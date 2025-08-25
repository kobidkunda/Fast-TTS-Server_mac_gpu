# fast_tts_api.py — Enhanced macOS Voices Version
# ─────────────────────────────────────────────────────────────────────
#  XTTS-v2  |  Indic Parler-TTS  |  macOS Enhanced TTS
#  All macOS voices are Enhanced versions for natural speech
# --------------------------------------------------------------------

import os, platform, subprocess, tempfile
from typing import Optional

import numpy as np
import soundfile as sf
import torch, uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
from TTS.api import TTS
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

# ── PyTorch 2.6+ safe globals ──────────────────────────────────────────
import torch.serialization
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.config.shared_configs import BaseDatasetConfig
from TTS.tts.models.xtts import XttsAudioConfig, XttsArgs

torch.serialization.add_safe_globals(
    [XttsConfig, BaseDatasetConfig, XttsAudioConfig, XttsArgs]
)

# ───────────────────────── Device ────────────────────────────────────
DEVICE = (
    "mps" if torch.backends.mps.is_available()
    else "cuda" if torch.cuda.is_available()
    else "cpu"
)

# ───────────────────────── Models ───────────────────────────────────
XTTS = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(DEVICE)
XTTS_SPK = list(XTTS.synthesizer.tts_model.speaker_manager.name_to_id)
XTTS_DEF = XTTS_SPK[0] if XTTS_SPK else None

PARLER_ID = "ai4bharat/indic-parler-tts"
PARLER = ParlerTTSForConditionalGeneration.from_pretrained(PARLER_ID).to(DEVICE)
P_PROMPT = AutoTokenizer.from_pretrained(PARLER_ID)
P_DESC   = AutoTokenizer.from_pretrained(PARLER.config.text_encoder._name_or_path)

# ───────────────────────── macOS Enhanced Voices ────────────────────
MAC = platform.system() == "Darwin"

# All Enhanced voices for natural speech
VOICE_MAP = {
    "en": {
        "neutral": "Samantha (Enhanced)",
        "happy":   "Sandy (Enhanced)", 
        "sad":     "Moira (Enhanced)",
        "angry":   "Aaron (Enhanced)",
    },
    "hi": {
        "neutral": "Lekha (Enhanced)",
        "happy":   "Lekha (Enhanced)",
        "sad":     "Lekha (Enhanced)", 
        "angry":   "Lekha (Enhanced)",
    },
    "bn": {
        "neutral": "Piya (Enhanced)",
        "happy":   "Piya (Enhanced)",
        "sad":     "Piya (Enhanced)",
        "angry":   "Piya (Enhanced)",
    },
}

def _get_voices():
    if not MAC: return {}
    try:
        out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
        voices = {}
        for line in out.splitlines():
            if line.strip() and "(Enhanced)" in line:
                # Parse "Samantha (Enhanced)    en_US    # A refined voice"
                parts = line.strip().split()
                # Extract voice name with (Enhanced)
                name_end = line.find(')')
                if name_end > 0:
                    voice_name = line[:name_end+1].strip()
                    voices[voice_name] = "enhanced"
        print(f"Found {len(voices)} Enhanced voices: {list(voices.keys())}")
        return voices
    except Exception as e:
        print(f"Voice detection error: {e}")
        return {}

AVAILABLE = _get_voices()

