import requests
import json
import time

def test_ollama():
    """Simple test to verify Ollama is working"""
    
    OLLAMA_BASE_URL = "http://localhost:11434/api"
    OLLAMA_MODEL = "llama3.2"
    
    print("🔍 Testing Ollama connection...")
    
    # Test connection
    try:
        response = requests.get(f"http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama server is running!")
            models = response.json().get('models', [])
            print(f"📋 Available models: {[m['name'] for m in models]}")
        else:
            print(f"❌ Connection failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False
    
    # Test AI generation
    print(f"\n🤔 Testing AI generation with model: {OLLAMA_MODEL}")
    
    test_prompt = "Hello! Please respond with just 'AI is working correctly!'"
    
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": test_prompt,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "top_p": 0.9,
            "num_predict": 50
        }
    }
    
    try:
        print("📤 Sending request to AI...")
        start_time = time.time()
        
        response = requests.post(
            f"{OLLAMA_BASE_URL}/generate",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=15
        )
        
        end_time = time.time()
        response_time = end_time - start_time
        
        if response.status_code == 200:
            ai_response = response.json()["response"].strip()
            print(f"✅ AI Response ({response_time:.1f}s): '{ai_response}'")
            print("🎉 Ollama is working perfectly!")
            return True
        else:
            print(f"❌ AI request failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ AI request error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 OLLAMA TEST SCRIPT")
    print("=" * 40)
    
    success = test_ollama()
    
    if success:
        print("\n✅ OLLAMA IS WORKING!")
        print("The problem is definitely with Whisper transcription.")
    else:
        print("\n❌ OLLAMA ISSUES DETECTED!")
        print("Fix Ollama first before testing voice assistant.")
    
    print("\nPress Enter to exit...")
    input()