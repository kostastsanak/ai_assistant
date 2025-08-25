"""
Updated main assistant with intelligent microphone selection.
"""

import sys
import signal
import threading
import time
import warnings
from typing import Optional

# Suppress warnings
warnings.filterwarnings("ignore")

# Import all components - UPDATED
from config import CONSOLE_WIDTH, CONVERSATION_PAUSE, MAX_RECORDING_TIME
from logger import log_info, log_error, log_warning, get_logger
from audio_devices import device_manager  # UPDATED: Using enhanced version
from vad import create_vad
from recording import RecordingSession
from speech_transcription import transcribe_speech
from text_to_speech import initialize_tts, speak_text
from ai_model import initialize_ai, generate_ai_response


class VoiceAssistant:
    """
    Main Voice Assistant class with intelligent microphone selection.
    """
    
    def __init__(self):
        """Initialize the voice assistant."""
        self.is_running = False
        self.stop_event = threading.Event()
        self.conversation_count = 0
        self.microphone_device_id: Optional[int] = None
        self.microphone_fallback_ids: List[int] = []
        
        log_info("VoiceAssistant initialized")
        
        # Set up signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        print("\n👋 Shutting down...")
        log_info(f"Received signal {signum}, shutting down")
        self.stop()
        sys.exit(0)
    
    def initialize(self, interactive: bool = True) -> bool:
        """
        Initialize all components of the voice assistant.
        
        Args:
            interactive: Whether to allow interactive microphone selection
            
        Returns:
            True if initialization successful, False otherwise
        """
        print("🚀 INTELLIGENT Voice Assistant Starting...")
        print("=" * CONSOLE_WIDTH)
        log_info("Starting voice assistant initialization")
        
        # Step 1: Find and configure microphone with intelligent selection
        if not self._setup_audio_devices(interactive):
            return False
        
        # Step 2: Initialize TTS system
        if not self._setup_tts():
            return False
        
        # Step 3: Initialize AI model
        if not self._setup_ai():
            return False
        
        # All systems ready
        self._print_ready_message()
        return True
    
    def _setup_audio_devices(self, interactive: bool = True) -> bool:
        """Set up audio devices with intelligent selection."""
        log_info("Setting up audio devices with intelligent selection")
        
        # Use the enhanced microphone finding system
        self.microphone_device_id = device_manager.find_best_microphone(interactive)
        
        if self.microphone_device_id is None:
            print("❌ No working microphone detected. Exiting.")
            log_error("No microphone found")
            return False
        
        # Get fallback IDs for the selected microphone
        self.microphone_fallback_ids = device_manager.get_microphone_fallback_ids()
        
        if len(self.microphone_fallback_ids) > 1:
            print(f"📋 Found {len(self.microphone_fallback_ids)} device IDs for this microphone: {self.microphone_fallback_ids}")
            log_info(f"Microphone fallback IDs: {self.microphone_fallback_ids}")
        
        # Configure default devices
        if not device_manager.configure_default_devices():
            log_warning("Device configuration failed, but continuing")
        
        return True
    
    def _setup_tts(self) -> bool:
        """Set up text-to-speech system."""
        log_info("Setting up TTS system")
        
        # Try to install pyttsx3 if not available
        try:
            import pyttsx3
            print("✅ pyttsx3 is available as TTS fallback")
        except ImportError:
            print("⚠️ pyttsx3 not installed. Installing...")
            import subprocess
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "pyttsx3"])
                print("✅ pyttsx3 installed successfully")
            except Exception as e:
                log_error(f"Failed to install pyttsx3: {e}")
                print("❌ Failed to install pyttsx3")
                return False
        
        # Initialize TTS engines
        if not initialize_tts():
            print("❌ TTS initialization failed")
            log_error("TTS initialization failed")
            return False
        
        return True
    
    def _setup_ai(self) -> bool:
        """Set up AI model connection."""
        log_info("Setting up AI model")
        
        if not initialize_ai():
            print("❌ AI model connection failed")
            log_error("AI initialization failed")
            return False
        
        return True
    
    def _print_ready_message(self) -> None:
        """Print the ready message to console."""
        print("\n" + "=" * CONSOLE_WIDTH)
        print("🎉 INTELLIGENT VOICE ASSISTANT READY!")
        print("=" * CONSOLE_WIDTH)
        print("✅ INTELLIGENT microphone detection & selection")
        print("✅ REAL speech transcription (Google)")
        print("✅ RELIABLE TTS (Coqui + pyttsx3 fallback)")
        print("✅ No more hanging or download issues")
        print("✅ Waits for speech to finish before next turn")
        print("\n💬 Just start speaking after you see 'Ready'!")
        print("🛑 Press Ctrl+C to quit")
        print("=" * CONSOLE_WIDTH + "\n")
        
        log_info("Voice assistant ready and waiting for user input")
    
    def run(self, interactive: bool = True) -> None:
        """
        Run the main voice assistant loop.
        
        Args:
            interactive: Whether to allow interactive microphone selection
        """
        if not self.initialize(interactive):
            log_error("Failed to initialize voice assistant")
            return
        
        self.is_running = True
        
        try:
            while not self.stop_event.is_set():
                self.conversation_count += 1
                
                if not self._handle_conversation():
                    # If conversation failed, wait a bit before trying again
                    time.sleep(0.5)
                    continue
                
                # Small pause between conversations
                time.sleep(CONVERSATION_PAUSE)
        
        except KeyboardInterrupt:
            print("\n👋 Shutting down...")
        except Exception as e:
            log_error(f"Unexpected error in main loop: {e}")
            print(f"❌ Unexpected error: {e}")
        finally:
            self.stop()
    
    def _handle_conversation(self) -> bool:
        """Handle a single conversation cycle."""
        print(f"\n{'='*20} Conversation {self.conversation_count} {'='*20}")
        log_info(f"Starting conversation {self.conversation_count}")
        
        # Step 1: Record audio
        audio_data = self._record_user_speech()
        if audio_data is None:
            return False
        
        # Step 2: Transcribe speech
        user_text = self._transcribe_speech(audio_data)
        if not user_text:
            return False
        
        # Step 3: Generate AI response
        ai_response = self._generate_ai_response(user_text)
        if not ai_response:
            return False
        
        # Step 4: Speak response
        success = self._speak_response(ai_response)
        
        if success:
            print("🎉 Turn complete - ready for next conversation!")
            log_info("Conversation completed successfully")
        else:
            print("⚠️ Speech synthesis failed, but continuing...")
            log_warning("Speech synthesis failed")
        
        return True
    
    def _record_user_speech(self) -> Optional[tuple]:
        """Record user speech using VAD with fallback device support."""
        # Try primary device first
        result = self._try_recording_with_device(self.microphone_device_id)
        if result is not None:
            return result
        
        # Try fallback devices if primary fails
        for fallback_id in self.microphone_fallback_ids:
            if fallback_id != self.microphone_device_id:
                print(f"⚠️ Trying fallback microphone device {fallback_id}...")
                log_info(f"Trying fallback device {fallback_id}")
                
                result = self._try_recording_with_device(fallback_id)
                if result is not None:
                    print(f"✅ Fallback device {fallback_id} worked!")
                    # Update primary device for future use
                    self.microphone_device_id = fallback_id
                    device_manager.microphone_device_id = fallback_id
                    device_manager._save_user_preferences()
                    return result
        
        print("❌ All microphone devices failed!")
        log_error("All microphone devices failed")
        return None
    
    def _try_recording_with_device(self, device_id: int) -> Optional[tuple]:
        """Try recording with a specific device."""
        try:
            # Create recording session with VAD
            vad_detector = create_vad("smart")
            recording_session = RecordingSession(
                device_id=device_id,
                vad_threshold=None  # Use default
            )
            
            # Start recording
            recording_session.start_recording()
            
            # Wait for completion
            recording_session.wait_for_completion(timeout=MAX_RECORDING_TIME + 3)
            
            # Check for stop signal
            if self.stop_event.is_set():
                return None
            
            # Get recorded audio
            audio_result = recording_session.get_recorded_audio()
            
            if audio_result is None:
                log_warning(f"No audio captured from device {device_id}")
                return None
            
            return audio_result
            
        except Exception as e:
            log_error(f"Error recording with device {device_id}: {e}")
            print(f"❌ Recording error with device {device_id}: {e}")
            return None
    
    def _transcribe_speech(self, audio_data: tuple) -> str:
        """Transcribe recorded speech to text."""
        try:
            audio_array, sample_rate = audio_data
            
            # Transcribe using Google Speech Recognition
            user_text = transcribe_speech(audio_array, sample_rate)
            
            if not user_text.strip():
                print("⚠️ No speech detected, please try again...\n")
                log_warning("No speech detected in transcription")
                return ""
            
            print(f"\n🗨️ You said: \"{user_text}\"")
            log_info(f"Transcribed user speech: '{user_text}'")
            return user_text
            
        except Exception as e:
            log_error(f"Error transcribing speech: {e}")
            print(f"❌ Transcription error: {e}")
            return ""
    
    def _generate_ai_response(self, user_text: str) -> str:
        """Generate AI response for user input."""
        try:
            # Generate AI response
            ai_response = generate_ai_response(user_text)
            
            if not ai_response.strip():
                print("⚠️ No AI response - trying again...\n")
                log_warning("AI generated empty response")
                return ""
            
            log_info(f"Generated AI response: '{ai_response[:100]}...'")
            return ai_response
            
        except Exception as e:
            log_error(f"Error generating AI response: {e}")
            print(f"❌ AI error: {e}")
            return ""
    
    def _speak_response(self, ai_response: str) -> bool:
        """Speak the AI response using TTS."""
        try:
            print("🔊 Starting speech synthesis...")
            log_info("Starting TTS synthesis")
            
            # Create interrupt event for stopping speech if needed
            interrupt_event = threading.Event()
            
            # Speak the response
            success = speak_text(ai_response, interrupt_event)
            
            if success:
                log_info("TTS synthesis completed successfully")
            else:
                log_warning("TTS synthesis failed")
            
            return success
            
        except Exception as e:
            log_error(f"Error in speech synthesis: {e}")
            print(f"❌ TTS error: {e}")
            return False
    
    def stop(self) -> None:
        """Stop the voice assistant gracefully."""
        if self.is_running:
            log_info("Stopping voice assistant")
            self.stop_event.set()
            self.is_running = False
    
    def get_stats(self) -> dict:
        """Get voice assistant statistics."""
        return {
            'is_running': self.is_running,
            'conversation_count': self.conversation_count,
            'microphone_device_id': self.microphone_device_id,
            'microphone_fallback_ids': self.microphone_fallback_ids,
            'stop_event_set': self.stop_event.is_set()
        }


