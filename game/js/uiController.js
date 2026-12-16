/**
 * uiController.js — Control de Interfaz, Pantalla de Inicio, Diálogos,
 * Indicadores Táctiles 3D->2D, Transiciones, Mensaje Secreto, Audio,
 * Pantalla Final y Reinicio.
 */
export class UIController {
  constructor(config, callbacks) {
    this.config = config;
    this.cb = callbacks;

    this.el = {
      loadingOverlay: document.getElementById("loading-overlay"),
      loadingBar: document.getElementById("loading-bar-fill"),
      loadingText: document.getElementById("loading-status-text"),

      startScreen: document.getElementById("start-screen"),
      startHeroName: document.getElementById("start-hero-name"),
      btnStart: document.getElementById("btn-start-game"),

      topBar: document.getElementById("top-hud-bar"),
      sceneBadge: document.getElementById("scene-step-badge"),
      btnSound: document.getElementById("btn-sound-toggle"),

      dialoguePanel: document.getElementById("dialogue-panel"),
      dialogueSpeaker: document.getElementById("dialogue-speaker"),
      dialogueText: document.getElementById("dialogue-text"),
      interactionHint: document.getElementById("interaction-hint"),
      btnPrimaryAction: document.getElementById("btn-primary-action"),

      hotspotButton: document.getElementById("interactive-hotspot"),
      hotspotLabel: document.getElementById("hotspot-label"),

      warpOverlay: document.getElementById("warp-transition"),
      solarFlash: document.getElementById("solar-flash"),

      passwordOverlay: document.getElementById("password-overlay"),
      passwordForm: document.getElementById("password-form"),
      passwordInput: document.getElementById("password-input"),
      passwordFeedback: document.getElementById("password-feedback"),
      passwordSubtitle: document.getElementById("password-subtitle"),
      passwordInstruction: document.getElementById("password-instruction"),
      btnPasswordSubmit: document.getElementById("btn-password-submit"),
      btnPasswordCancel: document.getElementById("btn-password-cancel"),

      messagePlayer: document.getElementById("message-player"),
      messageStatus: document.getElementById("message-player-status"),
      messageDetail: document.getElementById("message-player-detail"),
      messageProgress: document.getElementById("message-progress-fill"),
      btnMessageSkip: document.getElementById("btn-message-skip"),

      finalScreen: document.getElementById("final-screen"),
      finalTitleName: document.getElementById("final-protagonist-name"),
      finalDedicationText: document.getElementById("final-dedication-text"),
      btnRestart: document.getElementById("btn-restart-game"),
    };

    this._passwordLocked = false;
    this._initFormAndListeners();
  }

  _initFormAndListeners() {
    this.el.startHeroName.textContent = this.config.protagonistName;

    this.el.btnStart.addEventListener("click", () => {
      this.cb.onStartGame();
    });

    this.el.btnPrimaryAction.addEventListener("click", () => {
      if (this.cb.onScene1Travel) this.cb.onScene1Travel();
    });

    this.el.hotspotButton.addEventListener("click", (e) => {
      e.stopPropagation();
      if (this.cb.onHotspotTap) this.cb.onHotspotTap();
    });

    this.el.btnSound.addEventListener("click", () => {
      if (this.cb.onToggleSound) this.cb.onToggleSound();
    });

    this.el.btnRestart.addEventListener("click", () => {
      if (this.cb.onRestart) this.cb.onRestart();
    });

    this.el.passwordForm.addEventListener("submit", (event) => {
      event.preventDefault();
      if (this._passwordLocked) return;
      if (this.cb.onPasswordSubmit) {
        this.cb.onPasswordSubmit(this.el.passwordInput.value);
      }
    });

    this.el.btnPasswordCancel.addEventListener("click", () => {
      if (this._passwordLocked) return;
      if (this.cb.onPasswordCancel) this.cb.onPasswordCancel();
    });

    this.el.passwordInput.addEventListener("input", () => {
      if (this._passwordLocked) return;
      this._clearPasswordFeedback();
    });

    this.el.btnMessageSkip.addEventListener("click", () => {
      if (this.cb.onSkipMessageDev) this.cb.onSkipMessageDev();
    });
  }

  setLoadingProgress(pct, statusText) {
    this.el.loadingBar.style.width = `${Math.max(5, Math.min(100, pct))}%`;
    if (statusText) this.el.loadingText.textContent = statusText;
  }

