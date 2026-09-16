<div align="center">

# SoundRecognize
### Embedded Voice Interaction Prototype with Offline ASR and Local LLM Dialogue

![Python](https://img.shields.io/badge/Python-Flask-blue)
![ASR](https://img.shields.io/badge/ASR-Vosk-green)
![LLM](https://img.shields.io/badge/LLM-Yi--6B--Chat-purple)
![Device](https://img.shields.io/badge/Device-ESP32-orange)

</div>

## Overview

**SoundRecognize** is an experimental embedded-AI voice interaction system. The original prototype connects an embedded audio source (ESP32) to a Python server, receives audio as streamed raw chunks, reconstructs standard WAV files, performs offline speech recognition with **Vosk**, and prepares the recognized text for local large-language-model inference using **Yi-6B-Chat**.

This project predates my current research work and is retained as an example of an earlier end-to-end intelligent-system prototype spanning embedded acquisition, networking, speech processing, and local generative AI.

## System Architecture

```mermaid
flowchart LR
    A[ESP32 / Embedded Microphone] -->|Raw PCM audio chunks| B[Flask HTTP Server]
    B --> C[Chunk Buffer]
    C --> D[WAV Reconstruction]
    D --> E[Vosk Offline ASR]
    E --> F[Recognized Text]
    F --> G[Yi-6B-Chat via Transformers]
    G --> H[Generated Text Response]
    H --> I[Optional TTS / Audio Playback]
    I --> A
```

The current repository implements the acquisition, upload, WAV reconstruction, ASR, local LLM loading, and response-serving skeleton. The text-to-speech stage is represented in the prototype flow but is not fully implemented in `app.py`.

## Main Pipeline

### 1. Device Connectivity

The embedded client can test whether the backend is reachable through the `/root` endpoint. The original project stores an ESP32 address in `ESP32_IP`, which should be replaced with the address of the local device when reproducing the setup.

### 2. Chunked Audio Upload

The `/upload` endpoint accepts raw audio chunks and uses the request headers `Chunk-Start` and `Chunk-End` to track an utterance. Chunks are appended to a temporary raw file until the client marks the final packet.

### 3. WAV Reconstruction

`create_wav_header()` constructs a standard WAV header for mono 16-bit PCM audio. Once the final chunk is received, the backend combines the header and raw samples into a timestamped `.wav` file.

### 4. Offline Speech Recognition

The generated WAV file is read through `SpeechRecognition`, while Vosk performs offline decoding. The recognized text is extracted from Vosk's JSON result and normalized for downstream dialogue processing.

### 5. Local LLM Dialogue

`generate_dialogue()` loads **Yi-6B-Chat** with Hugging Face Transformers and can generate a response from the recognized text. The original code keeps this part modular so the ASR pipeline can be tested independently.

## HTTP Endpoints

| Endpoint | Method | Purpose |
| --- | --- | --- |
| `/root` | `POST` | Connectivity test between embedded client and server |
| `/upload` | `POST` | Receive raw audio chunks and trigger recognition when the utterance ends |
| `/plays/<filename>` | `GET` | Serve a generated / stored WAV file to the client |

## Repository Contents

```text
SoundRecognize/
├── app.py                # Flask backend, WAV generation, ASR and LLM pipeline
├── SoundRecognize.zip    # Archived original project resources
└── README.md
```

## Core Functions

| Function | Role |
| --- | --- |
| `create_wav_header()` | Build a PCM WAV header from raw audio size |
| `upload_audio_chunk()` | Receive chunks, assemble audio, and start recognition |
| `recognize_speech_from_audio_file()` | Perform Vosk-based speech-to-text |
| `generate_dialogue()` | Generate a local LLM response |
| `process_text()` | Normalize generated text for downstream use |
| `fetch_audio_file()` | Return an audio file to the requesting client |

## Requirements

Typical Python dependencies are:

```bash
pip install flask gevent SpeechRecognition vosk transformers torch
```

The prototype additionally expects:

- a Vosk acoustic model at `./model` or another configured path;
- a local **Yi-6B-Chat** model directory;
- a writable audio directory;
- an ESP32 or another HTTP-capable client if the embedded workflow is reproduced.

## Configuration

The original code includes machine-specific values. Before running it, update:

```python
MODEL_DIR = "Yi-6B-Chat"
UPLOAD_FOLDER = "<your-local-audio-folder>"
ESP32_IP = "http://<your-device-ip>"
```

For portability, a future refactor would move these values to environment variables or a configuration file.

## Run

```bash
python app.py
```

The original server starts a Gevent WSGI server on:

```text
127.0.0.1:5000
```

For communication with a physical device on the LAN, the bind address may need to be changed from loopback to an appropriate network interface.

## Engineering Notes

- The project uses **offline ASR**, which avoids sending speech to an external cloud API.
- Raw audio and generated WAV files are written locally, so storage paths and retention should be configured deliberately.
- The current prototype loads the full language model in the server process; GPU/CPU memory requirements therefore depend on the selected model checkpoint.
- Error handling, authentication, streaming backpressure, and concurrent-session isolation would need further work before production deployment.

## Project Context

This is a historical embedded-AI prototype rather than a production speech assistant. It demonstrates an early end-to-end system workflow combining embedded hardware, HTTP communication, speech processing, and local generative models.

## Author

**Bo Liu**  
College of Computer Science and Electronic Engineering, Hunan University  
Contact: `liubo317@hnu.edu.cn`  
Homepage: https://boliupro.github.io
