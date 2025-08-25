"""
Speech transcription functionality for the Voice Assistant.
Handles audio-to-text conversion using Google Speech Recognition.
"""

import speech_recognition as sr
import numpy as np
import io
import wave
from typing import Optional
from logger import log_info, log_error, log_debug, log_warning


class SpeechTranscriber:
    """
    Speech-to-text converter using Google Speech Recognition.
    
    Handles audio format conversion and transcription with proper
    error handling for various failure cases.
    """
    
    def __init__(self, language: str = "en-US"):
        """
        Initialize speech transcriber.
        
        Args:
            language: Language code for recognition (e.g., "en-US", "es-ES")
        """
        self.language = language
        self.recognizer = sr.Recognizer()
        
        # Configure recognizer settings for better performance
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        self.recognizer.phrase_threshold = 0.3
        
        log_info(f"SpeechTranscriber initialized with language: {language}")
    
    def convert_audio_for_recognition(self, audio_data: np.ndarray, sample_rate: int) -> Optional[io.BytesIO]:
        """
        Convert numpy audio array to WAV format for speech recognition.
        
        Args:
            audio_data: Audio data as numpy array
            sample_rate: Sample rate of the audio
            
        Returns:
            BytesIO buffer with WAV data, or None if conversion fails
        """
        try:
            log_debug(f"Converting audio: shape={audio_data.shape}, dtype={audio_data.dtype}, sr={sample_rate}")
            
            # Ensure audio is the right shape and type
            if len(audio_data.shape) > 1:
                audio_data = audio_data.flatten()
            
            # Convert float32 to int16 for WAV format
            if audio_data.dtype == np.float32:
                # Normalize and convert to int16
                audio_data = np.clip(audio_data, -1.0, 1.0)
                audio_data = (audio_data * 32767).astype(np.int16)
            elif audio_data.dtype != np.int16:
                # Convert other types to int16
                audio_data = audio_data.astype(np.int16)
            
            # Create WAV file in memory
            wav_buffer = io.BytesIO()
            
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 2 bytes per sample (int16)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(audio_data.tobytes())
            
            wav_buffer.seek(0)
            log_debug(f"Audio conversion successful - WAV size: {len(wav_buffer.getvalue())} bytes")
            return wav_buffer
            
        except Exception as e:
            log_error(f"Audio conversion error: {e}")
            print(f"❌ Audio conversion error: {e}")
            return None
    
    def transcribe_audio(self, audio_data: np.ndarray, sample_rate: int) -> str:
        """
        Transcribe audio data to text using Google Speech Recognition.
        
        Args:
            audio_data: Audio data as numpy array
            sample_rate: Sample rate of the audio
            
        Returns:
            Transcribed text, empty string if transcription fails
        """
        try:
            print("🔄 Converting speech to text (REAL transcription)...")
            log_info("Starting speech transcription")
            
            # Convert audio to WAV format
            wav_buffer = self.convert_audio_for_recognition(audio_data, sample_rate)
            if wav_buffer is None:
                return ""
            
            # Create AudioFile from buffer
            with sr.AudioFile(wav_buffer) as source:
                # Adjust for ambient noise if available
                try:
                    log_debug("Adjusting for ambient noise")
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                except Exception as e:
                    log_debug(f"Could not adjust for ambient noise: {e}")
                
                # Record the audio data
                audio = self.recognizer.record(source)
            
            print("🌐 Transcribing with Google Speech Recognition...")
            log_debug(f"Audio data size for recognition: {len(audio.get_wav_data())} bytes")
            
            # Perform speech recognition
            text = self.recognizer.recognize_google(audio, language=self.language)
            
            print("✅ Speech converted to text successfully!")
            log_info(f"Transcription successful: '{text}' (length: {len(text)} chars)")
            return text
            
        except sr.UnknownValueError:
            log_warning("Speech recognition could not understand audio")
            print("❌ Could not understand audio")
            return ""
            
        except sr.RequestError as e:
            log_error(f"Speech recognition service error: {e}")
            print(f"❌ Could not request results from Google Speech Recognition service; {e}")
            return ""
            
        except Exception as e:
            log_error(f"Unexpected transcription error: {e}")
            print(f"❌ Transcription error: {e}")
            return ""
    
    def transcribe_file(self, file_path: str) -> str:
        """
        Transcribe audio from a file.
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Transcribed text, empty string if transcription fails
        """
        try:
            log_info(f"Transcribing file: {file_path}")
            
            with sr.AudioFile(file_path) as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.record(source)
            
            # Perform recognition
            text = self.recognizer.recognize_google(audio, language=self.language)
            log_info(f"File transcription successful: '{text}'")
            return text
            
        except Exception as e:
            log_error(f"File transcription error: {e}")
            return ""
    
    def update_language(self, language: str) -> None:
        """
        Update the recognition language.
        
        Args:
            language: New language code (e.g., "en-US", "es-ES")
        """
        old_language = self.language
        self.language = language
        log_info(f"Language updated: {old_language} -> {language}")
    
    def update_recognition_settings(self, 
                                  energy_threshold: Optional[int] = None,
                                  pause_threshold: Optional[float] = None,
                                  phrase_threshold: Optional[float] = None) -> None:
        """
        Update speech recognition settings for better performance.
        
        Args:
            energy_threshold: Minimum audio energy to consider as speech
            pause_threshold: Seconds of silence to end a phrase  
            phrase_threshold: Minimum seconds of audio before considering as phrase
        """
        if energy_threshold is not None:
            self.recognizer.energy_threshold = energy_threshold
            log_debug(f"Energy threshold updated: {energy_threshold}")
        
        if pause_threshold is not None:
            self.recognizer.pause_threshold = pause_threshold
            log_debug(f"Pause threshold updated: {pause_threshold}")
        
        if phrase_threshold is not None:
            self.recognizer.phrase_threshold = phrase_threshold
            log_debug(f"Phrase threshold updated: {phrase_threshold}")
    
    def test_microphone(self, device_index: Optional[int] = None, duration: float = 5.0) -> str:
        """
        Test microphone by recording and transcribing audio.
        
        Args:
            device_index: Microphone device index
            duration: Recording duration in seconds
            
        Returns:
            Transcribed text from test recording
        """
        try:
            log_info(f"Testing microphone (device: {device_index}, duration: {duration}s)")
            print(f"🎤 Testing microphone for {duration} seconds...")
            
            mic = sr.Microphone(device_index=device_index)
            
            with mic as source:
                print("🔧 Calibrating microphone...")
                self.recognizer.adjust_for_ambient_noise(source)
                
                print("🎙️ Say something...")
                audio = self.recognizer.listen(source, timeout=duration, phrase_time_limit=duration)
            
            print("🔄 Processing test audio...")
            text = self.recognizer.recognize_google(audio, language=self.language)
            
            print(f"✅ Test successful! Heard: '{text}'")
            log_info(f"Microphone test successful: '{text}'")
            return text
            
        except Exception as e:
            log_error(f"Microphone test failed: {e}")
            print(f"❌ Microphone test failed: {e}")
            return ""


# Global speech transcriber instance
speech_transcriber = SpeechTranscriber()

# Convenience functions
def transcribe_speech(audio_data: np.ndarray, sample_rate: int) -> str:
    """
    Transcribe speech using the global transcriber.
    
    Args:
        audio_data: Audio data as numpy array
        sample_rate: Sample rate of the audio
        
    Returns:
        Transcribed text
    """
    return speech_transcriber.transcribe_audio(audio_data, sample_rate)

def set_recognition_language(language: str) -> None:
    """
    Set the recognition language for the global transcriber.
    
    Args:
        language: Language code (e.g., "en-US", "es-ES")
    """
    speech_transcriber.update_language(language)

def test_speech_recognition(device_index: Optional[int] = None, duration: float = 5.0) -> str:
    """
    Test speech recognition with the global transcriber.
    
    Args:
        device_index: Microphone device index
        duration: Test duration in seconds
        
    Returns:
        Transcribed text from test
    """
    return speech_transcriber.test_microphone(device_index, duration)