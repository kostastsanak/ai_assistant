import sounddevice as sd
import numpy as np
import time
import matplotlib.pyplot as plt
from collections import deque

def test_microphone_levels():
    """Test your microphone and find optimal VAD thresholds"""
    
    print("Microphone Level Testing Tool")
    print("=" * 40)
    
    # Get available audio devices
    devices = sd.query_devices()
    print("Available audio devices:")
    for i, device in enumerate(devices):
        if device['max_input_channels'] > 0:
            print(f"  {i}: {device['name']} (channels: {device['max_input_channels']})")
    
    # Use default input device
    device_info = sd.query_devices(sd.default.device)
    print(f"\nUsing device: {device_info['name']}")
    
    # Recording parameters
    duration = 30  # seconds
    sample_rate = 16000
    channels = 1
    
    volumes = deque(maxlen=1000)
    
    def callback(indata, frames, time, status):
        if status:
            print(f"Status: {status}")
        
        # Calculate RMS volume
        volume = np.sqrt(np.mean(indata**2))
        volumes.append(volume)
        
        # Print real-time volume with visual indicator
        bar_length = int(volume * 100)
        bar = "█" * min(bar_length, 50)
        print(f"\rVolume: {volume:.4f} |{bar:<50}|", end="", flush=True)
    
    print(f"\nRecording for {duration} seconds...")
    print("Try speaking and staying silent to see different volume levels")
    print("Volume meter:")
    
    try:
        with sd.InputStream(
            callback=callback,
            channels=channels,
            samplerate=sample_rate,
            device=sd.default.device
        ):
            time.sleep(duration)
    except KeyboardInterrupt:
        print("\nStopped by user")
    
    print("\n\nAnalysis Results:")
    print("=" * 20)
    
    if volumes:
        volumes_array = np.array(volumes)
        
        print(f"Total samples: {len(volumes_array)}")
        print(f"Mean volume: {np.mean(volumes_array):.4f}")
        print(f"Min volume: {np.min(volumes_array):.4f}")
        print(f"Max volume: {np.max(volumes_array):.4f}")
        print(f"Standard deviation: {np.std(volumes_array):.4f}")
        
        # Percentile analysis
        percentiles = [10, 25, 50, 75, 90, 95, 99]
        print("\nVolume percentiles:")
        for p in percentiles:
            value = np.percentile(volumes_array, p)
            print(f"  {p:2d}%: {value:.4f}")
        
        # Suggest thresholds
        noise_level = np.percentile(volumes_array, 25)  # 25th percentile as noise
        speech_level = np.percentile(volumes_array, 75)  # 75th percentile as speech
        
        suggested_threshold = noise_level + (speech_level - noise_level) * 0.3
        
        print(f"\nSuggested VAD settings:")
        print(f"  Estimated noise level: {noise_level:.4f}")
        print(f"  Estimated speech level: {speech_level:.4f}")
        print(f"  Recommended threshold: {suggested_threshold:.4f}")
        
        # Create histogram
        plt.figure(figsize=(12, 4))
        
        plt.subplot(1, 2, 1)
        plt.hist(volumes_array, bins=50, alpha=0.7, edgecolor='black')
        plt.axvline(suggested_threshold, color='red', linestyle='--', 
                   label=f'Suggested threshold: {suggested_threshold:.4f}')
        plt.xlabel('Volume Level')
        plt.ylabel('Frequency')
        plt.title('Volume Distribution')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.subplot(1, 2, 2)
        plt.plot(volumes_array)
        plt.axhline(suggested_threshold, color='red', linestyle='--', 
                   label=f'Suggested threshold: {suggested_threshold:.4f}')
        plt.xlabel('Sample Number')
        plt.ylabel('Volume Level')
        plt.title('Volume Over Time')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('microphone_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("\nGraphs saved as 'microphone_analysis.png'")
    
    return volumes_array if volumes else None

def test_whisper_audio_processing():
    """Test Whisper audio preprocessing"""
    
    print("Testing Whisper Audio Processing")
    print("=" * 35)
    
    # Record a short sample
    duration = 5
    sample_rate = 16000
    
    print(f"Recording {duration} seconds for Whisper test...")
    audio = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1)
    sd.wait()
    
    print("Audio recorded successfully")
    
    # Show original audio stats
    print(f"\nOriginal audio:")
    print(f"  Shape: {audio.shape}")
    print(f"  Data type: {audio.dtype}")
    print(f"  Min value: {audio.min():.4f}")
    print(f"  Max value: {audio.max():.4f}")
    print(f"  Mean: {audio.mean():.4f}")
    print(f"  RMS: {np.sqrt(np.mean(audio**2)):.4f}")
    
    # Process for Whisper
    def preprocess_for_whisper(audio_array):
        # Ensure float32
        audio = audio_array.astype(np.float32)
        
        # Normalize to [-1, 1]
        if audio.max() > 1.0 or audio.min() < -1.0:
            audio = audio / np.max(np.abs(audio))
        
        # Flatten if needed
        if len(audio.shape) > 1:
            audio = audio.flatten()
            
        return audio
    
    processed_audio = preprocess_for_whisper(audio)
    
    print(f"\nProcessed audio (for Whisper):")
    print(f"  Shape: {processed_audio.shape}")
    print(f"  Data type: {processed_audio.dtype}")
    print(f"  Min value: {processed_audio.min():.4f}")
    print(f"  Max value: {processed_audio.max():.4f}")
    print(f"  Mean: {processed_audio.mean():.4f}")
    print(f"  RMS: {np.sqrt(np.mean(processed_audio**2)):.4f}")
    
    # Check if audio meets Whisper requirements
    issues = []
    if processed_audio.dtype != np.float32:
        issues.append("Audio should be float32")
    if processed_audio.max() > 1.0 or processed_audio.min() < -1.0:
        issues.append("Audio should be normalized to [-1, 1] range")
    if len(processed_audio.shape) != 1:
        issues.append("Audio should be 1D (mono)")
    
    if issues:
        print(f"\n⚠️  Issues found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print(f"\n✅ Audio meets Whisper requirements")
    
    return processed_audio

def test_chatgpt_connection():
    """Test ChatGPT API connection"""
    
    print("Testing ChatGPT API Connection")
    print("=" * 32)
    
    import openai
    
    # Check if API key is set
    if not openai.api_key:
        print("❌ OpenAI API key not set")
        print("Set it with: openai.api_key = 'your-key-here'")
        return False
    
    print(f"API key set: {'*' * (len(openai.api_key) - 8) + openai.api_key[-4:]}")
    
    try:
        # Test API call
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a test assistant."},
                {"role": "user", "content": "Say 'Hello, API test successful!'"}
            ],
            max_tokens=50
        )
        
        reply = response.choices.message.content.strip()
        print(f"✅ API connection successful!")
        print(f"Test response: {reply}")
        
        # Show usage info
        usage = response.usage
        print(f"\nToken usage:")
        print(f"  Prompt tokens: {usage.prompt_tokens}")
        print(f"  Completion tokens: {usage.completion_tokens}")
        print(f"  Total tokens: {usage.total_tokens}")
        
        return True
        
    except Exception as e:
        print(f"❌ API connection failed: {e}")
        return False

