# Microphone Selection Tool
# Quick utility to test and select microphones

import sys
import os
sys.path.append('..')  # Add parent directory to path

from src.audio_devices import device_manager, reset_audio_preferences, show_microphone_menu

def main():
    print("🎤 Microphone Selection & Testing Tool")
    print("=" * 50)
    
    while True:
        print("\nOptions:")
        print("1. 🔍 Show current microphone selection")
        print("2. 🎤 Test & select microphones")
        print("3. 🔄 Reset saved preferences")
        print("4. 📋 Show all available devices")
        print("5. 🚀 Find best microphone (auto)")
        print("6. ❌ Exit")
        
        choice = input("\nSelect option (1-6): ").strip()
        
        if choice == '1':
            show_current_selection()
        elif choice == '2':
            manual_selection()
        elif choice == '3':
            reset_preferences()
        elif choice == '4':
            show_all_devices()
        elif choice == '5':
            auto_selection()
        elif choice == '6':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please select 1-6.")

def show_current_selection():
    """Show current microphone selection."""
    print("\n📍 Current Microphone Selection:")
    print("-" * 30)
    
    current_id = device_manager.microphone_device_id
    if current_id is not None:
        device_name = device_manager._get_device_name(current_id)
        print(f"Selected: Device {current_id} - {device_name}")
        
        # Test if it still works
        success, message = device_manager.test_microphone_device(current_id)
        if success:
            print(f"Status: {message}")
        else:
            print(f"⚠️ Warning: {message}")
        
        # Show fallback IDs
        fallback_ids = device_manager.get_microphone_fallback_ids()
        if len(fallback_ids) > 1:
            print(f"Fallback IDs: {fallback_ids}")
    else:
        print("❌ No microphone selected")
    
    # Show saved preferences
    prefs = device_manager.user_preferences
    if prefs:
        print(f"\nSaved preferences:")
        for key, value in prefs.items():
            print(f"  {key}: {value}")

def manual_selection():
    """Manual microphone selection."""
    print("\n🎤 Manual Microphone Selection:")
    selected_id = show_microphone_menu()
    
    if selected_id is not None:
        device_manager.microphone_device_id = selected_id
        device_manager._save_user_preferences()
        
        # Show fallback IDs
        fallback_ids = device_manager.get_microphone_fallback_ids()
        print(f"\nFallback device IDs: {fallback_ids}")
        
        print(f"\n✅ Microphone selection saved!")
    else:
        print("\n❌ No microphone selected")

def reset_preferences():
    """Reset saved preferences."""
    print("\n🔄 Resetting Preferences...")
    reset_audio_preferences()
    device_manager.microphone_device_id = None

def show_all_devices():
    """Show all available audio devices."""
    print("\n📋 All Available Audio Devices:")
    print("-" * 40)
    
    devices = device_manager.get_available_devices()
    
    for device in devices:
        device_type = []
        if device['max_input_channels'] > 0:
            device_type.append(f"INPUT({device['max_input_channels']} ch)")
        if device['max_output_channels'] > 0:
            device_type.append(f"OUTPUT({device['max_output_channels']} ch)")
        
        type_str = " + ".join(device_type) if device_type else "No I/O"
        
        print(f"ID {device['id']:2d}: {device['name']}")
        print(f"      Type: {type_str}")
        print(f"      Sample Rate: {device['default_samplerate']} Hz")
        print()

def auto_selection():
    """Automatic microphone selection."""
    print("\n🚀 Automatic Microphone Selection:")
    print("-" * 35)
    
    selected_id = device_manager.find_best_microphone(interactive=False)
    
    if selected_id is not None:
        device_name = device_manager._get_device_name(selected_id)
        print(f"\n✅ Auto-selected: Device {selected_id} - {device_name}")
        
        # Show fallback IDs
        fallback_ids = device_manager.get_microphone_fallback_ids()
        if len(fallback_ids) > 1:
            print(f"Fallback IDs: {fallback_ids}")
        
        print("Selection has been saved for future use.")
    else:
        print("\n❌ Could not auto-select a working microphone")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()