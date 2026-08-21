import json
import os
import secrets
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
PRODUCTION_FILE = DATA_DIR / "production_base.json"

# Authentication is managed ONLY with Render Environment Variables.
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "").strip()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
ADMIN_NAME = os.getenv("ADMIN_NAME", "Administrador").strip() or "Administrador"
ADMIN_ROLE = os.getenv("ADMIN_ROLE", "admin").strip() or "admin"

JWT_SECRET = os.getenv("JWT_SECRET", "").strip()
JWT_ALGORITHM = "HS256"
TOKEN_MINUTES = int(os.getenv("TOKEN_MINUTES", "480"))

raw_origins = os.getenv("ALLOWED_ORIGINS", "")
ALLOWED_ORIGINS = [x.strip() for x in raw_origins.split(",") if x.strip()]

if not ADMIN_USERNAME or not ADMIN_PASSWORD:
    raise RuntimeError(
        "Faltan ADMIN_USERNAME y/o ADMIN_PASSWORD en las variables de entorno de Render."
    )

if not JWT_SECRET:
    raise RuntimeError("Falta JWT_SECRET en las variables de entorno de Render.")

if not ALLOWED_ORIGINS:
    raise RuntimeError("Falta ALLOWED_ORIGINS en las variables de entorno de Render.")

app = FastAPI(title="FORMACERO Backend", version="1.1.0")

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


def load_base_data():
    with PRODUCTION_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def create_token():
    now = datetime.now(timezone.utc)
    payload = {
        "sub": ADMIN_USERNAME,
        "name": ADMIN_NAME,
        "role": ADMIN_ROLE,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=TOKEN_MINUTES)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
):
    if not credentials:
        raise HTTPException(status_code=401, detail="No autenticado")

    try:
        return jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Token inválido o vencido")


@app.get("/")
def root():
    return {
        "ok": True,
        "service": "FORMACERO Backend",
        "version": "1.1.0",
    }


@app.get("/health")
def health():
    return {
        "ok": True,
        "service": "formacero-backend",
        "auth": "environment",
    }


@app.post("/api/login")
def login(body: LoginRequest):
    username_ok = secrets.compare_digest(
        body.usuario.strip(),
        ADMIN_USERNAME,
    )
    password_ok = secrets.compare_digest(
        body.password,
        ADMIN_PASSWORD,
    )

    if not username_ok or not password_ok:
        raise HTTPException(
            status_code=401,
            detail="Usuario o contraseña incorrectos",
        )

    return {
        "access_token": create_token(),
        "token_type": "bearer",
        "usuario": ADMIN_USERNAME,
        "nombre": ADMIN_NAME,
        "rol": ADMIN_ROLE,
        "expires_in": TOKEN_MINUTES * 60,
    }


@app.get("/api/me")
def me(user=Depends(get_current_user)):
    return {
        "usuario": user["sub"],
        "nombre": user.get("name", user["sub"]),
        "rol": user.get("role", "user"),
    }


@app.post("/api/logout")
def logout(user=Depends(get_current_user)):
    return {
        "ok": True,
        "message": "Sesión cerrada",
        "usuario": user["sub"],
    }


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
async def upload_production(
    file: UploadFile = File(...),
    user=Depends(get_current_user),
):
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
