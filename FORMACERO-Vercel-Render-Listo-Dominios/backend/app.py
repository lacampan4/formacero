import json
import hashlib
import secrets
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import jwt
from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
USERS_FILE = DATA_DIR / "users.json"
PRODUCTION_FILE = DATA_DIR / "production_base.json"

JWT_SECRET = os.getenv("JWT_SECRET", "CAMBIAR_ESTA_CLAVE_EN_RENDER")
JWT_ALGORITHM = "HS256"
TOKEN_MINUTES = int(os.getenv("TOKEN_MINUTES", "480"))
raw_origins = os.getenv("ALLOWED_ORIGINS", "*")
ALLOWED_ORIGINS = [x.strip() for x in raw_origins.split(",") if x.strip()] or ["*"]

app = FastAPI(title="FORMACERO Backend", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer(auto_error=False)

class LoginRequest(BaseModel):
    usuario: str
    password: str

def load_users():
    with USERS_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)

def load_base_data():
    with PRODUCTION_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)

def create_token(user):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user["username"],
        "name": user.get("name", user["username"]),
        "role": user.get("role", "user"),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=TOKEN_MINUTES)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    if not credentials:
        raise HTTPException(status_code=401, detail="No autenticado")
    try:
        return jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Token inválido o vencido")

@app.get("/")
def root():
    return {"ok": True, "service": "FORMACERO Backend", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"ok": True, "service": "formacero-backend"}

@app.post("/api/login")
def login(body: LoginRequest):
    user = load_users().get(body.usuario)
    if not user or not user.get("active", True):
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    if user.get("password_scheme") != "pbkdf2_sha256":
        raise HTTPException(status_code=500, detail="Configuración de contraseña inválida")
    try:
        salt = bytes.fromhex(user["salt"])
        iterations = int(user["iterations"])
        expected = hashlib.pbkdf2_hmac(
            "sha256", body.password.encode("utf-8"), salt, iterations
        ).hex()
    except Exception:
        raise HTTPException(status_code=500, detail="Configuración de contraseña inválida")
    if not secrets.compare_digest(expected, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    return {
        "access_token": create_token(user),
        "token_type": "bearer",
        "usuario": user["username"],
        "nombre": user.get("name", user["username"]),
        "rol": user.get("role", "user"),
        "expires_in": TOKEN_MINUTES * 60,
    }

@app.get("/api/me")
def me(user=Depends(get_current_user)):
    return {"usuario": user["sub"], "nombre": user.get("name", user["sub"]), "rol": user.get("role", "user")}

@app.post("/api/logout")
def logout(user=Depends(get_current_user)):
    return {"ok": True, "message": "Sesión cerrada", "usuario": user["sub"]}

@app.get("/api/production")
def production(
    desde: Optional[str] = Query(default=None),
    hasta: Optional[str] = Query(default=None),
    user=Depends(get_current_user),
):
    data = load_base_data()
    records = data.get("records", [])
    if desde:
        records = [r for r in records if r.get("f", "") >= desde]
    if hasta:
        records = [r for r in records if r.get("f", "") <= hasta]

    if desde or hasta:
        data = dict(data)
        data["records"] = records
        data["total_filas"] = len(records)
        dates = sorted({r.get("f") for r in records if r.get("f")})
        data["fecha_min"] = dates[0] if dates else desde
        data["fecha_max"] = dates[-1] if dates else hasta

    data["fuente"] = "Backend"
    data["usuario_consulta"] = user["sub"]
    return data

@app.post("/api/production/upload")
async def upload_production(file: UploadFile = File(...), user=Depends(get_current_user)):
    filename = (file.filename or "").lower()
    if not filename.endswith((".xlsx", ".xls", ".csv", ".txt")):
        raise HTTPException(status_code=400, detail="Formato no soportado")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Archivo vacío")
    return {
        "ok": True,
        "filename": file.filename,
        "bytes": len(content),
        "message": "Archivo recibido correctamente.",
        "usuario": user["sub"],
    }
