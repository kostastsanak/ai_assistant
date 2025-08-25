# 🎙️ Intelligent Modular AI Voice Assistant

A **professional, intelligent voice assistant** with advanced microphone detection that automatically adapts to any system. Combines real-time speech recognition, AI conversation, and reliable text-to-speech synthesis with **zero-configuration setup** for maximum user convenience.

## 🌟 Key Features

- **🧠 Intelligent Microphone Detection**: Automatic device discovery with smart fallbacks and user preferences
- **🎯 Zero-Configuration Setup**: Works out-of-the-box on any system without manual device configuration
- **🌐 Accurate Speech Recognition**: Google Speech Recognition with robust audio processing
- **🤖 AI Conversations**: Powered by Ollama (llama3.2) with conversation management and context
- **🔊 Bulletproof Text-to-Speech**: Dual TTS system (Coqui TTS + pyttsx3) with automatic fallbacks
- **🛡️ Professional Error Handling**: Comprehensive logging, graceful degradation, and recovery
- **⚡ Optimized Performance**: Efficient audio processing, threading, and resource management
- **🔧 Highly Configurable**: Centralized configuration with easy parameter tuning
- **📦 Modular Architecture**: Clean separation of concerns for easy maintenance and extension

## 🚀 Quick Start

### Prerequisites

1. **Install Ollama** and pull the llama3.2 model:
   ```bash
   # Install Ollama from https://ollama.ai
   ollama pull llama3.2
   ollama serve
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Run the Assistant

```bash
python assistant.py
```

**That's it!** The assistant will:
1. **Intelligently detect your best microphone** (no configuration needed!)
2. **Test device functionality** automatically
3. **Save your preferences** for future runs
4. **Initialize all systems** with fallbacks
5. **Wait for you to speak** (you'll see "Ready - speak now!")
6. **Transcribe your speech** accurately
7. **Generate intelligent AI responses**
8. **Speak back** with high-quality TTS

### 🎤 First Run Experience

**For new users:**
```
🚀 INTELLIGENT Voice Assistant Starting...
🔍 Finding the best microphone...
🔍 Checking system default microphone...
✅ Using system default: ✅ Working - Microphone Array (Creative Live)
📋 Found 3 device IDs for this microphone: [1, 14, 33]
✅ Set input device: 1 (Microphone Array (Creative Live))
🎉 INTELLIGENT VOICE ASSISTANT READY!
```

**For returning users:**
```
🔍 Finding the best microphone...
📁 Found saved preference: Device 1
✅ Using saved microphone: ✅ Working - Microphone Array (Creative Live)
```

## 🧠 Intelligent Microphone System

### 🔄 **5-Stage Smart Detection**

The assistant uses a sophisticated **5-stage detection process** that adapts to any system:

| Stage | Method | Description |
|-------|---------|-------------|
| **1️⃣ Saved Preference** | 📁 User History | Uses your previously selected microphone |
| **2️⃣ System Default** | 🖥️ OS Integration | Tries your system's default input device |
| **3️⃣ Config Preferences** | 🎯 Smart Matching | Searches for known good devices by name/ID |
| **4️⃣ Auto-Discovery** | 🔍 Device Testing | Tests all available microphones automatically |
| **5️⃣ Interactive Menu** | 👤 User Choice | Shows selection menu when needed |

### 🛠️ **Multiple Device ID Support**

Handles devices that appear with multiple IDs (common with cameras/headsets):
- **Automatically discovers** all working IDs for your device
- **Tests each ID** for actual functionality
- **Uses fallback IDs** if primary device fails during recording
- **Saves working combinations** for future use

### 🎛️ **Command Line Options**

```bash
# Interactive mode (default) - shows menu if needed
python assistant.py

# Auto mode - no user interaction (perfect for servers)
python assistant.py --auto

