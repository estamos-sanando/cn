/**
 * solarMessage.js — Sol 3D interactivo del mensaje secreto.
 *
 * Construido 100% con geometría Three.js: núcleo emisivo, corona fresnel,
 * tres anillos de rayos instanciados, halos aditivos, partículas orbitales,
 * chispas de hover y una luz puntual dorada. No es un ícono plano ni una
 * imagen: rota, flota, pulsa y reacciona al puntero.
 */
import * as THREE from "three";

const UP = new THREE.Vector3(0, 1, 0);

function seededRandom(seed = 1986) {
  let value = seed % 2147483647;
  if (value <= 0) value += 2147483646;
  return () => {
    value = (value * 16807) % 2147483647;
    return (value - 1) / 2147483646;
  };
}

function createGlowTexture(size = 256) {
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d");
  const center = size / 2;
  const gradient = ctx.createRadialGradient(center, center, 0, center, center, center);
  gradient.addColorStop(0, "rgba(255, 248, 214, 1)");
  gradient.addColorStop(0.18, "rgba(255, 226, 142, 0.92)");
  gradient.addColorStop(0.42, "rgba(255, 184, 72, 0.42)");
  gradient.addColorStop(0.72, "rgba(255, 138, 28, 0.12)");
  gradient.addColorStop(1, "rgba(255, 120, 20, 0)");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, size, size);

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.needsUpdate = true;
  return texture;
}

function createSparkTexture(size = 64) {
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d");
  const center = size / 2;
  const gradient = ctx.createRadialGradient(center, center, 0, center, center, center);
  gradient.addColorStop(0, "rgba(255, 255, 235, 1)");
  gradient.addColorStop(0.35, "rgba(255, 218, 120, 0.9)");
  gradient.addColorStop(1, "rgba(255, 170, 40, 0)");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, size, size);

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.needsUpdate = true;
  return texture;
}

