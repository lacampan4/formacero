from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from typing import Optional
import pandas as pd
import io

from app.database import Base, engine, get_db
from app.models import OrdenFabricacion, LineaProduccion

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Backend Formaceros")

# Permite peticiones desde Vercel o local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "ok", "message": "API Formaceros conectada correctamente"}

@app.post("/api/import/excel")
async def importar_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not (file.filename.endswith(".xlsx") or file.filename.endswith(".csv")):
        raise HTTPException(status_code=400, detail="El archivo debe ser .xlsx o .csv")
    
    contents = await file.read()
    
    if file.filename.endswith(".xlsx"):
        df = pd.read_excel(io.BytesIO(contents))
    else:
        df = pd.read_csv(io.BytesIO(contents))
    
    filas_procesadas = 0
    for _, row in df.iterrows():
        linea_id = str(row.get("Línea", "DESCONOCIDO"))
        linea = db.query(LineaProduccion).filter(LineaProduccion.id == linea_id).first()
        if not linea:
            linea = LineaProduccion(
                id=linea_id,
                descripcion=str(row.get("Desc. Línea", "")),
                grupo=str(row.get("Grupo", "General")),
                tipo=str(row.get("Tipo", "Estándar")),
                meta_diaria_u=float(row.get("Meta Diaria U", 0.0))
            )
            db.add(linea)
            db.commit()

        orden = OrdenFabricacion(
            fecha=pd.to_datetime(row.get("Fecha")).date(),
            linea_id=linea_id,
            usuario_creador=str(row.get("Usuario Creador", "")),
            num_producto=str(row.get("N° Producto", "")),
            descripcion_producto=str(row.get("Descripción Producto", "")),
            articulo=str(row.get("Artículo", "")),
            peso_produccion=float(row.get("Peso Producción", 0.0)),
            cantidad_completada=int(row.get("Cantidad Completada", 0)),
            kg_primera=float(row.get("Kg 1ª Calidad", 0.0)),
            kg_segunda=float(row.get("Kg 2ª Calidad", 0.0)),
            kg_chatarra=float(row.get("Kg Chatarra", 0.0)),
        )
        db.add(orden)
        filas_procesadas += 1

    db.commit()
    return {"status": "exito", "filas_procesadas": filas_procesadas}

@app.get("/api/kpis")
def obtener_kpis(
    desde: Optional[date] = None,
    hasta: Optional[date] = None,
    recurso: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(
        func.coalesce(func.sum(OrdenFabricacion.peso_produccion), 0).label("total_kg"),
        func.coalesce(func.sum(OrdenFabricacion.kg_primera), 0).label("total_primera"),
        func.coalesce(func.sum(OrdenFabricacion.kg_segunda), 0).label("total_segunda"),
        func.coalesce(func.sum(OrdenFabricacion.kg_chatarra), 0).label("total_merma"),
    )

    if desde:
        query = query.filter(OrdenFabricacion.fecha >= desde)
    if hasta:
        query = query.filter(OrdenFabricacion.fecha <= hasta)
    if recurso and recurso != "__all__":
        query = query.filter(OrdenFabricacion.linea_id == recurso)

    res = query.first()
    total_kg = res.total_kg or 1.0

    return {
        "kg_totales": res.total_kg,
        "porcentaje_primera": round((res.total_primera / total_kg) * 100, 2),
        "porcentaje_segunda": round((res.total_segunda / total_kg) * 100, 2),
        "porcentaje_merma": round((res.total_merma / total_kg) * 100, 2)
    }

@app.get("/api/lineas")
def listar_lineas(db: Session = Depends(get_db)):
    return db.query(LineaProduccion).all()