# Show version and component info
python assistant.py --version
```

## 🏗️ Enhanced Architecture

### 📁 Core Components

| Component | File | Purpose | Key Features |
|-----------|------|---------|-------------|
| **🧠 Intelligent Audio** | `audio_devices.py` | Smart microphone detection | Auto-discovery, testing, fallbacks, preference saving |
| **🔧 Configuration** | `config.py` | Centralized settings hub | All parameters, constants, and tunable values |
| **📝 Logging** | `logger.py` | Professional logging system | File + console output, structured logging |
| **🎯 Voice Detection** | `vad.py` | Voice Activity Detection | Smart + adaptive VAD algorithms |
| **🎙️ Recording** | `recording.py` | Real-time audio capture | Thread-safe recording with VAD integration |
| **🗣️ Speech-to-Text** | `speech_transcription.py` | Google Speech Recognition | Robust transcription with error handling |
| **🔊 Text-to-Speech** | `text_to_speech.py` | Multi-engine TTS system | Coqui TTS + pyttsx3 with smart fallbacks |
| **🤖 AI Integration** | `ai_model.py` | Ollama AI interface | Conversation management and response generation |
| **🎮 Main App** | `assistant.py` | Intelligent orchestrator | Coordinates all components with smart device handling |

### 📁 Enhanced Project Structure

```
ai_assistant/
├── 🎮 assistant.py                 # Intelligent main application
├── 🧠 audio_devices.py            # Smart microphone detection & management
├── 🔧 config.py                   # Configuration hub
├── 📝 logger.py                   # Logging system
├── 🎯 vad.py                      # Voice Activity Detection
├── 🎙️ recording.py                # Audio recording with fallbacks
├── 🗣️ speech_transcription.py     # Speech-to-text
├── 🔊 text_to_speech.py           # Text-to-speech
├── 🤖 ai_model.py                 # AI model integration
├── 📦 requirements.txt            # Dependencies
├── 📖 README.md                   # This file
├── 🚫 .gitignore                  # Git ignore rules
├── 💾 user_audio_preferences.json  # Auto-saved user preferences
└── 🔧 tools/                      # Development & setup tools
    ├── microphone_selector.py     # Interactive microphone setup tool
    ├── detect_audio_devices.py    # Audio device scanner
    ├── mic_test.py                # Microphone tester
    ├── test-ollama.py             # AI connection tester
    └── debug-tools.py             # Advanced diagnostics
```

## 🛠️ Development & Setup Tools

### 🎤 **Microphone Setup Tool**

**Interactive microphone configuration:**
```bash
python tools/microphone_selector.py
```

**Features:**
- 🔍 **Show current selection** and test status
- 🎤 **Test & select microphones** interactively  
- 🔄 **Reset saved preferences** for fresh setup
- 📋 **Show all available devices** with detailed info
- 🚀 **Auto-find best microphone** without interaction
- ✅ **Real-time device testing** with feedback

**Sample Output:**
```
🎤 Microphone Selection & Testing Tool
==================================================

Options:
1. 🔍 Show current microphone selection
2. 🎤 Test & select microphones  
3. 🔄 Reset saved preferences
4. 📋 Show all available devices
5. 🚀 Find best microphone (auto)
6. ❌ Exit

Select option (1-6): 2

🎤 Available Microphones:
============================================================
 1. ✅ Working - Microphone Array (Creative Live)
 2. ✅ Working - USB Headset (Logitech H390)
 3. ❌ Error: Camera Microphone - Device not accessible
 4. ⚠️ No signal detected - Internal Microphone

✅ Found 2 working microphone(s)
Select a microphone:

Enter choice (1-4) or 'q' to quit: 1
✅ Selected: Microphone Array (Creative Live) (ID: 1)

Fallback device IDs: [1, 14, 33]

✅ Microphone selection saved!
```

### 🔍 **Other Diagnostic Tools**

| Tool | Purpose | Usage |
|------|---------|--------|
| **`detect_audio_devices.py`** | 🎤 **Audio Device Scanner** | Lists all microphones and speakers with detailed info |
| **`mic_test.py`** | 🧪 **Microphone Quality Tester** | Tests specific devices for audio quality and compatibility |  
| **`test-ollama.py`** | 🤖 **AI Connection Verifier** | Validates Ollama server and model availability |
| **`debug-tools.py`** | 🔬 **Advanced Diagnostics** | VAD tuning, audio analysis, and performance testing |

### 🧪 Running Diagnostics

```bash
# Interactive microphone setup
python tools/microphone_selector.py

