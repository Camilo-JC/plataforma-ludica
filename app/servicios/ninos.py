"""Lógica de negocio para consultar niños de una clase y registrar su ingreso."""

from sqlmodel import Session, select

from app.modelos import Clase, Nino

AVATARES: tuple[str, ...] = (
    "colibri",
    "tortuga",
    "delfin",
    "jaguar",
    "buho",
    "rana",
)

NOMBRES_AVATARES: dict[str, str] = {
    "colibri": "Colibrí",
    "tortuga": "Tortuga",
    "delfin": "Delfín",
    "jaguar": "Jaguar",
    "buho": "Búho",
    "rana": "Rana",
}


def obtener_clase_por_codigo(sesion: Session, codigo: str) -> Clase | None:
    """Busca una clase por su código normalizado a mayúsculas."""
    codigo_limpio = codigo.strip().upper()
    if not codigo_limpio:
        return None
    return sesion.exec(select(Clase).where(Clase.codigo == codigo_limpio)).first()


def listar_ninos_clase(sesion: Session, codigo: str) -> list[Nino] | None:
    """Devuelve los niños de la clase ordenados por id, o None si el código no existe."""
    clase = obtener_clase_por_codigo(sesion, codigo)
    if clase is None or clase.id is None:
        return None
    return list(
        sesion.exec(
            select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
        ).all()
    )


def ingresar_nino(
    sesion: Session, codigo: str, nino_id: int, avatar: str
) -> Nino | None:
    """Verifica clase y niño, actualiza su avatar y guarda en base de datos."""
    clase = obtener_clase_por_codigo(sesion, codigo)
    if clase is None or clase.id is None:
        return None

    nino = sesion.get(Nino, nino_id)
    if nino is None or nino.clase_id != clase.id:
        return None

    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return nino
