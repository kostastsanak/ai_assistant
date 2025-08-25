"""
Enhanced audio device detection and management for the Voice Assistant.
Handles automatic detection, user selection, and intelligent fallbacks.
"""

import sounddevice as sd
import json
import os
from typing import Optional, List, Tuple, Dict, Any
from logger import log_info, log_error, log_warning, log_debug
from config import PREFERRED_MIC_NAMES, PREFERRED_MIC_IDS


# Configuration file for storing user preferences
USER_PREFERENCES_FILE = "user_audio_preferences.json"


class AudioDeviceManager:
    """Enhanced audio device manager with intelligent selection."""
    
    def __init__(self):
        self.microphone_device_id: Optional[int] = None
        self.output_device_id: Optional[int] = None
        self.user_preferences = self._load_user_preferences()
    
    def _load_user_preferences(self) -> Dict[str, Any]:
        """Load user preferences from file."""
        try:
            if os.path.exists(USER_PREFERENCES_FILE):
                with open(USER_PREFERENCES_FILE, 'r') as f:
                    prefs = json.load(f)
                    log_info(f"Loaded user preferences: {prefs}")
                    return prefs
        except Exception as e:
            log_warning(f"Could not load user preferences: {e}")
        
        return {}
    
    def _save_user_preferences(self) -> None:
        """Save user preferences to file."""
        try:
            prefs = {
                'preferred_microphone_id': self.microphone_device_id,
                'preferred_microphone_name': self._get_device_name(self.microphone_device_id),
                'output_device_id': self.output_device_id
            }
            
            with open(USER_PREFERENCES_FILE, 'w') as f:
                json.dump(prefs, f, indent=2)
            log_info(f"Saved user preferences: {prefs}")
            
        except Exception as e:
            log_error(f"Could not save user preferences: {e}")
    
    def get_available_devices(self) -> List[Dict[str, Any]]:
        """Get list of all available audio devices."""
        try:
            devices = sd.query_devices()
            return [
                {
                    'id': i,
                    'name': device['name'],
                    'max_input_channels': device['max_input_channels'],
                    'max_output_channels': device['max_output_channels'],
                    'default_samplerate': device['default_samplerate'],
                    'hostapi': device['hostapi']
                }
                for i, device in enumerate(devices)
            ]
        except Exception as e:
            log_error(f"Error querying audio devices: {e}")
            return []
    
    def get_input_devices(self) -> List[Dict[str, Any]]:
        """Get list of available input devices (microphones)."""
        devices = self.get_available_devices()
        return [device for device in devices if device['max_input_channels'] > 0]
    
    def get_system_default_input(self) -> Optional[int]:
        """Get the system's default input device."""
        try:
            # Get system default input device
            default_device = sd.default.device
            if isinstance(default_device, (list, tuple)):
                default_input = default_device[0]
            else:
                default_input = default_device
            
            if default_input is not None:
                # Verify it's actually an input device
                device_info = sd.query_devices(default_input)
                if device_info['max_input_channels'] > 0:
                    log_info(f"System default input device: {default_input} ({device_info['name']})")
                    return default_input
            
            # If no default or not an input device, try to find first available input
            input_devices = self.get_input_devices()
            if input_devices:
                first_input = input_devices[0]['id']
                log_info(f"Using first available input device: {first_input}")
                return first_input
                
        except Exception as e:
            log_error(f"Error getting system default input: {e}")
        
        return None
    
    def test_microphone_device(self, device_id: int, duration: float = 1.0) -> Tuple[bool, str]:
        """
        Test if a microphone device actually works.
        
        Args:
            device_id: Device ID to test
            duration: Test duration in seconds
            
        Returns:
            Tuple of (success, message)
        """
        try:
            log_debug(f"Testing microphone device {device_id}")
            
            # Get device info first
            device_info = sd.query_devices(device_id)
            device_name = device_info['name']
            
            if device_info['max_input_channels'] <= 0:
                return False, f"Device {device_id} ({device_name}) is not an input device"
            
            # Try to record a short sample
            sample_rate = int(device_info['default_samplerate'])
            audio = sd.rec(
                int(sample_rate * duration), 
                samplerate=sample_rate, 
                channels=1, 
                device=device_id,
                dtype='float32'
            )
            sd.wait()
            
            # Check if we got actual audio data
            if audio is not None and len(audio) > 0:
                # Check if there's any signal (not just zeros)
                max_amplitude = abs(audio).max()
                if max_amplitude > 0.0001:  # Some minimal signal threshold
                    log_info(f"Microphone {device_id} ({device_name}) test successful")
                    return True, f"✅ Working - {device_name}"
                else:
                    return False, f"⚠️ No signal detected - {device_name}"
            else:
                return False, f"❌ No audio data - {device_name}"
                
        except Exception as e:
            device_name = self._get_device_name(device_id)
            log_debug(f"Microphone {device_id} test failed: {e}")
            return False, f"❌ Error: {device_name} - {str(e)}"
    
    def _get_device_name(self, device_id: Optional[int]) -> str:
        """Get device name safely."""
        if device_id is None:
            return "Unknown"
        try:
            return sd.query_devices(device_id)['name']
        except:
            return f"Device {device_id}"
    
    def find_working_microphone_ids(self, device_id: int) -> List[int]:
        """
        Find all working device IDs for a microphone.
        Some devices appear multiple times with different IDs.
        
        Args:
            device_id: Primary device ID
            
        Returns:
            List of working device IDs
        """
        working_ids = []
        device_name = self._get_device_name(device_id)
        
        # Test the primary ID first
        success, _ = self.test_microphone_device(device_id)
        if success:
            working_ids.append(device_id)
        
        # Look for other devices with similar names
        all_devices = self.get_input_devices()
        for device in all_devices:
            if device['id'] != device_id:
                # Check if it's the same device (similar name)
                if self._devices_are_similar(device_name, device['name']):
                    success, _ = self.test_microphone_device(device['id'])
                    if success:
                        working_ids.append(device['id'])
        
        log_info(f"Found {len(working_ids)} working IDs for {device_name}: {working_ids}")
        return working_ids
    
    def _devices_are_similar(self, name1: str, name2: str) -> bool:
        """Check if two device names refer to the same physical device."""
        name1_clean = name1.lower().strip()
        name2_clean = name2.lower().strip()
        
        # Exact match
        if name1_clean == name2_clean:
            return True
        
        # Check if one contains the other (accounting for driver variations)
        if name1_clean in name2_clean or name2_clean in name1_clean:
            return True
        
        # Check for common prefixes/suffixes that indicate same device
        common_indicators = ['microphone', 'mic', 'array', 'usb', 'webcam', 'camera']
        
        for indicator in common_indicators:
            if indicator in name1_clean and indicator in name2_clean:
                # Remove common words and compare
                clean1 = name1_clean.replace(indicator, '').strip()
                clean2 = name2_clean.replace(indicator, '').strip()
                if clean1 and clean2 and (clean1 in clean2 or clean2 in clean1):
                    return True
        
        return False
    
    def show_microphone_selection_menu(self) -> Optional[int]:
        """
        Display interactive microphone selection menu.
        
        Returns:
            Selected device ID or None if cancelled
        """
        input_devices = self.get_input_devices()
        
        if not input_devices:
            print("❌ No microphone devices found!")
            return None
        
        print("\n🎤 Available Microphones:")
        print("=" * 60)
        
        # Test all devices and show results
        working_devices = []
        for i, device in enumerate(input_devices):
            device_id = device['id']
            success, status = self.test_microphone_device(device_id, duration=0.5)
            
            print(f"{i+1:2d}. {status}")
            
            if success:
                working_devices.append((i+1, device_id, device['name']))
        
        if not working_devices:
            print("\n❌ No working microphones found!")
            return None
        
        print(f"\n✅ Found {len(working_devices)} working microphone(s)")
        print("\nSelect a microphone:")
        
        while True:
            try:
                choice = input(f"\nEnter choice (1-{len(input_devices)}) or 'q' to quit: ").strip()
                
                if choice.lower() == 'q':
                    return None
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(input_devices):
                    selected_device_id = input_devices[choice_num - 1]['id']
                    selected_name = input_devices[choice_num - 1]['name']
                    
                    # Test the selected device
                    success, _ = self.test_microphone_device(selected_device_id)
                    if success:
                        print(f"\n✅ Selected: {selected_name} (ID: {selected_device_id})")
                        return selected_device_id
                    else:
                        print(f"\n⚠️ Warning: {selected_name} may not work properly, but proceeding...")
                        return selected_device_id
                else:
                    print(f"Please enter a number between 1 and {len(input_devices)}")
                    
            except ValueError:
                print("Please enter a valid number or 'q' to quit")
            except KeyboardInterrupt:
                print("\n\nCancelled by user")
                return None
    
    def find_best_microphone(self, interactive: bool = True) -> Optional[int]:
        """
        Find the best microphone using intelligent selection.
        
        Args:
            interactive: Whether to show selection menu if needed
            
        Returns:
            Selected microphone device ID or None
        """
        print("🔍 Finding the best microphone...")
        
        # Step 1: Check if user has a saved preference
        saved_mic_id = self.user_preferences.get('preferred_microphone_id')
        if saved_mic_id is not None:
            print(f"📁 Found saved preference: Device {saved_mic_id}")
            success, message = self.test_microphone_device(saved_mic_id)
            if success:
                print(f"✅ Using saved microphone: {message}")
                self.microphone_device_id = saved_mic_id
                return saved_mic_id
            else:
                print(f"⚠️ Saved microphone not working: {message}")
        
        # Step 2: Try system default
        print("🔍 Checking system default microphone...")
        default_id = self.get_system_default_input()
        if default_id is not None:
            success, message = self.test_microphone_device(default_id)
            if success:
                print(f"✅ Using system default: {message}")
                self.microphone_device_id = default_id
                self._save_user_preferences()
                return default_id
            else:
                print(f"⚠️ System default not working: {message}")
        
        # Step 3: Try preferred names from config
        print("🔍 Checking preferred microphones from config...")
        devices = self.get_input_devices()
        
        for name_filter in PREFERRED_MIC_NAMES:
            for device in devices:
                if name_filter.lower() in device['name'].lower():
                    success, message = self.test_microphone_device(device['id'])
                    if success:
                        print(f"✅ Found preferred microphone: {message}")
                        self.microphone_device_id = device['id']
                        self._save_user_preferences()
                        return device['id']
        
        # Step 4: Try preferred IDs from config
        print("🔍 Checking preferred device IDs from config...")
        for device_id in PREFERRED_MIC_IDS:
            try:
                success, message = self.test_microphone_device(device_id)
                if success:
                    print(f"✅ Found working device ID: {message}")
                    self.microphone_device_id = device_id
                    self._save_user_preferences()
                    return device_id
            except:
                continue
        
        # Step 5: Try first working microphone
        print("🔍 Searching for any working microphone...")
        for device in devices:
            success, message = self.test_microphone_device(device['id'])
            if success:
                print(f"✅ Found working microphone: {message}")
                self.microphone_device_id = device['id']
                self._save_user_preferences()
                return device['id']
        
        # Step 6: Interactive selection if enabled
        if interactive:
            print("\n🎤 No working microphone found automatically...")
            print("Would you like to manually select a microphone?")
            
            choice = input("Show microphone selection menu? (Y/n): ").strip().lower()
            if choice != 'n':
                selected_id = self.show_microphone_selection_menu()
                if selected_id is not None:
                    self.microphone_device_id = selected_id
                    self._save_user_preferences()
                    return selected_id
        
        print("❌ No working microphone found!")
        return None
    
    def get_microphone_fallback_ids(self) -> List[int]:
        """
        Get list of fallback device IDs for the selected microphone.
        
        Returns:
            List of device IDs that might work for the same microphone
        """
        if self.microphone_device_id is None:
            return []
        
        return self.find_working_microphone_ids(self.microphone_device_id)
    
    def configure_default_devices(self) -> bool:
        """Configure default input and output devices."""
        try:
            print("🔧 Configuring audio devices...")
            log_info("Configuring default audio devices")
            
            if self.microphone_device_id is None:
                log_error("No microphone device set")
                return False
            
            # Find output device if not set
            if self.output_device_id is None:
                output_devices = [d for d in self.get_available_devices() if d['max_output_channels'] > 0]
                if output_devices:
                    self.output_device_id = output_devices[0]['id']
            
            # Set default devices
            sd.default.device = [self.microphone_device_id, self.output_device_id]
            
            print(f"✅ Set input device: {self.microphone_device_id} ({self._get_device_name(self.microphone_device_id)})")
            if self.output_device_id:
                print(f"✅ Set output device: {self.output_device_id} ({self._get_device_name(self.output_device_id)})")
            
            log_info(f"Configured devices - Input: {self.microphone_device_id}, Output: {self.output_device_id}")
            return True
            
        except Exception as e:
            log_error(f"Device configuration failed: {e}")
            print(f"⚠️ Device configuration warning: {e}")
            return False
    
    def reset_preferences(self) -> None:
        """Reset user preferences (for testing/debugging)."""
        try:
            if os.path.exists(USER_PREFERENCES_FILE):
                os.remove(USER_PREFERENCES_FILE)
            self.user_preferences = {}
            print("✅ User preferences reset")
            log_info("User preferences reset")
        except Exception as e:
            print(f"⚠️ Could not reset preferences: {e}")
            log_error(f"Could not reset preferences: {e}")


# Global device manager instance
device_manager = AudioDeviceManager()

# Convenience functions
def find_microphone(interactive: bool = True) -> Optional[int]:
    """Find best microphone using intelligent selection."""
    return device_manager.find_best_microphone(interactive)

def get_microphone_fallback_ids() -> List[int]:
    """Get fallback device IDs for selected microphone."""
    return device_manager.get_microphone_fallback_ids()

def configure_devices() -> bool:
    """Configure default devices using global device manager."""
    return device_manager.configure_default_devices()

def get_microphone_device_id() -> Optional[int]:
    """Get the current microphone device ID."""
    return device_manager.microphone_device_id

def reset_audio_preferences() -> None:
    """Reset saved audio preferences."""
    device_manager.reset_preferences()

def show_microphone_menu() -> Optional[int]:
    """Show interactive microphone selection menu."""
    return device_manager.show_microphone_selection_menu()