/**
 * animationDirector.js — Controlador de AnimationMixer, transiciones de clips NLA e interpolaciones suaves
 */
import * as THREE from "three";

export class CharacterAnimator {
  constructor(rootObject, animations = []) {
    this.root = rootObject;
    this.mixer = new THREE.AnimationMixer(rootObject);
    this.clips = new Map();
    this.actions = new Map();
    this.currentAction = null;
    this.currentName = null;

    for (const clip of animations) {
      this.clips.set(clip.name, clip);
      const action = this.mixer.clipAction(clip);
      this.actions.set(clip.name, action);
    }
  }

  play(clipName, { loop = true, fadeDuration = 0.28, timeScale = 1.0, onFinished = null } = {}) {
    const nextAction = this.actions.get(clipName);
    if (!nextAction) return null;

    const prevAction = this.currentAction;
    if (prevAction && prevAction !== nextAction) {
      prevAction.paused = false;
      prevAction.fadeOut(fadeDuration);
    }

    nextAction.reset();
    if (typeof nextAction.stopFading === "function") {
      nextAction.stopFading();
    }
    nextAction.enabled = true;
    nextAction.setEffectiveTimeScale(timeScale);
    nextAction.setEffectiveWeight(1.0);

    if (loop) {
      nextAction.setLoop(THREE.LoopRepeat, Infinity);
      nextAction.clampWhenFinished = false;
    } else {
      nextAction.setLoop(THREE.LoopOnce, 1);
      nextAction.clampWhenFinished = true;
    }

    if (prevAction && prevAction !== nextAction && fadeDuration > 0) {
      nextAction.fadeIn(fadeDuration);
    }
    nextAction.play();
    this.currentAction = nextAction;
    this.currentName = clipName;

    if (!loop && onFinished) {
      const handler = (e) => {
        if (e.action === nextAction) {
          this.mixer.removeEventListener("finished", handler);
          onFinished();
        }
      };
      this.mixer.addEventListener("finished", handler);
    }
    return nextAction;
  }

  update(dt) {
    this.mixer.update(dt);
  }
}

export class SceneClipController {
  constructor(sceneRoot, animations = []) {
    this.root = sceneRoot;
    this.mixer = new THREE.AnimationMixer(sceneRoot);
    this.actions = new Map();
    for (const clip of animations) {
      this.actions.set(clip.name, this.mixer.clipAction(clip));
    }
  }

  playClip(name, { loop = true, timeScale = 1.0, clamp = true, onFinished = null } = {}) {
    const action = this.actions.get(name);
    if (!action) return null;
    action.stop();
    action.reset();
    action.enabled = true;
    action.setEffectiveWeight(1.0);
    action.setEffectiveTimeScale(timeScale);
    if (loop) {
      action.setLoop(THREE.LoopRepeat, Infinity);
      action.clampWhenFinished = false;
    } else {
      action.setLoop(THREE.LoopOnce, 1);
      action.clampWhenFinished = clamp;
    }
    action.play();

    if (!loop && onFinished) {
      const handler = (e) => {
        if (e.action === action) {
          this.mixer.removeEventListener("finished", handler);
          onFinished();
        }
      };
      this.mixer.addEventListener("finished", handler);
    }
    return action;
  }

  setClipSpeed(name, timeScale) {
    const action = this.actions.get(name);
    if (action) action.setEffectiveTimeScale(timeScale);
  }

  stopClip(name) {
    const action = this.actions.get(name);
    if (action) {
      action.stop();
      action.enabled = false;
    }
  }

  stopAll() {
    this.mixer.stopAllAction();
  }

  update(dt) {
    this.mixer.update(dt);
  }
}

export class TweenQueue {
  constructor() {
    this.items = [];
  }

  add({ duration = 1.0, easing = (t) => t * (2 - t), onUpdate, onComplete }) {
    this.items.push({ elapsed: 0, duration: Math.max(0.001, duration), easing, onUpdate, onComplete });
  }

  clear() {
    this.items.length = 0;
  }

  update(dt) {
    for (let i = this.items.length - 1; i >= 0; i--) {
      const item = this.items[i];
      item.elapsed += dt;
      const raw = Math.min(1.0, item.elapsed / item.duration);
      const eased = item.easing(raw);
      if (item.onUpdate) item.onUpdate(eased, raw);
      if (raw >= 1.0) {
        this.items.splice(i, 1);
        if (item.onComplete) item.onComplete();
      }
    }
  }
}
