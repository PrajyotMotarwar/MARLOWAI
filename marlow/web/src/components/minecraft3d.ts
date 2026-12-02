import * as THREE from 'three';

/** Shared texture cache so block & skin PNGs are never loaded twice across re-renders */
const textureCache = new Map<string, THREE.Texture>();
const loader = new THREE.TextureLoader();

export function loadPixelTexture(url: string, repeatX = 1, repeatY = 1): THREE.Texture {
  const key = `${url}|${repeatX}|${repeatY}`;
  const existing = textureCache.get(key);
  if (existing) return existing;

  const tex = loader.load(url, (loaded) => {
    loaded.needsUpdate = true;
  });
  tex.magFilter = THREE.NearestFilter;
  tex.minFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  if (repeatX !== 1 || repeatY !== 1) {
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(repeatX, repeatY);
  }
  textureCache.set(key, tex);
  return tex;
}

/**
 * Create a Three.js BoxGeometry with exact 64x64 Minecraft skin UVs mapped per face.
 * Eliminates multi-material draw calls (1 draw call per limb!) with pixel-crisp alignment.
 */
function createMinecraftPartGeometry(
  sx: number,
  sy: number,
  sz: number,
  u: number,
  v: number,
  w: number,
  h: number,
  d: number
): THREE.BoxGeometry {
  const geo = new THREE.BoxGeometry(sx, sy, sz);
  const uv = geo.attributes.uv as THREE.BufferAttribute;

  // BoxGeometry face order: 0:+X, 1:-X, 2:+Y, 3:-Y, 4:+Z (Front), 5:-Z (Back)
  const faces: [number, number, number, number][] = [
    [u + d + w, v + d, d, h],         // +X (character left side)
    [u, v + d, d, h],                 // -X (character right side)
    [u + d, v, w, d],                 // +Y (top)
    [u + d + w, v, w, d],             // -Y (bottom)
    [u + d, v + d, w, h],             // +Z (front)
    [u + d + w + d, v + d, w, h],     // -Z (back)
  ];

  faces.forEach(([px, py, pw, ph], fIdx) => {
    const u0 = px / 64;
    const u1 = (px + pw) / 64;
    const vTop = 1 - py / 64;
    const vBot = 1 - (py + ph) / 64;
    const base = fIdx * 4;
    uv.setXY(base + 0, u0, vTop);
    uv.setXY(base + 1, u1, vTop);
    uv.setXY(base + 2, u0, vBot);
    uv.setXY(base + 3, u1, vBot);
  });
  uv.needsUpdate = true;
  return geo;
}

/** Build a procedural 64x64 Minecraft Commander skin for the playable YOU avatar */
function buildPlayerSkinTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 64;
  c.height = 64;
  const ctx = c.getContext('2d')!;

  const fillBox = (u: number, v: number, w: number, h: number, d: number, col: string, shade?: string) => {
    ctx.fillStyle = shade || col;
    ctx.fillRect(u + d, v, w * 2, d);
    ctx.fillStyle = col;
    ctx.fillRect(u, v + d, d * 2 + w * 2, h);
  };

  // Skin face + dark hair + glowing emerald visor band
  fillBox(0, 0, 8, 8, 8, '#E6B89C', '#D4A383');
  // Dark hair top & back
  ctx.fillStyle = '#2B2118';
  ctx.fillRect(8, 0, 8, 8);
  ctx.fillRect(24, 8, 8, 8);
  ctx.fillRect(8, 8, 8, 3);
  ctx.fillRect(0, 8, 8, 3);
  ctx.fillRect(16, 8, 8, 3);
  // Eyes & brass headset band
  ctx.fillStyle = '#1E293B';
  ctx.fillRect(9, 12, 2, 1);
  ctx.fillRect(13, 12, 2, 1);
  ctx.fillStyle = '#10B981';
  ctx.fillRect(10, 12, 1, 1);
  ctx.fillRect(13, 12, 1, 1);
  ctx.fillStyle = '#C9A227';
  ctx.fillRect(0, 11, 8, 2);
  ctx.fillRect(16, 11, 8, 2);

  // Emerald & Dark Walnut Jacket Torso
  fillBox(16, 16, 8, 12, 4, '#1B4332', '#133124');
  // Gold tie / trim down chest
  ctx.fillStyle = '#C9A227';
  ctx.fillRect(23, 20, 2, 8);
  // Right & Left Arms
  fillBox(40, 16, 4, 12, 4, '#2D6A4F', '#1B4332');
  fillBox(32, 48, 4, 12, 4, '#2D6A4F', '#1B4332');
  // Hands
  ctx.fillStyle = '#E6B89C';
  ctx.fillRect(44, 29, 4, 3);
  ctx.fillRect(36, 61, 4, 3);
  // Dark trousers + boots
  fillBox(0, 16, 4, 12, 4, '#262930', '#1B1E23');
  fillBox(16, 48, 4, 12, 4, '#262930', '#1B1E23');

  const tex = new THREE.CanvasTexture(c);
  tex.magFilter = THREE.NearestFilter;
  tex.minFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export interface MinecraftCharacterRig {
  root: THREE.Group;
  bodyGroup: THREE.Group;
  headGroup: THREE.Group;
  rightArmPivot: THREE.Group;
  leftArmPivot: THREE.Group;
  rightLegPivot: THREE.Group;
  leftLegPivot: THREE.Group;
  ringMesh: THREE.Mesh;
  nameSprite: THREE.Sprite;
  speechSprite: THREE.Sprite;
  updateNameplate: (name: string, dotColor: string, stateText: string, selected: boolean) => void;
  updateSpeechBubble: (text: string, borderHex: string) => void;
  dispose: () => void;
}

