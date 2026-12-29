#!/usr/bin/env python3
"""Kleine Weboberflaeche fuers Badge: Designs waehlen, bis zu 8 Slots belegen, uebertragen.

    .venv/bin/python ui.py      -> http://127.0.0.1:8040
"""
import io
import json
import subprocess
import sys
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from PIL import Image

from designs import ANIMS, CARDS, CATALOG
from make_gfx import W, H, big, image
from office import OFFICE
from extras import APPLE, PARTY
import editor

HERE = Path(__file__).parent
TOOL = HERE / "vendor" / "badge"
sys.path.insert(0, str(TOOL))
from lednamebadge import SimpleTextAndIcons  # noqa: E402

PORT = 8040
STEP = 48  # dieses Badge (CH583) liest Animationen in 48er Bildern
FPS = SimpleTextAndIcons.animation_fps[48]
MAX_COLS = (8192 - 64) // 11  # Speicher des Badges in 8-Pixel-Spalten
MODES = {0: "Laufschrift", 2: "von unten", 4: "steht", 6: "fallend", 7: "Vorhang", 8: "Laser"}


def clean_text(text):
    """Eigener Text: woertlich nehmen (Doppelpunkte escapen), nur darstellbare Zeichen."""
    text = "".join(c for c in str(text)[:60] if c in SimpleTextAndIcons.char_offsets).strip()
    return text, text.replace(":", "::")


def cost(slot):
    """Speicherbedarf eines Slots in Spalten."""
    if "text" in slot:
        return len(clean_text(slot["text"])[0])
    frames = CATALOG[slot["id"]][1]
    return len(frames) * STEP // 8 if slot["id"] in ANIMS else 6


def upload(slots, preview=False):
    """slots: [{id | text, speed, mode}] -> (ok, Meldung)"""
    if not 1 <= len(slots) <= 8:
        return False, "Bitte 1 bis 8 Slots belegen."
    used = sum(map(cost, slots))
    if used > MAX_COLS:
        return False, f"Zu gross fuer den Badge-Speicher: {used} von {MAX_COLS}. Nimm eine Animation raus."
    with tempfile.TemporaryDirectory() as tmp:
        messages, modes, speeds = [], [], []
        for n, slot in enumerate(slots):
            speed = min(8, max(1, int(slot.get("speed", 4))))
            mode = int(slot.get("mode", 4))
            mode = mode if mode in MODES else 4
            if "text" in slot:
                text, escaped = clean_text(slot["text"])
                if not text:
                    return False, f"Slot {n + 1}: Text ist leer."
                messages.append(escaped)
            else:
                frames = CATALOG[slot["id"]][1]
                path = Path(tmp) / f"slot{n}.png"
                if slot["id"] in ANIMS:
                    strip = Image.new("L", (STEP * len(frames), H), 0)
                    for i, f in enumerate(frames):
                        strip.paste(image(f), (STEP * i, 0))
                    mode = 5
                else:
                    strip = image(frames[0])
                strip.save(path)
                messages.append(str(path))
            modes.append(mode)
            speeds.append(speed)
        cmd = [sys.executable, str(TOOL / "led-badge-11x44.py"), "-w", "48",
               "-m", ",".join(map(str, modes)), "-s", ",".join(map(str, speeds))]
        cmd += (["--preview"] if preview else []) + ["--"] + messages
        try:
            run = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            return False, "Das Badge antwortet nicht. Kabel kurz ziehen und neu anstecken."
    if run.returncode:
        out = run.stdout + run.stderr
        if "Access denied" in out or "Errno 13" in out:
            return False, "Kein Zugriff aufs Badge. Linux: einmal ./install-udev.sh ausfuehren und neu anstecken."
        if "device is not available" in out:
            return False, "Badge nicht gefunden. Mit USB-Datenkabel anstecken."
        return False, out.strip()[-600:]
    return True, "Uebertragen! Kabel ziehen und die kleine Taste druecken, bis M1-8 erscheint."


def gif(frames, speed):
    pics = [big(image(f), "", 5).crop((0, 0, W * 5, H * 5)) for f in frames]
    buf = io.BytesIO()
    pics[0].save(buf, "GIF", save_all=len(pics) > 1, append_images=pics[1:], duration=int(1000 / FPS[speed - 1]), loop=0)
    return buf.getvalue()


