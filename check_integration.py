"""
Quick System Status Check
Verify all models are integrated and working
"""

import os
import sys

def check_file(path, description):
    """Check if a file exists"""
    exists = os.path.exists(path)
    icon = "✅" if exists else "❌"
    size = ""
    if exists and os.path.isfile(path):
        size_mb = os.path.getsize(path) / (1024 * 1024)
        size = f" ({size_mb:.1f} MB)"
    print(f"{icon} {description}: {path}{size}")
    return exists

def check_integration():
    """Check integration status"""
    
    print("\n" + "="*70)
    print("🔍 ULTRA FUSION INTEGRATION STATUS CHECK")
    print("="*70 + "\n")
    
    all_ok = True
    
    # Core models
    print("📦 TRAINED MODELS:")
    all_ok &= check_file("models/best.pt", "Custom YOLO")
    all_ok &= check_file("models/emotion_model.h5", "Emotion Model")
    all_ok &= check_file("models/action_model.pth", "Action Model")
    all_ok &= check_file("models/audio_model.pth", "Audio Model")
    
    # Support files
    print("\n📋 SUPPORT FILES:")
    all_ok &= check_file("models/class_mapping.py", "Class Mapping")
    all_ok &= check_file("models/args.yaml", "Training Args")
    all_ok &= check_file("models/dataset.yaml", "Dataset Config")
    
    # Integration code
    print("\n🔧 INTEGRATION CODE:")
    all_ok &= check_file("utils/ultra_fusion_engine.py", "Ultra Fusion Engine")
    all_ok &= check_file("utils/yolo_wrapper.py", "YOLO Wrapper")
    all_ok &= check_file("utils/emotion_wrapper.py", "Emotion Wrapper")
    all_ok &= check_file("utils/action_wrapper.py", "Action Wrapper")
    all_ok &= check_file("utils/audio_wrapper.py", "Audio Wrapper")
    
    # Main application
    print("\n🚀 APPLICATION FILES:")
    all_ok &= check_file("app.py", "Main Application")
    all_ok &= check_file("test_ultra_fusion.py", "Test Script")
    
    # Documentation
    print("\n📖 DOCUMENTATION:")
    all_ok &= check_file("ULTRA_FUSION_INTEGRATION.md", "Integration Guide")
    all_ok &= check_file("README.md", "Project README")
    
    print("\n" + "="*70)
    
    if all_ok:
        print("✅ ALL FILES PRESENT - SYSTEM READY!")
        print("="*70)
        print("\n🎯 Next Steps:")
        print("   1. Test fusion: python test_ultra_fusion.py")
        print("   2. Run app: python app.py")
        print("   3. Open browser: http://localhost:5001")
    else:
        print("⚠️ SOME FILES MISSING - CHECK ABOVE")
        print("="*70)
        print("\n💡 Tips:")
        print("   - Download best.pt from Kaggle")
        print("   - Place in models/ folder")
        print("   - Ensure all dependencies installed")
    
    print("\n" + "="*70 + "\n")
    
    # Try to import and initialize
    print("🧪 TESTING IMPORTS...")
    try:
        from utils.ultra_fusion_engine import UltraFusionEngine
        print("✅ Ultra Fusion Engine import successful")
        
        from utils.yolo_wrapper import YOLOWrapper
        print("✅ YOLO Wrapper import successful")
        
        from utils.emotion_wrapper import EmotionWrapper
        print("✅ Emotion Wrapper import successful")
        
        from utils.action_wrapper import ActionWrapper
        print("✅ Action Wrapper import successful")
        
        print("\n🎉 ALL IMPORTS SUCCESSFUL!")
        
        # Try to initialize fusion engine
        print("\n🚀 Initializing Ultra Fusion Engine...")
        engine = UltraFusionEngine()
        
        status = engine.get_system_status()
        print(f"\n📊 Active Models: {', '.join(status['active_models'])}")
        
        print("\n✅ SYSTEM FULLY OPERATIONAL!")
        
    except Exception as e:
        print(f"\n❌ Import/Initialization Error: {e}")
        import traceback
        traceback.print_exc()
        print("\n💡 Install dependencies: pip install -r requirements.txt")
    
    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    check_integration()