def diagnose_issues():
    """Run all diagnostic tests"""
    
    print("Voice Assistant Diagnostic Tool")
    print("=" * 35)
    print()
    
    # Test 1: Microphone levels
    print("1. Testing microphone and VAD thresholds...")
    try:
        volumes = test_microphone_levels()
        print("✅ Microphone test completed")
    except Exception as e:
        print(f"❌ Microphone test failed: {e}")
        volumes = None
    
    print("\n" + "="*50 + "\n")
    
    # Test 2: Audio processing
    print("2. Testing audio processing for Whisper...")
    try:
        processed = test_whisper_audio_processing()
        print("✅ Audio processing test completed")
    except Exception as e:
        print(f"❌ Audio processing test failed: {e}")
        processed = None
    
    print("\n" + "="*50 + "\n")
    
    # Test 3: ChatGPT API
    print("3. Testing ChatGPT API connection...")
    try:
        api_ok = test_chatgpt_connection()
    except Exception as e:
        print(f"❌ ChatGPT API test failed: {e}")
        api_ok = False
    
    print("\n" + "="*50 + "\n")
    
    # Summary
    print("DIAGNOSTIC SUMMARY")
    print("=" * 18)
    print(f"Microphone: {'✅ OK' if volumes is not None else '❌ FAILED'}")
    print(f"Audio processing: {'✅ OK' if processed is not None else '❌ FAILED'}")
    print(f"ChatGPT API: {'✅ OK' if api_ok else '❌ FAILED'}")
    
    if volumes is not None:
        print(f"\nRecommended VAD threshold: {np.percentile(volumes, 30):.4f}")
    
    return volumes is not None and processed is not None and api_ok

if __name__ == "__main__":
    # Set your OpenAI API key here for testing
    # import openai
    # openai.api_key = "your-api-key-here"
    
    diagnose_issues()
