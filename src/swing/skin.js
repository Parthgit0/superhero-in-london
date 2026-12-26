// The shape of the city from above: how high the solid things stand at every half metre. It is read back from the very shapes that are drawn, so a roof is where you see it.
import * as THREE from 'three';
const T = 128, N = 256, TOP = 420, key = (i, j) => i * 4096 + j;
const mat = () => new THREE.ShaderMaterial({ side: THREE.DoubleSide, fog: false, lights: false,
  vertexShader: `#include <common>
#include <batching_pars_vertex>
varying float vH; void main() { vec4 p = vec4(position, 1.);
#ifdef USE_BATCHING
p = getBatchingMatrix(getIndirectIndex(gl_DrawID)) * p;
#endif
#ifdef USE_INSTANCING
p = instanceMatrix * p;
#endif
p = modelMatrix * p; vH = p.y; gl_Position = projectionMatrix * viewMatrix * p; }`,
  fragmentShader: 'varying float vH; void main() { gl_FragColor = vec4(max(vH, 0.), 0., 0., 1.); }' });

export class Skin {
  constructor(renderer, scene, city, world) {
    Object.assign(this, { renderer, scene, city, world }); this.tiles = new Map(); this.mat = mat(); this.rt = new THREE.WebGLRenderTarget(N, N, { type: THREE.FloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    this.cam = new THREE.OrthographicCamera(-T / 2, T / 2, T / 2, -T / 2, .5, TOP + 20); this.cam.up.set(0, 0, -1); this.px = new Float32Array(N * N * 4); this.clear = new THREE.Color();
  }
  /** Which detailed landmarks reach into a square; some have no far version, so the square is read again when they arrive. */
  stamp(i, j) { let s = ''; for (const m of this.world.marks) if (m.near && Math.abs(m.cx - (i + .5) * T) < T / 2 + m.r && Math.abs(m.cz - (j + .5) * T) < T / 2 + m.r) s += m.id; return s; }
  /** One square a frame, nearest first. all: do not wait. */
  update(x, z, all) {
    const ci = Math.floor(x / T), cj = Math.floor(z / T); let best = null, bd = 1e9; for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) { const t = this.tiles.get(key(i, j)); if (t && t.stamp === this.stamp(i, j)) continue; const d = Math.hypot((i + .5) * T - x, (j + .5) * T - z) + (t ? 500 : 0); if (all) this.read(i, j); else if (d < bd) { bd = d; best = [i, j]; } }
    if (best && !this.busy) this.read(...best, true); if (this.tiles.size > 40) for (const [k, t] of this.tiles) if (Math.abs(t.i - ci) > 3 || Math.abs(t.j - cj) > 3) this.tiles.delete(k);
  }
  read(i, j, later) {
    const { renderer: R, scene: S, city, world, cam } = this, keep = [], hide = (o, v) => { if (o.visible !== v) { keep.push([o, o.visible]); o.visible = v; } }, marks = new Set(), ids = [];
    for (const m of world.marks) { const o = m.near || m.far; if (m.near) { marks.add(m.near); for (const [b, id] of m.ids) { ids.push([b, id, b.getVisibleAt(id)]); b.setVisibleAt(id, false); } } else { if (o) marks.add(o); for (const [b, id] of m.ids) { ids.push([b, id, b.getVisibleAt(id)]); b.setVisibleAt(id, true); } } }
    for (const o of S.children) hide(o, o === city.group || marks.has(o) || !!o.isBatchedMesh && /^far:/.test(o.name)); for (const o of city.group.children) hide(o, true);
    cam.position.set((i + .5) * T, TOP, (j + .5) * T); cam.lookAt(cam.position.x, 0, cam.position.z); cam.updateMatrixWorld();
    const rt = R.getRenderTarget(), bg = S.background, sh = R.shadowMap.autoUpdate, ca = R.getClearAlpha(); R.getClearColor(this.clear); S.background = null; S.overrideMaterial = this.mat; R.shadowMap.autoUpdate = false; R.setRenderTarget(this.rt); R.setClearColor(0, 0); R.clear();
    try { R.render(S, cam); if (!later) R.readRenderTargetPixels(this.rt, 0, 0, N, N, this.px); else { const stamp = this.stamp(i, j); this.busy = true; R.readRenderTargetPixelsAsync(this.rt, 0, 0, N, N, this.px).then(() => { this.keep(i, j, stamp); this.busy = false; }, () => { this.busy = false; }); } } finally { R.setRenderTarget(rt); R.setClearColor(this.clear, ca); S.background = bg; S.overrideMaterial = null; R.shadowMap.autoUpdate = sh; for (const [o, v] of keep) o.visible = v; for (const [b, id, v] of ids) b.setVisibleAt(id, v); }
    if (!later) this.keep(i, j, this.stamp(i, j));
  }
  keep(i, j, stamp) { const h = new Float32Array(N * N); for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) h[(N - 1 - r) * N + c] = this.px[(r * N + c) * 4]; this.tiles.set(key(i, j), { h, i, j, stamp }); this.last = null;
  }
  at(x, z) { const i = Math.floor(x / T), j = Math.floor(z / T), t = this.last?.i === i && this.last.j === j ? this.last : this.tiles.get(key(i, j)); if (!t) return 0; this.last = t; return t.h[Math.min(N - 1, (z / T - j) * N | 0) * N + Math.min(N - 1, (x / T - i) * N | 0)]; }
}
