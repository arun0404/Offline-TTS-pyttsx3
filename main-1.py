import os
import datetime
import uvicorn
import pyttsx3

from fastapi import FastAPI, Body, Response
from fastapi.responses import HTMLResponse

app = FastAPI()

# ==========================================
# Output Folder
# ==========================================

SAVE_DIR = "generated_tts"
os.makedirs(SAVE_DIR, exist_ok=True)


# ==========================================
# TTS Engine
# ==========================================

def get_engine():
    engine = pyttsx3.init()
    return engine


# ==========================================
# Get Voice List
# ==========================================

def get_voice_list():
    engine = get_engine()
    voices = engine.getProperty("voices")
    voice_data = []

    for idx, voice in enumerate(voices):
        name = voice.name
        label = name
        flag = "🔊"
        gender = "Unknown"

        if "Ravi" in name:
            label = "Microsoft Ravi"
            flag = "🇮🇳"
            gender = "Male"
        elif "Heera" in name:
            label = "Microsoft Heera"
            flag = "🇮🇳"
            gender = "Female"
        elif "David" in name:
            label = "Microsoft David"
            flag = "🇺🇸"
            gender = "Male"
        elif "Hazel" in name:
            label = "Microsoft Hazel"
            flag = "🇬🇧"
            gender = "Female"
        elif "Zira" in name:
            label = "Microsoft Zira"
            flag = "🇺🇸"
            gender = "Female"

        voice_data.append({
            "index": idx,
            "name": label,
            "id": voice.id,
            "flag": flag,
            "gender": gender
        })

    return voice_data


VOICE_LIST = get_voice_list()


# ==========================================
# Home Page
# ==========================================

@app.get("/", response_class=HTMLResponse)
async def index():
    voice_cards = ""
    for v in VOICE_LIST:
        selected_class = "selected" if "Ravi" in v["name"] else ""
        gender_icon = "♂" if v["gender"] == "Male" else ("♀" if v["gender"] == "Female" else "◆")
        gender_class = "male" if v["gender"] == "Male" else "female"
        voice_cards += f'''
        <div class="voice-card {selected_class}" data-index="{v["index"]}" onclick="selectVoice(this)">
            <span class="voice-flag">{v["flag"]}</span>
            <span class="voice-name">{v["name"]}</span>
            <span class="voice-gender {gender_class}">{gender_icon}</span>
        </div>
        '''

    html = HTML_CODE.replace("{{VOICE_CARDS}}", voice_cards)
    return html


# ==========================================
# Generate Preview
# ==========================================

@app.get("/generate")
async def generate(
    text: str,
    voice_index: int = 0,
    speed: int = 50,
    volume: int = 100
):
    temp_file = "preview_temp.wav"
    engine = get_engine()
    voices = engine.getProperty("voices")
    selected_idx = voice_index if voice_index < len(voices) else 0

    engine.setProperty("voice", voices[selected_idx].id)
    rate = 80 + int(speed * 2)
    engine.setProperty("rate", rate)
    engine.setProperty("volume", volume / 100)
    engine.save_to_file(text, temp_file)
    engine.runAndWait()

    with open(temp_file, "rb") as f:
        audio_data = f.read()

    return Response(content=audio_data, media_type="audio/wav")


# ==========================================
# Save Audio
# ==========================================

@app.post("/save_to_folder")
async def save_to_folder(data: dict = Body(...)):
    text = data.get("text", "")
    v_idx = data.get("voice_index", 0)
    speed = data.get("speed", 50)
    volume = data.get("volume", 100)

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"audio_{ts}.wav"
    filepath = os.path.join(SAVE_DIR, filename)

    engine = get_engine()
    voices = engine.getProperty("voices")
    selected_idx = v_idx if v_idx < len(voices) else 0

    engine.setProperty("voice", voices[selected_idx].id)
    rate = 80 + int(speed * 2)
    engine.setProperty("rate", rate)
    engine.setProperty("volume", volume / 100)
    engine.save_to_file(text, filepath)
    engine.runAndWait()

    return {"status": "success", "file": filename, "path": filepath}


# ==========================================
# HTML UI
# ==========================================

