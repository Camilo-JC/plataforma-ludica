"""Reglas de negocio para la mecánica Misiones e insignias."""

from sqlmodel import Session, select

from app.modelos import Actividad, InsigniaGanada, Intento, Mision

UMBRAL_COMPLETADA_PORCENTAJE = 60


def progreso_mision(sesion: Session, nino_id: int, mision_id: int) -> tuple[int, int]:
    """Devuelve (actividades completadas, total de actividades) de una misión."""
    actividades_ids = list(
        sesion.exec(
            select(Actividad.id).where(Actividad.mision_id == mision_id)
        ).all()
    )
    ids_validos = [aid for aid in actividades_ids if aid is not None]
    total = len(ids_validos)
    if total == 0:
        return (0, 0)

    intentos = sesion.exec(
        select(Intento).where(
            Intento.nino_id == nino_id,
            Intento.actividad_id.in_(ids_validos),
        )
    ).all()
    completadas = {
        intento.actividad_id
        for intento in intentos
        if intento.total > 0
        and (intento.aciertos / intento.total) * 100 >= UMBRAL_COMPLETADA_PORCENTAJE
    }
    return (len(completadas), total)


def insignias(sesion: Session, nino_id: int) -> list[int]:
    """Devuelve los identificadores de misiones cuyas insignias ganó el niño."""
    filas = sesion.exec(
        select(InsigniaGanada.mision_id)
        .where(InsigniaGanada.nino_id == nino_id)
        .order_by(InsigniaGanada.mision_id)
    ).all()
    return list(filas)


def otorgar_insignias(sesion: Session, nino_id: int) -> list[int]:
    """Otorga una insignia por cada misión completa aún no obtenida."""
    ganadas = set(insignias(sesion, nino_id))
    misiones = sesion.exec(select(Mision).order_by(Mision.id)).all()
    nuevas: list[int] = []

    for mision in misiones:
        if mision.id is None or mision.id in ganadas:
            continue
        completadas, total = progreso_mision(sesion, nino_id, mision.id)
        if total > 0 and completadas == total:
            sesion.add(InsigniaGanada(nino_id=nino_id, mision_id=mision.id))
            nuevas.append(mision.id)

    if nuevas:
        sesion.commit()
    return nuevas


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Evalúa y otorga insignias tras registrar un intento."""
    otorgar_insignias(sesion, nino_id)


def progreso(sesion: Session, nino_id: int) -> dict:
    """Devuelve el estado de todas las misiones y sus insignias para el niño."""
    ganadas = set(insignias(sesion, nino_id))
    misiones = sesion.exec(select(Mision).order_by(Mision.id)).all()
    resultado = []
    for mision in misiones:
        if mision.id is None:
            continue
        completadas, total = progreso_mision(sesion, nino_id, mision.id)
        resultado.append(
            {
                "id": mision.id,
                "nombre": mision.nombre,
                "completadas": completadas,
                "total": total,
                "insignia": mision.id in ganadas,
            }
        )
    return {"misiones": resultado}


def estado_juego_nino(sesion: Session, nino_id: int) -> dict:
    """Construye misiones con sus actividades y actividades sin misión para /juego."""
    ganadas = set(insignias(sesion, nino_id))
    misiones = sesion.exec(select(Mision).order_by(Mision.id)).all()
    todas_actividades = sesion.exec(
        select(Actividad).order_by(Actividad.orden, Actividad.id)
    ).all()

    por_mision: dict[int, list[Actividad]] = {}
    otras_actividades: list[Actividad] = []
    for act in todas_actividades:
        if act.mision_id is None:
            otras_actividades.append(act)
        else:
            por_mision.setdefault(act.mision_id, []).append(act)

    misiones_vista = []
    for mision in misiones:
        if mision.id is None:
            continue
        completadas, total = progreso_mision(sesion, nino_id, mision.id)
        misiones_vista.append(
            {
                "id": mision.id,
                "nombre": mision.nombre,
                "historia": mision.historia,
                "completadas": completadas,
                "total": total,
                "insignia": mision.id in ganadas,
                "actividades": por_mision.get(mision.id, []),
            }
        )

    return {
        "misiones": misiones_vista,
        "otras_actividades": otras_actividades,
    }
