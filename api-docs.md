# TTS API Documentation

## API Information

**Base URL**: `http://localhost:5003`  
**API Version**: v1.0  
**Content-Type**: `application/json`  
**Response Format**: Audio files (`audio/wav`) or JSON  

---

## Authentication

No authentication required for local deployment.

---

## Endpoints Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/tts` | Generate speech from text |
| `GET` | `/tts` | Download last generated audio |
| `GET` | `/voices` | List available voices |
| `GET` | `/health` | System health check |
| `GET` | `/test` | Interactive test interface |

---

## 1. POST /tts - Text to Speech Synthesis

### Description
Convert text to speech using one of three available TTS engines.

### Request

**URL**: `POST /tts`

**Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "text": "string (required)",
  "model": "string (optional, default: 'xtts')",
  "language": "string (optional, default: 'en')",
  "speaker": "string (optional)",
  "desc": "string (optional)",
  "emotion": "string (optional, default: 'neutral')"
}
```

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `text` | string | ✅ | - | Text to synthesize (max 1000 chars recommended) |
| `model` | string | ❌ | `"xtts"` | TTS engine: `"xtts"`, `"parler"`, `"mac"` |
| `language` | string | ❌ | `"en"` | Language code (XTTS/macOS only) |
| `speaker` | string | ❌ | auto | Voice name (XTTS only) |
| `desc` | string | ❌ | `""` | Style description (Parler only) |
| `emotion` | string | ❌ | `"neutral"` | Emotion: `"neutral"`, `"happy"`, `"sad"`, `"angry"` (macOS only) |

### Response

**Success (200)**:
- **Content-Type**: `audio/wav`
- **Body**: Binary WAV audio data

**Error (422/500)**:
```json
{
  "error": "string"
}
```

### Sample Requests & Responses

#### Example 1: XTTS English (Default)

**Request**:
```bash
curl -X POST http://localhost:5003/tts \
     -H "Content-Type: application/json" \
     -d '{
       "text": "Hello, this is a test of the XTTS system.",
       "model": "xtts",
       "language": "en"
     }' \
     --output xtts_english.wav
```

**Request JSON**:
```json
{
  "text": "Hello, this is a test of the XTTS system.",
  "model": "xtts",
  "language": "en"
}
```

**Response**: `xtts_english.wav` (audio file, ~3-5 seconds)

---

#### Example 2: XTTS Hindi with Specific Speaker

**Request JSON**:
```json
{
  "text": "नमस्कार! यह हमारा नया टेक्स्ट टू स्पीच सिस्टम है।",
  "model": "xtts",
  "language": "hi",
  "speaker": "Claribel Dervla"
}
```

**Response**: Audio file with Hindi speech in specified voice

---

#### Example 3: Indic Parler-TTS Bengali

**Request JSON**:
```json
{
  "text": "আপনি কেমন আছেন? আজকের আবহাওয়া বেশ সুন্দর।",
  "model": "parler",
  "desc": "Warm, friendly studio voice with clear pronunciation and moderate pace."
}
```

**Response**: Audio file with Bengali speech in described style

---

#### Example 4: macOS TTS with Emotion

**Request JSON**:
```json
{
  "text": "Great news! The system is working perfectly now!",
  "model": "mac",
  "language": "en",
  "emotion": "happy"
}
```

**Response**: Audio file with enhanced macOS voice expressing happiness

---

#### Example 5: Error Response

**Request JSON**:
```json
{
  "text": "Test",
  "model": "invalid_model"
}
```

**Response (500)**:
```json
{
  "error": "unknown model: invalid_model"
}
```

---

## 2. GET /tts - Download Last Audio

### Description
Download the most recently generated audio file.

### Request

**URL**: `GET /tts`

### Response

**Success (200)**:
- **Content-Type**: `audio/wav`
- **Body**: Binary WAV audio data

**No Audio (404)**:
```json
{
  "detail": "No audio generated"
}
```

### Sample Request & Response

**Request**:
```bash
curl http://localhost:5003/tts --output latest_audio.wav
```

**Response**: `latest_audio.wav` (last synthesized audio)

---

## 3. GET /voices - List Available Voices

### Description
Get all available voices and options for each TTS engine.

### Request

**URL**: `GET /voices`

### Response

**Success (200)**:
```json
{
  "xtts_default": "string",
  "xtts": ["string"],
  "parler": ["string"],
  "mac_enhanced_voices": ["string"],
  "mac_emotions": ["string"]
}
```

### Sample Request & Response

**Request**:
```bash
curl http://localhost:5003/voices
```

**Response**:
```json
{
  "xtts_default": "Claribel Dervla",
  "xtts": [
    "Claribel Dervla",
    "Daisy Studious", 
    "Gracie Wise",
    "Andrew Chipper",
    "Royston Min"
  ],
  "parler": ["default"],
  "mac_enhanced_voices": [
    "Samantha (Enhanced)",
    "Sandy (Enhanced)", 
    "Moira (Enhanced)",
    "Aaron (Enhanced)",
    "Lekha (Enhanced)",
    "Piya (Enhanced)"
  ],
  "mac_emotions": ["neutral", "happy", "sad", "angry"]
}
```

---

## 4. GET /health - System Health Check

### Description
Check API server status and loaded models.

### Request

**URL**: `GET /health`

### Response

**Success (200)**:
```json
{
  "device": "string",
  "xtts": boolean,
  "parler": boolean,
  "mac_enhanced": boolean
}
```

### Sample Request & Response

**Request**:
```bash
curl http://localhost:5003/health
```

**Response**:
```json
{
  "device": "mps",
  "xtts": true,
  "parler": true,
  "mac_enhanced": true
}
```

---

## 5. GET /test - Interactive Test Interface

### Description
Web-based testing interface with audio playback capabilities.

### Request

**URL**: `GET /test`

### Response

**Success (200)**:
- **Content-Type**: `text/html`
- **Body**: Interactive HTML test page

### Usage

Visit `http://localhost:5003/test` in browser for one-click testing of all TTS engines.

