"""
Text-to-Speech functionality for the Voice Assistant.
Handles speech synthesis using Coqui TTS with pyttsx3 fallback.
"""

import numpy as np
import pygame
import pyttsx3
import threading
from typing import Optional, Union, List
from TTS.api import TTS
from logger import log_info, log_error, log_debug, log_warning
from config import (
    COQUI_TTS_MODEL, COQUI_SPEAKER, COQUI_SAMPLE_RATE, COQUI_MAX_VALID_CHUNKS,
    PYTTSX3_RATE, PYTTSX3_VOLUME, PYTTSX3_PREFERRED_VOICES,
    PYGAME_FREQUENCY, PYGAME_SIZE, PYGAME_CHANNELS, PYGAME_BUFFER
)


class CoquiTTSEngine:
    """Coqui TTS engine with robust error handling."""
    
    def __init__(self, model_name: str = COQUI_TTS_MODEL):
        """
        Initialize Coqui TTS engine.
        
        Args:
            model_name: Name of the TTS model to use
        """
        self.model_name = model_name
        self.tts_model: Optional[TTS] = None
        self.sample_rate = COQUI_SAMPLE_RATE
        self.is_loaded = False
        
        log_info(f"Initializing Coqui TTS with model: {model_name}")
    
    def load_model(self, use_gpu: bool = True) -> bool:
        """
        Load the TTS model.
        
        Args:
            use_gpu: Whether to use GPU acceleration
            
        Returns:
            True if successful, False otherwise
        """
        try:
            log_info(f"Loading Coqui TTS model: {self.model_name}")
            self.tts_model = TTS(model_name=self.model_name, progress_bar=False, gpu=use_gpu)
            self.is_loaded = True
            
            gpu_status = "GPU" if use_gpu else "CPU"
            print(f"✅ Coqui TTS model loaded ({gpu_status})!")
            log_info(f"Coqui TTS model loaded successfully ({gpu_status})")
            return True
            
        except Exception as e:
            log_error(f"Failed to load Coqui TTS model: {e}")
            if use_gpu:
                log_info("Trying CPU fallback...")
                return self.load_model(use_gpu=False)
            return False
    
    def synthesize(self, text: str, speaker: Optional[str] = None) -> Optional[np.ndarray]:
        """
        Generate speech audio from text.
        
        Args:
            text: Text to synthesize
            speaker: Speaker voice to use (if supported by model)
            
        Returns:
            Audio data as numpy array, or None if failed
        """
        if not self.is_loaded or self.tts_model is None:
            log_error("TTS model not loaded")
            return None
        
        try:
            log_debug(f"Synthesizing text: '{text[:50]}...' with speaker: {speaker}")
            
            # Use speaker if provided and model supports it
            if speaker and "vits" in self.model_name.lower():
                audio_data = self.tts_model.tts(text, speaker=speaker)
            else:
                audio_data = self.tts_model.tts(text)
            
            return self._process_audio_output(audio_data)
            
        except Exception as e:
            log_error(f"Coqui TTS synthesis failed: {e}")
            return None
    
    def _process_audio_output(self, audio_data) -> Optional[np.ndarray]:
        """
        Process and validate TTS audio output.
        
        Args:
            audio_data: Raw output from TTS model
            
        Returns:
            Processed audio data or None if invalid
        """
        try:
            if isinstance(audio_data, list):
                total_chunks = len(audio_data)
                log_debug(f"Processing {total_chunks} audio chunks")
                
                # Check for excessive chunks (indicates broken model)
                if total_chunks > COQUI_MAX_VALID_CHUNKS:
                    log_warning(f"Too many chunks ({total_chunks}), model appears broken")
                    return None
                
                # Filter and concatenate valid chunks
                valid_chunks = []
                for i, chunk in enumerate(audio_data[:100]):  # Limit processing
                    if self._is_valid_chunk(chunk):
                        if isinstance(chunk, np.ndarray):
                            if chunk.ndim > 1:
                                chunk = chunk.flatten()
                            valid_chunks.append(chunk)
                        else:
                            chunk_array = np.array(chunk)
                            if chunk_array.ndim > 0 and chunk_array.size > 0:
                                valid_chunks.append(chunk_array.flatten())
                
                if not valid_chunks:
                    log_error("No valid audio chunks found")
                    return None
                
                log_debug(f"Found {len(valid_chunks)} valid chunks")
                return np.concatenate(valid_chunks)
            
            elif isinstance(audio_data, np.ndarray):
                if audio_data.ndim == 0 or audio_data.size == 0:
                    log_error("Invalid audio array (zero-dimensional or empty)")
                    return None
                
                if audio_data.ndim > 1:
                    audio_data = audio_data.flatten()
                
                return audio_data
            
            else:
                # Try to convert to numpy array
                audio_array = np.array(audio_data)
                if audio_array.ndim == 0 or audio_array.size == 0:
                    log_error("Converted audio is invalid")
                    return None
                
                return audio_array.flatten()
                
        except Exception as e:
            log_error(f"Error processing audio output: {e}")
            return None
    
    def _is_valid_chunk(self, chunk) -> bool:
        """Check if an audio chunk is valid."""
        try:
            if isinstance(chunk, np.ndarray):
                return chunk.ndim > 0 and chunk.size > 0
            else:
                # Try to convert and check
                chunk_array = np.array(chunk)
                return chunk_array.ndim > 0 and chunk_array.size > 0
        except:
            return False


