// Playing with two thumbs: the left one moves the hero, the right one looks round, and Swing is a button that can be held and dragged, so that one thumb swings and steers.
const el = (t, c, h, p) => { const e = document.createElement(t); if (c) e.className = c; if (h) e.innerHTML = h; p?.append(e); return e; }, REACH = 52, DEAD = .24, LOOK = 2.1;
export class Thumbs {
  constructor({ root, I, act, menu, wake }) {
    Object.assign(this, { root, I, act }); this.x = this.y = 0; this.run = this.hold = false; this.live = new Map();
    const r = this.el = el('div', 'thumbs off', '<div class="move"></div><div class="look"></div><div class="stick"><i></i></div><button class="swing" type="button">Swing</button><button class="pull" type="button">Pull</button><button class="menu" type="button">Menu</button>', root), q = s => r.querySelector(s); this.stick = q('.stick'); this.knob = q('.stick i'); this.big = q('.swing');
    const on = (e, down, move, up) => { e.addEventListener('pointerdown', v => { v.preventDefault(); wake(); try { e.setPointerCapture(v.pointerId); } catch {} const o = { x: v.clientX, y: v.clientY, up }; this.live.set(v.pointerId, o); down?.(o, v); }); e.addEventListener('pointermove', v => { const o = this.live.get(v.pointerId); if (o) move?.(o, v); }); for (const k of ['pointerup', 'pointercancel', 'lostpointercapture']) e.addEventListener(k, v => { const o = this.live.get(v.pointerId); if (!o) return; this.live.delete(v.pointerId); wake(); up?.(o); }); };
    on(q('.move'), (o, v) => { this.stick.style.left = v.clientX + 'px'; this.stick.style.top = v.clientY + 'px'; this.stick.classList.add('on'); this.thumb = o; }, (o, v) => { if (o === this.thumb) this.push(v.clientX - o.x, v.clientY - o.y); }, o => { if (o === this.thumb) this.rest(); });
    const look = (o, v) => this.look(o, v); on(q('.look'), null, look); on(this.big, () => { this.hold = true; this.big.classList.add('on'); act('hop'); }, look, () => { this.hold = false; this.big.classList.remove('on'); }); on(q('.pull'), () => act('zip'), look);
    q('.menu').onclick = menu; addEventListener('blur', () => this.free()); this.rest();
  }
  show(on) { if (on === this.on) return; this.on = on; this.el.classList.toggle('off', !on); if (!on) this.free(); }
  /** Everything let go. */
  free() { const L = [...this.live.values()]; this.live.clear(); for (const o of L) o.up?.(o); this.rest(); }
  rest() { this.x = this.y = 0; this.run = false; this.thumb = null; const s = this.stick; s.classList.remove('on', 'run'); s.style.left = s.style.top = ''; this.knob.style.transform = ''; }
  push(dx, dy) {
    const d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / REACH), a = dx / d * k, b = -dy / d * k, soft = v => Math.abs(v) < DEAD ? 0 : Math.sign(v) * (Math.abs(v) - DEAD) / (1 - DEAD); /* a thumb is never quite straight */ this.x = soft(a); this.y = soft(b); this.run = d > REACH * 1.25; this.stick.classList.toggle('run', this.run); this.knob.style.transform = `translate(${(dx / d * k * REACH).toFixed(1)}px,${(dy / d * k * REACH).toFixed(1)}px)`;
  }
  /** A resting thumb trembles: that must not count as looking, or the view would never follow the way by itself. */
  look(o, v) { const t = performance.now(); if (o.on && t - o.t > 160) { o.on = false; o.x = o.lx; o.y = o.ly; } const dx = v.clientX - (o.on ? o.lx : o.x), dy = v.clientY - (o.on ? o.ly : o.y); if (!o.on && Math.hypot(dx, dy) < 9) { o.lx = v.clientX; o.ly = v.clientY; return; } if (o.on) { this.I.mx += dx * LOOK; this.I.my += dy * LOOK; } o.on = true; o.t = t; o.lx = v.clientX; o.ly = v.clientY; }
}
