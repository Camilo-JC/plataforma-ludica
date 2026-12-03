"""Lógica de negocio para calcular el reporte de progreso del docente."""

from sqlmodel import Session, select

from app.modelos import Intento, Nino


def generar_reporte(sesion: Session, alias: str | None = None) -> list[dict]:
    """Devuelve una fila por niño ordenada por alias, con filtro opcional."""
    ninos = list(sesion.exec(select(Nino).order_by(Nino.alias)).all())
    if alias:
        filtro = alias.strip().lower()
        if filtro:
            ninos = [nino for nino in ninos if filtro in nino.alias.lower()]

    intentos = sesion.exec(select(Intento)).all()
    intentos_por_nino: dict[int, list[Intento]] = {}
    for intento in intentos:
        intentos_por_nino.setdefault(intento.nino_id, []).append(intento)

    filas = []
    for nino in ninos:
        if nino.id is None:
            continue
        lista_intentos = intentos_por_nino.get(nino.id, [])
        actividades_distintas = {i.actividad_id for i in lista_intentos}
        tiempo_total = sum(i.duracion_segundos for i in lista_intentos)
        filas.append(
            {
                "nino_id": nino.id,
                "alias": nino.alias,
                "avatar": nino.avatar,
                "intentos": len(lista_intentos),
                "actividades_completadas": len(actividades_distintas),
                "tiempo_juego_segundos": tiempo_total,
            }
        )
    return filas
