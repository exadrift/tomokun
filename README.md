# 🌟 Tomokun

**Realtime AI Conversations**

Tomokun is a configurable conversation bot that enables real-time, interactive audio conversations with AI. Built with [Pipecat](https://github.com/pipecat-ai/pipecat), it provides seamless WebRTC audio transport with speech-to-text, LLM processing, and text-to-speech capabilities.

## 🎯 Features

- **Realtime Audio Conversations**: Low-latency WebRTC-based audio processing
- **Multiple Conversation Scenarios**: Pre-configured scenarios like English Tutor and Job Interview
- **Modular AI Pipeline**: Configurable STT, LLM, and TTS services via OpenAI-compatible APIs
- **Dynamic Device Management**: Runtime audio device selection (microphone/speaker)

## 🏗️ Architecture

```
┌─────────────────┐
│   Frontend      │  React + TypeScript + Vite
│   (Client)      │  Pipecat Client with SmallWebRTC transport
└────────┬────────┘
         │ WebRTC
         ▼
┌─────────────────┐
│   Backend       │  FastAPI + Pipecat Python
│   (Server)      │  Session management & pipeline orchestration
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  AI Services    │  OpenAI-compatible APIs
│  (STT/LLM/TTS)  │  Configurable endpoints
└─────────────────┘
```

## 📁 Project Structure

```
tomokun/
├── backend/          # FastAPI Python backend
│   └── src/app/
│       ├── api/      # REST API endpoints
│       ├── models/   # Pydantic models
│       ├── services/ # Pipeline & session management
│       ├── scenarios/ # Conversation scenarios
│       └── config.py  # Application configuration
└── frontend/         # React TypeScript frontend
    └── src/
        ├── hooks/    # Custom React hooks
        ├── services/ # API service layer
        ├── components/ # React components
        └── types/    # TypeScript type definitions
```

## 🚀 Quick Start

1. **Configure environment**:
   ```bash
   # Backend
   cd backend
   cp .env.example .env
   # Edit .env with your AI service URLs
   ```

2. **Run backend**:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

3. **Run frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## 🛠️ Configuration

Environment variables (see `backend/src/app/config.py`):
- `AI_BASE_URL`: Primary OpenAI-compatible API endpoint
- `STT_BASE_URL`, `LLM_BASE_URL`, `TTS_BASE_URL`: Service-specific overrides
- `STT_MODEL`, `LLM_MODEL`, `TTS_MODEL`: Model names
- `FRONTEND_ORIGIN`: CORS allowed origin

## 📝 Scenarios

Built-in conversation scenarios:
- **english-tutor**: Practice conversational English
- **job-interview**: Realistic interview practice

Custom scenarios can be added in `backend/src/app/scenarios/registry.py`.

## 🌐 WebRTC Transport

Uses [SmallWebRTC](https://github.com/pipecat-ai/small-webrtc-transport) for:
- WebRTC offer/answer negotiation
- Audio streaming (16kHz mono)
- Device management via browser API

---

*Built with Pipecat AI* • *React 19* • *FastAPI*
