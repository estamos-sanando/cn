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

  // === GUION: cumpleaños, paréntesis temporal y regreso ===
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
      speakerKey: "companion",
      speakerLabel: "Compañera temporal",
      dialogue:
        "«Esto es solo un desvío de tu cumpleaños. Recuperemos la pieza y la máquina te llevará de vuelta».",
      interactionHint: "Tocá o hacé clic en la pieza temporal brillante",
    },
    3: {
      id: 3,
      title: "Escena 3 · Taller del tiempo",
      speakerKey: "companion",
      speakerLabel: "Compañera temporal",
      dialogue:
        "«La pieza ya está lista. Activá el mecanismo y volvemos a la fiesta».",
      interactionHint: "Activá el botón naranja del mecanismo central",
    },
    4: {
      id: 4,
      title: "Escena 4 · El regreso",
      speakerKey: "narrator",
      speakerLabel: "Narrador",
      dialogue:
        "«La máquina se apagó y el cumpleaños seguía esperándolo. Lo extraordinario había sido un paréntesis; la celebración, no».",
    },
  },
};