# Check available audio devices
python tools/detect_audio_devices.py

# Test your microphone quality
python tools/mic_test.py

# Verify AI connection
python tools/test-ollama.py

# Advanced system analysis
python tools/debug-tools.py
```

## ⚙️ Configuration & Customization

### 🎛️ Easy Configuration

All settings are centralized in `config.py`:

```python
# Voice Activity Detection
BASE_THRESHOLD = 0.008              # Sensitivity (lower = more sensitive)
MIN_SPEECH_DURATION = 1.0           # Minimum speech length
MAX_RECORDING_TIME = 8              # Recording timeout

# AI Parameters  
AI_TEMPERATURE = 0.7                # Creativity (0.1 = focused, 1.0 = creative)
AI_MAX_TOKENS = 100                 # Response length limit

# TTS Settings
PYTTSX3_RATE = 180                  # Speech speed (words/minute)
COQUI_SPEAKER = "p225"              # Voice selection

# Microphone Preferences (fallback only - auto-detection handles most cases)
PREFERRED_MIC_NAMES = ["Microphone Array", "USB Headset", "Webcam"]
PREFERRED_MIC_IDS = [1, 14, 33]     # Fallback device IDs
```

### 🔧 Advanced Tuning

```python
# VAD Fine-tuning
VAD_WARMUP_FRAMES = 90              # Initial frames to ignore
VAD_MIN_CONSECUTIVE_SPEECH = 5      # Speech confirmation frames
VAD_MIN_CONSECUTIVE_SILENCE = 25    # Silence detection frames

# Audio Processing
SAMPLE_RATE = 16000                 # Recording sample rate
BLOCKSIZE = 1024                    # Audio buffer size
```

## 🎯 Architecture Benefits

### 🧠 **Intelligence**
- **Zero-configuration setup** - works immediately on any system
- **Smart device testing** - ensures microphones actually function
- **Adaptive fallbacks** - handles device failures gracefully
- **User preference learning** - remembers and improves over time

### 🔧 **Maintainability**
- **Single Responsibility Principle**: Each component has one clear job
- **Loose Coupling**: Components interact through well-defined interfaces  
- **Easy Debugging**: Isolated components with comprehensive logging
- **Simple Testing**: Test components individually or as a system

### 🔄 **Extensibility**
- **Plugin Architecture**: Easy to add new TTS engines or VAD algorithms
- **Modular Design**: Swap any component without affecting others
- **Configuration-Driven**: Add new features through config changes
- **Future-Proof**: Ready for new capabilities like wake words, RAG, etc.

### 🛡️ **Reliability**
- **Comprehensive Error Handling**: Every component handles failures gracefully
- **Multiple Fallbacks**: Audio devices, TTS, and AI all have backup systems
- **Thread Safety**: Proper concurrent processing with safety guarantees
- **Resource Management**: Clean initialization, usage, and cleanup

## 🔧 Advanced Usage Examples

### 🎛️ **Intelligent Audio System**

```python
# The audio system now works intelligently
from audio_devices import device_manager

# Find best microphone (auto-detects and tests)
mic_id = device_manager.find_best_microphone()

# Get fallback device IDs for reliability
fallback_ids = device_manager.get_microphone_fallback_ids()
print(f"Primary: {mic_id}, Fallbacks: {fallback_ids}")

# Test any device
success, message = device_manager.test_microphone_device(device_id)
print(f"Device {device_id}: {message}")
```

### 🎤 **Manual Device Selection**

```python
# Show interactive device selection menu
from audio_devices import show_microphone_menu

selected_id = show_microphone_menu()
if selected_id:
    print(f"User selected device: {selected_id}")
```

### 🔄 **Preference Management**

```python
# Reset preferences for fresh setup
from audio_devices import reset_audio_preferences

reset_audio_preferences()  # Clears saved preferences
# Next run will auto-detect again
```

### 🤖 **AI Customization**

```python
# Adjust AI personality
from ai_model import update_ai_settings

