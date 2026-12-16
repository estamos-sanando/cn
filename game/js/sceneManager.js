/**
 * sceneManager.js — Motor 3D Three.js, Carga Progresiva de GLBs, Iluminación Económica,
 * Coreografía de las 4 Escenas e Interacciones Táctiles / Raycast.
 */
import * as THREE from "three";
import { GLTFLoader } from "../vendor/loaders/GLTFLoader.js";
import { CharacterAnimator, SceneClipController, TweenQueue } from "./animationDirector.js";

// Evita que el protagonista quede recortado por el borde izquierdo en pantallas 16:10 y móviles.
const PROTAGONIST_SAFE_MIN_X = -1.0;

const MODEL_PATHS = {
  protagonist: "./assets/models/protagonist.glb",
  visitor: "./assets/models/visitor_future.glb",
  companion: "./assets/models/woman_temporal.glb",
  scene1: "./assets/models/scene1_birthday.glb",
  scene2: "./assets/models/scene2_dimension.glb",
  scene3: "./assets/models/scene3_workshop.glb",
  scene4: "./assets/models/scene4_return.glb",
};

const SCENE_ATMOSPHERES = {
  1: {
    bg: 0x0c1428,
    fogColor: 0x0c1428,
    fogNear: 9.5,
    fogFar: 22.0,
    hemiSky: 0x5c7cfa,
    hemiGround: 0x3b2314,
    hemiIntensity: 1.05,
    dirColor: 0xffbe78,
    dirPos: [4.2, 6.5, 4.8],
    dirIntensity: 2.15,
    accentColor: 0x24f0d8,
    accentPos: [0.0, 1.4, -1.1],
    accentIntensity: 3.4,
    camBase: [0.15, 2.15, 5.25],
    camTarget: [0.0, 1.15, -0.55],
  },
  2: {
    bg: 0x100926,
    fogColor: 0x120a2a,
    fogNear: 9.0,
    fogFar: 21.0,
    hemiSky: 0x8d5cff,
    hemiGround: 0x152e3a,
    hemiIntensity: 1.15,
    dirColor: 0xc59bff,
    dirPos: [-3.5, 6.2, 4.2],
    dirIntensity: 1.85,
    accentColor: 0x1fe0c8,
    accentPos: [1.45, 1.35, 0.35],
    accentIntensity: 3.8,
    camBase: [0.25, 2.25, 5.45],
    camTarget: [0.05, 1.05, -0.35],
  },
  3: {
    bg: 0x0f172c,
    fogColor: 0x0f172c,
    fogNear: 9.5,
    fogFar: 22.0,
    hemiSky: 0x6488ea,
    hemiGround: 0x472815,
    hemiIntensity: 1.1,
    dirColor: 0xffb866,
    dirPos: [3.8, 6.4, 4.6],
    dirIntensity: 2.3,
    accentColor: 0x24f0d8,
    accentPos: [0.0, 1.35, 0.3],
    accentIntensity: 3.2,
    camBase: [0.0, 2.35, 5.35],
    camTarget: [0.0, 1.15, -0.45],
  },
  4: {
    bg: 0x121a36,
    fogColor: 0x121a36,
    fogNear: 10.0,
    fogFar: 24.0,
    hemiSky: 0x7c96ff,
    hemiGround: 0x4f2e1d,
    hemiIntensity: 1.25,
    dirColor: 0xffd27d,
    dirPos: [3.6, 6.8, 5.0],
    dirIntensity: 2.5,
    accentColor: 0xffae42,
    accentPos: [0.2, 1.55, 0.55],
    accentIntensity: 3.6,
    camBase: [0.15, 2.22, 5.3],
    camTarget: [0.05, 1.15, -0.35],
  },
};

