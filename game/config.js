/**
 * config.js — Configuración Editable del Videojuego
 * UN CUMPLEAÑOS FUERA DEL TIEMPO
 *
 * Podés editar libremente `protagonistName` y `dedicationMessage` aquí,
 * o pasar parámetros en la URL: ?nombre=Nacho&dedicatoria=Tu+mensaje
 */

const params = new URLSearchParams(window.location.search);

export const GAME_CONFIG = {
  title: "UN CUMPLEAÑOS FUERA DEL TIEMPO",
  subtitle: "Una pequeña aventura temporal hecha a mano",

  // === PERSONALIZACIÓN EDITABLE ===
  protagonistName: (params.get("nombre") || "Nacho").trim(),
  dedicationMessage: (
    params.get("dedicatoria") ||
    "¡Feliz cumpleaños! Que nunca te falten ideas, aventuras ni motivos para sorprenderte."
  ).trim(),

  // === AUDIO Y RENDIMIENTO ===
  soundEnabledByDefault: true,
  maxPixelRatio: 2.0,

  // === GUION Y DIÁLOGOS OFICIALES DE LAS 4 ESCENAS ===
  scenes: {
    1: {
      id: 1,
      title: "Escena 1 · El cumpleaños",
      speakerKey: "narrator",
      speakerLabel: "Narrador",
      dialogue:
        "«Hoy parecía un cumpleaños normal... hasta que el tiempo decidió hacer otra cosa».",
      actionButtonText: "INICIAR VIAJE",
    },
    2: {
      id: 2,
      title: "Escena 2 · Dimensión desconocida",
      speakerKey: "visitor",
      speakerLabel: "Visitante del futuro",
      dialogue:
        "«¡Por fin llegaste! Tenemos un pequeño problema temporal».",
      interactionHint: "Tocá o hacé clic en la pieza temporal brillante",
    },
    3: {
      id: 3,
      title: "Escena 3 · Taller del inventor",
      speakerKey: "inventor",
      speakerLabel: "Inventor imposible",
      dialogue:
        "«¡Excelente! Ahora solo falta activar el mecanismo. No preguntes qué puede salir mal».",
      interactionHint: "Activá el botón naranja del mecanismo central",
    },
    4: {
      id: 4,
      title: "Escena 4 · El regreso",
      speakerKey: "guardian",
      speakerLabel: "Guardián del tiempo",
      dialogue:
        "«Toda aventura merece un regreso. Y hoy, especialmente, una celebración».",
    },
  },
};