update_ai_settings(
    temperature=0.9,    # More creative
    max_tokens=150,     # Longer responses
    top_p=0.95         # More diverse vocabulary
)
```

## 🔧 Troubleshooting

### 🚨 Common Issues & Solutions

| Problem | Symptoms | Solution | Tool |
|---------|----------|----------|------|
| **No microphone detected** | "❌ No working microphone detected" | Run microphone selector | `tools/microphone_selector.py` |
| **Wrong microphone selected** | Poor audio quality/recognition | Reset preferences and reselect | `tools/microphone_selector.py` |
| **Microphone stops working** | Recording failures mid-session | Check device status, try fallbacks | Automatic fallback system |
| **AI not responding** | "❌ AI model connection failed" | Verify Ollama is running | `tools/test-ollama.py` |
| **Background noise issues** | False speech detection | Tune VAD thresholds | `tools/debug-tools.py` |
| **Performance issues** | Slow responses, timeouts | Analyze system performance | `tools/debug-tools.py` |

### 🔍 **Intelligent Troubleshooting Workflow**

1. **Microphone Issues**: 
   ```bash
   python tools/microphone_selector.py  # Test & select microphone
   ```

2. **Audio Problems**:
   ```bash
   python tools/detect_audio_devices.py  # Check available devices
   python tools/mic_test.py              # Test microphone quality
   ```

3. **AI Issues**:
   ```bash
   python tools/test-ollama.py          # Verify Ollama connection
   ```

4. **System Performance**:
   ```bash
   python tools/debug-tools.py          # Advanced diagnostics
   tail -f assistant.log                # Monitor real-time logs
   ```

### 🎤 **Microphone-Specific Solutions**

**Device not detected:**
```bash
# Reset and auto-detect
python tools/microphone_selector.py
# Option 3: Reset saved preferences
# Option 5: Find best microphone (auto)
```

**Multiple device IDs for same microphone:**
```bash
# The system handles this automatically!
# Shows: "📋 Found 3 device IDs for this microphone: [1, 14, 33]"
# Uses working fallbacks automatically during recording
```

**Saved microphone stopped working:**
```bash
# System automatically detects and switches:
# "⚠️ Saved microphone not working: Device not found"
# "🔍 Checking system default microphone..."
# "✅ Using system default: ✅ Working - USB Headset"
```

## 📊 System Requirements

- **Python**: 3.8+ (tested on 3.9-3.11)
- **OS**: Windows 10/11, macOS 10.15+, Linux (Ubuntu 18.04+)
- **RAM**: 4GB minimum, 8GB+ recommended
- **Storage**: 2GB for models and cache
- **Microphone**: Any USB or built-in microphone (automatically detected!)
- **Internet**: Required for Google Speech Recognition and initial model downloads

## 🎨 Customization Examples

### 🌍 **Multi-Language Support**

```python
# In speech_transcription.py
from speech_transcription import set_recognition_language

set_recognition_language("es-ES")  # Spanish
set_recognition_language("fr-FR")  # French
set_recognition_language("de-DE")  # German
```

### 🎵 **Custom Voice Profiles**

```python
# In config.py
PYTTSX3_PREFERRED_VOICES = ['female', 'david', 'zira']
COQUI_SPEAKER = "p227"  # Different voice
PYTTSX3_RATE = 200      # Faster speech
```

### 🎯 **Sensitivity Tuning**

```python
# In config.py - Make more/less sensitive
BASE_THRESHOLD = 0.005           # More sensitive (picks up quieter speech)
BASE_THRESHOLD = 0.015           # Less sensitive (ignores background noise)

VAD_MIN_CONSECUTIVE_SPEECH = 3   # Faster speech detection
VAD_MIN_CONSECUTIVE_SILENCE = 35 # Longer silence required
```

### 🎤 **Custom Microphone Preferences**

```python
# In config.py - Add your preferred devices (fallback only)
PREFERRED_MIC_NAMES = [
    "Blue Yeti",           # Professional USB microphone
    "Audio-Technica",      # Studio microphone brand
    "Webcam",              # Generic webcam microphones
    "Headset"              # Gaming/office headsets
]