  showStartScreen() {
    this.el.loadingOverlay.classList.add("fade-out");
    setTimeout(() => this.el.loadingOverlay.classList.add("hidden"), 450);
    this.el.startScreen.classList.remove("hidden");
    this.el.topBar.classList.remove("hidden");
  }

  hideStartScreen() {
    this.el.startScreen.classList.add("hidden");
  }

  updateSoundButton(enabled) {
    this.el.btnSound.textContent = enabled ? "🔊 Sonido: ON" : "🔇 Sonido: OFF";
    this.el.btnSound.setAttribute("aria-pressed", String(enabled));
  }

  showSceneHUD({
    sceneNumber,
    sceneTotal = 3,
    sceneTitle,
    speaker,
    dialogue,
    primaryButtonText,
    interactionHint,
    hotspotLabel = "",
  }) {
    this.el.sceneBadge.textContent = `${sceneTitle} (${sceneNumber}/${sceneTotal})`;
    this.el.dialogueSpeaker.textContent = speaker;
    this.el.dialogueText.textContent = dialogue;
    this.el.dialoguePanel.classList.remove("hidden");

    this.setInteractionHint(interactionHint);
    this.setPrimaryAction(primaryButtonText);
    this.setHotspotLabel(hotspotLabel);
  }

  setPrimaryAction(text) {
    if (text) {
      this.el.btnPrimaryAction.textContent = text;
      this.el.btnPrimaryAction.classList.remove("hidden");
    } else {
      this.el.btnPrimaryAction.classList.add("hidden");
    }
  }

  hidePrimaryActionButton() {
    this.el.btnPrimaryAction.classList.add("hidden");
  }

  showDialogue({ speaker, text, hint = null } = {}) {
    if (typeof speaker === "string") this.el.dialogueSpeaker.textContent = speaker;
    if (typeof text === "string") this.el.dialogueText.textContent = text;
    this.el.dialoguePanel.classList.remove("hidden");
    if (hint !== undefined) this.setInteractionHint(hint);
  }

  hideDialogue() {
    this.el.dialoguePanel.classList.add("hidden");
  }

  setInteractionHint(text) {
    if (text) {
      this.el.interactionHint.textContent = `✦ ${text}`;
      this.el.interactionHint.classList.remove("hidden");
    } else {
      this.el.interactionHint.classList.add("hidden");
    }
  }

  setHotspotLabel(text) {
    this.el.hotspotLabel.textContent = text || "";
    if (!text) {
      this.el.hotspotButton.classList.add("hidden");
    }
  }

  updateHotspotPosition(visible, x, y, hovered) {
    if (!visible || !this.el.hotspotLabel.textContent) {
      this.el.hotspotButton.classList.add("hidden");
      return;
    }
    // Mantener dentro del área segura de pantalla en móviles
    const pad = 44;
    const cx = Math.max(pad, Math.min(window.innerWidth - pad, x));
    const cy = Math.max(pad, Math.min(window.innerHeight - pad, y));
    this.el.hotspotButton.style.transform = `translate3d(${cx}px, ${cy}px, 0) translate(-50%, -50%)`;
    this.el.hotspotButton.classList.remove("hidden");
    this.el.hotspotButton.classList.toggle("is-hovered", Boolean(hovered));
  }

  // =====================================================================
  // VENTANA DE CONTRASEÑA DEL MENSAJE
  // =====================================================================

  openPasswordModal() {
    this._passwordLocked = false;
    this.el.passwordOverlay.classList.remove("hidden");
    this.el.passwordInput.value = "";
    this.el.passwordInput.disabled = false;
    this.el.btnPasswordSubmit.disabled = false;
    this.el.btnPasswordCancel.disabled = false;
    this.el.passwordSubtitle.textContent = this.config.secretMessage.subtitle;
    this.el.passwordInstruction.textContent = this.config.secretMessage.instruction;
    this.el.passwordInstruction.classList.remove("hidden");
    this._clearPasswordFeedback();
    setTimeout(() => this.el.passwordInput.focus({ preventScroll: true }), 60);
  }

  closePasswordModal() {
    this._passwordLocked = false;
    this.el.passwordOverlay.classList.add("hidden");
    this.el.passwordInput.blur();
    this.el.passwordInput.value = "";
  }

  isPasswordModalOpen() {
    return !this.el.passwordOverlay.classList.contains("hidden");
  }

  getPasswordValue() {
    return this.el.passwordInput.value;
  }

