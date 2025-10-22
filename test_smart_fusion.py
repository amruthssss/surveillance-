"""
Test Smart Fusion Engine
Tests if all 5 models load and work together
"""

import cv2
import numpy as np
import time

print("\n" + "="*70)
print("🧪 TESTING SMART FUSION ENGINE")
print("="*70 + "\n")

# Test 1: Import Smart Fusion Engine
print("📦 Test 1: Importing Smart Fusion Engine...")
try:
    from utils.smart_fusion_engine import SmartFusionEngine
    print("   ✅ Smart Fusion Engine imported successfully\n")
except Exception as e:
    print(f"   ❌ Failed to import: {e}\n")
    exit(1)

# Test 2: Initialize Smart Fusion Engine
print("🚀 Test 2: Initializing Smart Fusion Engine...")
try:
    fusion = SmartFusionEngine(
        learning_interval=10,
        boost_threshold=0.6
    )
    print("   ✅ Smart Fusion Engine initialized\n")
except Exception as e:
    print(f"   ❌ Initialization failed: {e}\n")
    import traceback
    traceback.print_exc()
    exit(1)

# Test 3: Check individual models
print("🔍 Test 3: Checking individual model status...")
models_status = {
    'YOLO': fusion.yolo is not None,
    'Emotion': fusion.emotion is not None,
    'Action': fusion.action is not None,
    'SVM': fusion.svm is not None,
    'Audio': fusion.audio is not None
}

for model_name, status in models_status.items():
    if status:
        print(f"   ✅ {model_name}: Loaded")
    else:
        print(f"   ⚠️  {model_name}: Not loaded (may be optional)")

print()

# Test 4: Create a test frame
print("🖼️  Test 4: Creating test frame...")
test_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
print("   ✅ Test frame created (640x480)\n")

# Test 5: Run detection on test frame
print("🎯 Test 5: Running Smart Fusion detection...")
try:
    start_time = time.time()
    results = fusion.analyze_frame(test_frame)
    end_time = time.time()
    
    inference_time = (end_time - start_time) * 1000  # Convert to ms
    fps = 1.0 / (end_time - start_time)
    
    print(f"   ✅ Detection completed in {inference_time:.2f}ms")
    print(f"   📊 Estimated FPS: {fps:.1f}\n")
    
    # Display results
    print("📋 Detection Results:")
    print(f"   Primary Threat: {results.primary_threat}")
    print(f"   Threat Level: {results.threat_level}")
    print(f"   YOLO Confidence: {results.confidence:.2%}")
    print(f"   Boosted Confidence: {results.boosted_confidence:.2%}")
    print(f"   YOLO Detections: {len(results.yolo_detections)}")
    print(f"   Models Consulted: {', '.join(results.models_consulted)}")
    print(f"   Should Alert: {results.should_alert}")
    print()
    
except Exception as e:
    print(f"   ❌ Detection failed: {e}\n")
    import traceback
    traceback.print_exc()
    exit(1)

# Test 6: Get learning stats
print("📊 Test 6: Checking learning stats...")
try:
    stats = fusion.get_learning_stats()
    print("   ✅ Learning stats retrieved:")
    print(f"      Total frames: {stats.get('total_frames', 0)}")
    print(f"      Learning frames: {stats.get('learning_frames', 0)}")
    print(f"      Boost frames: {stats.get('boost_frames', 0)}")
    print(f"      Emotion patterns: {stats.get('emotion_patterns', 0)}")
    print(f"      Action patterns: {stats.get('action_patterns', 0)}")
    print(f"      SVM anomalies: {stats.get('svm_anomalies', 0)}")
    print()
except Exception as e:
    print(f"   ⚠️  Stats not available: {e}\n")

# Test 7: Speed test (multiple frames)
print("⚡ Test 7: Speed test (10 frames)...")
try:
    start_time = time.time()
    frame_count = 10
    
    for i in range(frame_count):
        test_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        fusion.analyze_frame(test_frame)
    
    end_time = time.time()
    total_time = end_time - start_time
    avg_fps = frame_count / total_time
    avg_time = (total_time / frame_count) * 1000
    
    print(f"   ✅ Processed {frame_count} frames in {total_time:.2f}s")
    print(f"   📊 Average FPS: {avg_fps:.1f}")
    print(f"   ⏱️  Average time per frame: {avg_time:.2f}ms\n")
    
    # Performance evaluation
    if avg_fps >= 25:
        print("   🎉 EXCELLENT: Real-time performance (>25 FPS)")
    elif avg_fps >= 15:
        print("   ✅ GOOD: Acceptable performance (>15 FPS)")
    elif avg_fps >= 10:
        print("   ⚠️  MODERATE: May need optimization (>10 FPS)")
    else:
        print("   ❌ SLOW: Performance needs improvement (<10 FPS)")
    print()
    
except Exception as e:
    print(f"   ❌ Speed test failed: {e}\n")
    import traceback
    traceback.print_exc()

# Final Summary
print("="*70)
print("✅ SMART FUSION ENGINE TEST COMPLETE")
print("="*70)
print("\n📊 SUMMARY:")
print(f"   Models Loaded: {sum(models_status.values())}/5")
print(f"   Detection: {'✅ Working' if 'results' in locals() else '❌ Failed'}")
print(f"   Performance: {avg_fps:.1f} FPS" if 'avg_fps' in locals() else "   Performance: N/A")
print("\n🎯 NEXT STEPS:")
print("   1. If all tests passed: Run 'python app.py'")
print("   2. Open http://localhost:5001 in browser")
print("   3. Configure camera and start detection")
print("\n" + "="*70 + "\n")