function makeParticleCloud({
  count,
  innerRadius,
  outerRadius,
  size,
  opacity,
  texture,
  random,
  flatten = 0.55,
}) {
  const positions = new Float32Array(count * 3);
  for (let i = 0; i < count; i += 1) {
    const theta = random() * Math.PI * 2;
    const phi = Math.acos(2 * random() - 1);
    const radius = innerRadius + random() * (outerRadius - innerRadius);
    positions[i * 3] = Math.sin(phi) * Math.cos(theta) * radius;
    positions[i * 3 + 1] = Math.cos(phi) * radius * flatten;
    positions[i * 3 + 2] = Math.sin(phi) * Math.sin(theta) * radius;
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  const material = new THREE.PointsMaterial({
    map: texture,
    color: 0xffd27a,
    size,
    transparent: true,
    opacity,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    sizeAttenuation: true,
  });
  const points = new THREE.Points(geometry, material);
  points.frustumCulled = false;
  points.raycast = () => {};
  return points;
}

export class SolarMessage {
  constructor({ position = new THREE.Vector3(0, 1, 0), scale = 1 } = {}) {
    this.root = new THREE.Group();
    this.root.name = "SolarMessageRoot";
    this.root.position.copy(position);
    this.root.scale.setScalar(scale);

    this.basePosition = position.clone();
    this.baseScale = scale;
    this.baseY = position.y;

    this.time = 0;
    this.hover = false;
    this.hoverEnabled = true;
    this.hoverAmount = 0;
    this.energy = 0;
    this.energyTarget = 0;
    this.burst = 0;
    this.bursting = false;
    this.returnReady = false;

    this._build();
    this.reset();
  }

  _build() {
    const glowTexture = createGlowTexture();
    const sparkTexture = createSparkTexture();
    const random = seededRandom();

    // Núcleo dorado
    this.coreMaterial = new THREE.MeshStandardMaterial({
      color: 0xffd25a,
      emissive: 0xff9f1c,
      emissiveIntensity: 1.9,
      roughness: 0.32,
      metalness: 0.18,
    });
    this.core = new THREE.Mesh(new THREE.SphereGeometry(0.3, 32, 24), this.coreMaterial);
    this.root.add(this.core);

    // Corona fresnel 3D (no un contorno plano)
    this.rimMaterial = new THREE.ShaderMaterial({
      uniforms: {
        uColor: { value: new THREE.Color(0xffc65a) },
        uIntensity: { value: 1.0 },
      },
      vertexShader: `
        varying vec3 vNormal;
        varying vec3 vView;
        void main() {
          vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
          vNormal = normalize(normalMatrix * normal);
          vView = normalize(-mvPosition.xyz);
          gl_Position = projectionMatrix * mvPosition;
        }
      `,
      fragmentShader: `
        uniform vec3 uColor;
        uniform float uIntensity;
        varying vec3 vNormal;
        varying vec3 vView;
        void main() {
          float fresnel = pow(1.0 - abs(dot(normalize(vNormal), normalize(vView))), 2.1);
          gl_FragColor = vec4(uColor * fresnel * uIntensity, fresnel * 0.9);
        }
      `,
      transparent: true,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      side: THREE.FrontSide,
    });
    this.rim = new THREE.Mesh(new THREE.SphereGeometry(0.385, 32, 24), this.rimMaterial);
    this.rim.raycast = () => {};
    this.root.add(this.rim);

    // Halos aditivos (dan luminosidad sobre el fondo oscuro)
    this.haloNear = new THREE.Sprite(
      new THREE.SpriteMaterial({
        map: glowTexture,
        color: 0xffd97a,
        transparent: true,
        opacity: 0.58,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      })
    );
    this.haloNear.scale.setScalar(2.15);
    this.haloNear.raycast = () => {};
    this.haloFar = new THREE.Sprite(
      new THREE.SpriteMaterial({
        map: glowTexture,
        color: 0xffa43a,
        transparent: true,
        opacity: 0.24,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      })
    );
    this.haloFar.scale.setScalar(4.2);
    this.haloFar.raycast = () => {};
    this.root.add(this.haloFar, this.haloNear);

    // Rayos en tres anillos inclinados, una sola llamada de dibujo instanciada
    const rayGeometry = new THREE.ConeGeometry(0.052, 1, 6, 1, true);
    rayGeometry.translate(0, 0.5, 0);
    this.rayMaterial = new THREE.MeshStandardMaterial({
      color: 0xffca55,
      emissive: 0xff9418,
      emissiveIntensity: 1.25,
      roughness: 0.4,
      metalness: 0.08,
      side: THREE.DoubleSide,
    });

    const raySpecs = [];
    const addRing = (count, radius, minLength, maxLength, euler) => {
      const ringQuaternion = new THREE.Quaternion().setFromEuler(new THREE.Euler(...euler));
      for (let i = 0; i < count; i += 1) {
        const angle = (i / count) * Math.PI * 2 + random() * 0.06;
        const localDirection = new THREE.Vector3(Math.cos(angle), Math.sin(angle), 0);
        const direction = localDirection.applyQuaternion(ringQuaternion).normalize();
        const length = minLength + random() * (maxLength - minLength);
        raySpecs.push({ direction, radius, length });
      }
    };
    addRing(16, 0.285, 0.46, 0.68, [0, 0, 0]);
    addRing(11, 0.27, 0.28, 0.4, [0.96, 0.35, 0.45]);
    addRing(9, 0.26, 0.24, 0.36, [-0.82, -0.4, -0.5]);

    this.rays = new THREE.InstancedMesh(rayGeometry, this.rayMaterial, raySpecs.length);
    const matrix = new THREE.Matrix4();
    const quaternion = new THREE.Quaternion();
    const rayScale = new THREE.Vector3(1, 1, 1);
    raySpecs.forEach((spec, index) => {
      const position = spec.direction.clone().multiplyScalar(spec.radius);
      quaternion.setFromUnitVectors(UP, spec.direction);
      rayScale.set(1, spec.length, 1);
      matrix.compose(position, quaternion, rayScale);
      this.rays.setMatrixAt(index, matrix);
    });
    this.rays.instanceMatrix.needsUpdate = true;
    this.rays.frustumCulled = false;
    this.raysPivot = new THREE.Group();
    this.raysPivot.add(this.rays);
    this.root.add(this.raysPivot);

    // Partículas orbitales y polvo solar
    this.orbitParticles = makeParticleCloud({
      count: 96,
      innerRadius: 0.55,
      outerRadius: 1.25,
      size: 0.075,
      opacity: 0.62,
      texture: sparkTexture,
      random,
      flatten: 0.72,
    });
    this.dust = makeParticleCloud({
      count: 72,
      innerRadius: 1.25,
      outerRadius: 2.1,
      size: 0.055,
      opacity: 0.28,
      texture: sparkTexture,
      random,
      flatten: 0.8,
    });
    this.hoverSparks = makeParticleCloud({
      count: 54,
      innerRadius: 0.38,
      outerRadius: 0.85,
      size: 0.09,
      opacity: 0,
      texture: sparkTexture,
      random,
      flatten: 0.9,
    });
    this.root.add(this.orbitParticles, this.dust, this.hoverSparks);

    // Onda expansiva para la transición de regreso
    this.shockwave = new THREE.Mesh(
      new THREE.TorusGeometry(0.72, 0.022, 8, 64),
      new THREE.MeshBasicMaterial({
        color: 0xffd98a,
        transparent: true,
        opacity: 0,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      })
    );
    this.shockwave.rotation.x = Math.PI / 2.35;
    this.shockwave.raycast = () => {};
    this.root.add(this.shockwave);

    // Luz dorada propia del sol
    this.light = new THREE.PointLight(0xffb347, 2.4, 6.5, 1.7);
    this.light.castShadow = false;
    this.light.raycast = () => {};
    this.root.add(this.light);
  }

  /** Activa o desactiva el resplandor de hover. */
  setHover(value) {
    this.hover = Boolean(value) && this.hoverEnabled;
  }

  setHoverEnabled(value) {
    this.hoverEnabled = Boolean(value);
    if (!this.hoverEnabled) this.hover = false;
  }

  /**
   * Intensidad sostenida del sol:
   * 0 = mundo temporal, 0.5 = mensaje reproduciéndose, 1 = regreso habilitado.
   */
  setIntensity(level) {
    this.energyTarget = THREE.MathUtils.clamp(Number(level) || 0, 0, 1);
  }

  setReturnReady(value) {
    this.returnReady = Boolean(value);
    this.setIntensity(this.returnReady ? 1 : 0);
  }

  triggerBurst() {
    this.bursting = true;
    this.burst = 0;
    this.setIntensity(1);
  }

  reset() {
    this.time = 0;
    this.hover = false;
    this.hoverAmount = 0;
    this.energy = 0;
    this.energyTarget = 0;
    this.burst = 0;
    this.bursting = false;
    this.returnReady = false;
    this.root.visible = true;
    this.root.position.copy(this.basePosition);
    this.root.scale.setScalar(this.baseScale);
    this.core.scale.setScalar(1);
    this.rim.scale.setScalar(1.04);
    this.raysPivot.rotation.set(0, 0, 0);
    this.raysPivot.scale.setScalar(1);
    this.orbitParticles.scale.setScalar(1);
    this.dust.scale.setScalar(1);
    this.hoverSparks.scale.setScalar(1);
    this.shockwave.scale.setScalar(1);
    this.shockwave.material.opacity = 0;
    this.coreMaterial.emissiveIntensity = 1.9;
    this.rayMaterial.emissiveIntensity = 1.25;
    this.rimMaterial.uniforms.uIntensity.value = 1;
    this.light.intensity = 2.4;
    this.haloNear.material.opacity = 0.58;
    this.haloFar.material.opacity = 0.24;
  }

  update(dt) {
    const step = Math.min(Math.max(dt, 0), 0.05);
    this.time += step;

    const follow = Math.min(1, step * 8);
    this.hoverAmount += ((this.hover ? 1 : 0) - this.hoverAmount) * follow;
    this.energy += (this.energyTarget - this.energy) * Math.min(1, step * 2.4);

    if (this.bursting) {
      this.burst = Math.min(1, this.burst + step * 0.72);
    }

    const spinSpeed =
      0.3 + this.hoverAmount * 0.28 + this.energy * 0.9 + (this.bursting ? this.burst * 6.5 : 0);
    this.raysPivot.rotation.y += step * spinSpeed;
    this.raysPivot.rotation.z = Math.sin(this.time * 0.34) * 0.1;
    this.core.rotation.y += step * 0.16;
    this.rim.rotation.y -= step * 0.1;

    const pulse =
      1 +
      Math.sin(this.time * 2.15) * 0.032 +
      this.hoverAmount * 0.05 +
      this.energy * 0.065 +
      this.burst * 0.4;
    this.core.scale.setScalar(pulse);
    this.rim.scale.setScalar(1.04 + this.hoverAmount * 0.045 + this.burst * 0.7);
    this.raysPivot.scale.setScalar(1 + this.hoverAmount * 0.04 + this.burst * 0.95);

    this.coreMaterial.emissiveIntensity =
      1.9 + this.hoverAmount * 1.1 + this.energy * 1.25 + this.burst * 5.2;
    this.rayMaterial.emissiveIntensity =
      1.25 + this.hoverAmount * 0.9 + this.energy * 1.1 + this.burst * 4.2;
    this.rimMaterial.uniforms.uIntensity.value =
      1 + this.hoverAmount * 1.15 + this.energy * 1.35 + this.burst * 4.8;

    const haloBoost =
      1 + this.hoverAmount * 0.16 + this.energy * 0.22 + this.burst * 3.1;
    this.haloNear.scale.setScalar(2.15 * haloBoost);
    this.haloFar.scale.setScalar(4.2 * haloBoost);
    this.haloNear.material.opacity =
      0.58 + this.hoverAmount * 0.16 + this.energy * 0.16 + this.burst * 0.2;
    this.haloFar.material.opacity =
      0.24 + this.hoverAmount * 0.1 + this.energy * 0.14 + this.burst * 0.2;

    this.light.intensity =
      2.4 + this.hoverAmount * 1.5 + this.energy * 2.4 + this.burst * 14;

    this.root.position.y = this.baseY + Math.sin(this.time * 0.86) * 0.075 + this.energy * 0.055;
    this.root.position.x = this.basePosition.x + Math.sin(this.time * 0.42) * 0.018;
    this.root.position.z = this.basePosition.z + Math.cos(this.time * 0.37) * 0.018;

    this.orbitParticles.rotation.y += step * (0.16 + this.hoverAmount * 0.2 + this.burst * 1.4);
    this.orbitParticles.rotation.x += step * 0.035;
    this.dust.rotation.y -= step * 0.055;
    this.hoverSparks.rotation.y -= step * (0.35 + this.hoverAmount * 0.5);
    this.hoverSparks.material.opacity =
      this.hoverAmount * (0.62 + Math.sin(this.time * 6.5) * 0.14);

    if (this.bursting) {
      this.shockwave.scale.setScalar(1 + this.burst * 6.5);
      this.shockwave.material.opacity = Math.max(0, (1 - this.burst) * 0.85);
      this.orbitParticles.scale.setScalar(1 + this.burst * 1.6);
      this.dust.scale.setScalar(1 + this.burst * 2.1);
      this.hoverSparks.scale.setScalar(1 + this.burst * 2.4);
    }
  }
}
