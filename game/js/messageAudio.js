/**
 * messageAudio.js — Reproductor del audio personal del mensaje.
 *
 * No genera audio ficticio, TTS ni música de reemplazo. Busca un archivo real
 * configurado en `GAME_CONFIG.secretMessage` (MP3, WAV u OGG) y expone
 * progreso real, `ended`, errores y bloqueo de reproducciones duplicadas.
 */

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

export class MessageAudio {
  constructor(config, callbacks = {}) {
    this.config = config || {};
    this.cb = callbacks;

    this.element = null;
    this.source = null;
    this.available = null;
    this.prepared = false;
    this._preparePromise = null;
    this._probeResults = [];

    this.playing = false;
    this._hasEnded = false;
    this._starting = false;
    this._unlocking = false;
    this._unlocked = false;
    this._playRequested = false;
    this._lastError = null;
    this._needsGesture = false;
    this._endedNotified = false;
    this._bound = false;

    this._onTimeUpdate = () => this._notifyProgress();
    this._onLoadedMetadata = () => this._notifyDuration();
    this._onPlay = () => {
      if (this._unlocking) return;
      if (this.playing) return;
      this.playing = true;
      this._needsGesture = false;
      if (this.cb.onStarted) {
        this.cb.onStarted({
          source: this.source,
          duration: this.getDuration(),
        });
      }
      this._notifyProgress();
    };
    this._onEnded = () => {
      if (this._endedNotified) return;
      this._endedNotified = true;
      this.playing = false;
      this._hasEnded = true;
      if (this.cb.onEnded) {
        this.cb.onEnded({
          source: this.source,
          duration: this.getDuration(),
        });
      }
    };
    this._onError = () => {
      if (this._unlocking) return;
      this.playing = false;
      this._lastError = "playback_error";
      if (this.cb.onError) {
        this.cb.onError(new Error("No se pudo reproducir el audio del mensaje."));
      }
    };
  }

  getCandidates() {
    const configuredFile = String(this.config.audioFile || "").trim();
    if (configuredFile) return [configuredFile];

    const folder = String(this.config.audioFolder || "./assets/audio/mensaje_personal/");
    const normalizedFolder = folder.endsWith("/") ? folder : `${folder}/`;
    const candidates = Array.isArray(this.config.audioCandidates)
      ? this.config.audioCandidates
      : ["mensaje.mp3", "mensaje.wav", "mensaje.ogg"];

    return candidates
      .map((name) => String(name || "").trim())
      .filter(Boolean)
      .map((name) => (name.includes("/") ? name : `${normalizedFolder}${name}`));
  }

  async prepare({ force = false } = {}) {
    if (force) {
      this.prepared = false;
      this.available = null;
      this.source = null;
      if (this.element?.parentNode) this.element.parentNode.removeChild(this.element);
      this.element = null;
      this._preparePromise = null;
      this._probeResults = [];
      this._bound = false;
      this._unlocked = false;
      this._unlocking = false;
      this._playRequested = false;
    }
    if (this.prepared) return this.available;
    if (this._preparePromise) return this._preparePromise;

    this._preparePromise = this._probeCandidates();
    const result = await this._preparePromise;
    this._preparePromise = null;
    return result;
  }

  async _probeCandidates() {
    const sources = this.getCandidates();
    if (sources.length === 0) {
      this.prepared = true;
      this.available = false;
      this._lastError = "missing";
      return false;
    }

    const results = await Promise.all(sources.map((source) => this._probeSource(source)));
    this._probeResults = results.map(({ ok, source, reason }) => ({ ok, source, reason }));

    const chosen = results.find((result) => result.ok) || null;
    this.available = Boolean(chosen);
    this.source = chosen ? chosen.source : null;
    this.element = chosen ? chosen.audio : null;
    this.prepared = true;
    this._lastError = this.available ? null : "missing";

    if (this.element) this._attachElement(this.element);
    if (this.cb.onPrepared) {
      this.cb.onPrepared({
        available: this.available,
        source: this.source,
        candidates: sources,
        results: this._probeResults,
      });
    }
    return this.available;
  }

  _probeSource(source) {
    return new Promise((resolve) => {
      if (typeof Audio === "undefined") {
        resolve({ ok: false, source, reason: "unsupported", audio: null });
        return;
      }

      let settled = false;
      let audio;
      try {
        audio = new Audio();
      } catch {
        resolve({ ok: false, source, reason: "unsupported", audio: null });
        return;
      }

      audio.preload = "metadata";
      audio.volume = clamp(Number(this.config.audioVolume ?? 1), 0, 1);

      const finish = (ok, reason = null) => {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        audio.removeEventListener("loadedmetadata", onLoaded);
        audio.removeEventListener("error", onError);
        if (!ok) {
          try {
            audio.removeAttribute("src");
            audio.load();
          } catch {
            // El elemento se descarta de todos modos.
          }
        }
        resolve({ ok, source, reason, audio: ok ? audio : null });
      };

      const onLoaded = () => finish(true);
      const onError = () => finish(false, "error");
      const timer = setTimeout(
        () => finish(false, "timeout"),
        Math.max(1000, Number(this.config.audioProbeTimeoutMs) || 4500)
      );

      audio.addEventListener("loadedmetadata", onLoaded, { once: true });
      audio.addEventListener("error", onError, { once: true });
      try {
        audio.src = source;
        audio.load();
      } catch {
        finish(false, "load_failed");
      }
    });
  }

