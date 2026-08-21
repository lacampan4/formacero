from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from app.database import Base

class LineaProduccion(Base):
    __tablename__ = "lineas_produccion"

    id = Column(String, primary_key=True)
    descripcion = Column(String)
    grupo = Column(String)
    tipo = Column(String)
    meta_diaria_u = Column(Float, default=0.0)

class OrdenFabricacion(Base):
    __tablename__ = "ordenes_fabricacion"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fecha = Column(Date, index=True)
    linea_id = Column(String, ForeignKey("lineas_produccion.id"), index=True)
    usuario_creador = Column(String)
    num_producto = Column(String)
    descripcion_producto = Column(String)
    articulo = Column(String)
    peso_produccion = Column(Float)
    cantidad_completada = Column(Integer)
    kg_primera = Column(Float, default=0.0)
    kg_segunda = Column(Float, default=0.0)
    kg_chatarra = Column(Float, default=0.0)