def _mac_tts(text: str, lang: str, emo: str):
    if not MAC:
        raise RuntimeError("macOS required")
    
    voice = VOICE_MAP[lang][emo]
    print(f"🎵 macOS Enhanced TTS: '{text[:50]}...' using {voice}")
    
    with tempfile.NamedTemporaryFile(suffix=".aiff", delete=False) as tmp:
        tmp_path = tmp.name
    
    # High-quality Enhanced voice synthesis
    commands = [
        # Maximum quality with Enhanced voice
        ["say", text, "-v", voice, "-o", tmp_path, 
         "--data-format=LEF32@44100", "--quality=127"],
        # Standard quality fallback
        ["say", text, "-v", voice, "-o", tmp_path, 
         "--data-format=LEF32@44100"],
        # Final fallback
        ["say", text, "-v", voice, "-o", tmp_path]
    ]
    
    success = False
    for i, cmd in enumerate(commands):
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            success = True
            print(f"✅ Enhanced synthesis successful (method {i+1})")
            break
        except subprocess.CalledProcessError:
            continue
    
    if not success:
        os.unlink(tmp_path)
        raise RuntimeError(f"Enhanced voice synthesis failed: {voice}")
    
    # Read high-quality audio
    data, sr = sf.read(tmp_path, dtype='float32')
    os.unlink(tmp_path)
    
    print(f"Enhanced audio: {len(data)/sr:.1f}s @ {sr}Hz, range=[{data.min():.3f}, {data.max():.3f}]")
    return data, sr

# ───────────────────────── Audio Save ───────────────────────────────
LAST = "last.wav"

def _save_audio(audio_data, sample_rate: int):
    if torch.is_tensor(audio_data):
        audio_np = audio_data.detach().cpu().numpy()
    else:
        audio_np = np.array(audio_data)
    
    if audio_np.ndim > 1:
        audio_np = audio_np.squeeze()
    
    if audio_np.dtype not in [np.float32, np.float64]:
        audio_np = audio_np.astype(np.float32)
    
    print(f"Audio: {len(audio_np)/sample_rate:.1f}s, range=[{audio_np.min():.4f}, {audio_np.max():.4f}]")
    
    if np.abs(audio_np).max() < 1e-8:
        print("⚠️  Silent audio detected!")
        return False
    
    sf.write(LAST, audio_np, sample_rate, subtype='PCM_16')
    print(f"✅ Saved to {LAST}")
    return True

# ───────────────────────── Synthesis ────────────────────────────────
def _xtts(text: str, lang: str, speaker: Optional[str]):
    print(f"🎵 XTTS: '{text[:50]}...'")
    wav = XTTS.tts(text=text, language=lang, speaker=speaker or XTTS_DEF)
    if isinstance(wav, list):
        wav = np.array(wav, dtype=np.float32)
    elif torch.is_tensor(wav):
        wav = wav.detach().cpu().numpy().astype(np.float32)
    else:
        wav = np.array(wav, dtype=np.float32)
    return wav, XTTS.synthesizer.output_sample_rate

def _parler(text: str, desc: str):
    print(f"🎵 Parler: '{text[:50]}...'")
    desc_ids = P_DESC(desc or "", return_tensors="pt").input_ids.to(DEVICE)
    prompt_ids = P_PROMPT(text, return_tensors="pt").input_ids.to(DEVICE)
    wav = PARLER.generate(
        input_ids=desc_ids,
        prompt_input_ids=prompt_ids
    ).cpu().numpy().squeeze()
    return wav.astype(np.float32), PARLER.config.sampling_rate

# ───────────────────────── FastAPI ───────────────────────────────────
app = FastAPI(title="TTS with Enhanced macOS Voices")

class Req(BaseModel):
    text: str
    model: str = "xtts"
    language: str = "en"
    speaker: Optional[str] = None
    desc: Optional[str] = ""
    emotion: str = "neutral"

@app.post("/tts")
async def tts(req: Req):
    try:
        print(f"\n{'='*60}")
        
        if req.model.lower() == "xtts":
            wav, sr = _xtts(req.text, req.language.lower(), req.speaker)
        elif req.model.lower() == "parler":
            wav, sr = _parler(req.text, req.desc)
        elif req.model.lower() == "mac":
            wav, sr = _mac_tts(req.text, req.language.lower(), req.emotion.lower())
        else:
            return {"error": f"unknown model: {req.model}"}
        
        if _save_audio(wav, sr):
            return FileResponse(LAST, media_type="audio/wav")
        else:
            return {"error": "Silent audio generated"}
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return {"error": str(e)}

