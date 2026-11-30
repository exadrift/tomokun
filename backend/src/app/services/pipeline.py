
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
    """A processor that logs transcribed text as soon as it's available."""

    async def process_frame(self, frame, direction):
        await super().process_frame(frame, direction)

        if isinstance(frame, TranscriptionFrame):
            print(f'-------{frame.text}')

        await self.push_frame(frame, direction)



async def build_pipeline(
    connection: SmallWebRTCConnection,
    scenario: Scenario,
):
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

    user_aggregator, assistant_aggregator = (
        LLMContextAggregatorPair(
            context,
            user_params=LLMUserAggregatorParams(
                vad_analyzer=SileroVADAnalyzer(),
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
        logger.info("WebRTC client connected")

        context.add_message({
            "role": "developer",
            "content": "Introduce yourself briefly and naturally.",
        })

        await worker.queue_frames([LLMRunFrame()])

    return transport, worker, runner
