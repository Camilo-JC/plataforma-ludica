"""Esquemas de validación y respuesta para la API."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

AvatarValido = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


class NinoRespuesta(BaseModel):
    """Datos públicos de un niño para respuestas de la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    alias: str
    avatar: str


class IngresoEntrada(BaseModel):
    """Datos enviados por el niño para ingresar a una clase."""

    codigo: str
    nino_id: int
    avatar: AvatarValido


class PreguntaEntrada(BaseModel):
    """Datos necesarios para crear una pregunta."""

    enunciado: str
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @model_validator(mode="after")
    def validar_respuesta_correcta(self):
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return self


class ActividadEntrada(BaseModel):
    """Datos necesarios para crear o reemplazar una actividad."""

    titulo: str = Field(min_length=1)
    descripcion: str = ""
    orden: int = Field(default=1, ge=1)
    preguntas: list[PreguntaEntrada] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def validar_titulo(cls, titulo: str) -> str:
        if not titulo.strip():
            raise ValueError("El título no puede estar vacío.")
        return titulo


class PreguntaRespuesta(PreguntaEntrada):
    """Pregunta con su identificador de base de datos."""

    model_config = ConfigDict(from_attributes=True)

    id: int


class ActividadRespuesta(BaseModel):
    """Actividad con sus preguntas para las respuestas de la API."""

    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: list[PreguntaRespuesta]