export class SceneManager {
  constructor(canvas, maxPixelRatio = 2.0) {
    this.canvas = canvas;
    this.renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      powerPreference: "high-performance",
    });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, maxPixelRatio));
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.12;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(
      43,
      window.innerWidth / Math.max(1, window.innerHeight),
      0.1,
      45
    );

    // Máximo 3 luces dinámicas económicas compartidas entre escenas (mapa de sombras adaptativo en móvil)
    const isMobileScreen = Math.min(window.innerWidth, window.innerHeight) < 768;
    const shadowRes = isMobileScreen ? 512 : 1024;
    this.hemiLight = new THREE.HemisphereLight(0x6b8cff, 0x3b2314, 1.1);
    this.dirLight = new THREE.DirectionalLight(0xffbe78, 2.2);
    this.dirLight.castShadow = true;
    this.dirLight.shadow.mapSize.set(shadowRes, shadowRes);
    this.dirLight.shadow.camera.near = 0.5;
    this.dirLight.shadow.camera.far = 20;
    const d = 6.2;
    this.dirLight.shadow.camera.left = -d;
    this.dirLight.shadow.camera.right = d;
    this.dirLight.shadow.camera.top = d;
    this.dirLight.shadow.camera.bottom = -d;
    this.dirLight.shadow.bias = -0.0012;

    this.accentLight = new THREE.PointLight(0x24f0d8, 3.2, 9.5, 1.6);
    this.scene.add(this.hemiLight, this.dirLight, this.accentLight);

    this.stageGroup = new THREE.Group();
    this.scene.add(this.stageGroup);

    this.loader = new GLTFLoader();
    this.cache = new Map();
    this.loadingPromises = new Map();

    this.charAnimators = new Map();
    this.activeSceneClips = null;
    this.tweens = new TweenQueue();

    this.currentSceneId = 0;
    this.elapsedTime = 0;
    this.camBasePos = new THREE.Vector3(0, 2.2, 5.3);
    this.camLookTarget = new THREE.Vector3(0, 1.1, -0.5);
    this.pointerParallax = new THREE.Vector2(0, 0);

    // Interacción 3D por clic o toque
    this.raycaster = new THREE.Raycaster();
    this.pointerNDC = new THREE.Vector2();
    this.interactiveTarget = null;
    this.interactiveHitSphere = null;
    this.interactionEnabled = false;
    this.isHoveringInteractive = false;
    this.onInteractiveTriggered = null;
    this.onHotspotScreenUpdate = null;

    this._bindEvents();
  }

  _bindEvents() {
    window.addEventListener("resize", () => this.handleResize());

    window.addEventListener("pointermove", (e) => {
      const nx = (e.clientX / Math.max(1, window.innerWidth)) * 2 - 1;
      const ny = -(e.clientY / Math.max(1, window.innerHeight)) * 2 + 1;
      this.pointerParallax.set(nx * 0.22, ny * 0.12);
      if (this.interactionEnabled && this.interactiveTarget) {
        this.pointerNDC.set(nx, ny);
        const hit = this._testInteractiveHit();
        if (hit !== this.isHoveringInteractive) {
          this.isHoveringInteractive = hit;
          document.body.style.cursor = hit ? "pointer" : "default";
        }
      }
    });

    this.canvas.addEventListener("pointerdown", (e) => {
      if (!this.interactionEnabled || !this.interactiveTarget) return;
      const rect = this.canvas.getBoundingClientRect();
      this.pointerNDC.x = ((e.clientX - rect.left) / Math.max(1, rect.width)) * 2 - 1;
      this.pointerNDC.y = -((e.clientY - rect.top) / Math.max(1, rect.height)) * 2 + 1;
      if (this._testInteractiveHit()) {
        this.triggerCurrentInteraction();
      }
    });
  }

  handleResize() {
    const w = window.innerWidth;
    const h = Math.max(1, window.innerHeight);
    this.camera.aspect = w / h;
    // Ajustar FOV ligeramente en pantallas verticales móviles para que siempre entre toda la escena
    this.camera.fov = w < h ? 54 : 43;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h);
  }

  loadAsset(key, onProgress = null) {
    if (this.cache.has(key)) return Promise.resolve(this.cache.get(key));
    if (this.loadingPromises.has(key)) return this.loadingPromises.get(key);

    const url = MODEL_PATHS[key];
    const promise = new Promise((resolve, reject) => {
      this.loader.load(
        url,
        (gltf) => {
          gltf.scene.traverse((child) => {
            if (child.isMesh) {
              child.castShadow = true;
              child.receiveShadow = true;
              // Evitar que el frustum culling oculte mallas con Armature al moverse
              if (child.isSkinnedMesh) {
                child.frustumCulled = false;
              }
            }
          });
          this.cache.set(key, gltf);
          if (["protagonist", "visitor", "companion"].includes(key)) {
            this.charAnimators.set(key, new CharacterAnimator(gltf.scene, gltf.animations));
          }
          resolve(gltf);
        },
        (evt) => {
          if (onProgress && evt.lengthComputable) {
            onProgress(evt.loaded / evt.total);
          }
        },
        (err) => reject(err)
      );
    });
    this.loadingPromises.set(key, promise);
    return promise;
  }

  /**
   * Carga progresiva: descarga lo mínimo indispensable para arrancar Escena 1 rápido,
   * y lanza en segundo plano las escenas 2, 3 y 4 junto con sus personajes secundarios.
   */
  async loadInitialBundle(onProgressPercent) {
    let p1 = 0;
    let p2 = 0;
    const report = () => {
      if (onProgressPercent) onProgressPercent(Math.round(((p1 + p2) / 2) * 100));
    };
    await Promise.all([
      this.loadAsset("protagonist", (v) => { p1 = v; report(); }),
      this.loadAsset("scene1", (v) => { p2 = v; report(); }),
    ]);
    if (onProgressPercent) onProgressPercent(100);

    // Precarga progresiva asíncrona sin bloquear el inicio
    this.preloadRemainingAssets();
  }

  preloadRemainingAssets() {
    const bgKeys = ["scene2", "visitor", "companion", "scene3", "scene4"];
    (async () => {
      for (const k of bgKeys) {
        try {
          await this.loadAsset(k);
        } catch (err) {
          console.error(`Error precargando ${k}:`, err);
        }
      }
    })();
  }

  _applyAtmosphere(sceneId) {
    const atm = SCENE_ATMOSPHERES[sceneId];
    this.scene.background = new THREE.Color(atm.bg);
    this.scene.fog = new THREE.Fog(atm.fogColor, atm.fogNear, atm.fogFar);

    this.hemiLight.color.setHex(atm.hemiSky);
    this.hemiLight.groundColor.setHex(atm.hemiGround);
    this.hemiLight.intensity = atm.hemiIntensity;

    this.dirLight.color.setHex(atm.dirColor);
    this.dirLight.position.set(...atm.dirPos);
    this.dirLight.intensity = atm.dirIntensity;

    this.accentLight.color.setHex(atm.accentColor);
    this.accentLight.position.set(...atm.accentPos);
    this.accentLight.intensity = atm.accentIntensity;

    const isPortrait = window.innerWidth < window.innerHeight;
    const zBoost = isPortrait ? 1.15 : 0.0;
    this.camBasePos.set(atm.camBase[0], atm.camBase[1], atm.camBase[2] + zBoost);
    this.camLookTarget.set(...atm.camTarget);
    this.handleResize();
  }

  _clearStage() {
    this.tweens.clear();
    this.interactionEnabled = false;
    this.interactiveTarget = null;
    this.interactiveHitSphere = null;
    this.isHoveringInteractive = false;
    document.body.style.cursor = "default";
    if (this.activeSceneClips) {
      this.activeSceneClips.stopAll();
      this.activeSceneClips = null;
    }
    while (this.stageGroup.children.length > 0) {
      this.stageGroup.remove(this.stageGroup.children[0]);
    }
  }

  _placeCharacter(charKey, envRoot, spawnNodeName, fallbackPos, lookAtPos) {
    const gltf = this.cache.get(charKey);
    if (!gltf) return null;
    const charObj = gltf.scene;
    charObj.scale.set(1, 1, 1);

    const marker = envRoot.getObjectByName(spawnNodeName);
    if (marker) {
      marker.updateWorldMatrix(true, false);
      const wp = new THREE.Vector3();
      marker.getWorldPosition(wp);
      charObj.position.copy(wp);
    } else {
      charObj.position.set(...fallbackPos);
    }

    this.stageGroup.add(charObj);
    if (charKey === "protagonist") {
      charObj.position.x = Math.max(charObj.position.x, PROTAGONIST_SAFE_MIN_X);
    }
    if (lookAtPos) {
      charObj.lookAt(lookAtPos[0], charObj.position.y, lookAtPos[2]);
    }
    return charObj;
  }

  _setupInteractiveObject(targetObj, hitRadius = 0.65, onTrigger) {
    this.interactiveTarget = targetObj;
    this.onInteractiveTriggered = onTrigger;

    // Esfera invisible generosa para facilitar el toque en pantallas móviles
    const hitGeo = new THREE.SphereGeometry(hitRadius, 10, 8);
    const hitMat = new THREE.MeshBasicMaterial({ visible: false });
    this.interactiveHitSphere = new THREE.Mesh(hitGeo, hitMat);
    targetObj.add(this.interactiveHitSphere);
    this.interactionEnabled = true;
  }

  _testInteractiveHit() {
    if (!this.interactiveTarget) return false;
    this.raycaster.setFromCamera(this.pointerNDC, this.camera);
    const targets = [this.interactiveTarget];
    if (this.interactiveHitSphere) targets.push(this.interactiveHitSphere);
    const hits = this.raycaster.intersectObjects(targets, true);
    return hits.length > 0;
  }

  triggerCurrentInteraction() {
    if (!this.interactionEnabled || !this.onInteractiveTriggered) return;
    this.interactionEnabled = false;
    this.isHoveringInteractive = false;
    document.body.style.cursor = "default";
    if (this.interactiveHitSphere && this.interactiveHitSphere.parent) {
      this.interactiveHitSphere.parent.remove(this.interactiveHitSphere);
    }
    const cb = this.onInteractiveTriggered;
    this.onInteractiveTriggered = null;
    cb();
  }

  // =====================================================================
  // MONTAJE Y COREOGRAFÍA DE CADA UNA DE LAS 4 ESCENAS
  // =====================================================================

  async enterScene1() {
    await Promise.all([this.loadAsset("scene1"), this.loadAsset("protagonist")]);
    this._clearStage();
    this.currentSceneId = 1;
    this._applyAtmosphere(1);

    const envGltf = this.cache.get("scene1");
    this.stageGroup.add(envGltf.scene);
    this.activeSceneClips = new SceneClipController(envGltf.scene, envGltf.animations);

    // Mantener el vórtice cerrado hasta que el jugador pulse INICIAR VIAJE
    const portalCore = envGltf.scene.getObjectByName("S1_TimeMachine_PortalCore");
    if (portalCore) {
      portalCore.scale.set(0.02, 1.0, 0.02);
    }

    // Aparición de la máquina + luces + giro continuo del anillo
    this.activeSceneClips.playClip("TM_Appear", { loop: false });
    this.activeSceneClips.playClip("TM_LightsActivate", { loop: false });
    this.activeSceneClips.playClip("TM_CoilsPulse", { loop: true });
    this.activeSceneClips.playClip("TM_RingSpin", { loop: true, timeScale: 0.65 });

    // Protagonista entra caminando, se sorprende al ver la máquina y queda en Idle
    const prot = this._placeCharacter("protagonist", envGltf.scene, "Spawn_Protagonist", [-1.2, 0, 1.35], [0, 0, -1.2]);
    const protAnim = this.charAnimators.get("protagonist");
    const startPos = prot.position.clone().add(new THREE.Vector3(-0.7, 0, 0.55));
    const endPos = prot.position.clone();
    prot.position.copy(startPos);
    prot.lookAt(endPos.x, prot.position.y, endPos.z);
    protAnim.play("Walk", { loop: true, fadeDuration: 0.1 });

    this.tweens.add({
      duration: 1.35,
      onUpdate: (t) => {
        prot.position.lerpVectors(startPos, endPos, t);
      },
      onComplete: () => {
        prot.lookAt(0.15, prot.position.y, -0.6);
        protAnim.play("Surprise", {
          loop: false,
          fadeDuration: 0.2,
          onFinished: () => protAnim.play("Idle", { loop: true, fadeDuration: 0.35 }),
        });
      },
    });
  }

  playScene1TravelSequence(onReadyToTeleport) {
    const prot = this.cache.get("protagonist")?.scene;
    const protAnim = this.charAnimators.get("protagonist");
    if (!prot || !this.activeSceneClips) {
      if (onReadyToTeleport) onReadyToTeleport();
      return;
    }

    // Accionar palancas, abrir portal y acercar protagonista al vórtice
    this.activeSceneClips.playClip("TM_LeversPull", { loop: false });
    this.activeSceneClips.playClip("TM_PortalOpen", { loop: false });
    this.activeSceneClips.setClipSpeed("TM_RingSpin", 2.4);

    prot.lookAt(0, prot.position.y, -1.25);
    protAnim.play("ArmsMove", { loop: false, fadeDuration: 0.2 });

    const p0 = prot.position.clone();
    const portalStep = new THREE.Vector3(0.0, 0.26, -1.15);

    this.tweens.add({
      duration: 1.55,
      easing: (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2),
      onUpdate: (t) => {
        if (t > 0.28 && protAnim.currentName !== "Walk") {
          protAnim.play("Walk", { loop: true, fadeDuration: 0.18, timeScale: 1.25 });
        }
        prot.position.lerpVectors(p0, portalStep, t);
        if (t > 0.65) {
          const shrink = Math.max(0.08, 1.0 - (t - 0.65) / 0.38);
          prot.scale.setScalar(shrink);
        }
        this.accentLight.intensity = 3.4 + t * 5.5;
      },
      onComplete: () => {
        this.activeSceneClips.stopClip("TM_PortalOpen");
        this.activeSceneClips.playClip("TM_TeleportPulse", { loop: false });
        prot.scale.set(1, 1, 1);
        if (onReadyToTeleport) onReadyToTeleport();
      },
    });
  }

  async enterScene2(onPieceCollected) {
    await Promise.all([
      this.loadAsset("scene2"),
      this.loadAsset("protagonist"),
      this.loadAsset("visitor"),
      this.loadAsset("companion"),
    ]);
    this._clearStage();
    this.currentSceneId = 2;
    this._applyAtmosphere(2);

    const envGltf = this.cache.get("scene2");
    this.stageGroup.add(envGltf.scene);
    this.activeSceneClips = new SceneClipController(envGltf.scene, envGltf.animations);

    this.activeSceneClips.playClip("S2_VortexSpin", { loop: true });
    this.activeSceneClips.playClip("S2_IsleFloat_0", { loop: true });
    this.activeSceneClips.playClip("S2_IsleFloat_1", { loop: true });
    this.activeSceneClips.playClip("S2_IsleFloat_2", { loop: true });
    this.activeSceneClips.playClip("TP_IdleFloat", { loop: true });

    // Protagonista emerge del portal dimensional
    const prot = this._placeCharacter("protagonist", envGltf.scene, "Spawn_Protagonist", [-1.35, 0, 0.95], [0.2, 0, -0.4]);
    const protAnim = this.charAnimators.get("protagonist");
    prot.scale.setScalar(0.15);
    protAnim.play("Surprise", {
      loop: false,
      onFinished: () => protAnim.play("Idle", { loop: true, fadeDuration: 0.3 }),
    });
    this.tweens.add({
      duration: 0.65,
      onUpdate: (t) => prot.scale.setScalar(0.15 + 0.85 * t),
    });

    // Visitante del futuro flota, parpadea y gesticula hacia el jugador
    const visitor = this._placeCharacter("visitor", envGltf.scene, "Spawn_Visitor", [0.05, 0, -0.65], [-0.4, 0, 2.2]);
    const visAnim = this.charAnimators.get("visitor");
    visAnim.play("Gesture_Talk", {
      loop: false,
      fadeDuration: 0.15,
      onFinished: () => visAnim.play("Idle_Float", { loop: true, fadeDuration: 0.35 }),
    });
    visitor.position.y = 0.05;

    // La compañera humana recibe a Nacho de frente en este paréntesis temporal.
    const companion = this._placeCharacter(
      "companion",
      envGltf.scene,
      "Spawn_Companion",
      [0.95, 0, -0.55],
      [prot.position.x, 0, prot.position.z]
    );
    const companionAnim = this.charAnimators.get("companion");
    companionAnim.play("Wave", {
      loop: false,
      fadeDuration: 0.18,
      onFinished: () => companionAnim.play("Gesture_Talk", { loop: true, fadeDuration: 0.3 }),
    });
    companion.position.y = 0.02;

    // Configurar Pieza Temporal interactiva
    const pieceObj = envGltf.scene.getObjectByName("Interactive_TemporalPiece");
    if (pieceObj) {
      pieceObj.scale.set(1.25, 1.25, 1.25);
      this._setupInteractiveObject(pieceObj, 0.72, () => {
        prot.lookAt(pieceObj.position.x, prot.position.y, pieceObj.position.z);
        protAnim.play("ArmsMove", {
          loop: false,
          fadeDuration: 0.15,
          onFinished: () => protAnim.play("Celebrate", { loop: true, fadeDuration: 0.25 }),
        });
        visAnim.play("Gesture_Talk", { loop: true, fadeDuration: 0.2 });
        companion.lookAt(prot.position.x, companion.position.y, prot.position.z);
        companionAnim.play("Interact", {
          loop: false,
          fadeDuration: 0.15,
          onFinished: () => companionAnim.play("Idle", { loop: true, fadeDuration: 0.25 }),
        });
        this.activeSceneClips.stopClip("TP_IdleFloat");
        this.activeSceneClips.playClip("TP_Collect", {
          loop: false,
          onFinished: () => {
            if (onPieceCollected) onPieceCollected();
          },
        });
        this.tweens.add({
          duration: 1.1,
          onUpdate: (t) => {
            this.accentLight.intensity = 3.8 + Math.sin(t * Math.PI) * 6.0;
          },
        });
      });
    }
  }

  async enterScene3(onMechanismActivated) {
    await Promise.all([
      this.loadAsset("scene3"),
      this.loadAsset("protagonist"),
      this.loadAsset("companion"),
    ]);
    this._clearStage();
    this.currentSceneId = 3;
    this._applyAtmosphere(3);

    const envGltf = this.cache.get("scene3");
    this.stageGroup.add(envGltf.scene);
    this.activeSceneClips = new SceneClipController(envGltf.scene, envGltf.animations);

    for (let i = 0; i < 4; i++) {
      this.activeSceneClips.playClip(`S3_GearSpin_${i}`, { loop: true, timeScale: 0.85 });
    }
    this.activeSceneClips.playClip("Btn_IdlePulse", { loop: true });

    const prot = this._placeCharacter("protagonist", envGltf.scene, "Spawn_Protagonist", [-1.35, 0, 1.15], [0.2, 0, 0.1]);
    const protAnim = this.charAnimators.get("protagonist");
    protAnim.play("Idle", { loop: true, fadeDuration: 0.2 });

    const companion = this._placeCharacter("companion", envGltf.scene, "Spawn_Companion", [1.15, 0, -0.55], [-0.3, 0, 1.8]);
    const companionAnim = this.charAnimators.get("companion");
    companionAnim.play("Gesture_Talk", {
      loop: true,
      fadeDuration: 0.2,
    });
    companion.position.y = 0.02;

    const btnObj = envGltf.scene.getObjectByName("Interactive_ActivationButton");
    if (btnObj) {
      btnObj.scale.set(1, 1, 1);
      this._setupInteractiveObject(btnObj, 0.68, () => {
        prot.lookAt(0, prot.position.y, 0.3);
        protAnim.play("ArmsMove", {
          loop: false,
          fadeDuration: 0.15,
          onFinished: () => protAnim.play("Surprise", { loop: false, fadeDuration: 0.2 }),
        });
        companion.lookAt(btnObj.position.x, companion.position.y, btnObj.position.z);
        companionAnim.play("Point", {
          loop: false,
          fadeDuration: 0.18,
          onFinished: () => companionAnim.play("Gesture_Talk", { loop: true, fadeDuration: 0.25 }),
        });

        for (let i = 0; i < 4; i++) {
          this.activeSceneClips.setClipSpeed(`S3_GearSpin_${i}`, 3.4);
        }
        this.activeSceneClips.stopClip("Btn_IdlePulse");
        this.activeSceneClips.playClip("Btn_Activate", { loop: false });

        this.tweens.add({
          duration: 1.45,
          onUpdate: (t) => {
            this.accentLight.color.setHex(t > 0.4 ? 0xaa66ff : 0xff9e44);
            this.accentLight.intensity = 3.2 + t * 6.5;
          },
          onComplete: () => {
            if (onMechanismActivated) onMechanismActivated();
          },
        });
      });
    }
  }

  async enterScene4(onCelebrationClimax) {
    await Promise.all([
      this.loadAsset("scene4"),
      this.loadAsset("protagonist"),
    ]);
    this._clearStage();
    this.currentSceneId = 4;
    this._applyAtmosphere(4);

    const envGltf = this.cache.get("scene4");
    this.stageGroup.add(envGltf.scene);
    this.activeSceneClips = new SceneClipController(envGltf.scene, envGltf.animations);

    this.activeSceneClips.playClip("S4_ReturnArrival", { loop: false });
    this.activeSceneClips.playClip("S4_RingSpin", { loop: true, timeScale: 0.6 });
    this.activeSceneClips.playClip("S4_CakeAppear", { loop: false });
    this.activeSceneClips.playClip("S4_FlamesFlicker", { loop: true });
    this.activeSceneClips.playClip("S4_ConfettiCelebrate", { loop: true, timeScale: 0.85 });

    // Protagonista regresa y celebra frente a la torta mirando hacia la cámara/fiesta
    const prot = this._placeCharacter("protagonist", envGltf.scene, "Spawn_Protagonist", [-0.85, 0.08, 0.85], [0.2, 0.08, 3.2]);
    const protAnim = this.charAnimators.get("protagonist");
    protAnim.play("Surprise", {
      loop: false,
      fadeDuration: 0.15,
      onFinished: () => protAnim.play("Celebrate", { loop: true, fadeDuration: 0.25 }),
    });

    // El protagonista reaparece en el cuarto original; la escena recupera la fiesta.
    this.tweens.add({
      duration: 5.2,
      onUpdate: (t) => {
        this.accentLight.intensity = 3.4 + 0.5 * Math.sin(t * Math.PI * 6);
      },
      onComplete: () => {
        if (onCelebrationClimax) onCelebrationClimax();
      },
    });
  }

  // =====================================================================
  // BUCLE DE RENDERIZADO Y PROYECCIÓN DE INDICADORES TÁCTILES 3D -> 2D
  // =====================================================================

  update(dt) {
    const clampedDt = Math.min(dt, 0.05);
    this.elapsedTime += clampedDt;

    this.tweens.update(clampedDt);
    if (this.activeSceneClips) {
      this.activeSceneClips.update(clampedDt);
    }
    for (const anim of this.charAnimators.values()) {
      anim.update(clampedDt);
    }

    // Movimiento cinematográfico suave de cámara (respiración + paralaje sutil)
    const swayX = Math.sin(this.elapsedTime * 0.55) * 0.12 + this.pointerParallax.x;
    const swayY = Math.cos(this.elapsedTime * 0.42) * 0.05 + this.pointerParallax.y;
    this.camera.position.x += (this.camBasePos.x + swayX - this.camera.position.x) * 0.06;
    this.camera.position.y += (this.camBasePos.y + swayY - this.camera.position.y) * 0.06;
    this.camera.position.z += (this.camBasePos.z - this.camera.position.z) * 0.06;
    this.camera.lookAt(this.camLookTarget);

    // Actualizar posición 2D del indicador de objeto interactivo si está activo
    if (this.onHotspotScreenUpdate) {
      if (this.interactionEnabled && this.interactiveTarget) {
        const wp = new THREE.Vector3();
        this.interactiveTarget.getWorldPosition(wp);
        wp.y += 0.36;
        wp.project(this.camera);
        const sx = (wp.x * 0.5 + 0.5) * window.innerWidth;
        const sy = (-wp.y * 0.5 + 0.5) * window.innerHeight;
        this.onHotspotScreenUpdate(true, sx, sy, this.isHoveringInteractive);
      } else {
        this.onHotspotScreenUpdate(false, 0, 0, false);
      }
    }

    this.renderer.render(this.scene, this.camera);
  }
}
