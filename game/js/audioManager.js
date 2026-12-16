/**
 * audioManager.js — Sintetizador Retrofuturista Años 80 (Web Audio API, 0 KB externos)
 * Genera música ambiental adaptativa por escena y efectos de sonido artesanales.
 */
export class AudioManager {
  constructor(enabledByDefault = true) {
    this.enabled = enabledByDefault;
    this.ctx = null;
    this.masterGain = null;
    this.musicTimer = null;
    this.stepIndex = 0;
    this.currentMood = "birthday_mystery";

    // Progresiones de arpegios estilo sintetizador cálido años 80 (frecuencias en Hz)
    this.moodPatterns = {
      birthday_mystery: {
        tempoMs: 420,
        wave: "triangle",
        notes: [261.63, 329.63, 392.0, 493.88, 392.0, 329.63, 293.66, 392.0],
      },
      unknown_dimension: {
        tempoMs: 460,
        wave: "sine",
        notes: [220.0, 277.18, 329.63, 415.3, 493.88, 415.3, 329.63, 261.63],
      },
      inventor_workshop: {
        tempoMs: 310,
        wave: "triangle",
        notes: [293.66, 369.99, 440.0, 523.25, 440.0, 369.99, 329.63, 440.0],
      },
      celebration_return: {
        tempoMs: 360,
        wave: "triangle",
        notes: [261.63, 329.63, 392.0, 523.25, 587.33, 523.25, 392.0, 493.88],
      },
    };
  }

  _ensureContext() {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return false;
      this.ctx = new AudioCtx();
      this.masterGain = this.ctx.createGain();
      this.masterGain.gain.value = this.enabled ? 0.28 : 0.0;
      this.masterGain.connect(this.ctx.destination);
    }
    if (this.ctx.state === "suspended") {
      this.ctx.resume();
    }
    return true;
  }

  unlockAndStartMusic() {
    if (!this._ensureContext()) return;
    if (!this.musicTimer) {
      this._scheduleLoop();
    }
  }

  setMood(moodKey) {
    if (this.moodPatterns[moodKey]) {
      this.currentMood = moodKey;
      this.stepIndex = 0;
      if (this.musicTimer) {
        clearInterval(this.musicTimer);
        this._scheduleLoop();
      }
    }
  }

  _scheduleLoop() {
    const pattern = this.moodPatterns[this.currentMood];
    this.musicTimer = setInterval(() => {
      if (!this.enabled || !this.ctx || this.ctx.state !== "running") return;
      const p = this.moodPatterns[this.currentMood];
      const freq = p.notes[this.stepIndex % p.notes.length];
      this.stepIndex++;
      this._playTone(freq, 0.34, p.wave, 0.14);
      if (this.currentMood === "inventor_workshop" && this.stepIndex % 2 === 0) {
        // Sutil tic-tac de relojería artesanal
        this._playTone(1180, 0.03, "sine", 0.035);
      }
    }, pattern.tempoMs);
  }

  toggleMute() {
    this.enabled = !this.enabled;
    if (this._ensureContext() && this.masterGain) {
      this.masterGain.gain.setTargetAtTime(this.enabled ? 0.28 : 0.0, this.ctx.currentTime, 0.05);
      if (this.enabled && !this.musicTimer) {
        this._scheduleLoop();
      }
    }
    return this.enabled;
  }

  _playTone(freq, duration = 0.2, type = "sine", volume = 0.25, delay = 0, slideTo = null) {
    if (!this.enabled || !this._ensureContext()) return;
    const now = this.ctx.currentTime + delay;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    if (slideTo) {
      osc.frequency.exponentialRampToValueAtTime(Math.max(20, slideTo), now + duration);
    }
    gain.gain.setValueAtTime(0.001, now);
    gain.gain.exponentialRampToValueAtTime(volume, now + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.001, now + duration);

    osc.connect(gain);
    gain.connect(this.masterGain);
    osc.start(now);
    osc.stop(now + duration + 0.02);
  }

  playSfx(name) {
    if (!this.enabled || !this._ensureContext()) return;
    switch (name) {
      case "click":
        this._playTone(520, 0.09, "triangle", 0.3, 0, 740);
        break;
      case "machine_appear":
        this._playTone(150, 0.45, "sawtooth", 0.18, 0, 340);
        this._playTone(440, 0.35, "sine", 0.2, 0.18, 660);
        break;
      case "portal_open":
        this._playTone(220, 0.65, "sine", 0.26, 0, 880);
        this._playTone(330, 0.6, "triangle", 0.2, 0.1, 990);
        break;
      case "teleport":
        this._playTone(780, 0.38, "sine", 0.3, 0, 180);
        this._playTone(520, 0.42, "triangle", 0.24, 0.06, 980);
        break;
      case "collect_piece":
        [523.25, 659.25, 783.99, 1046.5].forEach((f, idx) => {
          this._playTone(f, 0.22, "triangle", 0.28, idx * 0.07);
        });
        break;
      case "activate_button":
        this._playTone(190, 0.14, "square", 0.22, 0, 130);
        this._playTone(440, 0.38, "triangle", 0.26, 0.1, 880);
        break;
      case "celebration_fanfare":
        // Breve guiño melódico festivo de cumpleaños en sintetizador cálido
        [
          [392.0, 0.0, 0.18],
          [392.0, 0.2, 0.16],
          [440.0, 0.4, 0.32],
          [392.0, 0.76, 0.32],
          [523.25, 1.12, 0.34],
          [493.88, 1.5, 0.55],
        ].forEach(([f, d, dur]) => {
          this._playTone(f, dur, "triangle", 0.32, d);
        });
        break;
    }
  }
}