class PyTTSXEngine:
    """pyttsx3 TTS engine for reliable offline synthesis."""
    
    def __init__(self):
        """Initialize pyttsx3 engine."""
        self.engine: Optional[pyttsx3.Engine] = None
        self.is_initialized = False
        
        log_info("Initializing pyttsx3 TTS engine")
    
    def initialize(self) -> bool:
        """
        Initialize the pyttsx3 engine.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.engine = pyttsx3.init()
            
            # Configure voice settings
            self._configure_voice()
            
            # Set speech properties
            self.engine.setProperty('rate', PYTTSX3_RATE)
            self.engine.setProperty('volume', PYTTSX3_VOLUME)
            
            self.is_initialized = True
            print("✅ pyttsx3 TTS engine initialized!")
            log_info("pyttsx3 engine initialized successfully")
            return True
            
        except Exception as e:
            log_error(f"Failed to initialize pyttsx3: {e}")
            return False
    
    def _configure_voice(self) -> None:
        """Configure voice selection for better quality."""
        try:
            voices = self.engine.getProperty('voices')
            if not voices:
                log_warning("No voices available in pyttsx3")
                return
            
            # Try to find preferred voice types
            for voice in voices:
                voice_name = voice.name.lower()
                for preferred in PYTTSX3_PREFERRED_VOICES:
                    if preferred in voice_name:
                        self.engine.setProperty('voice', voice.id)
                        log_debug(f"Selected voice: {voice.name}")
                        return
            
            log_debug("Using default voice")
            
        except Exception as e:
            log_warning(f"Error configuring voice: {e}")
    
    def synthesize(self, text: str) -> bool:
        """
        Synthesize speech using pyttsx3.
        
        Args:
            text: Text to synthesize
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_initialized:
            if not self.initialize():
                return False
        
        try:
            log_debug(f"Synthesizing with pyttsx3: '{text[:50]}...'")
            print("🔊 Using pyttsx3 for speech synthesis...")
            print("🎵 Playing speech with pyttsx3...")
            
            self.engine.say(text)
            self.engine.runAndWait()
            
            print("✅ Finished speaking!")
            log_info("pyttsx3 synthesis completed successfully")
            return True
            
        except Exception as e:
            log_error(f"pyttsx3 synthesis failed: {e}")
            return False