def main():
    """Main entry point for the voice assistant."""
    try:
        # Check for command line arguments
        interactive = True
        if len(sys.argv) > 1:
            if sys.argv[1] in ['--no-interactive', '--auto']:
                interactive = False
                print("🤖 Running in non-interactive mode (auto microphone selection)")
        
        # Create and run voice assistant
        assistant = VoiceAssistant()
        assistant.run(interactive)
        
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        log_error(f"Fatal error in main: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

def print_version_info():
    """Print version and component information."""
    print("🎙️ Intelligent Modular Voice Assistant")
    print("=" * 50)
    print("Components:")
    print("  • Intelligent Audio Detection: Auto + manual microphone selection")
    print("  • Advanced VAD: Smart Voice Activity Detection")
    print("  • Recording: Real-time audio capture with fallbacks")
    print("  • Speech Transcription: Google Speech-to-Text")
    print("  • AI Model: Ollama integration")
    print("  • TTS: Coqui TTS + pyttsx3 fallback")
    print("  • Logger: Centralized logging system")
    print("=" * 50)
    print("\nUsage:")
    print("  python assistant.py                    # Interactive mode (default)")
    print("  python assistant.py --auto             # Auto-detect mode")
    print("  python assistant.py --version          # Show this information")

if __name__ == "__main__":
    # Check for version flag
    if len(sys.argv) > 1 and sys.argv[1] in ['--version', '-v']:
        print_version_info()
        sys.exit(0)
    
    # Run the main application
    main()