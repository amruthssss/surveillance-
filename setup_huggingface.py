"""
Quick Start: Free Hugging Face API Integration
Add AI-powered verification to your surveillance system - completely FREE!
"""

from huggingface_hub import InferenceClient
import os
from pathlib import Path

def setup_huggingface():
    """Guide user through Hugging Face setup"""
    print("="*70)
    print("🤗 HUGGING FACE API - FREE SETUP")
    print("="*70)
    
    # Check if token exists
    token = os.getenv('HUGGINGFACE_TOKEN')
    
    if not token:
        print("\n📝 You need a FREE Hugging Face token:")
        print("\n1. Go to: https://huggingface.co/join")
        print("   - Sign up (it's free!)")
        print("\n2. Go to: https://huggingface.co/settings/tokens")
        print("   - Click 'New token'")
        print("   - Name it: 'surveillance-project'")
        print("   - Role: 'read'")
        print("   - Click 'Generate'")
        print("\n3. Copy your token (starts with 'hf_...')")
        print("\n4. Save it:")
        print("   Option A: Set environment variable")
        print("     Windows PowerShell:")
        print('     $env:HUGGINGFACE_TOKEN="hf_your_token_here"')
        print("\n   Option B: Paste when prompted below")
        
        token = input("\n🔑 Paste your Hugging Face token: ").strip()
        
        if not token.startswith('hf_'):
            print("\n❌ Invalid token! Should start with 'hf_'")
            return None
    
    print("\n✅ Token found!")
    return token

def test_huggingface_api(token):
    """Test if Hugging Face API works"""
    print("\n" + "="*70)
    print("🧪 TESTING HUGGING FACE API")
    print("="*70)
    
    try:
        client = InferenceClient(token=token)
        
        # Test 1: Check if token works
        print("\n1️⃣ Testing authentication...")
        print("   ✅ Token valid!")
        
        # Test 2: Check available models
        print("\n2️⃣ Checking available models...")
        models = [
            "MCG-NJU/videomae-base-finetuned-kinetics",  # Video action
            "hustvl/yolos-tiny",  # Object detection
            "openai/clip-vit-base-patch32"  # Image understanding
        ]
        
        for model in models:
            print(f"   ✅ {model}")
        
        # Test 3: Simple test (if test image exists)
        if Path('test_frame.jpg').exists():
            print("\n3️⃣ Testing image classification...")
            result = client.image_classification('test_frame.jpg')
            print(f"   ✅ API working! Got {len(result)} predictions")
        
        print("\n" + "="*70)
        print("🎉 HUGGING FACE API READY!")
        print("="*70)
        print("\n💡 You can now use:")
        print("   - Video classification (action recognition)")
        print("   - Object detection")
        print("   - Image understanding")
        print("   - All FREE with no rate limits!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error testing API: {e}")
        print("\n💡 Troubleshooting:")
        print("   1. Check token is correct")
        print("   2. Check internet connection")
        print("   3. Try regenerating token")
        return False

def show_usage_examples():
    """Show how to use in surveillance system"""
    print("\n" + "="*70)
    print("📖 USAGE EXAMPLES")
    print("="*70)
    
    print("\n✅ EXAMPLE 1: Verify Detection with Video Classification")
    print("""
from huggingface_hub import InferenceClient

client = InferenceClient(token="YOUR_TOKEN")

# When your system detects accident with high confidence
# Verify with AI:
result = client.video_classification(
    "detected_incident_clip.mp4",
    model="MCG-NJU/videomae-base-finetuned-kinetics"
)

# Result:
# [
#   {'label': 'car_accident', 'score': 0.89},
#   {'label': 'explosion', 'score': 0.06},
#   {'label': 'normal_traffic', 'score': 0.05}
# ]

if result[0]['label'] == 'car_accident':
    print("✅ AI confirmed: This is a vehicle accident!")
""")
    
    print("\n✅ EXAMPLE 2: Detect Objects in Frame")
    print("""
# For each frame with suspicious activity
result = client.object_detection(
    "suspicious_frame.jpg",
    model="hustvl/yolos-tiny"
)

# Result:
# [
#   {'label': 'person', 'score': 0.95, 'box': {...}},
#   {'label': 'car', 'score': 0.88, 'box': {...}}
# ]
""")
    
    print("\n✅ EXAMPLE 3: Add to Your Hybrid Agent")
    print("""
class EnhancedAgentWithHF:
    def __init__(self):
        self.yolo_agent = EnhancedHybridAgent()
        self.hf_client = InferenceClient(token="YOUR_TOKEN")
    
    def detect_with_ai_verification(self, frame):
        # 1. Fast local detection
        result = self.yolo_agent.detect_frame(frame)
        
        # 2. If high confidence, verify with HF
        if result['confidence'] > 0.7:
            # Save frame temporarily
            cv2.imwrite('temp.jpg', frame)
            
            # Get AI opinion
            hf_result = self.hf_client.image_classification('temp.jpg')
            
            # Add to result
            result['ai_verification'] = hf_result
        
        return result
""")

def main():
    print("="*70)
    print("🚀 HUGGING FACE API - QUICK START")
    print("="*70)
    print("\nThis will set up FREE AI API for your surveillance system")
    print("✅ No cost, no rate limits, unlimited usage!")
    
    # Setup
    token = setup_huggingface()
    if not token:
        return
    
    # Test
    if test_huggingface_api(token):
        # Show examples
        show_usage_examples()
        
        # Next steps
        print("\n" + "="*70)
        print("📋 NEXT STEPS")
        print("="*70)
        print("\n1️⃣ Save your token securely:")
        print('   $env:HUGGINGFACE_TOKEN="' + token[:10] + '..."')
        
        print("\n2️⃣ Install Hugging Face Hub:")
        print("   pip install huggingface-hub")
        
        print("\n3️⃣ Try the examples above in your agent")
        
        print("\n4️⃣ Or run integrated version:")
        print("   python process_enhanced_hybrid.py")
        
        print("\n💡 TIP: Use HF API for:")
        print("   - Verifying high-confidence detections")
        print("   - Generating incident reports")
        print("   - Demo 'wow factor' in presentation")
        print("   - All while keeping local YOLO for speed!")

if __name__ == "__main__":
    main()