---

## Supported Languages & Models

### XTTS-v2 Engine

**Languages** (16):
```
en, es, fr, de, it, pt, pl, tr, ru, nl, cs, ar, zh-cn, ja, hu, ko
```

**Features**:
- 50+ built-in speakers
- Voice cloning support
- High-quality neural synthesis

### Indic Parler-TTS Engine

**Languages** (21):
```
as, bn, brx, doi, en, gu, hi, kn, kok, mai, ml, mni, mr, ne, or, sa, sat, sd, ta, te, ur
```

**Features**:
- Style control via natural language descriptions
- Optimized for Indian languages
- Fast synthesis speed

### macOS Enhanced TTS Engine

**Languages** (3):
```
en, hi, bn
```

**Features**:
- Enhanced neural voices (human-like quality)
- Emotion control (4 emotions)
- Native macOS integration
- Fastest synthesis

---

## Error Codes & Messages

| HTTP Code | Error Type | Description |
|-----------|------------|-------------|
| `200` | Success | Audio generated successfully |
| `422` | Validation Error | Invalid request format |
| `500` | Server Error | Synthesis or system error |

### Common Error Messages

```json
{"error": "unknown model: xyz"}
```

```json
{"error": "unknown Parler speaker 'InvalidName'"}
```

```json
{"error": "macOS TTS requested but OS is not macOS"}
```

```json
{"error": "Generated silent audio"}
```

---

## Audio Format Specifications

### Output Format
- **Container**: WAV (RIFF)
- **Encoding**: PCM 16-bit signed integer
- **Channels**: 1 (mono)
- **Sample Rate**: 22050-44100 Hz (engine dependent)
- **Bit Rate**: 352-705 kbps

### Quality by Engine

| Engine | Sample Rate | Quality | File Size (10s) |
|--------|-------------|---------|-----------------|
| XTTS | 24000 Hz | High | ~480 KB |
| Parler | 44100 Hz | High | ~882 KB |
| macOS | 44100 Hz | Excellent | ~882 KB |

---

## Usage Examples

### Python Client

```python
import requests

# Text synthesis
response = requests.post('http://localhost:5003/tts', json={
    'text': 'Hello world',
    'model': 'xtts',
    'language': 'en'
})

if response.status_code == 200:
    with open('speech.wav', 'wb') as f:
        f.write(response.content)

# Get available voices
voices = requests.get('http://localhost:5003/voices').json()
print(voices['xtts'][:5])  # First 5 XTTS voices
```

### JavaScript/Fetch

```javascript
// Synthesize text
const synthesize = async (text, model = 'xtts') => {
    const response = await fetch('/tts', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({text, model, language: 'en'})
    });
    
    if (response.ok) {
        const audioBlob = await response.blob();
        const audioUrl = URL.createObjectURL(audioBlob);
        const audio = new Audio(audioUrl);
        audio.play();
    }
};

// Usage
synthesize('Hello from JavaScript!', 'mac');
```

### Batch Processing

```bash
#!/bin/bash
# Batch synthesis script

texts=(
    "English test"
    "हिंदी टेस्ट"  
    "বাংলা টেস্ট"
)

models=("xtts" "xtts" "parler")
languages=("en" "hi" "")

for i in "${!texts[@]}"; do
    curl -X POST http://localhost:5003/tts \
         -H "Content-Type: application/json" \
         -d "{\"text\":\"${texts[i]}\",\"model\":\"${models[i]}\",\"language\":\"${languages[i]}\"}" \
         --output "audio_$i.wav"
done
```

---

## Rate Limits & Performance

### Performance Metrics

| Metric | Value |
|--------|-------|
| Max concurrent requests | 5 |
| Avg response time | 3-8 seconds |
| Max text length | 1000 characters |
| Audio duration limit | 60 seconds |

### Optimization Recommendations

1. **Cache responses** for repeated text
2. **Use shorter text** for faster synthesis
3. **Batch requests** to minimize model switching
4. **Pre-warm models** on server startup

---

**API Version**: 1.0  
**Last Updated**: August 25, 2025  
**Server**: FastAPI + Uvicorn