HTML_CODE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>VoiceCraft — Offline TTS</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg: #0d0f14;
  --surface: #161a23;
  --surface2: #1e2330;
  --border: rgba(255,255,255,0.07);
  --accent: #6c63ff;
  --accent2: #ff6584;
  --accent3: #43e97b;
  --text: #e8eaf0;
  --muted: #6b7280;
  --radius: 14px;
}

body {
  font-family: 'DM Sans', sans-serif;
  background: var(--bg);
  color: var(--text);
  min-height: 100vh;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 40px 20px 60px;
  background-image:
    radial-gradient(ellipse at 20% 10%, rgba(108,99,255,0.12) 0%, transparent 50%),
    radial-gradient(ellipse at 80% 80%, rgba(255,101,132,0.08) 0%, transparent 50%);
}

.shell {
  width: 100%;
  max-width: 680px;
}

/* Header */
.header {
  text-align: center;
  margin-bottom: 36px;
  animation: fadeDown 0.6s ease both;
}

.logo-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 100px;
  padding: 6px 16px 6px 10px;
  font-size: 12px;
  font-weight: 500;
  color: var(--muted);
  margin-bottom: 20px;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.logo-dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  background: var(--accent3);
  box-shadow: 0 0 8px var(--accent3);
  animation: pulse 2s infinite;
}

h1 {
  font-family: 'Syne', sans-serif;
  font-size: clamp(2rem, 5vw, 2.8rem);
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.1;
  background: linear-gradient(135deg, #fff 0%, rgba(255,255,255,0.6) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.subtitle {
  color: var(--muted);
  font-size: 15px;
  margin-top: 8px;
  font-weight: 300;
}

/* Card */
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 24px;
  padding: 32px;
  animation: fadeUp 0.6s ease 0.1s both;
}

/* Section labels */
.section-label {
  font-family: 'Syne', sans-serif;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-label::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--border);
}

/* Voice selector */
.voice-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 8px;
  margin-bottom: 28px;
}

.voice-card {
  display: flex;
  align-items: center;
  gap: 10px;
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 11px 14px;
  cursor: pointer;
  transition: all 0.18s ease;
  user-select: none;
}

.voice-card:hover {
  border-color: rgba(108,99,255,0.4);
  background: rgba(108,99,255,0.08);
  transform: translateY(-1px);
}

.voice-card.selected {
  border-color: var(--accent);
  background: rgba(108,99,255,0.15);
  box-shadow: 0 0 0 1px var(--accent) inset, 0 4px 20px rgba(108,99,255,0.2);
}

.voice-flag { font-size: 18px; line-height: 1; }

.voice-name {
  font-size: 13px;
  font-weight: 500;
  flex: 1;
  line-height: 1.3;
}

.voice-gender {
  font-size: 13px;
  font-weight: 700;
  width: 20px;
  height: 20px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.voice-gender.male { background: rgba(67,233,123,0.15); color: var(--accent3); }
.voice-gender.female { background: rgba(255,101,132,0.15); color: var(--accent2); }

/* Textarea */
.text-wrap {
  position: relative;
  margin-bottom: 28px;
}

textarea {
  width: 100%;
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  color: var(--text);
  font-family: 'DM Sans', sans-serif;
  font-size: 15px;
  font-weight: 300;
  line-height: 1.7;
  padding: 16px 18px 44px;
  resize: none;
  height: 150px;
  outline: none;
  transition: border-color 0.2s;
}

textarea:focus { border-color: rgba(108,99,255,0.5); }
textarea::placeholder { color: var(--muted); }

.char-count {
  position: absolute;
  bottom: 14px;
  right: 16px;
  font-size: 11px;
  color: var(--muted);
  pointer-events: none;
}

.char-count.warn { color: var(--accent2); }

/* Sliders */
.controls-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 28px;
}

@media (max-width: 500px) {
  .controls-grid { grid-template-columns: 1fr; }
}

.control-box {
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 18px;
}

.control-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.control-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--muted);
  display: flex;
  align-items: center;
  gap: 6px;
}

.control-value {
  font-family: 'Syne', sans-serif;
  font-size: 15px;
  font-weight: 700;
  color: var(--text);
  min-width: 32px;
  text-align: right;
}

input[type=range] {
  -webkit-appearance: none;
  width: 100%;
  height: 4px;
  border-radius: 2px;
  background: var(--border);
  outline: none;
  cursor: pointer;
}