def text_frames(text):
    """Laufschrift-Vorschau fuer eigenen Text."""
    buf, cols = SimpleTextAndIcons(48).bitmap_text(clean_text(text)[1] or " ")
    lit = [(c * 8 + b, r) for c in range(cols) for r in range(H) for b in range(8) if buf[c * H + r] >> (7 - b) & 1]
    return [{(x + W - shift, y) for x, y in lit if 0 <= x + W - shift < W} for shift in range(0, cols * 8 + W, 2)]


PAGE = """<!doctype html><meta charset=utf-8><title>40C3 Badge</title>
<style>
body{background:#111;color:#ddd;font:14px/1.4 ui-monospace,monospace;margin:0 16px 40px}
header{position:sticky;top:0;background:#111;padding:10px 0;border-bottom:1px solid #333;z-index:1}
h1,h2{font-size:16px;margin:8px 0}
.grid{display:flex;flex-wrap:wrap;gap:8px}
#slots{flex-wrap:nowrap;overflow-x:auto}#slots>div{flex:none}
button,select,input{font:inherit;background:#222;color:#ddd;border:1px solid #444;border-radius:4px;padding:4px 8px}
button:hover{border-color:#f43;cursor:pointer}
img{width:220px;height:55px;display:block;background:#000}
.card{text-align:left;padding:6px}
.slot{border:1px solid #444;border-radius:4px;padding:6px;width:232px;box-sizing:border-box}
.empty{color:#666;display:flex;align-items:center;justify-content:center;min-height:100px;border-style:dashed}
#send{background:#a21;border-color:#f43;font-weight:bold}
#msg{margin-left:8px}
</style>
<header><h1>40C3 Badge &mdash; 8 Slots</h1><div id=slots class=grid></div>
<p><button id=send>Aufs Badge &uuml;bertragen</button> <button id=clear>Alle leeren</button>
 Speicher: <meter id=mem min=0></meter> <span id=memtext></span><span id=msg></span></p></header>
<p><input id=text maxlength=60 size=40 placeholder="Eigener Text, z.B. dein Nickname"> <button id=addtext>Als Slot hinzuf&uuml;gen</button>
 <input id=filter placeholder="Designs filtern"></p>
<h2>Meine Designs <a href=/editor style="color:#f86">&#9998; Pixel-Editor</a></h2><div id=mine class=grid></div>
<h2>Geburtstag</h2><div id=party class=grid></div>
<h2>F&uuml;r Apple-Fans</h2><div id=apple class=grid></div>
<h2>B&uuml;ro</h2><div id=office class=grid></div>
<h2>Animationen</h2><div id=anims class=grid></div>
<h2>Text &amp; Symbole</h2><div id=cards class=grid></div>
<script>
const $=id=>document.getElementById(id);
let DATA, slots=JSON.parse(localStorage.slots||'[]');
const el=(tag,props,...kids)=>{const e=Object.assign(document.createElement(tag),props);e.append(...kids);return e};
const src=s=>'text' in s?`/textgif?speed=${s.speed}&text=${encodeURIComponent(s.text)}`:`/gif/${s.id}?speed=${s.speed}`;
const cost=s=>'text' in s?s.text.length:DATA.designs[s.id].cost;
function select(options,value,onchange){
  const e=el('select',{onchange:()=>onchange(+e.value)},...options.map(([v,t])=>el('option',{value:v,textContent:t})));
  e.value=value;return e}
function add(s){if(slots.length>=8){say('Alle 8 Slots sind belegt.');return}slots.push(s);draw()}
function say(t){$('msg').textContent=t}
function draw(){
  localStorage.slots=JSON.stringify(slots);
  $('slots').replaceChildren(...Array.from({length:8},(_,i)=>{
    const s=slots[i];
    if(!s)return el('div',{className:'slot empty'},`Slot ${i+1}`);
    const anim=!('text' in s)&&DATA.designs[s.id].anim;
    const move=d=>{const j=i+d;if(j<0||j>=slots.length)return;[slots[i],slots[j]]=[slots[j],slots[i]];draw()};
    return el('div',{className:'slot'},el('img',{src:src(s)}),
      el('div',{},`${i+1}. ${'text' in s?'"'+s.text+'"':DATA.designs[s.id].name}`),
      anim?'':select(Object.entries(DATA.modes),s.mode,v=>{s.mode=v;draw()}),
      select([1,2,3,4,5,6,7,8].map(n=>[n,'Tempo '+n]),s.speed,v=>{s.speed=v;draw()}),
      el('div',{},el('button',{textContent:'←',onclick:()=>move(-1)}),
        el('button',{textContent:'→',onclick:()=>move(1)}),
        el('button',{textContent:'✕',onclick:()=>{slots.splice(i,1);draw()}})))}));
  const used=slots.reduce((a,s)=>a+cost(s),0);
  $('mem').max=$('mem').high=DATA.max;$('mem').value=used;
  $('memtext').textContent=`${used}/${DATA.max}`+(used>DATA.max?' — ZU VOLL!':'');
  $('send').disabled=!slots.length||used>DATA.max;say('')}
fetch('/api/designs').then(r=>r.json()).then(d=>{
  DATA=d;slots=slots.filter(s=>'text' in s||d.designs[s.id]);
  for(const [id,x] of Object.entries(d.designs))
    $(x.group).append(el('button',{className:'card',onclick:()=>add({id,speed:x.speed,mode:4})},
      el('img',{src:`/gif/${id}?speed=${x.speed}`,loading:'lazy'}),x.name));
  draw()});
$('addtext').onclick=()=>{const t=$('text').value.trim();if(t){add({text:t,speed:6,mode:0});$('text').value=''}};
$('clear').onclick=()=>{slots=[];draw()};
$('filter').oninput=e=>{for(const c of document.querySelectorAll('.card'))
  c.style.display=c.textContent.toLowerCase().includes(e.target.value.toLowerCase())?'':'none'};
$('send').onclick=async()=>{say('Übertrage …');$('send').disabled=true;
  try{const r=await fetch('/upload',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(slots)});
    const x=await r.json();$('send').disabled=false;say(x.message)}
  catch(e){$('send').disabled=false;say('Server nicht erreichbar.')}};
</script>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, ctype="application/json", status=200):
        if not isinstance(body, bytes):
            body = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        """Nur echte lokale Aufrufe: fremde Webseiten sollen nichts aufs Badge schreiben."""
        ok = (f"127.0.0.1:{PORT}", f"localhost:{PORT}")
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in ok and (origin is None or urlparse(origin).netloc in ok)

    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        try:
            speed = min(8, max(1, int(q.get("speed", ["4"])[0])))
            if not self.local():
                self.reply({"message": "nur lokal"}, status=403)
            elif url.path == "/":
                self.reply(PAGE, "text/html; charset=utf-8")
            elif url.path == "/editor":
                self.reply(editor.PAGE.replace("__FPS__", json.dumps(FPS)), "text/html; charset=utf-8")
            elif url.path.startswith("/api/frames/") and url.path[12:] in CATALOG:
                self.reply(editor.rows(url.path[12:]))
            elif url.path == "/api/designs":
                self.reply({"max": MAX_COLS, "modes": MODES, "designs": {
                    k: {"name": name, "anim": k in ANIMS, "group": "mine" if k in editor.MINE else "party" if k in PARTY else "apple" if k in APPLE else "office" if k in OFFICE
                             else "anims" if k in ANIMS else "cards", "speed": sp, "cost": cost({"id": k})}
                    for k, (name, _, sp) in list(CATALOG.items())}})
            elif url.path.startswith("/gif/") and url.path[5:] in CATALOG:
                self.reply(gif(CATALOG[url.path[5:]][1], speed), "image/gif")
            elif url.path == "/textgif":
                self.reply(gif(text_frames(q.get("text", [""])[0]), speed), "image/gif")
            else:
                self.reply({"message": "nicht gefunden"}, status=404)
        except ValueError:
            self.reply({"message": "ungueltig"}, status=400)

    def do_POST(self):
        if (not self.local() or self.path not in ("/upload", "/api/save", "/api/delete")
                or self.headers.get("Content-Type") != "application/json"):
            return self.reply({"message": "nicht erlaubt"}, status=403)
        try:
            data = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 100000)))
            if self.path == "/upload":
                ok, message = upload(data)
                return self.reply({"ok": ok, "message": message})
            if self.path == "/api/save":
                return self.reply({"ok": True, "id": editor.save(data), "message": "Gespeichert."})
            editor.delete(data["id"])
            self.reply({"ok": True, "message": "Geloescht."})
        except (ValueError, KeyError, TypeError, AttributeError, OSError) as e:
            self.reply({"ok": False, "message": str(e)})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Badge-UI: http://127.0.0.1:{PORT}  (Ende mit Ctrl+C)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(f"http://127.0.0.1:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
