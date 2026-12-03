"""Modelos de datos con SQLModel para la plataforma lúdica."""

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime
from sqlmodel import Field, SQLModel

from app.servicios.fechas import ahora_colombia


class Clase(SQLModel, table=True):
    """Representa una clase escolar identificada por un código único."""

    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    codigo: str = Field(min_length=6, max_length=6, unique=True)


class Nino(SQLModel, table=True):
    """Representa a un niño inscrito en una clase con su alias y avatar."""

    id: int | None = Field(default=None, primary_key=True)
    alias: str
    avatar: str
    clase_id: int = Field(foreign_key="clase.id")


class Actividad(SQLModel, table=True):
    """Representa una actividad de Ciencias con un orden dentro del curso."""

    id: int | None = Field(default=None, primary_key=True)
    titulo: str
    descripcion: str = Field(default="")
    orden: int = Field(default=1, ge=1)


class Pregunta(SQLModel, table=True):
    """Representa una pregunta de selección múltiple perteneciente a una actividad."""

    id: int | None = Field(default=None, primary_key=True)
    enunciado: str
    opciones: list[str] = Field(sa_column=Column(JSON))
    respuesta_correcta: str
    actividad_id: int = Field(foreign_key="actividad.id")


class Intento(SQLModel, table=True):
    """Representa un intento completado por un niño en una actividad."""

    id: int | None = Field(default=None, primary_key=True)
    nino_id: int = Field(foreign_key="nino.id")
    actividad_id: int = Field(foreign_key="actividad.id")
    aciertos: int
    total: int
    duracion_segundos: int
    fecha: datetime = Field(
        default_factory=ahora_colombia,
        sa_column=Column(DateTime),
    )


__all__ = ["Clase", "Nino", "Actividad", "Pregunta", "Intento"]