class AudioPlayer:
    """Audio player using pygame for high-quality playback."""
    
    def __init__(self):
        """Initialize audio player."""
        self.is_initialized = False
        log_debug("AudioPlayer initialized")
    
    def initialize(self) -> bool:
        """
        Initialize pygame audio.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            pygame.mixer.quit()  # Clean slate
            pygame.mixer.pre_init(
                frequency=PYGAME_FREQUENCY,
                size=PYGAME_SIZE,
                channels=PYGAME_CHANNELS,
                buffer=PYGAME_BUFFER
            )
            pygame.mixer.init()
            
            self.is_initialized = True
            log_debug("Pygame audio initialized")
            return True
            
        except Exception as e:
            log_error(f"Failed to initialize pygame audio: {e}")
            return False
    
    def play_audio(self, audio_data: np.ndarray, interrupt_event: Optional[threading.Event] = None) -> bool:
        """
        Play audio data using pygame.
        
        Args:
            audio_data: Audio data as numpy array
            interrupt_event: Event to signal playback interruption
            
        Returns:
            True if playback completed, False if failed/interrupted
        """
        if not self.is_initialized:
            if not self.initialize():
                return False
        
        try:
            log_debug(f"Playing audio: shape={audio_data.shape}, dtype={audio_data.dtype}")
            print("🎵 Playing with pygame...")
            
            # Convert audio to proper format for pygame (int16)
            if audio_data.dtype != np.int16:
                if audio_data.dtype in [np.float32, np.float64]:
                    # Normalize and convert float to int16
                    audio_data = np.clip(audio_data, -1.0, 1.0)
                    audio_array = (audio_data * 32767).astype(np.int16)
                else:
                    audio_array = audio_data.astype(np.int16)
            else:
                audio_array = audio_data
            
            # Ensure correct shape for pygame
            if len(audio_array.shape) > 1:
                audio_array = audio_array.flatten()
            
            # Create and play sound
            sound = pygame.sndarray.make_sound(audio_array)
            sound.play()
            
            # Wait for playback completion
            print("⏳ Speaking... (please wait)")
            while pygame.mixer.get_busy():
                if interrupt_event and interrupt_event.is_set():
                    pygame.mixer.stop()
                    log_info("Audio playback interrupted")
                    return False
                
                threading.Event().wait(0.1)  # Non-blocking sleep
            
            print("✅ Finished speaking with Coqui TTS!")
            log_info("Audio playback completed")
            return True
            
        except Exception as e:
            log_error(f"Audio playback failed: {e}")
            return False


class TextToSpeechEngine:
    """
    Main TTS engine that combines Coqui TTS and pyttsx3.
    
    Provides automatic fallback and robust error handling.
    """
    
    def __init__(self):
        """Initialize the TTS engine."""
        self.coqui_engine = CoquiTTSEngine()
        self.pyttsx3_engine = PyTTSXEngine()
        self.audio_player = AudioPlayer()
        
        self.coqui_available = False
        self.pyttsx3_available = False
        
        log_info("TextToSpeechEngine initialized")
    
    def initialize(self) -> bool:
        """
        Initialize TTS engines.
        
        Returns:
            True if at least one engine is available
        """
        print("\n🔄 Loading TTS model (with pyttsx3 fallback)...")
        
        # Try to load Coqui TTS
        self.coqui_available = self.coqui_engine.load_model()
        
        # Initialize pyttsx3 as fallback
        self.pyttsx3_available = self.pyttsx3_engine.initialize()
        
        if not self.coqui_available and not self.pyttsx3_available:
            log_error("No TTS engines available")
            print("❌ No TTS engines available!")
            return False
        
        if not self.coqui_available:
            print("⚠️ Coqui TTS loading failed")
            print("✅ Will use pyttsx3 only for TTS")
        
        return True
    
    def synthesize_speech(self, text: str, interrupt_event: Optional[threading.Event] = None) -> bool:
        """
        Synthesize and play speech.
        
        Args:
            text: Text to synthesize
            interrupt_event: Event to signal interruption
            
        Returns:
            True if successful, False otherwise
        """
        if not text.strip():
            log_warning("Empty text provided for synthesis")
            return False
        
        print(f"\n🤖 Assistant: {text}")
        log_info(f"Synthesizing text: '{text[:100]}...'")
        
        # Try Coqui TTS first
        if self.coqui_available:
            if self._try_coqui_synthesis(text, interrupt_event):
                return True
            
            log_warning("Coqui TTS failed, falling back to pyttsx3")
            print("🔄 Falling back to pyttsx3...")
        
        # Fallback to pyttsx3
        if self.pyttsx3_available:
            return self.pyttsx3_engine.synthesize(text)
        
        log_error("All TTS engines failed")
        print("❌ All TTS methods failed")
        return False
    
    def _try_coqui_synthesis(self, text: str, interrupt_event: Optional[threading.Event]) -> bool:
        """
        Try Coqui TTS synthesis.
        
        Args:
            text: Text to synthesize
            interrupt_event: Interrupt event
            
        Returns:
            True if successful, False otherwise
        """
        try:
            print("🔊 Attempting Coqui TTS...")
            
            # Generate audio
            audio_data = self.coqui_engine.synthesize(text, COQUI_SPEAKER)
            
            if interrupt_event and interrupt_event.is_set():
                return False
            
            if audio_data is None:
                log_warning("Coqui TTS returned no audio data")
                return False
            
            log_info(f"Coqui TTS generated {len(audio_data)} audio samples")
            
            # Play audio
            return self.audio_player.play_audio(audio_data, interrupt_event)
            
        except Exception as e:
            log_error(f"Coqui TTS synthesis error: {e}")
            return False


# Global TTS engine instance
tts_engine = TextToSpeechEngine()

# Convenience functions
def initialize_tts() -> bool:
    """Initialize the global TTS engine."""
    return tts_engine.initialize()

def speak_text(text: str, interrupt_event: Optional[threading.Event] = None) -> bool:
    """
    Speak text using the global TTS engine.
    
    Args:
        text: Text to synthesize and speak
        interrupt_event: Event to signal interruption
        
    Returns:
        True if successful, False otherwise
    """
    return tts_engine.synthesize_speech(text, interrupt_event)