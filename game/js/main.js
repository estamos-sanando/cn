/**
 * main.js — Orquestador Principal del Videojuego Web 3D
 * UN CUMPLEAÑOS FUERA DEL TIEMPO
 *
 * Recorrido: cumpleaños → dimensión del mensaje → regreso a la fiesta.
 * La escena 3 del taller queda como contenido legacy fuera del flujo.
 *
 * Flujo del mensaje del sol:
 *   TEMPORAL_WORLD_IDLE → WAITING_FOR_PASSWORD → PASSWORD_ACCEPTED
 *   → AUDIO_PLAYING → AUDIO_FINISHED → RETURN_READY → RETURN_TRANSITION
 *   → BIRTHDAY_RETURNED → FINAL_INTERACTION
 */
import { GAME_CONFIG } from "../config.js";
import { SceneManager } from "./sceneManager.js";
import { AudioManager } from "./audioManager.js";
import { UIController } from "./uiController.js";
import { MessageQuest, QUEST_STATES } from "./messageQuest.js";
import { MessageAudio } from "./messageAudio.js";

class BirthdayTimeGame {
  constructor() {
    this.canvas = document.getElementById("game-canvas");
    this.audio = new AudioManager(GAME_CONFIG.soundEnabledByDefault);
    this.sceneManager = new SceneManager(this.canvas, GAME_CONFIG.maxPixelRatio);

    this.quest = new MessageQuest({
      password: GAME_CONFIG.secretMessage.password,
    });

    this.messageAudio = new MessageAudio(GAME_CONFIG.secretMessage, {
      onPrepared: (info) => {
        this._audioAvailability = Boolean(info.available);
        if (!info.available) {
          console.warn(
            "[Mensaje secreto] No se encontró el audio personal. Candidatos:",
            info.candidates,
            info.results
          );
        }
      },
      onProgress: ({ currentTime, duration }) => {
        this.ui.updateMessageProgress(currentTime, duration);
      },
      onEnded: () => this._handleMessageEnded(),
      onError: (error) => this._handleAudioFailure({ reason: "error", error }),
      onUnavailable: (info) => this._handleAudioFailure({ reason: "missing", info }),
      onNeedsGesture: () => this._handleAudioFailure({ reason: "gesture" }),
    });

    this.ui = new UIController(GAME_CONFIG, {
      onStartGame: () => this.startAdventure(),
      onScene1Travel: () => this.handleScene1Travel(),
      onHotspotTap: () => this.sceneManager.triggerCurrentInteraction(),
      onToggleSound: () => this.toggleSound(),
      onRestart: () => this.restartAdventure(),
      onPasswordSubmit: (value) => this.handlePasswordSubmit(value),
      onPasswordCancel: () => this.handlePasswordCancel(),
      onSkipMessageDev: () => this.handleMessagePlayerButton(),
    });

    this.sceneManager.onHotspotScreenUpdate = (visible, x, y, hovered) => {
      this.ui.updateHotspotPosition(visible, x, y, hovered);
    };

    this.lastTime = performance.now();
    this.isTransitioning = false;
    this._flowTimers = new Set();
    this._flowToken = 0;
    this._passwordBusy = false;
    this._messageStarting = false;
    this._messageFinishing = false;
    this._messageEndedEarly = false;
    this._retryAudioMode = false;
    this._devSkipMode = false;
    this._audioAvailability = null;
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

  // =====================================================================
  // TEMPORIZADORES DEL FLUJO
  // =====================================================================

  _schedule(ms, fn) {
    const id = setTimeout(() => {
      this._flowTimers.delete(id);
      fn();
    }, ms);
    this._flowTimers.add(id);
    return id;
  }

  _clearFlowTimers() {
    for (const id of this._flowTimers) clearTimeout(id);
    this._flowTimers.clear();
  }

  _nextFlowToken() {
    this._flowToken += 1;
    return this._flowToken;
  }

  toggleSound() {
    const enabled = this.audio.toggleMute();
    this.ui.updateSoundButton(enabled);
  }

  // =====================================================================
  // ESCENA 1 · CUMPLEAÑOS
  // =====================================================================

  async startAdventure() {
    this.audio.unlockAndStartMusic();
    this.ui.updateSoundButton(this.audio.enabled);
    this.audio.playSfx("click");

    this.ui.hideStartScreen();
    await this.runScene1();
  }

  async runScene1() {
    const token = this._nextFlowToken();
    this._clearFlowTimers();
    this.isTransitioning = false;
    this.audio.setMood("birthday_mystery");
    await this.sceneManager.enterScene1();
    if (token !== this._flowToken) return;
    this.audio.playSfx("machine_appear");

    const sc = GAME_CONFIG.scenes[1];
    this.ui.showSceneHUD({
      sceneNumber: 1,
      sceneTotal: 3,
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

  // =====================================================================
  // ESCENA 2 · EL MENSAJE SECRETO DEL SOL
  // =====================================================================

  async runScene2() {
    const token = this._nextFlowToken();
    this._clearFlowTimers();
    this.isTransitioning = true;
    this._passwordBusy = false;
    this._messageStarting = false;
    this._messageFinishing = false;
    this._messageEndedEarly = false;
    this._retryAudioMode = false;
    this._devSkipMode = false;

    this.audio.setMood("unknown_dimension");
    this.audio.setAmbientDucked(false);
    this.ui.hideMessagePlayer();

    const sc = GAME_CONFIG.scenes[2];
    const secret = GAME_CONFIG.secretMessage;

    await this.sceneManager.enterScene2();
    if (token !== this._flowToken) return;

    this.quest.enterTemporalWorld();
    this.isTransitioning = false;

    this.ui.showSceneHUD({
      sceneNumber: 2,
      sceneTotal: 3,
      sceneTitle: sc.title,
      speaker: sc.speakerLabel,
      dialogue: secret.companionLine1,
      primaryButtonText: null,
      interactionHint: null,
      hotspotLabel: "",
    });

    this._schedule(600, () => {
      this.audio.playSfx("solar_ping");
    });

    // Pausa narrativa: la compañera explica que hay algo protegido y señala el sol.
    this._schedule(4600, () => {
      if (this.quest.state !== QUEST_STATES.TEMPORAL_WORLD_IDLE) return;
      this.ui.showDialogue({
        speaker: sc.speakerLabel,
        text: secret.companionLine2,
        hint: null,
      });
      this.sceneManager.companionPointAtSun();

      this._schedule(2100, () => {
        if (this.quest.state !== QUEST_STATES.TEMPORAL_WORLD_IDLE) return;
        this.ui.setInteractionHint(sc.interactionHint);
        this.ui.setHotspotLabel(secret.sunHotspot);
        this.sceneManager.enableSunInteraction(() => this.handleSunClick());
      });
    });
  }

  handleSunClick() {
    if (this.sceneManager.currentSceneId !== 2) return;
    if (this.quest.state !== QUEST_STATES.TEMPORAL_WORLD_IDLE) return;
    if (!this.quest.openPassword()) return;

    this._clearFlowTimers();
    this.audio.playSfx("solar_ping");
    this.sceneManager.setInteractionEnabled(false);
    this.ui.setHotspotLabel("");
    this.ui.hideDialogue();
    this.ui.openPasswordModal();

    // Preparar el archivo real en segundo plano mientras el jugador escribe.
    this.messageAudio.prepare().catch(() => false);
  }

  handlePasswordCancel() {
    if (!this.quest.cancelPassword()) return;
    this.ui.closePasswordModal();
    this.audio.playSfx("click");

    const sc = GAME_CONFIG.scenes[2];
    const secret = GAME_CONFIG.secretMessage;
    this.ui.showDialogue({
      speaker: sc.speakerLabel,
      text: secret.companionLine2,
      hint: sc.interactionHint,
    });
    this.ui.setHotspotLabel(secret.sunHotspot);
    this.sceneManager.enableSunInteraction(() => this.handleSunClick());
  }

  async handlePasswordSubmit(rawValue) {
    if (this._passwordBusy) return;
    if (!this.ui.isPasswordModalOpen()) return;

    this._passwordBusy = true;
    const result = this.quest.submitPassword(rawValue);

    if (!result) {
      this._passwordBusy = false;
      return;
    }

    if (!result.ok) {
      this._passwordBusy = false;
      this.audio.playSfx("password_error");
      this.ui.setPasswordError(GAME_CONFIG.secretMessage.errorText);
      return;
    }

    this._passwordBusy = false;
    this.audio.playSfx("unlock");
    // Safari/iOS exige que el primer play ocurra dentro del gesto del usuario.
    // Se desbloquea en silencio acá y el play real (1,5 s después) queda habilitado.
    this.messageAudio.unlock().catch(() => false);
    this.ui.showPasswordSuccess(GAME_CONFIG.secretMessage.waitingText);
    this._schedule(1500, () => {
      this.ui.closePasswordModal();
      this.beginMessagePlayback();
    });
  }

  async beginMessagePlayback() {
    if (this._messageStarting) return;
    if (this.quest.state !== QUEST_STATES.PASSWORD_ACCEPTED) return;

    this._messageStarting = true;
    this._retryAudioMode = false;
    this._devSkipMode = false;

    const secret = GAME_CONFIG.secretMessage;
    this.ui.hideDialogue();
    this.ui.setHotspotLabel("");
    this.sceneManager.setInteractionEnabled(false);
    this.ui.showMessagePlayer({
      status: secret.playingText,
      detail: "Escuchá hasta el final. Si no lo escuchás, subí el volumen del dispositivo.",
    });
    this.ui.setDevSkipVisible(false);

    const available = await this.messageAudio.prepare();
    if (!available) {
      this._messageStarting = false;
      this._handleAudioFailure({ reason: "missing" });
      return;
    }

    const result = await this.messageAudio.play();
    this._messageStarting = false;

    if (!result.ok) {
      this._handleAudioFailure(result);
      return;
    }

    const started = this.quest.startAudio();
    if (!started && this.quest.state !== QUEST_STATES.AUDIO_PLAYING) {
      this.messageAudio.stop();
      return;
    }

    this.audio.setAmbientDucked(true);
    this.sceneManager.setSunMessagePhase("playing");
    this.ui.setMessagePlayerStatus(
      secret.playingText,
      "Escuchá hasta el final. Si no lo escuchás, subí el volumen del dispositivo."
    );
    this.ui.setDevSkipVisible(false);

    // Por si el archivo es tan corto que terminó antes de registrar el estado.
    if (this._messageEndedEarly) {
      this._messageEndedEarly = false;
      this._handleMessageEnded();
    }
  }

  _handleAudioFailure(result = {}) {
    if (this.quest.state !== QUEST_STATES.PASSWORD_ACCEPTED) return;

    const secret = GAME_CONFIG.secretMessage;
    this.audio.setAmbientDucked(false);
    this.sceneManager.setSunMessagePhase("listening");
    this.messageAudio.stop({ resetEnded: true });

    if (result.reason === "missing") {
      this.ui.showMessagePlayer({
        status: GAME_CONFIG.isDevelopment ? "CONTENIDO PENDIENTE" : "MENSAJE NO DISPONIBLE",
        detail: GAME_CONFIG.isDevelopment ? secret.pendingDevText : secret.pendingProdText,
      });
      if (GAME_CONFIG.isDevelopment) {
        this._devSkipMode = true;
        this._retryAudioMode = false;
        this.ui.setDevSkipVisible(true, "CONTINUAR SIN AUDIO (MODO DESARROLLO)");
      } else {
        this._devSkipMode = false;
        this._retryAudioMode = false;
        this.ui.setDevSkipVisible(false);
      }
      return;
    }

    this._retryAudioMode = true;
    this._devSkipMode = false;
    this.ui.showMessagePlayer({
      status:
        result.reason === "gesture" || result.reason === "NotAllowedError"
          ? "TOCÁ PARA ESCUCHAR EL MENSAJE"
          : "NO SE PUDO REPRODUCIR EL MENSAJE",
      detail:
        result.reason === "gesture" || result.reason === "NotAllowedError"
          ? "El navegador necesita un gesto para iniciar el audio."
          : "Revisá que el archivo de audio exista y sea MP3, WAV u OGG.",
    });
    this.ui.setDevSkipVisible(true, "REINTENTAR");
  }

  handleMessagePlayerButton() {
    if (this._retryAudioMode) {
      this._retryAudioMode = false;
      this.ui.setDevSkipVisible(false);
      this.beginMessagePlayback();
      return;
    }
    if (this._devSkipMode) {
      // Solo desarrollo: permite recorrer el resto del juego sin marcar el
      // audio como reproducido (el progreso guarda `audioSimulated`).
      this._devSkipMode = false;
      this.ui.setDevSkipVisible(false);
      if (!this.quest.startAudio()) return;
      if (!this.quest.finishAudio({ simulated: true })) return;
      this.audio.setAmbientDucked(false);
      this._afterMessageFinished({ simulated: true });
    }
  }

  _handleMessageEnded({ simulated = false } = {}) {
    if (this.quest.state === QUEST_STATES.AUDIO_FINISHED) {
      // El modo desarrollo ya completó la transición antes de notificar.
      if (simulated) this._afterMessageFinished({ simulated: true });
      return;
    }
    if (this.quest.state !== QUEST_STATES.AUDIO_PLAYING) {
      this._messageEndedEarly = true;
      return;
    }

    if (!this.quest.finishAudio({ simulated })) return;
    this._afterMessageFinished({ simulated });
  }

  _afterMessageFinished({ simulated = false } = {}) {
    if (this._messageFinishing) return;
    this._messageFinishing = true;

    const secret = GAME_CONFIG.secretMessage;
    const sc = GAME_CONFIG.scenes[2];

    this.audio.setAmbientDucked(false);
    this.sceneManager.setInteractionEnabled(false);
    this.sceneManager.setSunMessagePhase("finished");
    this.ui.updateMessageProgress(1, 1);
    this.audio.playSfx("message_finish");

    if (simulated) {
      this.ui.setMessagePlayerStatus(
        "MODO DESARROLLO · AUDIO PENDIENTE",
        "El mensaje real todavía no fue reproducido."
      );
    } else {
      this.ui.setMessagePlayerStatus(secret.deliveredText, "El sol vuelve a responder.");
    }

    this._schedule(1700, () => {
      this.ui.hideMessagePlayer();
      this.sceneManager.setSunMessagePhase("returnReady");
      this.sceneManager.companionLookAtPortal();
      this.ui.showDialogue({
        speaker: sc.speakerLabel,
        text: secret.companionLine3,
        hint: secret.returnHint,
      });
      this.ui.setHotspotLabel(secret.returnHint);

      const ready = this.quest.enableReturn();
      this._messageFinishing = false;
      if (!ready) return;
      this.sceneManager.enableSunReturnInteraction(() => this.handleSunReturn());
    });
  }

  handleSunReturn() {
    if (this.sceneManager.currentSceneId !== 2) return;
    if (this.quest.state !== QUEST_STATES.RETURN_READY) return;
    if (!this.quest.beginReturn()) return;

    this._clearFlowTimers();
    const token = this._nextFlowToken();
    this.isTransitioning = true;
    this.sceneManager.setInteractionEnabled(false);
    this.ui.setHotspotLabel("");
    this.ui.hideDialogue();
    this.audio.playSfx("solar_return");

    this.sceneManager.playSolarReturnSequence(() => {
      this.ui.playSolarFlash(async () => {
        if (token !== this._flowToken) return;
        this.audio.playSfx("teleport");
        await this.runScene4(token);
      });
    });
  }

  // =====================================================================
  // ESCENA 4 · REGRESO AL CUMPLEAÑOS
  // =====================================================================

  async runScene4(tokenFromReturn = null) {
    const token = tokenFromReturn ?? this._nextFlowToken();
    this._clearFlowTimers();
    this.isTransitioning = true;
    this.audio.setMood("celebration_return");

    await this.sceneManager.enterScene4();
    if (token !== this._flowToken) return;

    this.isTransitioning = false;
    if (!this.quest.completeReturn() && this.quest.state !== QUEST_STATES.BIRTHDAY_RETURNED) {
      console.warn("[Cierre] La máquina de estados no estaba en RETURN_TRANSITION al llegar al cumpleaños.");
    }

    const sc = GAME_CONFIG.scenes[4];
    const secret = GAME_CONFIG.secretMessage;

    this.ui.showSceneHUD({
      sceneNumber: 3,
      sceneTotal: 3,
      sceneTitle: sc.title,
      speaker: secret.docName,
      dialogue: secret.docLine,
      primaryButtonText: null,
      interactionHint: null,
      hotspotLabel: "",
    });

    this.sceneManager.playDocGreeting();

    this._schedule(4200, () => {
      this.ui.showDialogue({
        speaker: "Narrador",
        text: secret.narratorLine,
        hint: null,
      });
    });

    this._schedule(8200, () => {
      if (this.quest.state !== QUEST_STATES.BIRTHDAY_RETURNED) return;
      this.ui.showDialogue({
        speaker: sc.speakerLabel,
        text: "«La torta te está esperando. Soplá las velas».",
        hint: sc.interactionHint,
      });
      this.ui.setHotspotLabel(sc.cakeHotspot);
      const enabled = this.sceneManager.revealCakeInteraction(() => this.handleCakeInteraction());
      if (!enabled) {
        console.warn("[Cierre] No se encontró S4_BirthdayCake_Root para interactuar.");
      }
    });
  }

  handleCakeInteraction() {
    if (this.quest.state !== QUEST_STATES.BIRTHDAY_RETURNED) return;
    if (!this.quest.beginFinalInteraction()) return;

    this._clearFlowTimers();
    this.audio.playSfx("blow_candles");
    this.sceneManager.blowCandles();
    this.ui.setHotspotLabel("");
    this.ui.setInteractionHint("");
    this.ui.showDialogue({
      speaker: GAME_CONFIG.secretMessage.docName,
      text: "«¡Soplá fuerte! ¡El tiempo se merece una buena fiesta!»",
      hint: null,
    });

    this._schedule(900, () => {
      this.audio.playSfx("celebration_fanfare");
      this.sceneManager.playCakeCelebration();
    });

    this._schedule(3000, () => {
      this.quest.markCompleted();
      this.ui.showFinalScreen(
        GAME_CONFIG.protagonistName,
        GAME_CONFIG.dedicationMessage
      );
    });
  }

  // =====================================================================
  // REINICIO
  // =====================================================================

  async restartAdventure() {
    if (this.isTransitioning) return;
    this.isTransitioning = true;

    this._clearFlowTimers();
    this._nextFlowToken();
    this.audio.playSfx("click");
    this.audio.setAmbientDucked(false);
    this.messageAudio.stop({ resetEnded: true });
    this.quest.reset();
    this._passwordBusy = false;
    this._messageStarting = false;
    this._messageFinishing = false;
    this._messageEndedEarly = false;
    this._retryAudioMode = false;
    this._devSkipMode = false;

    this.ui.hideFinalScreen();
    this.ui.hideMessagePlayer();
    this.ui.closePasswordModal();
    this.ui.setHotspotLabel("");
    this.sceneManager.setInteractionEnabled(false);

    this.ui.playWarpTransition(async () => {
      await this.runScene1();
    });
  }
}

window.addEventListener("DOMContentLoaded", () => {
  const game = new BirthdayTimeGame();
  window.__birthdayGame = game;
  window.__solarQuest = game.quest;
  window.__solarAudio = game.messageAudio;
  game.init();
});
