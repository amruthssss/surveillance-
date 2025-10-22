"""
YOLO Model Verification
=======================
Check if YOLO model is working correctly
"""

import cv2
import numpy as np
from utils.yolo_wrapper import YOLOWrapper
from ultralytics import YOLO

print("\n" + "="*70)
print("🔍 YOLO MODEL VERIFICATION")
print("="*70 + "\n")

# Load YOLO wrapper
print("📦 Loading YOLO via wrapper...")
yolo_wrapper = YOLOWrapper(auto_download=True)
print()

# Load YOLO directly
print("📦 Loading YOLO directly...")
try:
    yolo_model = YOLO('models/best.pt')
    print("✅ YOLO loaded directly\n")
    
    # Print model info
    print("📊 YOLO Model Information:")
    print(f"   Model type: {type(yolo_model)}")
    print(f"   Classes: {yolo_model.names}")
    print(f"   Number of classes: {len(yolo_model.names)}\n")
    
except Exception as e:
    print(f"❌ Error loading YOLO: {e}\n")
    exit(1)

# Test on your video frame
print("="*70)
print("🎬 Testing on actual video frames")
print("="*70 + "\n")

video_path = "D:\\test.mp4"
cap = cv2.VideoCapture(video_path)

if cap.isOpened():
    # Test multiple frames
    test_frames = [0, 500, 1000, 1500, 2000]
    
    for frame_idx in test_frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        
        if not ret:
            continue
        
        print(f"📸 Frame {frame_idx}:")
        print(f"   Shape: {frame.shape}")
        print(f"   Dtype: {frame.dtype}")
        print(f"   Range: [{frame.min()}, {frame.max()}]")
        
        # Test with direct YOLO
        try:
            results = yolo_model(frame, conf=0.01, verbose=False)  # Very low threshold
            
            if len(results) > 0 and len(results[0].boxes) > 0:
                print(f"   ✅ YOLO detected {len(results[0].boxes)} objects:")
                for box in results[0].boxes:
                    cls = int(box.cls[0])
                    conf = float(box.conf[0])
                    class_name = yolo_model.names[cls]
                    print(f"      - {class_name}: {conf:.1%}")
            else:
                print(f"   ❌ No detections")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print()
    
    cap.release()
else:
    print("❌ Cannot open video\n")

# Test on random colored frames (sanity check)
print("="*70)
print("🎨 Testing on synthetic frames")
print("="*70 + "\n")

# Create different test frames
test_cases = {
    'Random noise': np.random.randint(0, 255, (640, 480, 3), dtype=np.uint8),
    'Red frame': np.full((640, 480, 3), [0, 0, 255], dtype=np.uint8),
    'Blue frame': np.full((640, 480, 3), [255, 0, 0], dtype=np.uint8),
    'Yellow frame': np.full((640, 480, 3), [0, 255, 255], dtype=np.uint8),
}

for name, test_frame in test_cases.items():
    print(f"🖼️  {name}:")
    try:
        results = yolo_model(test_frame, conf=0.01, verbose=False)
        
        if len(results) > 0 and len(results[0].boxes) > 0:
            print(f"   ✅ Detected {len(results[0].boxes)} objects")
            for box in results[0].boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = yolo_model.names[cls]
                print(f"      - {class_name}: {conf:.1%}")
        else:
            print(f"   ❌ No detections")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    print()

print("="*70)
print("🔍 ANALYSIS")
print("="*70 + "\n")

print("💡 If YOLO detects nothing on actual video frames:")
print("   1. Video content doesn't match training data characteristics")
print("   2. Need to retrain YOLO on similar videos")
print("   3. Or use videos from the same dataset YOLO was trained on")
print("\n💡 If YOLO detects on synthetic frames:")
print("   1. Model is working but not recognizing video content")
print("   2. Training data was different from your test videos")
print("\n💡 If YOLO detects nothing anywhere:")
print("   1. Model file might be corrupted")
print("   2. Model might not be loaded correctly")
print("\n" + "="*70 + "\n")
