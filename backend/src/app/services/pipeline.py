"""
Tomokun Backend - Pipeline Builder

This module constructs the audio processing pipeline for conversation sessions.
The pipeline chains together multiple Pipecat components for real-time
speech-to-text, LLM processing, and text-to-speech.

Pipeline Flow:
    ┌───────────────┐
    │  Transport    │  WebRTC audio input/output
    │   (Input)     │
    └──────┬────────┘
           │
    ┌──────▼────────┐
    │     STT       │  Speech-to-Text (Whisper)
    └──────┬────────┘
           │
    ┌──────▼────────┐
    │  Transcription│  Log user speech
    │    Logger     │
    └──────┬────────┘
           │
    ┌──────▼────────┐
    │   User        │  Aggregate user speech
    │   Aggregator  │
    └──────┬────────┘
           │
    ┌──────▼────────┐
    │     LLM       │  Chat completion
    └──────┬────────┘
           │
    ┌──────▼────────┐
    │ Assistant     │  Aggregate AI responses
    │   Aggregator  │
    └──────┬────────┘
           │
    ┌──────▼────────┐
    │     TTS       │  Text-to-Speech
    └──────┬────────┘
           │
    ┌──────▼────────┐
    │  Transport    │  WebRTC audio output
    │   (Output)    │
    └───────────────┘

The pipeline is built per-session and managed by a WorkerRunner.
"""

import logging

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.frames.frames import LLMRunFrame, TranscriptionFrame
from pipecat.processors.frame_processor import FrameProcessor
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import WorkerRunner
from pipecat.pipeline.worker import PipelineParams, PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
    UserTurnStrategies,
)
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.services.openai.stt import OpenAISTTService
from pipecat.services.openai.tts import OpenAITTSService
from pipecat.transports.base_transport import TransportParams
from pipecat.transports.smallwebrtc.connection import SmallWebRTCConnection
from pipecat.transports.smallwebrtc.transport import SmallWebRTCTransport

from app.config import settings
from app.scenarios.registry import Scenario

logger = logging.getLogger(__name__)


class TranscriptionLogger(FrameProcessor):
    """
    A frame processor that logs transcribed text as it becomes available.
    
    This processor intercepts TranscriptionFrame instances and prints
    them to stdout, allowing real-time visibility into what the user
    has spoken.
    """

    async def process_frame(self, frame, direction):
        """
        Process a frame and log transcriptions.
        
        Args:
            frame: The frame to process
            direction: The direction of frame flow (input/output)
        """
        await super().process_frame(frame, direction)

        if isinstance(frame, TranscriptionFrame):
            print(f'-------{frame.text}')

        await self.push_frame(frame, direction)


async def build_pipeline(
    connection: SmallWebRTCConnection,
    scenario: Scenario,
):
    """
    Build and configure a complete audio processing pipeline.
    
    Creates all necessary Pipecat components:
    - SmallWebRTC transport for audio I/O
    - STT service for speech recognition
    - LLM service for conversational processing
    - TTS service for voice synthesis
    - Aggregators for managing conversation context
    - VAD for voice activity detection
    
    Args:
        connection: The SmallWebRTCConnection from the WebRTC offer
        scenario: The conversation scenario configuration
        
    Returns:
        tuple: (transport, worker, runner) for the pipeline
        
    The pipeline is structured as:
        Input -> STT -> Logger -> User Aggregator -> LLM -> Assistant Aggregator -> TTS -> Output
    """
    transport = SmallWebRTCTransport(
        webrtc_connection=connection,
        params=TransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
        ),
    )

    stt = OpenAISTTService(
        api_key=settings.ai_api_key,
        base_url=settings.effective_stt_base_url,
        settings=OpenAISTTService.Settings(
            model=settings.stt_model,
        ),
    )

    llm = OpenAILLMService(
        api_key=settings.ai_api_key,
        base_url=settings.effective_llm_base_url,
        settings=OpenAILLMService.Settings(
            model=settings.llm_model,
            system_instruction=scenario.system_prompt,
            temperature=0.7,
        ),
    )

    tts = OpenAITTSService(
        api_key=settings.ai_api_key,
        base_url=settings.effective_tts_base_url,
        settings=OpenAITTSService.Settings(
            model=settings.tts_model,
            # voice=settings.tts_voice,
        ),
    )
    print("----------------------------------------------------------------------------")
    print(f"STT: using {settings.effective_stt_base_url}")
    print(f"TTS: using {settings.effective_tts_base_url}")
    print(f"LLM: using {settings.effective_llm_base_url}")

    context = LLMContext()

    # Create user turn strategies with default start/stop strategies
    user_turn_strategies = UserTurnStrategies()

    user_aggregator, assistant_aggregator = (
        LLMContextAggregatorPair(
            context,
            user_params=LLMUserAggregatorParams(
                vad_analyzer=SileroVADAnalyzer(),
                user_turn_strategies=user_turn_strategies,
            ),
        )
    )

    # Create transcription logger for logging user speech as soon as it's transcribed
    transcription_logger = TranscriptionLogger()

    pipeline = Pipeline([
        transport.input(),
        stt,
        transcription_logger,
        user_aggregator,
        llm,
        assistant_aggregator,
        tts,
        transport.output(),
    ])

    worker = PipelineWorker(
        pipeline,
        params=PipelineParams(
            audio_in_sample_rate=settings.audio_sample_rate,
            enable_metrics=True,
            enable_usage_metrics=True,
        ),
    )

    runner = WorkerRunner(handle_sigint=False)

    await runner.add_workers(worker)

    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, client):
        """
        Event handler for when a WebRTC client connects.
        
        Sends an initial developer message to the LLM to trigger
        the first response from the AI.
        """
        logger.info("WebRTC client connected")

        context.add_message({
            "role": "developer",
            "content": "Introduce yourself briefly and naturally.",
        })

        await worker.queue_frames([LLMRunFrame()])

    return transport, worker, runner
