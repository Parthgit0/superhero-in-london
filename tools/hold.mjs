// Phones get this page first: the city needs a lot of memory, so the game is best on a computer. It runs before anything heavy is fetched.
// The second button (or ?ride in the address) loads the game on the phone anyway.
const CSS = `.hold { position: fixed; inset: 0; overflow: auto; display: flex; flex-direction: column; background: #10302c; pointer-events: auto; -webkit-text-size-adjust: 100% }
.hold > img { width: 100%; flex: 1 1 40%; min-height: 160px; object-fit: cover; object-position: 36% 50%; display: block }
.hold > div { flex: none; box-sizing: border-box; padding: 26px 24px calc(24px + env(safe-area-inset-bottom)); display: flex; flex-direction: column; align-items: flex-start }
.hold h1 { font: 700 34px/1 'Archivo Narrow', 'Arial Narrow', sans-serif; margin: 0; color: #ffb347; text-transform: uppercase }
.hold h2 { font-size: 22px; line-height: 1.25; font-weight: 700; margin: 20px 0 0 } .hold p { margin: 6px 0 0; font-size: 17px; line-height: 1.4 }
.hold button { font: 600 17px/1 Cabin, sans-serif; width: 100%; min-height: 52px; margin: 20px 0 0; border: 0; border-radius: 26px; background: var(--paper); color: #101010 } .hold button:active { background: #fff } .hold button.try { background: none; color: #fff; border: 2px solid #fff8; margin-top: 12px }
.hold output { font-size: 17px; font-weight: 600; margin-top: 12px; word-break: break-all; -webkit-user-select: text; user-select: text } .hold output:empty { display: none }
@media (orientation: landscape) { .hold { flex-direction: row } .hold > img { width: auto; height: 100%; min-height: 0; flex: 1 1 45% ; min-width: 0 } .hold > div { flex: 1 1 55%; min-height: 100%; height: max-content; justify-content: center; padding: 16px calc(24px + env(safe-area-inset-right)) 16px 24px } .hold h1 { font-size: 26px } .hold h2 { font-size: 19px; margin-top: 12px } .hold p { font-size: 15px } .hold button { min-height: 46px; margin-top: 12px } }`;
const HTML = `<img src="./share.jpg" alt="A masked hero swings on a rope above a London street"><div><h1>Superhero in London</h1><h2>Best on a computer</h2><p>This London is big, and some phones run out of memory. Copy the link for later, or try it here.</p><button type="button">Copy the link</button><output></output><button type="button" class="try">Try it on this phone</button></div>`;
/** Shows the page on a phone (a touch screen with a short side under 600 px), then stops the start-up it sits in. */
export const HOLD = `if (matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 600 && !/[?&]ride\\b/.test(location.search)) {
    document.head.append(Object.assign(document.createElement('style'), { textContent: ${JSON.stringify(CSS)} }));
    const m = Object.assign(document.createElement('main'), { className: 'hold', innerHTML: ${JSON.stringify(HTML)} }), b = m.querySelector('button'), link = location.origin + location.pathname;
    m.querySelector('.try').onclick = () => { location.search = '?ride'; };
    b.onclick = async () => { let ok = true; try { await navigator.clipboard.writeText(link); } catch { const t = Object.assign(document.createElement('textarea'), { value: link, readOnly: true }); m.append(t); t.select(); try { ok = document.execCommand('copy'); } catch { ok = false; } t.remove(); }
      b.textContent = ok ? 'Copied' : 'Copy the link'; m.querySelector('output').textContent = ok ? '' : link; if (ok) setTimeout(() => { b.textContent = 'Copy the link'; }, 2500); };
    document.querySelector('#ui').replaceChildren(m); return; }`;