export function createMinecraftCharacterRig(
  id: string,
  skinUrl: string | null,
  slim: boolean,
  accentHex: string
): MinecraftCharacterRig {
  const tex = skinUrl ? loadPixelTexture(skinUrl) : buildPlayerSkinTexture();
  const baseMat = new THREE.MeshLambertMaterial({ map: tex });
  const hatMat = new THREE.MeshLambertMaterial({
    map: tex,
    transparent: true,
    alphaTest: 0.4,
    depthWrite: true,
  });

  const root = new THREE.Group();
  const bodyGroup = new THREE.Group();
  root.add(bodyGroup);

  const unit = 0.0625; // 16px = 1.0 block; player height ~1.88 blocks
  const armW = slim ? 3 : 4;

  // Legs (pivot at hip y = 12 * unit = 0.75)
  const legGeoR = createMinecraftPartGeometry(4 * unit, 12 * unit, 4 * unit, 0, 16, 4, 12, 4);
  const legGeoL = createMinecraftPartGeometry(4 * unit, 12 * unit, 4 * unit, 16, 48, 4, 12, 4);
  const rightLegPivot = new THREE.Group();
  rightLegPivot.position.set(-2 * unit, 12 * unit, 0);
  const rightLegMesh = new THREE.Mesh(legGeoR, baseMat);
  rightLegMesh.position.y = -6 * unit;
  rightLegMesh.castShadow = true;
  rightLegMesh.userData.agentId = id;
  rightLegPivot.add(rightLegMesh);

  const leftLegPivot = new THREE.Group();
  leftLegPivot.position.set(2 * unit, 12 * unit, 0);
  const leftLegMesh = new THREE.Mesh(legGeoL, baseMat);
  leftLegMesh.position.y = -6 * unit;
  leftLegMesh.castShadow = true;
  leftLegMesh.userData.agentId = id;
  leftLegPivot.add(leftLegMesh);

  bodyGroup.add(rightLegPivot, leftLegPivot);

  // Torso (center y = 18 * unit = 1.125)
  const torsoGeo = createMinecraftPartGeometry(8 * unit, 12 * unit, 4 * unit, 16, 16, 8, 12, 4);
  const torsoMesh = new THREE.Mesh(torsoGeo, baseMat);
  torsoMesh.position.set(0, 18 * unit, 0);
  torsoMesh.castShadow = true;
  torsoMesh.userData.agentId = id;
  bodyGroup.add(torsoMesh);

  // Arms (pivot at shoulder y = 23 * unit)
  const armGeoR = createMinecraftPartGeometry(armW * unit, 12 * unit, 4 * unit, 40, 16, armW, 12, 4);
  const armGeoL = createMinecraftPartGeometry(armW * unit, 12 * unit, 4 * unit, 32, 48, armW, 12, 4);
  const armX = (4 + armW / 2) * unit;

  const rightArmPivot = new THREE.Group();
  rightArmPivot.position.set(-armX, 23 * unit, 0);
  const rightArmMesh = new THREE.Mesh(armGeoR, baseMat);
  rightArmMesh.position.y = -5 * unit;
  rightArmMesh.castShadow = true;
  rightArmMesh.userData.agentId = id;
  rightArmPivot.add(rightArmMesh);

  const leftArmPivot = new THREE.Group();
  leftArmPivot.position.set(armX, 23 * unit, 0);
  const leftArmMesh = new THREE.Mesh(armGeoL, baseMat);
  leftArmMesh.position.y = -5 * unit;
  leftArmMesh.castShadow = true;
  leftArmMesh.userData.agentId = id;
  leftArmPivot.add(leftArmMesh);

  bodyGroup.add(rightArmPivot, leftArmPivot);

  // Head + Hat overlay (pivot at neck y = 24 * unit)
  const headGroup = new THREE.Group();
  headGroup.position.set(0, 24 * unit, 0);
  const headGeo = createMinecraftPartGeometry(8 * unit, 8 * unit, 8 * unit, 0, 0, 8, 8, 8);
  const headMesh = new THREE.Mesh(headGeo, baseMat);
  headMesh.position.y = 4 * unit;
  headMesh.castShadow = true;
  headMesh.userData.agentId = id;

  const hatGeo = createMinecraftPartGeometry(8.8 * unit, 8.8 * unit, 8.8 * unit, 32, 0, 8, 8, 8);
  const hatMesh = new THREE.Mesh(hatGeo, hatMat);
  hatMesh.position.y = 4 * unit;
  hatMesh.userData.agentId = id;

  headGroup.add(headMesh, hatMesh);
  bodyGroup.add(headGroup);

  // Selection ring under feet
  const ringGeo = new THREE.RingGeometry(0.42, 0.56, 20);
  const ringMat = new THREE.MeshBasicMaterial({
    color: accentHex,
    side: THREE.DoubleSide,
    transparent: true,
    opacity: 0.9,
  });
  const ringMesh = new THREE.Mesh(ringGeo, ringMat);
  ringMesh.rotation.x = -Math.PI / 2;
  ringMesh.position.y = 0.03;
  ringMesh.visible = false;
  root.add(ringMesh);

  // 3D Sprite Nameplate cleanly anchored above character's head
  const nameCanvas = document.createElement('canvas');
  nameCanvas.width = 256;
  nameCanvas.height = 64;
  const nameTex = new THREE.CanvasTexture(nameCanvas);
  nameTex.colorSpace = THREE.SRGBColorSpace;
  nameTex.minFilter = THREE.LinearFilter;
  const nameMat = new THREE.SpriteMaterial({ map: nameTex, transparent: true, depthTest: true, depthWrite: false });
  const nameSprite = new THREE.Sprite(nameMat);
  nameSprite.position.set(0, 2.28, 0);
  nameSprite.scale.set(1.85, 0.46, 1);
  nameSprite.renderOrder = 10;
  root.add(nameSprite);

  // 3D Sprite Speech Bubble directly above nameplate
  const speechCanvas = document.createElement('canvas');
  speechCanvas.width = 448;
  speechCanvas.height = 144;
  const speechTex = new THREE.CanvasTexture(speechCanvas);
  speechTex.colorSpace = THREE.SRGBColorSpace;
  speechTex.minFilter = THREE.LinearFilter;
  const speechMat = new THREE.SpriteMaterial({ map: speechTex, transparent: true, depthTest: false, depthWrite: false });
  const speechSprite = new THREE.Sprite(speechMat);
  speechSprite.position.set(0, 3.05, 0);
  speechSprite.scale.set(3.15, 1.0, 1);
  speechSprite.renderOrder = 20;
  speechSprite.visible = false;
  root.add(speechSprite);

  let lastBadgeKey = '';
  let lastSpeechKey = '';

  const updateNameplate = (name: string, dotColor: string, stateText: string, selected: boolean) => {
    const key = `${name}|${dotColor}|${stateText}|${selected}`;
    if (key === lastBadgeKey) return;
    lastBadgeKey = key;

    const ctx = nameCanvas.getContext('2d')!;
    ctx.clearRect(0, 0, nameCanvas.width, nameCanvas.height);

    ctx.fillStyle = selected ? '#2E2318' : 'rgba(20, 16, 13, 0.90)';
    ctx.fillRect(8, 8, 240, 48);
    ctx.strokeStyle = selected ? '#FACC15' : '#6B5441';
    ctx.lineWidth = selected ? 4 : 3;
    ctx.strokeRect(8, 8, 240, 48);

    // Status dot
    ctx.fillStyle = dotColor;
    ctx.fillRect(20, 25, 14, 14);

    // Name + micro state
    ctx.font = 'bold 21px "JetBrains Mono", monospace';
    ctx.fillStyle = '#F8FAFC';
    ctx.fillText(name.slice(0, 12), 42, 34);

    ctx.font = 'bold 12px "JetBrains Mono", monospace';
    ctx.fillStyle = dotColor;
    ctx.fillText(stateText.slice(0, 16).toUpperCase(), 42, 50);

    nameTex.needsUpdate = true;
  };

  const updateSpeechBubble = (text: string, borderHex: string) => {
    const clean = text.trim();
    const key = `${clean}|${borderHex}`;
    if (key === lastSpeechKey) return;
    lastSpeechKey = key;

    if (!clean) {
      speechSprite.visible = false;
      return;
    }

    const ctx = speechCanvas.getContext('2d')!;
    ctx.clearRect(0, 0, speechCanvas.width, speechCanvas.height);

    ctx.fillStyle = '#F7F1E3';
    ctx.fillRect(8, 8, 432, 108);
    ctx.strokeStyle = borderHex;
    ctx.lineWidth = 5;
    ctx.strokeRect(8, 8, 432, 108);

    // Tail triangle
    ctx.fillStyle = '#F7F1E3';
    ctx.beginPath();
    ctx.moveTo(212, 114);
    ctx.lineTo(236, 114);
    ctx.lineTo(224, 138);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = borderHex;
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(212, 116);
    ctx.lineTo(224, 138);
    ctx.lineTo(236, 116);
    ctx.stroke();

    // Text wrap (max 2 lines)
    ctx.font = 'bold 20px "JetBrains Mono", monospace';
    ctx.fillStyle = '#1C1612';
    const words = clean.split(/\s+/);
    const lines: string[] = [];
    let cur = '';
    for (const w of words) {
      const cand = cur ? `${cur} ${w}` : w;
      if (ctx.measureText(cand).width > 400 && cur) {
        lines.push(cur);
        cur = w;
        if (lines.length === 2) break;
      } else {
        cur = cand;
      }
    }
    if (cur && lines.length < 2) lines.push(cur);
    if (lines.length === 2 && words.length > 0 && clean.length > lines.join(' ').length + 4) {
      lines[1] = `${lines[1].slice(0, 26)}...`;
    }

    lines.forEach((ln, idx) => {
      ctx.fillText(ln, 24, 52 + idx * 34);
    });

    speechTex.needsUpdate = true;
    speechSprite.visible = true;
  };

  const dispose = () => {
    [legGeoR, legGeoL, torsoGeo, armGeoR, armGeoL, headGeo, hatGeo, ringGeo].forEach((g) => g.dispose());
    [baseMat, hatMat, ringMat, nameMat, speechMat].forEach((m) => m.dispose());
    nameTex.dispose();
    speechTex.dispose();
    if (!skinUrl) tex.dispose();
  };

  return {
    root,
    bodyGroup,
    headGroup,
    rightArmPivot,
    leftArmPivot,
    rightLegPivot,
    leftLegPivot,
    ringMesh,
    nameSprite,
    speechSprite,
    updateNameplate,
    updateSpeechBubble,
    dispose,
  };
}

/** Crisp 3D Wall Zone Banner plaque mounted strictly on indoor walls/dividers */
export function makeZoneSignSprite(title: string, accentHex: string): {
  sprite: THREE.Sprite;
  dispose: () => void;
} {
  const c = document.createElement('canvas');
  c.width = 320;
  c.height = 56;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = 'rgba(20, 16, 13, 0.90)';
  ctx.fillRect(4, 4, 312, 48);
  ctx.strokeStyle = accentHex;
  ctx.lineWidth = 4;
  ctx.strokeRect(4, 4, 312, 48);
  ctx.font = 'bold 21px "JetBrains Mono", monospace';
  ctx.fillStyle = '#F8FAFC';
  ctx.textAlign = 'center';
  ctx.fillText(title, 160, 35);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: true, depthWrite: false });
  const sprite = new THREE.Sprite(mat);
  sprite.scale.set(3.2, 0.56, 1);
  return {
    sprite,
    dispose: () => {
      mat.dispose();
      tex.dispose();
    },
  };
}