  _attachElement(audio) {
    audio.muted = false;
    audio.setAttribute("playsinline", "");
    audio.setAttribute("aria-hidden", "true");
    audio.style.position = "absolute";
    audio.style.width = "0";
    audio.style.height = "0";
    audio.style.opacity = "0";
    audio.style.pointerEvents = "none";
    if (typeof document !== "undefined" && audio.parentNode !== document.body) {
      document.body.appendChild(audio);
    }
    this._bindElement(audio);
  }

  _bindElement(audio) {
    if (this._bound) return;
    this._bound = true;
    audio.addEventListener("timeupdate", this._onTimeUpdate);
    audio.addEventListener("loadedmetadata", this._onLoadedMetadata);
    audio.addEventListener("play", this._onPlay);
    audio.addEventListener("ended", this._onEnded);
    audio.addEventListener("error", this._onError);
  }

  _notifyDuration() {
    if (!this.cb.onDuration) return;
    this.cb.onDuration(this.getDuration());
  }

  _notifyProgress() {
    if (this._unlocking) return;
    if (!this.cb.onProgress) return;
    const duration = this.getDuration();
    const current = Number(this.element?.currentTime || 0);
    this.cb.onProgress({
      currentTime: Number.isFinite(current) ? current : 0,
      duration: Number.isFinite(duration) ? duration : 0,
    });
  }

  /**
   * Desbloquea el elemento dentro de un gesto del usuario (Safari/iOS).
   * Reproduce en silencio y pausa; luego el `play()` diferido sí está permitido.
   */
  async unlock() {
    if (this._unlocked || !this.element) return false;
    const audio = this.element;
    this._unlocking = true;
    audio.muted = false;
    audio.volume = 0;
    try {
      const playPromise = audio.play();
      if (playPromise && typeof playPromise.then === "function") {
        await playPromise;
      }
      if (!this._playRequested) {
        audio.pause();
        try {
          audio.currentTime = 0;
        } catch {
          // Sin metadata todavía: el play real reinicia igual.
        }
      }
      this._unlocked = true;
      return true;
    } catch {
      return false;
    } finally {
      if (!this._playRequested) {
        this.playing = false;
        this._hasEnded = false;
        this._endedNotified = false;
      }
      audio.volume = clamp(Number(this.config.audioVolume ?? 1), 0, 1);
      this._unlocking = false;
    }
  }

  async play() {
    if (this._starting) {
      return { ok: false, reason: "starting" };
    }
    if (this.playing) {
      return { ok: false, reason: "already_playing" };
    }
    if (this._hasEnded) {
      return { ok: false, reason: "already_ended" };
    }

    if (!this.prepared) {
      await this.prepare();
    }
    if (!this.element) {
      this._lastError = "missing";
      if (this.cb.onUnavailable) {
        this.cb.onUnavailable({
          reason: "missing",
          candidates: this.getCandidates(),
          results: this._probeResults,
        });
      }
      return { ok: false, reason: "missing" };
    }

    this._starting = true;
    this._endedNotified = false;
    this._lastError = null;
    const audio = this.element;
    audio.muted = false;
    audio.volume = clamp(Number(this.config.audioVolume ?? 1), 0, 1);
    try {
      audio.currentTime = 0;
    } catch {
      // Algunos navegadores no permiten seek antes de tener metadata.
    }

    try {
      this._playRequested = true;
      const playPromise = audio.play();
      if (playPromise && typeof playPromise.then === "function") {
        await playPromise;
      }
      this.playing = true;
      this._needsGesture = false;
      return { ok: true, source: this.source };
    } catch (error) {
      this._playRequested = false;
      const reason = error?.name || "play_failed";
      this._lastError = reason;
      if (reason === "NotAllowedError") {
        this._needsGesture = true;
        if (this.cb.onNeedsGesture) this.cb.onNeedsGesture({ error });
      } else if (this.cb.onError) {
        this.cb.onError(error);
      }
      return { ok: false, reason, error };
    } finally {
      this._starting = false;
    }
  }

  stop({ resetEnded = true } = {}) {
    if (this.element) {
      try {
        this.element.pause();
        this.element.currentTime = 0;
      } catch {
        // Elemento no reproducible o ya descartado.
      }
    }
    this.playing = false;
    this._playRequested = false;
    if (resetEnded) {
      this._hasEnded = false;
      this._endedNotified = false;
    }
  }

  getDuration() {
    const duration = Number(this.element?.duration);
    return Number.isFinite(duration) && duration > 0 ? duration : 0;
  }

  getCurrentTime() {
    const current = Number(this.element?.currentTime);
    return Number.isFinite(current) ? current : 0;
  }

  isAvailable() {
    return this.available === true;
  }

  needsGesture() {
    return this._needsGesture;
  }

  getStatus() {
    return {
      prepared: this.prepared,
      available: this.available,
      source: this.source,
      candidates: this.getCandidates(),
      playing: this.playing,
      ended: this._hasEnded,
      lastError: this._lastError,
      probeResults: this._probeResults,
    };
  }
}
