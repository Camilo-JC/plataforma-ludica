"""Contenido inicial del curso de Ciencias."""

import os

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Docente, Mision, Nino, Pregunta
from app.servicios.docentes import crear_docente


def cargar_datos_iniciales(sesion: Session) -> None:
    """Inserta una clase, tres niños y tres actividades si no hay clases."""
    if sesion.exec(select(Clase).limit(1)).first() is not None:
        return

    clase = Clase(nombre="Exploradores de Ciencias", codigo="CIE826")
    sesion.add(clase)
    sesion.flush()
    if clase.id is None:
        raise RuntimeError("La base de datos no asignó un identificador a la clase.")

    sesion.add_all(
        [
            Nino(alias="Colibrí Curioso", avatar="colibri", clase_id=clase.id),
            Nino(alias="Tortuga Viajera", avatar="tortuga", clase_id=clase.id),
            Nino(alias="Delfín Azul", avatar="delfin", clase_id=clase.id),
        ]
    )

    actividades = (
        (
            "Exploradores de los seres vivos",
            "Descubre características de plantas y animales, cómo crecen y dónde viven.",
            [
                (
                    "¿Cuál de estos seres vivos es una planta?",
                    ["Pez", "Árbol", "Perro"],
                    "Árbol",
                ),
                (
                    "¿Qué dos cosas ayudan a muchas plantas a crecer?",
                    ["Caramelos y juguetes", "Zapatos y cuadernos", "Agua y luz del Sol"],
                    "Agua y luz del Sol",
                ),
                (
                    "¿En qué puede convertirse una oruga?",
                    ["Mariposa", "Roca", "Hongo"],
                    "Mariposa",
                ),
                (
                    "¿Dónde vive normalmente un pez?",
                    ["En un árbol", "En una cueva seca", "En el agua"],
                    "En el agua",
                ),
                (
                    "¿Cuál de estos animales nace de un huevo?",
                    ["Tortuga", "Gato", "Perro"],
                    "Tortuga",
                ),
            ],
        ),
        (
            "Mi cuerpo por dentro",
            "Conoce algunos órganos, sentidos y hábitos que ayudan a cuidar el cuerpo.",
            [
                (
                    "¿Qué órgano bombea la sangre por el cuerpo?",
                    ["Estómago", "Pulmón", "Corazón"],
                    "Corazón",
                ),
                (
                    "¿Con qué parte del cuerpo escuchamos sonidos?",
                    ["Codos", "Oídos", "Rodillas"],
                    "Oídos",
                ),
                (
                    "¿Qué órganos nos ayudan a respirar?",
                    ["Pulmones", "Dientes", "Huesos"],
                    "Pulmones",
                ),
                (
                    "¿Qué hábito ayuda a cuidar los dientes?",
                    ["Morder piedras", "No lavarlos nunca", "Cepillarlos cada día"],
                    "Cepillarlos cada día",
                ),
                (
                    "¿Qué función cumplen los huesos del esqueleto?",
                    [
                        "Digieren la comida",
                        "Sostienen el cuerpo y protegen algunos órganos",
                        "Hacen que el pelo crezca",
                    ],
                    "Sostienen el cuerpo y protegen algunos órganos",
                ),
            ],
        ),
        (
            "Guardianes del medio ambiente",
            "Practica acciones sencillas para cuidar el agua, reducir la basura "
            "y proteger a los animales.",
            [
                (
                    "¿Qué acción ahorra agua mientras te cepillas los dientes?",
                    ["Dejarlo abierto", "Llenar la tina", "Cerrar el grifo"],
                    "Cerrar el grifo",
                ),
                (
                    "¿Qué haces con una hoja de papel limpia que ya no necesitas para reciclarla?",
                    [
                        "Ponerla en el lugar de reciclaje de papel",
                        "Tirarla al río",
                        "Enterrarla en el parque",
                    ],
                    "Ponerla en el lugar de reciclaje de papel",
                ),
                (
                    "¿Cómo protegemos a los animales silvestres?",
                    [
                        "Llevándolos a casa",
                        "Dejándolos vivir en su hábitat",
                        "Destruyendo sus nidos",
                    ],
                    "Dejándolos vivir en su hábitat",
                ),
                (
                    "¿Qué acción ayuda a producir menos basura?",
                    [
                        "Usar muchos vasos desechables",
                        "Tirar botellas en el campo",
                        "Reutilizar una botella limpia",
                    ],
                    "Reutilizar una botella limpia",
                ),
                (
                    "¿Qué debemos hacer con la basura al visitar un parque?",
                    ["Ponerla en un basurero", "Dejarla bajo un árbol", "Tirarla al lago"],
                    "Ponerla en un basurero",
                ),
            ],
        ),
    )

    mision = Mision(
        nombre="Exploradores de la Naturaleza",
        historia=(
            "Recorre el museo de Ciencias para descubrir los seres vivos, "
            "cuidar tu cuerpo y proteger el medio ambiente."
        ),
    )
    sesion.add(mision)
    sesion.flush()
    if mision.id is None:
        raise RuntimeError("La base de datos no asignó un identificador a la misión.")

    for orden, (titulo, descripcion, preguntas) in enumerate(actividades, start=1):
        actividad = Actividad(
            titulo=titulo,
            descripcion=descripcion,
            orden=orden,
            mision_id=mision.id,
        )
        sesion.add(actividad)
        sesion.flush()
        if actividad.id is None:
            raise RuntimeError("La base de datos no asignó un identificador a la actividad.")

        for enunciado, opciones, respuesta_correcta in preguntas:
            sesion.add(
                Pregunta(
                    enunciado=enunciado,
                    opciones=opciones,
                    respuesta_correcta=respuesta_correcta,
                    actividad_id=actividad.id,
                )
            )

    sesion.commit()


def asegurar_docente_inicial(sesion: Session) -> None:
    """Crea el docente inicial desde DOCENTE_CONTRASENA si no existe ninguno."""
    contrasena = os.getenv("DOCENTE_CONTRASENA", "")
    if not contrasena:
        return
    if sesion.exec(select(Docente).limit(1)).first() is not None:
        return
    crear_docente(sesion, "docente", contrasena)
