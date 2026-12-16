/**
 * messageQuest.js — Máquina de estados del mensaje secreto del sol.
 *
 * Flujo oficial:
 *   TEMPORAL_WORLD_IDLE → WAITING_FOR_PASSWORD → (PASSWORD_ERROR ⇄ WAITING)
 *   → PASSWORD_ACCEPTED → AUDIO_PLAYING → AUDIO_FINISHED → RETURN_READY
 *   → RETURN_TRANSITION → BIRTHDAY_RETURNED → FINAL_INTERACTION
 *
 * Todas las transiciones tienen guardas: una acción duplicada o fuera de orden
 * devuelve `false` sin disparar callbacks ni guardar progreso.
 */

export const QUEST_STATES = Object.freeze({
  TEMPORAL_WORLD_IDLE: "TEMPORAL_WORLD_IDLE",
  WAITING_FOR_PASSWORD: "WAITING_FOR_PASSWORD",
  PASSWORD_ERROR: "PASSWORD_ERROR",
  PASSWORD_ACCEPTED: "PASSWORD_ACCEPTED",
  AUDIO_PLAYING: "AUDIO_PLAYING",
  AUDIO_FINISHED: "AUDIO_FINISHED",
  RETURN_READY: "RETURN_READY",
  RETURN_TRANSITION: "RETURN_TRANSITION",
  BIRTHDAY_RETURNED: "BIRTHDAY_RETURNED",
  FINAL_INTERACTION: "FINAL_INTERACTION",
});

export const QUEST_EVENTS = Object.freeze({
  ENTER_TEMPORAL_WORLD: "ENTER_TEMPORAL_WORLD",
  OPEN_PASSWORD: "OPEN_PASSWORD",
  CANCEL_PASSWORD: "CANCEL_PASSWORD",
  PASSWORD_RETRY: "PASSWORD_RETRY",
  PASSWORD_REJECTED: "PASSWORD_REJECTED",
  PASSWORD_ACCEPTED: "PASSWORD_ACCEPTED",
  AUDIO_START: "AUDIO_START",
  AUDIO_END: "AUDIO_END",
  RETURN_ENABLE: "RETURN_ENABLE",
  RETURN_START: "RETURN_START",
  RETURN_COMPLETE: "RETURN_COMPLETE",
  FINAL_INTERACTION_START: "FINAL_INTERACTION_START",
});

const TRANSITIONS = Object.freeze({
  [QUEST_EVENTS.ENTER_TEMPORAL_WORLD]: {
    from: ["BOOT"],
    to: QUEST_STATES.TEMPORAL_WORLD_IDLE,
  },
  [QUEST_EVENTS.OPEN_PASSWORD]: {
    from: [QUEST_STATES.TEMPORAL_WORLD_IDLE],
    to: QUEST_STATES.WAITING_FOR_PASSWORD,
  },
  [QUEST_EVENTS.CANCEL_PASSWORD]: {
    from: [QUEST_STATES.WAITING_FOR_PASSWORD, QUEST_STATES.PASSWORD_ERROR],
    to: QUEST_STATES.TEMPORAL_WORLD_IDLE,
  },
  [QUEST_EVENTS.PASSWORD_RETRY]: {
    from: [QUEST_STATES.PASSWORD_ERROR],
    to: QUEST_STATES.WAITING_FOR_PASSWORD,
  },
  [QUEST_EVENTS.PASSWORD_REJECTED]: {
    from: [QUEST_STATES.WAITING_FOR_PASSWORD, QUEST_STATES.PASSWORD_ERROR],
    to: QUEST_STATES.PASSWORD_ERROR,
  },
  [QUEST_EVENTS.PASSWORD_ACCEPTED]: {
    from: [QUEST_STATES.WAITING_FOR_PASSWORD, QUEST_STATES.PASSWORD_ERROR],
    to: QUEST_STATES.PASSWORD_ACCEPTED,
  },
  [QUEST_EVENTS.AUDIO_START]: {
    from: [QUEST_STATES.PASSWORD_ACCEPTED],
    to: QUEST_STATES.AUDIO_PLAYING,
  },
  [QUEST_EVENTS.AUDIO_END]: {
    from: [QUEST_STATES.AUDIO_PLAYING],
    to: QUEST_STATES.AUDIO_FINISHED,
  },
  [QUEST_EVENTS.RETURN_ENABLE]: {
    from: [QUEST_STATES.AUDIO_FINISHED],
    to: QUEST_STATES.RETURN_READY,
  },
  [QUEST_EVENTS.RETURN_START]: {
    from: [QUEST_STATES.RETURN_READY],
    to: QUEST_STATES.RETURN_TRANSITION,
  },
  [QUEST_EVENTS.RETURN_COMPLETE]: {
    from: [QUEST_STATES.RETURN_TRANSITION],
    to: QUEST_STATES.BIRTHDAY_RETURNED,
  },
  [QUEST_EVENTS.FINAL_INTERACTION_START]: {
    from: [QUEST_STATES.BIRTHDAY_RETURNED],
    to: QUEST_STATES.FINAL_INTERACTION,
  },
});

const STORAGE_KEY = "cumpleanacho.solarMessage.progress.v1";

function normalizePassword(value) {
  return String(value ?? "")
    .normalize("NFC")
    .trim()
    .toLowerCase();
}

