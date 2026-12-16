/**
 * config.js — Configuración del Videojuego
 * UN CUMPLEAÑOS FUERA DEL TIEMPO — un juego para el cumpleaños de NACHO
 *
 * El protagonista y la dedicatoria están fijados en este archivo. El juego
 * no se personaliza desde la interfaz ni por parámetros de URL.
 *
 * El mensaje secreto del sol se configura en `secretMessage`.
 * IMPORTANTE: el audio personal es un archivo real ya integrado.
 * No se genera audio ficticio ni se reemplaza por música.
 */

const params = new URLSearchParams(window.location.search);

const hostname = window.location.hostname;
const isLocalHost = ["localhost", "127.0.0.1", "[::1]", ""].includes(hostname);
const isDevelopment = isLocalHost || params.get("dev") === "1";

export const GAME_CONFIG = {
  title: "UN CUMPLEAÑOS FUERA DEL TIEMPO",
  subtitle: "Una pequeña aventura temporal hecha a mano",

  // === PROTAGONISTA Y CIERRE (FIJOS) ===
  protagonistName: "NACHO",
  dedicationMessage:
    "¡Feliz cumpleaños! Que nunca te falten ideas, aventuras ni motivos para sorprenderte.",

  // === AUDIO Y RENDIMIENTO ===
  soundEnabledByDefault: true,
  maxPixelRatio: 2.0,
  isDevelopment,

  // === MENSAJE SECRETO DEL SOL ===
  secretMessage: {
    // Contraseña exacta. Se valida sin distinguir mayúsculas/minúsculas y recortando espacios.
    password: "solazo",

    // Textos oficiales del mensaje
    title: "UN MENSAJE PARA VOS",
    subtitle: "Hay algo esperando del otro lado del tiempo",
    instruction: "Escribí la contraseña para desbloquear el mensaje",
    errorText: "Esa no es la contraseña. El mensaje sigue protegido",
    acceptedText: "CONTRASEÑA CORRECTA",
    waitingText: "Tenés un mensaje esperando",
    playingText: "REPRODUCIENDO MENSAJE...",
    deliveredText: "El mensaje ha llegado a su destino",
    returnHint: "TOCÁ EL SOL PARA REGRESAR",
    sunHotspot: "EL MENSAJE ESTÁ AQUÍ",
    sunHoverText: "EL MENSAJE ESTÁ AQUÍ",

    // Compañera temporal
    companionLine1:
      "«Encontramos algo que no pertenece a esta dimensión. Parece que alguien dejó un mensaje para vos».",
    companionLine2:
      "«Pero está protegido. Para descubrirlo vas a necesitar una contraseña».",
    companionLine3:
      "«Creo que ya es hora de volver. Tu cumpleaños todavía no terminó».",

    // Cierre en el cumpleaños
    docName: "Doc Brown",
    docLine: "«¡Por fin! ¡Pensé que te habías perdido en otra época!»",
    narratorLine:
      "«Al final, algunos viajes son mucho más largos de lo que parecen. Pero lo importante es volver para seguir celebrando».",

    // === AUDIO PERSONAL (archivo real entregado) ===
    // Opción A (recomendada): asigná acá la ruta exacta del archivo entregado.
    // Ejemplo: "./assets/audio/mensaje_personal/mensaje.mp3"
    audioFile: params.get("audio") || "",

    // Opción B: dejá `audioFile` vacío y colocá el archivo en esta carpeta
    // con alguno de los nombres de `audioCandidates`. Se detecta solo.
    audioFolder: "./assets/audio/mensaje_personal/",
    audioCandidates: ["mensaje.mp3", "mensaje.wav", "mensaje.ogg"],
    audioVolume: 1.0,
    audioProbeTimeoutMs: 4500,

    // Aviso técnico visible únicamente en desarrollo cuando falta el archivo.
    pendingDevText:
      "CONTENIDO PENDIENTE: falta el archivo de audio del mensaje en assets/audio/mensaje_personal/ (MP3, WAV u OGG).",
    pendingProdText:
      "El mensaje todavía no está disponible. Avisale a quien preparó esta sorpresa.",
  },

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
      // La línea 1 se muestra al entrar; la línea 2 aparece tras una pausa.
      dialogue: "",
      interactionHint: "Tocá o hacé clic en el sol dorado",
      hotspotLabel: "EL MENSAJE ESTÁ AQUÍ",
    },
    3: {
      // Escena legacy: ya no forma parte del recorrido del mensaje del sol.
      id: 3,
      title: "Escena 3 · Taller del tiempo",
      speakerKey: "companion",
      speakerLabel: "Compañera temporal",
      dialogue:
        "«La pieza ya está lista. Activá el mecanismo y volvemos a la fiesta».",
      interactionHint: "Activá el botón naranja del mecanismo central",
    },
    4: {
      // La habitación del cumpleaños es el tercer y último acto del recorrido nuevo.
      id: 4,
      title: "Escena 3 · El regreso",
      speakerKey: "doc",
      speakerLabel: "Doc Brown",
      dialogue: "",
      interactionHint: "Tocá la torta para soplar las velas",
      cakeHotspot: "SOPLAR LAS VELAS",
      cakeHoverText: "TOCÁ LA TORTA",
    },
  },
};
