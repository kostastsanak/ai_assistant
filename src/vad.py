"""
Voice Activity Detection (VAD) for the Voice Assistant.
Implements smart speech detection with configurable thresholds.
"""

import numpy as np
from typing import Optional
from logger import log_debug, log_info
from config import (
    BASE_THRESHOLD, VAD_WARMUP_FRAMES, VAD_SPEECH_THRESHOLD_MULTIPLIER,
    VAD_MIN_CONSECUTIVE_SPEECH, VAD_MIN_CONSECUTIVE_SILENCE
)


class SmartVAD:
    """
    Smart Voice Activity Detection system.
    
    Detects when speech starts and stops using volume analysis
    with configurable thresholds and consecutive frame counting.
    """
    
    def __init__(self, base_threshold: float = BASE_THRESHOLD):
        """
        Initialize VAD with configurable threshold.
        
        Args:
            base_threshold: Base volume threshold for speech detection
        """
        self.base_threshold = base_threshold
        self.speech_detected = False
        self.consecutive_speech = 0
        self.consecutive_silence = 0
        self.frames_since_start = 0
        
        # Derived thresholds
        self.speech_threshold = base_threshold * VAD_SPEECH_THRESHOLD_MULTIPLIER
        
        log_info(f"VAD initialized - base_threshold: {base_threshold}, speech_threshold: {self.speech_threshold}")
    
    def reset(self) -> None:
        """Reset VAD state for new recording session."""
        self.speech_detected = False
        self.consecutive_speech = 0
        self.consecutive_silence = 0
        self.frames_since_start = 0
        log_debug("VAD state reset")
    
    def calculate_volume(self, audio_data: np.ndarray) -> float:
        """
        Calculate RMS volume of audio data.
        
        Args:
            audio_data: Input audio as numpy array
            
        Returns:
            RMS volume as float
        """
        if audio_data.size == 0:
            return 0.0
        return float(np.sqrt(np.mean(audio_data**2)))
    
    def is_speech_detected(self, volume: float) -> bool:
        """
        Determine if current volume indicates speech.
        
        Args:
            volume: Current audio volume (RMS)
            
        Returns:
            True if speech is detected, False otherwise
        """
        self.frames_since_start += 1
        
        # Warmup period - ignore initial frames to avoid false positives
        if self.frames_since_start < VAD_WARMUP_FRAMES:
            return False
        
        # Check if volume exceeds speech threshold
        if volume > self.speech_threshold:
            self.consecutive_speech += 1
            self.consecutive_silence = 0
            
            # Require minimum consecutive speech frames
            if self.consecutive_speech >= VAD_MIN_CONSECUTIVE_SPEECH:
                if not self.speech_detected:
                    log_info(f"Speech detected - volume: {volume:.4f}, threshold: {self.speech_threshold:.4f}")
                self.speech_detected = True
        else:
            self.consecutive_silence += 1
            self.consecutive_speech = 0
        
        return self.speech_detected
    
    def should_stop_recording(self, volume: float) -> bool:
        """
        Determine if recording should stop based on silence detection.
        
        Args:
            volume: Current audio volume (RMS)
            
        Returns:
            True if recording should stop, False otherwise
        """
        if not self.speech_detected:
            return False
        
        # Check for silence after speech
        if volume < self.base_threshold:
            self.consecutive_silence += 1
            
            # Stop recording after sufficient consecutive silence
            if self.consecutive_silence >= VAD_MIN_CONSECUTIVE_SILENCE:
                log_info(f"Silence detected - stopping recording (silence frames: {self.consecutive_silence})")
                return True
        else:
            # Reset silence counter if we detect audio again
            self.consecutive_silence = 0
        
        return False
    
    def get_state_info(self) -> dict:
        """
        Get current VAD state information for debugging.
        
        Returns:
            Dictionary with current VAD state
        """
        return {
            'speech_detected': self.speech_detected,
            'consecutive_speech': self.consecutive_speech,
            'consecutive_silence': self.consecutive_silence,
            'frames_since_start': self.frames_since_start,
            'base_threshold': self.base_threshold,
            'speech_threshold': self.speech_threshold
        }
    
    def update_threshold(self, new_threshold: float) -> None:
        """
        Update the base threshold and recalculate derived thresholds.
        
        Args:
            new_threshold: New base threshold value
        """
        old_threshold = self.base_threshold
        self.base_threshold = new_threshold
        self.speech_threshold = new_threshold * VAD_SPEECH_THRESHOLD_MULTIPLIER
        
        log_info(f"VAD threshold updated: {old_threshold:.4f} -> {new_threshold:.4f}")
        log_info(f"Speech threshold updated to: {self.speech_threshold:.4f}")


class AdaptiveVAD(SmartVAD):
    """
    Adaptive VAD that adjusts thresholds based on background noise.
    
    Inherits from SmartVAD and adds noise floor estimation.
    """
    
    def __init__(self, base_threshold: float = BASE_THRESHOLD, adaptation_rate: float = 0.1):
        """
        Initialize adaptive VAD.
        
        Args:
            base_threshold: Initial base threshold
            adaptation_rate: Rate of threshold adaptation (0.0 to 1.0)
        """
        super().__init__(base_threshold)
        self.adaptation_rate = adaptation_rate
        self.noise_floor = base_threshold
        self.volume_history = []
        self.max_history_length = 100
        
        log_info(f"Adaptive VAD initialized - adaptation_rate: {adaptation_rate}")
    
    def update_noise_floor(self, volume: float) -> None:
        """
        Update noise floor estimation based on recent volumes.
        
        Args:
            volume: Current volume to add to history
        """
        self.volume_history.append(volume)
        
        # Keep only recent history
        if len(self.volume_history) > self.max_history_length:
            self.volume_history.pop(0)
        
        # Update noise floor if we have enough history
        if len(self.volume_history) >= 10:
            # Use 25th percentile as noise floor estimate
            noise_estimate = np.percentile(self.volume_history, 25)
            
            # Adapt noise floor gradually
            self.noise_floor = (
                self.noise_floor * (1 - self.adaptation_rate) + 
                noise_estimate * self.adaptation_rate
            )
            
            # Update thresholds based on new noise floor
            adaptive_threshold = max(self.noise_floor * 1.5, BASE_THRESHOLD)
            if abs(adaptive_threshold - self.base_threshold) > 0.001:
                self.update_threshold(adaptive_threshold)
    
    def is_speech_detected(self, volume: float) -> bool:
        """
        Detect speech with adaptive thresholds.
        
        Args:
            volume: Current audio volume
            
        Returns:
            True if speech detected, False otherwise
        """
        # Update noise floor before detection
        if not self.speech_detected:  # Only adapt during non-speech periods
            self.update_noise_floor(volume)
        
        return super().is_speech_detected(volume)


# Factory function for creating VAD instances
def create_vad(vad_type: str = "smart", base_threshold: Optional[float] = None) -> SmartVAD:
    """
    Create a VAD instance of the specified type.
    
    Args:
        vad_type: Type of VAD to create ('smart' or 'adaptive')
        base_threshold: Base threshold for detection
        
    Returns:
        VAD instance
    """
    threshold = base_threshold or BASE_THRESHOLD
    
    if vad_type.lower() == "adaptive":
        return AdaptiveVAD(threshold)
    else:
        return SmartVAD(threshold)