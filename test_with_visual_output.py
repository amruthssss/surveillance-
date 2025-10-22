"""
Comprehensive Video Test with Visual Output
============================================
Tests videos with:
- Lower detection threshold (0.15 instead of 0.5)
- More frames processed (every 3rd frame)
- Visual output saved to see what YOLO detects
- Detailed statistics
"""

import cv2
import numpy as np
from utils.yolo_wrapper import YOLOWrapper
from models.class_mapping import DISPLAY_NAMES, RISK_LEVELS
from pathlib import Path

print("\n" + "="*70)
print("🎥 COMPREHENSIVE VIDEO DETECTION TEST")
print("="*70 + "\n")

# Videos to test
videos = [
    "D:\\test.mp4",
    "D:\\WhatsApp Video 2025-10-14 at 20.50.36_5386c77e.mp4"
]

# Create output directory for visualizations
output_dir = Path("detection_output")
output_dir.mkdir(exist_ok=True)

# Initialize YOLO with LOWER threshold
print("⚡ Loading YOLO with LOWER threshold (more sensitive)...")
yolo = YOLOWrapper(auto_download=True, confidence_threshold=0.15)  # Lower threshold
print("✅ YOLO ready\n")

# Process videos
for video_path in videos:
    video_name = Path(video_path).stem
    print("\n" + "="*70)
    print(f"📹 Testing: {video_name}")
    print("="*70 + "\n")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Could not open: {video_path}")
        continue
    
    # Video info
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"📊 Video Info:")
    print(f"   Resolution: {width}x{height}")
    print(f"   FPS: {fps}")
    print(f"   Total Frames: {total_frames}")
    print(f"   Duration: {total_frames/fps:.1f}s\n")
    
    # Statistics
    frame_count = 0
    frames_processed = 0
    detections_by_type = {}
    sample_detections = []
    
    print("🔍 Processing (every 3rd frame, threshold=0.15)...\n")
    
    # Process every 3rd frame
    sample_rate = 3
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Skip frames
        if frame_count % sample_rate != 0:
            continue
        
        frames_processed += 1
        
        # Detect with lower threshold
        results = yolo.detect(frame)
        detections = results.get('detections', [])
        
        if detections:
            for detection in detections:
                event = detection.get('event', 'unknown')
                conf = detection.get('confidence', 0)
                bbox = detection.get('bbox', [])
                
                # Count detections
                if event not in detections_by_type:
                    detections_by_type[event] = 0
                detections_by_type[event] += 1
                
                # Save sample detections (first 10)
                if len(sample_detections) < 10:
                    timestamp = frame_count / fps
                    time_str = f"{int(timestamp//60):02d}:{int(timestamp%60):02d}"
                    
                    # Draw bounding box on frame
                    if bbox and len(bbox) == 4:
                        x1, y1, x2, y2 = bbox
                        color = (0, 255, 0) if conf > 0.5 else (0, 165, 255)  # Green if high conf, orange if low
                        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                        label = f"{event} {conf:.2f}"
                        cv2.putText(frame, label, (int(x1), int(y1)-10), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                    
                    # Save annotated frame
                    output_path = output_dir / f"{video_name}_frame_{frame_count}_{event}.jpg"
                    cv2.imwrite(str(output_path), frame)
                    
                    sample_detections.append({
                        'frame': frame_count,
                        'time': time_str,
                        'event': event,
                        'confidence': conf,
                        'saved_image': str(output_path)
                    })
                    
                    print(f"✅ Detected: {event} ({conf:.1%}) at {time_str} (Frame {frame_count})")
        
        # Progress
        if frames_processed % 100 == 0:
            progress = (frame_count / total_frames) * 100
            print(f"   Progress: {progress:.1f}% ({frame_count}/{total_frames} frames)", end='\r')
    
    cap.release()
    
    # Summary
    print("\n\n" + "="*70)
    print(f"📊 RESULTS FOR: {video_name}")
    print("="*70)
    
    print(f"\n📈 Processing Stats:")
    print(f"   Total Frames: {frame_count}")
    print(f"   Frames Processed: {frames_processed}")
    print(f"   Sample Rate: Every {sample_rate} frames")
    
    if detections_by_type:
        print(f"\n✅ DETECTIONS FOUND:")
        total_detections = sum(detections_by_type.values())
        print(f"   Total Detections: {total_detections}")
        print(f"\n   By Event Type:")
        for event, count in sorted(detections_by_type.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / total_detections) * 100
            print(f"      {event}: {count} ({percentage:.1f}%)")
        
        if sample_detections:
            print(f"\n📸 Sample Detections (saved with bounding boxes):")
            for i, det in enumerate(sample_detections[:5], 1):
                print(f"\n   {i}. {det['event']} at {det['time']}")
                print(f"      Confidence: {det['confidence']:.1%}")
                print(f"      Frame: {det['frame']}")
                print(f"      Image: {det['saved_image']}")
    else:
        print(f"\n❌ NO DETECTIONS FOUND")
        print(f"\n🔍 Possible Reasons:")
        print(f"   1. Video content doesn't match YOLO training data")
        print(f"   2. Events are too brief or small in frame")
        print(f"   3. Video quality/lighting different from training")
        print(f"   4. YOLO model needs retraining on this type of footage")
    
    print("="*70 + "\n")

# Final summary
print("\n" + "="*70)
print("🎯 TEST COMPLETE")
print("="*70)
print(f"\n💡 Settings Used:")
print(f"   Detection Threshold: 0.15 (15% - very sensitive)")
print(f"   Sample Rate: Every 3 frames")
print(f"   Output Directory: {output_dir}")
print(f"\n📁 Check '{output_dir}' folder for images with bounding boxes")
print("="*70 + "\n")