function readStoredProgress() {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" ? parsed : {};
  } catch {
    return {};
  }
}

export class MessageQuest {
  constructor({ password, onTransition = null, storageKey = STORAGE_KEY } = {}) {
    this.password = normalizePassword(password);
    this.onTransition = onTransition;
    this.storageKey = storageKey;
    this.state = "BOOT";
    this.history = [];
    this.progress = readStoredProgress();
    this.progress.lastState = this.state;
    this.completed = Boolean(this.progress.completed);
  }

  static normalizePassword = normalizePassword;

  can(event) {
    const rule = TRANSITIONS[event];
    return Boolean(rule && rule.from.includes(this.state));
  }

  _saveProgress() {
    this.progress.lastState = this.state;
    this.progress.updatedAt = new Date().toISOString();
    try {
      window.localStorage.setItem(this.storageKey, JSON.stringify(this.progress));
    } catch {
      // El guardado es best-effort: el juego debe seguir funcionando en modo privado.
    }
  }

  _transition(event, payload = {}) {
    const rule = TRANSITIONS[event];
    if (!rule || !rule.from.includes(this.state)) return false;

    const from = this.state;
    this.state = rule.to;
    this.history.push({ event, from, to: rule.to, at: Date.now() });

    if (event === QUEST_EVENTS.PASSWORD_ACCEPTED) {
      this.progress.passwordAccepted = true;
      this.progress.passwordAcceptedAt = new Date().toISOString();
    }
    if (event === QUEST_EVENTS.AUDIO_END) {
      if (payload.simulated) {
        this.progress.audioSimulated = true;
      } else {
        this.progress.audioCompleted = true;
        this.progress.audioCompletedAt = new Date().toISOString();
      }
    }
    if (event === QUEST_EVENTS.RETURN_COMPLETE) {
      this.progress.birthdayReturned = true;
    }

    this._saveProgress();

    if (this.onTransition) {
      this.onTransition({ event, from, to: rule.to, payload, progress: this.progress });
    }
    if (typeof window !== "undefined" && typeof window.dispatchEvent === "function") {
      try {
        window.dispatchEvent(
          new CustomEvent("solar-message-state", {
            detail: { event, from, to: rule.to, payload },
          })
        );
      } catch {
        // CustomEvent no disponible: no es crítico para el juego.
      }
    }
    return true;
  }

  enterTemporalWorld() {
    return this._transition(QUEST_EVENTS.ENTER_TEMPORAL_WORLD);
  }

  openPassword() {
    return this._transition(QUEST_EVENTS.OPEN_PASSWORD);
  }

  cancelPassword() {
    return this._transition(QUEST_EVENTS.CANCEL_PASSWORD);
  }

  notifyPasswordInput() {
    if (this.state !== QUEST_STATES.PASSWORD_ERROR) return false;
    return this._transition(QUEST_EVENTS.PASSWORD_RETRY);
  }

  /**
   * Valida una contraseña sin distinguir mayúsculas/minúsculas y recortando espacios.
   * @returns {{ok:boolean, state:string}|null} null si la acción está fuera de orden.
   */
  submitPassword(rawValue) {
    if (
      this.state !== QUEST_STATES.WAITING_FOR_PASSWORD &&
      this.state !== QUEST_STATES.PASSWORD_ERROR
    ) {
      return null;
    }

    const normalized = normalizePassword(rawValue);
    if (normalized.length > 0 && normalized === this.password) {
      const accepted = this._transition(QUEST_EVENTS.PASSWORD_ACCEPTED);
      return accepted ? { ok: true, state: this.state } : null;
    }

    const rejected = this._transition(QUEST_EVENTS.PASSWORD_REJECTED);
    return rejected ? { ok: false, state: this.state } : null;
  }

  startAudio() {
    return this._transition(QUEST_EVENTS.AUDIO_START);
  }

  finishAudio({ simulated = false } = {}) {
    return this._transition(QUEST_EVENTS.AUDIO_END, { simulated });
  }

  enableReturn() {
    return this._transition(QUEST_EVENTS.RETURN_ENABLE);
  }

  beginReturn() {
    return this._transition(QUEST_EVENTS.RETURN_START);
  }

  completeReturn() {
    return this._transition(QUEST_EVENTS.RETURN_COMPLETE);
  }

  beginFinalInteraction() {
    return this._transition(QUEST_EVENTS.FINAL_INTERACTION_START);
  }

  markCompleted() {
    this.completed = true;
    this.progress.completed = true;
    this.progress.completedAt = new Date().toISOString();
    this._saveProgress();
    return true;
  }

  reset({ clearProgress = false } = {}) {
    this.state = "BOOT";
    this.history = [];
    this.completed = false;
    if (clearProgress) {
      this.progress = {};
      try {
        window.localStorage.removeItem(this.storageKey);
      } catch {
        // Sin almacenamiento disponible.
      }
    } else {
      this.progress.lastState = this.state;
      this._saveProgress();
    }
  }

  getProgress() {
    return { ...this.progress };
  }

  serialize() {
    return {
      state: this.state,
      completed: this.completed,
      progress: this.getProgress(),
      history: this.history.map((h) => ({ event: h.event, from: h.from, to: h.to })),
    };
  }
}
