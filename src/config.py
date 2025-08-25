"""
Configuration settings for the Voice Assistant.
Contains all configurable parameters and constants.
"""

from typing import List

# ==========================
# OLLAMA AI CONFIGURATION
# ==========================

OLLAMA_BASE_URL: str = "http://localhost:11434/api"
OLLAMA_MODEL: str = "llama3.2"

# AI Generation Parameters
AI_TEMPERATURE: float = 0.7
AI_TOP_P: float = 0.9
AI_MAX_TOKENS: int = 100
AI_TIMEOUT: int = 12

# ==========================
# AUDIO CONFIGURATION
# ==========================

# Recording Parameters
SAMPLE_RATE: int = 16000
CHANNELS: int = 1
BLOCKSIZE: int = 1024
AUDIO_DTYPE: str = "float32"

# Voice Activity Detection
BASE_THRESHOLD: float = 0.008
SILENCE_DURATION: float = 1.5
MIN_SPEECH_DURATION: float = 1.0
MAX_RECORDING_TIME: int = 8

# VAD Tuning Parameters
VAD_WARMUP_FRAMES: int = 90
VAD_SPEECH_THRESHOLD_MULTIPLIER: float = 2.0
VAD_MIN_CONSECUTIVE_SPEECH: int = 5
VAD_MIN_CONSECUTIVE_SILENCE: int = 25

# ==========================
# DEVICE PREFERENCES
# ==========================

PREFERRED_MIC_NAMES: List[str] = ["Microphone Array (Creative Live"]
PREFERRED_MIC_IDS: List[int] = [1, 14, 33]

# ==========================
# TTS CONFIGURATION
# ==========================

# Coqui TTS Settings
COQUI_TTS_MODEL: str = "tts_models/en/vctk/vits"
COQUI_SPEAKER: str = "p225"
COQUI_SAMPLE_RATE: int = 22050
COQUI_MAX_VALID_CHUNKS: int = 10000

# pyttsx3 Settings  
PYTTSX3_RATE: int = 180  # Words per minute
PYTTSX3_VOLUME: float = 0.9  # 0.0 to 1.0
PYTTSX3_PREFERRED_VOICES: List[str] = ['female', 'zira', 'hazel']

# Pygame Audio Settings
PYGAME_FREQUENCY: int = 22050
PYGAME_SIZE: int = -16
PYGAME_CHANNELS: int = 1
PYGAME_BUFFER: int = 1024

# ==========================
# LOGGING CONFIGURATION
# ==========================

LOG_FILENAME: str = "assistant.log"
LOG_LEVEL: str = "DEBUG"
LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ==========================
# SYSTEM CONFIGURATION
# ==========================

# Timeouts and Delays
DEVICE_DETECTION_TIMEOUT: int = 5
RECORDING_SAFETY_TIMEOUT: int = 2
CONVERSATION_PAUSE: float = 1.0

# Thread Settings
RECORDING_THREAD_TIMEOUT: int = MAX_RECORDING_TIME + 3
AUDIO_QUEUE_TIMEOUT: int = 2

# ==========================
# UI CONFIGURATION
# ==========================

# Console Output Settings
CONSOLE_WIDTH: int = 60
ENABLE_EMOJIS: bool = True
SHOW_DETAILED_LOGS: bool = True