# Specific device IDs (discovered via tools)
PREFERRED_MIC_IDS = [1, 5, 12, 25]
```

## 🔮 Future Enhancements Roadmap

### 🎯 **Planned Features**
- **💾 Conversation Memory**: Persistent chat history with context awareness
- **🎤 Wake Word Detection**: "Hey Assistant" activation with custom phrases
- **🌍 Multi-Language Support**: Seamless language switching and detection
- **📱 Web Interface**: Browser-based control panel and configuration
- **🧠 RAG Integration**: Long-term knowledge retrieval and document processing
- **🎵 Voice Cloning**: Custom voice synthesis from samples
- **📊 Analytics Dashboard**: Usage statistics and performance monitoring
- **🔗 Plugin System**: Third-party integrations and extensions

### 🏗️ **Architecture Extensions**
- **🔌 Plugin Framework**: Easy component replacement and extension
- **📡 Remote API**: Network-based voice assistant services  
- **🐳 Docker Support**: Containerized deployment options
- **☁️ Cloud Integration**: Azure/AWS/GCP speech services
- **📱 Mobile Companion**: Smartphone app integration

## 🤝 Contributing

This intelligent, modular architecture makes contributions easy and safe:

### 🎯 **Component Development**
- **Add new TTS engines** by extending `text_to_speech.py`
- **Implement custom VAD** by adding to `vad.py`
- **Create new AI backends** by extending `ai_model.py`
- **Add audio processors** by extending `recording.py`
- **Enhance microphone detection** by extending `audio_devices.py`

### 🔧 **Configuration Extensions**
- Add new parameters to `config.py`
- Update documentation in `README.md`
- Test with existing diagnostic tools

### 🧪 **Testing Guidelines**
- Test individual components first using `tools/`
- Use diagnostic tools for validation
- Check logs for proper integration
- Verify fallback systems work
- Test on different hardware configurations

## 📄 License

This project is open source and available under the **MIT License**.

## 🙏 Acknowledgments

### 🛠️ **Core Technologies**
- **[Coqui TTS](https://github.com/coqui-ai/TTS)**: High-quality neural text-to-speech
- **[Ollama](https://ollama.ai/)**: Local large language model serving
- **[SpeechRecognition](https://github.com/Uberi/speech_recognition)**: Robust speech-to-text processing
- **[SoundDevice](https://python-sounddevice.readthedocs.io/)**: Professional audio I/O
- **[pyttsx3](https://github.com/nateshmbhat/pyttsx3)**: Reliable offline TTS fallback

### 🎨 **Architecture Inspiration**
- **Clean Architecture**: Robert C. Martin's principles
- **Modular Design**: Unix philosophy of small, focused tools
- **Error Handling**: Robust systems design patterns
- **User Experience**: Apple's "it just works" philosophy

---

**🎉 Enjoy your intelligent, zero-configuration AI voice assistant!** 

*Built with ❤️ for reliability, intelligence, and universal compatibility.*

---

### 🆘 **Need Help?**

1. **🎤 Microphone Issues**: Run `python tools/microphone_selector.py`
2. **📖 Check this README** for comprehensive documentation
3. **🔧 Run diagnostic tools** in the `tools/` folder  
4. **📝 Review logs** in `assistant.log` for detailed error information
5. **⚙️ Adjust configuration** in `config.py` for your specific setup
6. **🧪 Test components individually** using the modular architecture

### 🚀 **Ready to Start?**

```bash
# Zero-configuration setup - works on any system!
pip install -r requirements.txt
ollama pull llama3.2 && ollama serve
python assistant.py

# That's it! Your microphone will be detected automatically! 🎙️
```

### 🎤 **First Time Setup?**

The assistant will automatically:
- ✅ **Detect your best microphone** without any configuration
- ✅ **Test device functionality** to ensure it works
- ✅ **Save your preferences** for future runs
- ✅ **Handle device failures** with automatic fallbacks
- ✅ **Work universally** on any Windows, macOS, or Linux system

**No manual device configuration required - it just works!** ✨