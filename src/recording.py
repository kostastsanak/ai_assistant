"""
Audio recording functionality for the Voice Assistant.
Handles real-time audio capture with Voice Activity Detection.
"""

import sounddevice as sd
import numpy as np
import time
import threading
import queue
from typing import Optional, Tuple, Callable
from logger import log_info, log_error, log_debug, log_warning
from vad import SmartVAD
from config import (
    SAMPLE_RATE, CHANNELS, BLOCKSIZE, AUDIO_DTYPE,
    MAX_RECORDING_TIME, MIN_SPEECH_DURATION
)


class AudioRecorder:
    """
    Real-time audio recorder with Voice Activity Detection.
    
    Handles microphone input, VAD processing, and audio buffering
    for the voice assistant.
    """
    
    def __init__(self, device_id: Optional[int] = None):
        """
        Initialize the audio recorder.
        
        Args:
            device_id: Specific device ID to use, None for default
        """
        self.device_id = device_id
        self.device_sample_rate: Optional[int] = None
        self.is_recording = False
        self.audio_buffer = []
        self.recording_complete = False
        
        log_info(f"AudioRecorder initialized with device_id: {device_id}")
    
    def _get_device_info(self) -> bool:
        """
        Get device information and sample rate.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.device_id is not None:
                device_info = sd.query_devices(self.device_id)
                self.device_sample_rate = int(device_info['default_samplerate'])
                log_info(f"Device {self.device_id} sample rate: {self.device_sample_rate} Hz")
                print(f"🔧 Device: {self.device_id}, Sample Rate: {self.device_sample_rate}")
                return True
            else:
                # Use default sample rate
                self.device_sample_rate = SAMPLE_RATE
                log_info(f"Using default sample rate: {self.device_sample_rate} Hz")
                return True
                
        except Exception as e:
            log_error(f"Error getting device info: {e}")
            print(f"❌ Microphone setup error: {e}")
            return False
    
    def record_audio(
        self, 
        audio_queue: queue.Queue, 
        stop_event: threading.Event, 
        vad_detector: SmartVAD
    ) -> None:
        """
        Record audio with Voice Activity Detection.
        
        Args:
            audio_queue: Queue to put recorded audio
            stop_event: Event to signal recording stop
            vad_detector: VAD instance for speech detection
        """
        if not self._get_device_info():
            audio_queue.put(("ERROR", 0))
            return
        
        # Reset recorder state
        self.audio_buffer = []
        self.recording_complete = False
        self.is_recording = False
        
        # Recording state
        speech_start_time = None
        recording_start_time = time.time()
        ready_announced = False
        
        log_info("Starting audio recording session")
        
        def audio_callback(indata, frames, time_info, status):
            """Callback function for audio stream."""
            nonlocal speech_start_time, ready_announced
            
            if self.recording_complete or stop_event.is_set():
                return
            
            current_time = time.time()
            
            # Announce ready state after initial delay
            if not ready_announced and (current_time - recording_start_time) > 2.0:
                print("🎯 Ready - speak now!")
                ready_announced = True
                log_debug("Recording ready state announced")
            
            # Check for recording timeout
            if current_time - recording_start_time > MAX_RECORDING_TIME:
                print("⏰ Recording timeout - stopping")
                log_info(f"Recording timeout reached ({MAX_RECORDING_TIME}s)")
                self._finalize_recording(audio_queue)
                return
            
            # Process audio frame
            try:
                # Calculate volume and detect speech
                volume = vad_detector.calculate_volume(indata)
                is_speech = vad_detector.is_speech_detected(volume)
                
                # Buffer audio data
                self.audio_buffer.append(indata.copy())
                
                # Track speech start
                if is_speech and speech_start_time is None:
                    speech_start_time = current_time
                    print("🎤 Recording your speech...")
                    log_info("Speech detection started")
                
                # Check for recording completion
                if speech_start_time is not None:
                    should_stop = vad_detector.should_stop_recording(volume)
                    speech_duration = current_time - speech_start_time
                    
                    # Stop conditions: silence detected or max speech duration
                    if should_stop or speech_duration >= 5.0:
                        if speech_duration >= MIN_SPEECH_DURATION:
                            print(f"🎬 Recording complete ({speech_duration:.1f}s)")
                            log_info(f"Recording completed - duration: {speech_duration:.1f}s")
                            self._finalize_recording(audio_queue)
                        else:
                            log_debug(f"Speech too short ({speech_duration:.1f}s), continuing...")
            
            except Exception as e:
                log_error(f"Error in audio callback: {e}")
                self.recording_complete = True
        
        # Start audio stream
        try:
            print("🎙️ Starting audio stream...")
            log_info("Starting audio input stream")
            
            stream_params = {
                'callback': audio_callback,
                'channels': CHANNELS,
                'samplerate': self.device_sample_rate,
                'blocksize': BLOCKSIZE,
                'dtype': AUDIO_DTYPE
            }
            
            if self.device_id is not None:
                stream_params['device'] = self.device_id
            
            stream = sd.InputStream(**stream_params)
            
            with stream:
                print("👂 Listening... (wait for 'Ready' message)")
                self.is_recording = True
                
                # Wait for recording completion
                start_time = time.time()
                while not self.recording_complete and not stop_event.is_set():
                    time.sleep(0.1)
                    
                    # Safety timeout
                    if time.time() - start_time > MAX_RECORDING_TIME + 2:
                        print("🚨 Safety timeout reached!")
                        log_warning("Safety timeout reached")
                        break
            
            self.is_recording = False
            print("🏁 Audio stream closed successfully!")
            log_info("Audio recording session completed")
            
        except Exception as e:
            log_error(f"Audio recording error: {e}")
            print(f"❌ Recording error: {e}")
            audio_queue.put(("ERROR", 0))
            self.is_recording = False
    
    def _finalize_recording(self, audio_queue: queue.Queue) -> None:
        """
        Finalize recording and put audio data in queue.
        
        Args:
            audio_queue: Queue to put the final audio data
        """
        if self.recording_complete:
            return
        
        self.recording_complete = True
        
        if not self.audio_buffer:
            log_warning("No audio data recorded")
            audio_queue.put(("ERROR", 0))
            return
        
        try:
            print("📦 Processing audio buffer...")
            log_debug(f"Processing {len(self.audio_buffer)} audio chunks")
            
            # Concatenate all audio chunks
            full_audio = np.concatenate(self.audio_buffer, axis=0)
            
            print(f"✅ Audio processed: shape {full_audio.shape}")
            log_info(f"Audio processing complete - shape: {full_audio.shape}, samples: {len(full_audio)}")
            
            # Put in queue
            print("📤 Putting audio in queue...")
            audio_queue.put((full_audio, self.device_sample_rate))
            print("✅ Audio successfully queued!")
            log_debug("Audio data queued successfully")
            
        except Exception as e:
            log_error(f"Error processing audio buffer: {e}")
            print(f"❌ Error processing audio: {e}")
            audio_queue.put(("ERROR", 0))
    
    def stop_recording(self) -> None:
        """Stop the current recording session."""
        if self.is_recording:
            self.recording_complete = True
            log_info("Recording stop requested")


class RecordingSession:
    """
    High-level interface for managing a complete recording session.
    
    Combines AudioRecorder, VAD, and thread management.
    """
    
    def __init__(self, device_id: Optional[int] = None, vad_threshold: Optional[float] = None):
        """
        Initialize recording session.
        
        Args:
            device_id: Audio device ID to use
            vad_threshold: Custom VAD threshold
        """
        self.recorder = AudioRecorder(device_id)
        self.vad_detector = SmartVAD(vad_threshold) if vad_threshold else SmartVAD()
        self.audio_queue = queue.Queue()
        self.stop_event = threading.Event()
        self.recording_thread: Optional[threading.Thread] = None
        
        log_info(f"RecordingSession initialized - device: {device_id}")
    
    def start_recording(self, timeout: Optional[float] = None) -> None:
        """
        Start recording in a separate thread.
        
        Args:
            timeout: Optional timeout for recording
        """
        if self.recording_thread and self.recording_thread.is_alive():
            log_warning("Recording already in progress")
            return
        
        # Reset state
        self.stop_event.clear()
        self.vad_detector.reset()
        
        # Start recording thread
        self.recording_thread = threading.Thread(
            target=self.recorder.record_audio,
            args=(self.audio_queue, self.stop_event, self.vad_detector),
            daemon=True
        )
        
        print("🎙️ Starting recording...")
        log_info("Starting recording thread")
        self.recording_thread.start()
    
    def wait_for_completion(self, timeout: Optional[float] = None) -> None:
        """
        Wait for recording to complete.
        
        Args:
            timeout: Maximum time to wait
        """
        if self.recording_thread:
            self.recording_thread.join(timeout=timeout)
            
            if self.recording_thread.is_alive():
                log_warning("Recording thread still alive after timeout")
                print("⚠️ Recording thread still alive - continuing anyway")
    
    def get_recorded_audio(self, timeout: float = 2.0) -> Optional[Tuple[np.ndarray, int]]:
        """
        Get the recorded audio data.
        
        Args:
            timeout: Timeout for getting audio from queue
            
        Returns:
            Tuple of (audio_data, sample_rate) or None if error/timeout
        """
        try:
            print("📦 Getting recorded audio...")
            audio_result = self.audio_queue.get(timeout=timeout)
            print("✅ Audio retrieved from queue!")
            
            if isinstance(audio_result[0], str) and audio_result[0] == "ERROR":
                log_error("Audio processing error detected")
                print("❌ Audio processing error detected")
                return None
            
            audio_data, sample_rate = audio_result
            log_info(f"Retrieved audio: {type(audio_data)}, shape: {getattr(audio_data, 'shape', 'no shape')}")
            print(f"📊 Audio info: {type(audio_data)}, shape: {getattr(audio_data, 'shape', 'no shape')}")
            
            return audio_data, sample_rate
            
        except queue.Empty:
            log_warning("Audio queue timeout")
            print("⚠️ No audio captured - trying again...")
            return None
        except Exception as e:
            log_error(f"Error getting recorded audio: {e}")
            return None
    
    def stop_recording(self) -> None:
        """Stop the recording session."""
        self.stop_event.set()
        self.recorder.stop_recording()
        log_info("Recording session stopped")


# Convenience function for simple recording
def record_with_vad(
    device_id: Optional[int] = None,
    vad_threshold: Optional[float] = None,
    timeout: Optional[float] = None
) -> Optional[Tuple[np.ndarray, int]]:
    """
    Simple function to record audio with VAD.
    
    Args:
        device_id: Audio device ID
        vad_threshold: VAD threshold
        timeout: Recording timeout
        
    Returns:
        Tuple of (audio_data, sample_rate) or None
    """
    session = RecordingSession(device_id, vad_threshold)
    session.start_recording(timeout)
    session.wait_for_completion(timeout or MAX_RECORDING_TIME + 3)
    return session.get_recorded_audio()