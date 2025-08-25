import sounddevice as sd

print("🎤 Available Audio Devices:")
print("=" * 60)

devices = sd.query_devices()
input_devices = []

for i, device in enumerate(devices):
    device_type = []
    if device['max_input_channels'] > 0:
        device_type.append(f"INPUT({device['max_input_channels']} ch)")
        input_devices.append(i)
    if device['max_output_channels'] > 0:
        device_type.append(f"OUTPUT({device['max_output_channels']} ch)")
    
    marker = "🎤" if device['max_input_channels'] > 0 else "🔊"
    status = "✅ CAN RECORD" if device['max_input_channels'] > 0 else "❌ NO INPUT"
    
    print(f"{marker} Device {i}: {device['name']}")
    print(f"   Type: {' + '.join(device_type)}")
    print(f"   Sample Rate: {device['default_samplerate']} Hz")
    print(f"   Status: {status}")
    print()

print("📍 Current Default Devices:")
try:
    default_input = sd.default.device if sd.default.device is not None else 'None'
    default_output = sd.default.device if sd.default.device is not None else 'None'
    
    print(f"   Default Input: Device {default_input}")
    print(f"   Default Output: Device {default_output}")
    
    if default_input != 'None':
        input_info = sd.query_devices(default_input)
        print(f"   Input Device Name: {input_info['name']}")
    
except Exception as e:
    print(f"   Error getting defaults: {e}")

print("\n🎯 Available Input Devices (Microphones):")
for device_id in input_devices:
    device = devices[device_id]
    print(f"   ID {device_id}: {device['name']} ({device['max_input_channels']} channels)")

print(f"\n💡 You have {len(input_devices)} microphone(s) available!")
print("💡 Choose one of the input device IDs above for your voice assistant.")
