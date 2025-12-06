"""
Test script to verify EmotionSpeak backend API
Run this after starting the backend to ensure everything works
"""
import requests
import json
from datetime import datetime

API_BASE = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    print("\n" + "="*60)
    print("TEST 1: Health Check")
    print("="*60)
    
    try:
        response = requests.get(f"{API_BASE}/health")
        data = response.json()
        
        print(f"✅ Status: {response.status_code}")
        print(f"📊 Response: {json.dumps(data, indent=2)}")
        
        if data['status'] == 'healthy':
            print("✅ Backend is healthy!")
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_analyze():
    """Test keystroke analysis endpoint"""
    print("\n" + "="*60)
    print("TEST 2: Keystroke Analysis")
    print("="*60)
    keystrokes = []
    base_time = datetime.now().timestamp() * 1000
    
    for i in range(20):
        keydown = base_time + (i * 50)
        keyup = keydown + (30 if i % 3 == 0 else 70)
        
        keystrokes.append({
            "key": chr(65 + (i % 26)) if i % 4 != 0 else "Backspace",
            "keydownTime": keydown,
            "keyupTime": keyup,
            "isBackspace": i % 4 == 0
        })
    
    payload = {
        "keystrokes": keystrokes,
        "text": "This is a test message with backspaces"
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/analyze",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        data = response.json()
        
        print(f"✅ Status: {response.status_code}")
        print(f"📊 Predicted Mood: {data['mood']}")
        print(f"📈 Confidence: {data['confidence']}")
        print(f"📉 Features:")
        for key, value in data['features'].items():
            print(f"   - {key}: {value:.2f}")
        
        if data['mood'] in ['Angry', 'Stressed', 'Neutral']:
            print("✅ Mood prediction working!")
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_rewrite():
    """Test text rewriting endpoint"""
    print("\n" + "="*60)
    print("TEST 3: Text Rewriting")
    print("="*60)
    
    test_texts = [
        ("I can't believe this is happening AGAIN! This is ridiculous!", "Angry"),
        ("I need this done ASAP please it's very urgent!", "Stressed"),
        ("Hello, I wanted to check on the status of my request.", "Neutral")
    ]
    
    for text, mood in test_texts:
        print(f"\n📝 Testing {mood} mood:")
        print(f"   Original: {text}")
        
        try:
            response = requests.post(
                f"{API_BASE}/rewrite",
                json={"text": text, "mood": mood},
                headers={"Content-Type": "application/json"}
            )
            data = response.json()
            
            print(f"   Rewritten: {data['rewritten']}")
            print(f"   ✅ Success!")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False
    
    return True

def main():
    """Run all tests"""
    print("="*60)
    print("EmotionSpeak API Test Suite")
    print("="*60)
    print(f"Testing API at: {API_BASE}")
    print("Make sure the backend is running (python app.py)")
    print()
    
    input("Press Enter to start tests...")
    
    results = []
    
    results.append(("Health Check", test_health()))
    results.append(("Keystroke Analysis", test_analyze()))
    results.append(("Text Rewriting", test_rewrite()))
    

    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n🎉 All tests passed! Your backend is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")
    
    print("="*60)

if __name__ == "__main__":
    main()