  _clearPasswordFeedback() {
    this.el.passwordFeedback.textContent = "";
    this.el.passwordFeedback.classList.remove("is-error", "is-success");
  }

  setPasswordSubmitting(submitting) {
    this._passwordLocked = Boolean(submitting);
    this.el.passwordInput.disabled = Boolean(submitting);
    this.el.btnPasswordSubmit.disabled = Boolean(submitting);
    this.el.btnPasswordCancel.disabled = Boolean(submitting);
  }

  setPasswordError(message) {
    this.setPasswordSubmitting(false);
    this.el.passwordInput.value = "";
    this.el.passwordFeedback.textContent = message;
    this.el.passwordFeedback.classList.remove("is-success");
    this.el.passwordFeedback.classList.remove("is-error");
    // Reinicio de animación para que el shake se perciba en cada intento.
    void this.el.passwordFeedback.offsetWidth;
    this.el.passwordFeedback.classList.add("is-error");
    this.el.passwordInput.focus({ preventScroll: true });
  }

  showPasswordSuccess(waitingText) {
    this.setPasswordSubmitting(true);
    this.el.passwordFeedback.textContent = this.config.secretMessage.acceptedText;
    this.el.passwordFeedback.classList.remove("is-error");
    this.el.passwordFeedback.classList.add("is-success");
    this.el.passwordSubtitle.textContent = waitingText;
    this.el.passwordInstruction.classList.add("hidden");
  }

  // =====================================================================
  // REPRODUCTOR DEL MENSAJE PERSONAL
  // =====================================================================

  showMessagePlayer({ status, detail = "" } = {}) {
    if (status) this.el.messageStatus.textContent = status;
    this.el.messageDetail.textContent = detail;
    this.el.messageProgress.style.width = "0%";
    this.el.messagePlayer.classList.remove("hidden");
  }

  setMessagePlayerStatus(status, detail = "") {
    if (status) this.el.messageStatus.textContent = status;
    this.el.messageDetail.textContent = detail;
  }

  updateMessageProgress(currentTime, duration) {
    if (!Number.isFinite(duration) || duration <= 0) {
      this.el.messageProgress.style.width = "0%";
      return;
    }
    const pct = Math.max(0, Math.min(100, (currentTime / duration) * 100));
    this.el.messageProgress.style.width = `${pct.toFixed(2)}%`;
  }

  setDevSkipVisible(visible, label = null) {
    if (label) this.el.btnMessageSkip.textContent = label;
    this.el.btnMessageSkip.classList.toggle("hidden", !visible);
  }

  hideMessagePlayer() {
    this.el.messagePlayer.classList.add("hidden");
    this.setDevSkipVisible(false);
  }

  // =====================================================================
  // TRANSICIONES
  // =====================================================================

  playWarpTransition(midpointCallback) {
    this.el.warpOverlay.classList.remove("hidden");
    requestAnimationFrame(() => {
      this.el.warpOverlay.classList.add("active");
    });

    setTimeout(async () => {
      if (midpointCallback) await midpointCallback();
      setTimeout(() => {
        this.el.warpOverlay.classList.remove("active");
        setTimeout(() => this.el.warpOverlay.classList.add("hidden"), 420);
      }, 160);
    }, 420);
  }

  playSolarFlash(midpointCallback) {
    this.el.solarFlash.classList.remove("hidden");
    requestAnimationFrame(() => {
      this.el.solarFlash.classList.add("active");
    });

    setTimeout(async () => {
      if (midpointCallback) await midpointCallback();
      setTimeout(() => {
        this.el.solarFlash.classList.remove("active");
        setTimeout(() => this.el.solarFlash.classList.add("hidden"), 560);
      }, 180);
    }, 720);
  }

  // =====================================================================
  // PANTALLA FINAL
  // =====================================================================

  showFinalScreen(protagonistName, dedicationMessage) {
    this.hideDialogue();
    this.el.finalTitleName.textContent = `¡Feliz vuelta al sol, ${protagonistName}!`;
    this.el.finalDedicationText.textContent = `«${dedicationMessage.replace(/^[«"]+|[»"]+$/g, "")}»`;
    this.el.finalScreen.classList.remove("hidden");
    setTimeout(() => this.el.btnRestart.focus({ preventScroll: true }), 80);
  }

  hideFinalScreen() {
    this.el.finalScreen.classList.add("hidden");
  }
}
