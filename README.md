<div align="center">

# SoundRecognize
### Embedded voice interaction prototype with speech recognition and LLM dialogue

![Python](https://img.shields.io/badge/Python-Flask-blue)
![ASR](https://img.shields.io/badge/ASR-Vosk-green)
![LLM](https://img.shields.io/badge/LLM-Yi--6B--Chat-purple)

</div>

## Overview

SoundRecognize is an experimental voice-interaction prototype that connects an embedded audio source with a Python backend. The backend receives audio chunks, reconstructs WAV files, performs offline speech recognition, and can pass recognized text to a local large language model for dialogue generation.

## Pipeline

```text
Embedded Device / ESP32
        ↓ audio chunks
Flask HTTP Server
        ↓
WAV reconstruction
        ↓
Vosk Speech Recognition
        ↓
Recognized Text
        ↓
Local LLM (Yi-6B-Chat)
        ↓
Generated Response
```

## Main Features

- Chunked audio upload through a Flask HTTP endpoint.
- WAV header reconstruction for raw PCM audio.
- Offline speech-to-text using **Vosk** through `speech_recognition`.
- Local LLM loading with Hugging Face Transformers.
- Simple API endpoints for device connectivity and audio retrieval.
- Gevent WSGI server for local deployment.

## Repository Contents

- `app.py` — Flask backend and the main speech/LLM processing pipeline.
- `SoundRecognize.zip` — archived project resources from the original prototype.

## Requirements

Typical Python dependencies include:

```bash
pip install flask gevent SpeechRecognition vosk transformers torch
```

You also need:

- a local Vosk model directory (configured as `./model` in the original code),
- a local Yi-6B-Chat model directory,
- an audio upload folder,
- and, for the original embedded workflow, an ESP32 or compatible client.

## Configuration

The original prototype contains machine-specific paths and a local device IP. Before running it, update:

```python
MODEL_DIR = "Yi-6B-Chat"
UPLOAD_FOLDER = "<your-local-audio-folder>"
ESP32_IP = "http://<your-device-ip>"
```

## Run

```bash
python app.py
```

The server is configured in the original implementation to listen on `127.0.0.1:5000`.

## Notes

This is an experimental prototype rather than a production speech service. The repository is preserved to document an earlier embedded-AI project and may require model/path configuration before reproduction.

## Author

**Bo Liu**  
Contact: `liubo317@hnu.edu.cn`
