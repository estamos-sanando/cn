/**
 * uiController.js — Control de Interfaz, Pantalla de Inicio, Diálogos,
 * Indicadores Táctiles 3D->2D, Transiciones, Audio, Pantalla Final y Reinicio.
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
      inputName: document.getElementById("custom-name-input"),
      inputDedication: document.getElementById("custom-dedication-input"),
      btnToggleCustomize: document.getElementById("btn-toggle-customize"),
      customizePanel: document.getElementById("customize-panel"),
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

      finalScreen: document.getElementById("final-screen"),
      finalTitleName: document.getElementById("final-protagonist-name"),
      finalDedicationText: document.getElementById("final-dedication-text"),
      btnRestart: document.getElementById("btn-restart-game"),
    };

    this._initFormAndListeners();
  }

  _initFormAndListeners() {
    this.el.inputName.value = this.config.protagonistName;
    this.el.inputDedication.value = this.config.dedicationMessage;
    this.el.startHeroName.textContent = this.config.protagonistName;

    this.el.inputName.addEventListener("input", () => {
      const val = this.el.inputName.value.trim() || "Viajero";
      this.el.startHeroName.textContent = val;
    });

    this.el.btnToggleCustomize.addEventListener("click", () => {
      const hidden = this.el.customizePanel.classList.toggle("hidden");
      this.el.btnToggleCustomize.setAttribute("aria-expanded", String(!hidden));
    });

    this.el.btnStart.addEventListener("click", () => {
      const name = this.el.inputName.value.trim() || this.config.protagonistName;
      const ded = this.el.inputDedication.value.trim() || this.config.dedicationMessage;
      this.cb.onStartGame(name, ded);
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
    sceneTitle,
    speaker,
    dialogue,
    primaryButtonText,
    interactionHint,
    hotspotLabel = "",
  }) {
    this.el.sceneBadge.textContent = `${sceneTitle} (${sceneNumber}/4)`;
    this.el.dialogueSpeaker.textContent = speaker;
    this.el.dialogueText.textContent = dialogue;
    this.el.dialoguePanel.classList.remove("hidden");

    if (interactionHint) {
      this.el.interactionHint.textContent = `✦ ${interactionHint}`;
      this.el.interactionHint.classList.remove("hidden");
    } else {
      this.el.interactionHint.classList.add("hidden");
    }

    if (primaryButtonText) {
      this.el.btnPrimaryAction.textContent = primaryButtonText;
      this.el.btnPrimaryAction.classList.remove("hidden");
    } else {
      this.el.btnPrimaryAction.classList.add("hidden");
    }

    this.setHotspotLabel(hotspotLabel);
  }

  hidePrimaryActionButton() {
    this.el.btnPrimaryAction.classList.add("hidden");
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

  showFinalScreen(protagonistName, dedicationMessage) {
    this.el.dialoguePanel.classList.add("hidden");
    this.el.finalTitleName.textContent = `¡Feliz vuelta al sol, ${protagonistName}!`;
    this.el.finalDedicationText.textContent = `«${dedicationMessage.replace(/^[«"]+|[»"]+$/g, "")}»`;
    this.el.finalScreen.classList.remove("hidden");
  }

  hideFinalScreen() {
    this.el.finalScreen.classList.add("hidden");
  }
}
