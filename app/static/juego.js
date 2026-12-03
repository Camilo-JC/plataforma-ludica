(() => {
  const zona = document.getElementById("zona-juego");
  if (!zona) return;

  const actividadId = Number(zona.dataset.actividadId);
  let preguntas = [];
  let indice = 0;
  let aciertos = 0;
  let insigniasPrevias = new Set();
  const inicioMs = Date.now();

  async function cargarInsigniasPrevias() {
    try {
      const resp = await fetch("/api/progreso");
      if (!resp.ok) return;
      const datos = await resp.json();
      insigniasPrevias = new Set(
        (datos.misiones || []).filter((m) => m.insignia).map((m) => m.id)
      );
    } catch (_) {
      // Ignorar si falla la consulta previa de progreso
    }
  }

  async function iniciar() {
    await cargarInsigniasPrevias();
    const resp = await fetch(`/api/actividades/${actividadId}/jugar`);
    if (!resp.ok) {
      zona.innerHTML = "<div class='alerta'>No pudimos cargar esta actividad.</div>";
      return;
    }
    const datos = await resp.json();
    preguntas = datos.preguntas || [];
    if (preguntas.length === 0) {
      zona.innerHTML = "<p>Esta actividad aún no tiene preguntas.</p>";
      return;
    }
    mostrarPregunta();
  }

  function mostrarPregunta() {
    const pregunta = preguntas[indice];
    zona.innerHTML = "";

    const progreso = document.createElement("p");
    progreso.className = "progreso-pregunta";
    progreso.textContent = `Pregunta ${indice + 1} de ${preguntas.length}`;

    const enunciado = document.createElement("h2");
    enunciado.className = "enunciado-pregunta";
    enunciado.textContent = pregunta.enunciado;

    const opcionesDiv = document.createElement("div");
    opcionesDiv.className = "opciones-juego";

    const feedback = document.createElement("div");
    feedback.className = "retroalimentacion";
    feedback.hidden = true;

    const btnSiguiente = document.createElement("button");
    btnSiguiente.type = "button";
    btnSiguiente.className = "boton boton-principal";
    btnSiguiente.hidden = true;
    btnSiguiente.textContent =
      indice + 1 < preguntas.length ? "Siguiente pregunta" : "Terminar actividad";

    pregunta.opciones.forEach((opcion) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "boton boton-opcion";
      btn.textContent = opcion;
      btn.addEventListener("click", () => responder(pregunta.id, opcion, opcionesDiv, feedback, btnSiguiente, btn));
      opcionesDiv.appendChild(btn);
    });

    btnSiguiente.addEventListener("click", () => {
      indice += 1;
      if (indice < preguntas.length) {
        mostrarPregunta();
      } else {
        finalizarActividad();
      }
    });

    zona.append(progreso, enunciado, opcionesDiv, feedback, btnSiguiente);
  }

  async function responder(preguntaId, opcion, opcionesDiv, feedback, btnSiguiente, btnElegido) {
    const botones = opcionesDiv.querySelectorAll("button");
    botones.forEach((b) => {
      b.disabled = true;
    });

    const resp = await fetch(`/api/actividades/${actividadId}/respuestas`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pregunta_id: preguntaId, respuesta: opcion }),
    });
    if (!resp.ok) {
      feedback.hidden = false;
      feedback.className = "alerta";
      feedback.textContent = "Error al verificar la respuesta.";
      return;
    }

    const resultado = await resp.json();
    feedback.hidden = false;
    if (resultado.correcta) {
      aciertos += 1;
      btnElegido.classList.add("opcion-correcta");
      feedback.className = "exito";
      feedback.textContent = "¡Muy bien!";
    } else {
      btnElegido.classList.add("opcion-incorrecta");
      feedback.className = "alerta";
      feedback.textContent = `Casi. La respuesta correcta es: ${resultado.respuesta_correcta}`;
    }
    btnSiguiente.hidden = false;
  }

  async function finalizarActividad() {
    const duracionSegundos = Math.max(1, Math.round((Date.now() - inicioMs) / 1000));
    const resp = await fetch("/api/intentos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        actividad_id: actividadId,
        aciertos,
        total: preguntas.length,
        duracion_segundos: duracionSegundos,
      }),
    });

    if (!resp.ok) {
      zona.innerHTML = "<div class='alerta'>No pudimos guardar tu intento. Intenta de nuevo.</div>";
      return;
    }

    const intento = await resp.json();
    let avisoMecanica = "";
    try {
      const progResp = await fetch("/api/progreso");
      if (progResp.ok) {
        const prog = await progResp.json();
        const misiones = prog.misiones || [];
        const nuevas = misiones.filter((m) => m.insignia && !insigniasPrevias.has(m.id));
        if (nuevas.length > 0) {
          const nombres = nuevas.map((m) => m.nombre).join(", ");
          avisoMecanica = `<div class="exito">★ ¡Ganaste una nueva insignia en la misión: ${nombres}!</div>`;
        } else if (misiones.length > 0) {
          const m = misiones[0];
          avisoMecanica = `<p class="progreso-pill">Misión "${m.nombre}": ${m.completadas} de ${m.total} actividades completadas</p>`;
        }
      }
    } catch (_) {
      // Continuar mostrando el resumen del intento
    }

    zona.innerHTML = `
      <div class="resumen-intento">
        <h2>¡Actividad terminada!</h2>
        <p class="puntaje-grande">${intento.aciertos} de ${intento.total} aciertos (${intento.porcentaje}%)</p>
        <p>Tu intento quedó guardado.</p>
        ${avisoMecanica}
      </div>
    `;
  }

  iniciar();
})();