@app.get("/tts")
async def latest():
    return FileResponse(LAST, media_type="audio/wav") if os.path.exists(LAST) \
        else {"detail": "No audio"}

@app.get("/test", response_class=HTMLResponse)
async def test_page():
    return """
    <!DOCTYPE html>
    <html>
    <head><title>Enhanced TTS Test</title></head>
    <body style="font-family: Arial; padding: 20px;">
        <h1>🎵 Enhanced TTS Test Interface</h1>
        
        <div style="margin: 20px 0;">
            <button onclick="testEnglishHappy()">English Happy (Enhanced)</button>
            <button onclick="testHindi()">Hindi Natural (Enhanced)</button>
            <button onclick="testBengali()">Bengali Natural (Enhanced)</button>
            <button onclick="testXTTS()">XTTS English</button>
            <button onclick="testParler()">Parler Bengali</button>
        </div>

        <audio id="player" controls style="width: 100%; margin: 10px 0;"></audio>
        <div id="status">Ready for Enhanced voice testing...</div>

        <script>
            const player = document.getElementById('player');
            const status = document.getElementById('status');
            
            async function synthesize(data) {
                status.textContent = 'Synthesizing with Enhanced voices...';
                try {
                    const response = await fetch('/tts', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify(data)
                    });
                    
                    if (!response.ok) {
                        const error = await response.json();
                        status.textContent = `Error: ${error.error}`;
                        return;
                    }
                    
                    const audioBlob = await response.blob();
                    const audioUrl = URL.createObjectURL(audioBlob);
                    player.src = audioUrl;
                    player.play();
                    status.textContent = 'Playing Enhanced quality audio...';
                    
                } catch (e) {
                    status.textContent = `Failed: ${e.message}`;
                }
            }
            
            function testEnglishHappy() {
                synthesize({
                    text: "Welcome! This is Sandy Enhanced voice speaking with natural human-like quality and emotion.",
                    model: "mac",
                    language: "en",
                    emotion: "happy"
                });
            }
            
            function testHindi() {
                synthesize({
                    text: "नमस्कार! यह लेखा एन्हांस्ड वॉयस है जो बहुत प्राकृतिक लगती है।",
                    model: "mac",
                    language: "hi",
                    emotion: "neutral"
                });
            }
            
            function testBengali() {
                synthesize({
                    text: "নমস্কার! এই পিয়া এনহান্সড ভয়েস খুবই প্রাকৃতিক শোনায়।",
                    model: "mac",
                    language: "bn", 
                    emotion: "neutral"
                });
            }
            
            function testXTTS() {
                synthesize({
                    text: "This is XTTS technology for comparison with the Enhanced macOS voices.",
                    model: "xtts",
                    language: "en"
                });
            }
            
            function testParler() {
                synthesize({
                    text: "আপনি কেমন আছেন? পার্লার টিটিএস দিয়ে বাংলা কথা বলছি।",
                    model: "parler",
                    desc: "Warm, friendly voice."
                });
            }
        </script>
    </body>
    </html>
    """

@app.get("/voices")
async def voices():
    return {
        "xtts_default": XTTS_DEF,
        "xtts": XTTS_SPK,
        "parler": ["default"],
        "mac_enhanced_voices": list(VOICE_MAP["en"].values()) + list(VOICE_MAP["hi"].values()) + list(VOICE_MAP["bn"].values()),
        "mac_emotions": ["neutral", "happy", "sad", "angry"]
    }

@app.get("/health")
async def health():
    return {"device": DEVICE, "xtts": True, "parler": True, "mac_enhanced": MAC and len(AVAILABLE) > 0}

if __name__ == "__main__":
    print("🎵 TTS Server with Enhanced macOS Voices")
    print("Swagger: http://localhost:5003/docs")
    print("Test UI: http://localhost:5003/test")
    uvicorn.run(app, host="0.0.0.0", port=5003)
