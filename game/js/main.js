/**
 * main.js — Orquestador Principal del Videojuego Web 3D
 * UN CUMPLEAÑOS FUERA DEL TIEMPO
 *
 * Estructura estricta de 4 escenas (~1 a 2 minutos de duración) sin sistemas innecesarios.
 */
import { GAME_CONFIG } from "../config.js";
import { SceneManager } from "./sceneManager.js";
import { AudioManager } from "./audioManager.js";
import { UIController } from "./uiController.js";

class BirthdayTimeGame {
  constructor() {
    this.canvas = document.getElementById("game-canvas");
    this.audio = new AudioManager(GAME_CONFIG.soundEnabledByDefault);
    this.sceneManager = new SceneManager(this.canvas, GAME_CONFIG.maxPixelRatio);
    this.ui = new UIController(GAME_CONFIG, {
      onStartGame: (customName, customDedication) => this.startAdventure(customName, customDedication),
      onScene1Travel: () => this.handleScene1Travel(),
      onHotspotTap: () => this.sceneManager.triggerCurrentInteraction(),
      onToggleSound: () => this.toggleSound(),
      onRestart: () => this.restartAdventure(),
    });

    this.sceneManager.onHotspotScreenUpdate = (visible, x, y, hovered) => {
      this.ui.updateHotspotPosition(visible, x, y, hovered);
    };

    this.lastTime = performance.now();
    this.isTransitioning = false;
  }

  async init() {
    this.ui.setLoadingProgress(5, "Preparando línea temporal...");
    try {
      await this.sceneManager.loadInitialBundle((pct) => {
        this.ui.setLoadingProgress(pct, "Cargando modelos 3D artesanales...");
      });
      // Pre-montar Escena 1 de fondo detrás de la pantalla de inicio para vista viva inmediata
      await this.sceneManager.enterScene1();
      this.ui.showStartScreen();
    } catch (err) {
      console.error("Error inicializando juego:", err);
      this.ui.setLoadingProgress(100, "Error al cargar modelos 3D. Revisá la consola.");
    }

    this._animateLoop(performance.now());
  }

  _animateLoop(now) {
    requestAnimationFrame((t) => this._animateLoop(t));
    if (document.hidden) {
      this.lastTime = now;
      return;
    }
    const dt = (now - this.lastTime) / 1000;
    this.lastTime = now;
    this.sceneManager.update(dt);
  }

  toggleSound() {
    const enabled = this.audio.toggleMute();
    this.ui.updateSoundButton(enabled);
  }

  async startAdventure(customName, customDedication) {
    if (customName) GAME_CONFIG.protagonistName = customName;
    if (customDedication) GAME_CONFIG.dedicationMessage = customDedication;

    this.audio.unlockAndStartMusic();
    this.ui.updateSoundButton(this.audio.enabled);
    this.audio.playSfx("click");

    this.ui.hideStartScreen();
    await this.runScene1();
  }

  async runScene1() {
    this.isTransitioning = false;
    this.audio.setMood("birthday_mystery");
    await this.sceneManager.enterScene1();
    this.audio.playSfx("machine_appear");

    const sc = GAME_CONFIG.scenes[1];
    this.ui.showSceneHUD({
      sceneNumber: 1,
      sceneTitle: sc.title,
      speaker: `${sc.speakerLabel} · ${GAME_CONFIG.protagonistName}`,
      dialogue: sc.dialogue,
      primaryButtonText: sc.actionButtonText,
      interactionHint: null,
    });
  }

  handleScene1Travel() {
    if (this.isTransitioning) return;
    this.isTransitioning = true;
    this.audio.playSfx("portal_open");
    this.ui.hidePrimaryActionButton();

    this.sceneManager.playScene1TravelSequence(() => {
      this.audio.playSfx("teleport");
      this.ui.playWarpTransition(async () => {
        await this.runScene2();
      });
    });
  }

  async runScene2() {
    this.audio.setMood("unknown_dimension");
    const sc = GAME_CONFIG.scenes[2];

    await this.sceneManager.enterScene2(() => {
      // Pieza temporal recogida por clic o toque
      if (this.isTransitioning) return;
      this.isTransitioning = true;
      this.audio.playSfx("collect_piece");
      this.ui.setHotspotLabel("");

      setTimeout(() => {
        this.audio.playSfx("teleport");
        this.ui.playWarpTransition(async () => {
          await this.runScene3();
        });
      }, 650);
    });

    this.isTransitioning = false;
    this.ui.showSceneHUD({
      sceneNumber: 2,
      sceneTitle: sc.title,
      speaker: sc.speakerLabel,
      dialogue: sc.dialogue,
      primaryButtonText: null,
      interactionHint: sc.interactionHint,
      hotspotLabel: "PIEZA TEMPORAL",
    });
  }

  async runScene3() {
    this.audio.setMood("inventor_workshop");
    const sc = GAME_CONFIG.scenes[3];

    await this.sceneManager.enterScene3(() => {
      // Único botón activado por clic o toque
      if (this.isTransitioning) return;
      this.isTransitioning = true;
      this.audio.playSfx("activate_button");
      this.ui.setHotspotLabel("");

      setTimeout(() => {
        this.audio.playSfx("teleport");
        this.ui.playWarpTransition(async () => {
          await this.runScene4();
        });
      }, 450);
    });

    this.isTransitioning = false;
    this.ui.showSceneHUD({
      sceneNumber: 3,
      sceneTitle: sc.title,
      speaker: sc.speakerLabel,
      dialogue: sc.dialogue,
      primaryButtonText: null,
      interactionHint: sc.interactionHint,
      hotspotLabel: "ACTIVAR",
    });
  }

  async runScene4() {
    this.audio.setMood("celebration_return");
    const sc = GAME_CONFIG.scenes[4];

    await this.sceneManager.enterScene4(() => {
      this.audio.playSfx("celebration_fanfare");
      this.ui.showFinalScreen(GAME_CONFIG.protagonistName, GAME_CONFIG.dedicationMessage);
    });

    this.isTransitioning = false;
    this.ui.showSceneHUD({
      sceneNumber: 4,
      sceneTitle: sc.title,
      speaker: sc.speakerLabel,
      dialogue: sc.dialogue,
      primaryButtonText: null,
      interactionHint: null,
    });
  }

  async restartAdventure() {
    if (this.isTransitioning) return;
    this.isTransitioning = true;
    this.audio.playSfx("click");
    this.ui.hideFinalScreen();
    this.ui.playWarpTransition(async () => {
      await this.runScene1();
    });
  }
}

window.addEventListener("DOMContentLoaded", () => {
  const game = new BirthdayTimeGame();
  window.__birthdayGame = game;
  game.init();
});