input[type=range]::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 16px; height: 16px;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 0 3px rgba(108,99,255,0.25);
  transition: box-shadow 0.15s;
}

input[type=range]::-webkit-slider-thumb:hover {
  box-shadow: 0 0 0 5px rgba(108,99,255,0.35);
}

/* Buttons */
.btn-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 24px;
}

@media (max-width: 500px) {
  .btn-row { grid-template-columns: 1fr; }
}

button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  padding: 14px 20px;
  border: none;
  border-radius: var(--radius);
  font-family: 'Syne', sans-serif;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  letter-spacing: 0.02em;
  transition: all 0.18s ease;
  position: relative;
  overflow: hidden;
}

button::after {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(255,255,255,0);
  transition: background 0.15s;
}

button:hover::after { background: rgba(255,255,255,0.06); }
button:active { transform: scale(0.97); }

.btn-preview {
  background: linear-gradient(135deg, #6c63ff, #8b84ff);
  color: white;
  box-shadow: 0 4px 20px rgba(108,99,255,0.35);
}

.btn-save {
  background: var(--surface2);
  color: var(--text);
  border: 1px solid var(--border);
}

.btn-save:hover { border-color: rgba(67,233,123,0.4); }

.btn-icon { font-size: 16px; }

/* Audio player */
.player-wrap {
  display: none;
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 14px 18px;
  margin-bottom: 20px;
  animation: fadeUp 0.3s ease both;
}

.player-wrap.visible { display: block; }

.player-label {
  font-size: 11px;
  color: var(--muted);
  margin-bottom: 10px;
  font-weight: 500;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

audio {
  width: 100%;
  height: 36px;
  accent-color: var(--accent);
}

/* Toast */
.toast {
  position: fixed;
  bottom: 30px;
  left: 50%;
  transform: translateX(-50%) translateY(80px);
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 100px;
  padding: 12px 22px;
  font-size: 14px;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.4);
  transition: transform 0.4s cubic-bezier(0.34,1.56,0.64,1);
  z-index: 999;
  white-space: nowrap;
}

.toast.show { transform: translateX(-50%) translateY(0); }
.toast-icon { font-size: 16px; }
.toast.success { border-color: rgba(67,233,123,0.35); }
.toast.error { border-color: rgba(255,101,132,0.35); }

/* Loading spinner */
.spin {
  display: inline-block;
  width: 16px; height: 16px;
  border: 2px solid rgba(255,255,255,0.25);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
  flex-shrink: 0;
}

/* Animations */
@keyframes fadeDown {
  from { opacity: 0; transform: translateY(-20px); }
  to   { opacity: 1; transform: translateY(0); }
}

@keyframes fadeUp {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

</style>
</head>
<body>

<div class="shell">

  <div class="header">
    <div class="logo-pill">
      <span class="logo-dot"></span>
      Offline · No internet required
    </div>
    <h1>VoiceCraft</h1>
    <p class="subtitle">Offline Indian Text-to-Speech Engine</p>
  </div>

  <div class="card">

    <!-- Voice Selection -->
    <div class="section-label">Voice</div>
    <div class="voice-grid" id="voiceGrid">
      {{VOICE_CARDS}}
    </div>

    <!-- Text Input -->
    <div class="section-label">Text</div>
    <div class="text-wrap">
      <textarea
        id="textIn"
        placeholder="Type or paste the text you want to convert to speech…"
        oninput="updateCharCount()"
        maxlength="2000"
      >Hello. This is an offline Indian English text-to-speech system.</textarea>
      <span class="char-count" id="charCount">64 / 2000</span>
    </div>

    <!-- Controls -->
    <div class="section-label">Controls</div>
    <div class="controls-grid">

      <div class="control-box">
        <div class="control-header">
          <span class="control-title">⚡ Speed</span>
          <span class="control-value" id="speedVal">50</span>
        </div>
        <input type="range" id="speed" min="0" max="100" value="50"
          oninput="speedVal.innerText = this.value; updateTrack(this)">
      </div>

      <div class="control-box">
        <div class="control-header">
          <span class="control-title">🔊 Volume</span>
          <span class="control-value" id="volVal">100</span>
        </div>
        <input type="range" id="volume" min="0" max="100" value="100"
          oninput="volVal.innerText = this.value; updateTrack(this)">
      </div>

    </div>

    <!-- Buttons -->
    <div class="btn-row">
      <button class="btn-preview" id="previewBtn" onclick="playAudio()">
        <span class="btn-icon">▶</span> Generate Preview
      </button>
      <button class="btn-save" id="saveBtn" onclick="saveToFile()">
        <span class="btn-icon">↓</span> Save Audio
      </button>
    </div>

    <!-- Audio Player -->
    <div class="player-wrap" id="playerWrap">
      <div class="player-label">Preview</div>
      <audio id="player" controls></audio>
    </div>

  </div>

</div>

<!-- Toast -->
<div class="toast" id="toast">
  <span class="toast-icon" id="toastIcon"></span>
  <span id="toastMsg"></span>
</div>

<script>

let selectedVoiceIndex = (() => {
  const selected = document.querySelector('.voice-card.selected');
  return selected ? parseInt(selected.dataset.index) : 0;
})();

function selectVoice(el) {
  document.querySelectorAll('.voice-card').forEach(c => c.classList.remove('selected'));
  el.classList.add('selected');
  selectedVoiceIndex = parseInt(el.dataset.index);
}

function updateCharCount() {
  const t = document.getElementById('textIn');
  const c = document.getElementById('charCount');
  const len = t.value.length;
  c.textContent = `${len} / 2000`;
  c.classList.toggle('warn', len > 1800);
}

function updateTrack(el) {
  const pct = (el.value - el.min) / (el.max - el.min) * 100;
  el.style.background = `linear-gradient(to right, #6c63ff ${pct}%, rgba(255,255,255,0.07) ${pct}%)`;
}

// Init tracks
document.querySelectorAll('input[type=range]').forEach(updateTrack);

function showToast(msg, type = 'success', icon = '✓') {
  const t = document.getElementById('toast');
  const m = document.getElementById('toastMsg');
  const i = document.getElementById('toastIcon');
  m.textContent = msg;
  i.textContent = icon;
  t.className = `toast ${type} show`;
  setTimeout(() => t.classList.remove('show'), 3200);
}

async function playAudio() {
  const text = document.getElementById('textIn').value.trim();
  if (!text) { showToast('Please enter some text first.', 'error', '✕'); return; }

  const btn = document.getElementById('previewBtn');
  btn.innerHTML = '<span class="spin"></span> Generating…';
  btn.disabled = true;

  const speed = document.getElementById('speed').value;
  const volume = document.getElementById('volume').value;
  const player = document.getElementById('player');
  const wrap = document.getElementById('playerWrap');

  const url = `/generate?text=${encodeURIComponent(text)}&voice_index=${selectedVoiceIndex}&speed=${speed}&volume=${volume}&t=${Date.now()}`;

  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error('Generation failed');
    const blob = await res.blob();
    player.src = URL.createObjectURL(blob);
    wrap.classList.add('visible');
    player.play();
    showToast('Preview ready!', 'success', '🔊');
  } catch(e) {
    showToast('Failed to generate audio.', 'error', '✕');
  } finally {
    btn.innerHTML = '<span class="btn-icon">▶</span> Generate Preview';
    btn.disabled = false;
  }
}

async function saveToFile() {
  const text = document.getElementById('textIn').value.trim();
  if (!text) { showToast('Please enter some text first.', 'error', '✕'); return; }

  const btn = document.getElementById('saveBtn');
  btn.innerHTML = '<span class="spin"></span> Saving…';
  btn.disabled = true;

  const speed = parseInt(document.getElementById('speed').value);
  const volume = parseInt(document.getElementById('volume').value);

  try {
    const res = await fetch('/save_to_folder', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text, voice_index: selectedVoiceIndex,
        speed, volume
      })
    });
    const data = await res.json();
    if (data.status === 'success') {
      showToast(`Saved: ${data.file}`, 'success', '💾');
    } else {
      throw new Error('Save failed');
    }
  } catch(e) {
    showToast('Failed to save audio.', 'error', '✕');
  } finally {
    btn.innerHTML = '<span class="btn-icon">↓</span> Save Audio';
    btn.disabled = false;
  }
}

updateCharCount();

</script>
</body>
</html>"""


# ==========================================
# Run Server
# ==========================================

if __name__ == "__main__":
    print("Server running at: http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
