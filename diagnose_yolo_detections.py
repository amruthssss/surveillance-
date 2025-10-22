"""
Diagnostic: Check what YOLO detects in your videos
Shows all detections with confidence scores
"""

import cv2
from utils.yolo_wrapper import YOLOWrapper

print("\n" + "="*70)
print("🔍 YOLO DETECTION DIAGNOSTIC")
print("="*70 + "\n")

# Videos to test
videos = [
    "D:\\test.mp4",
    "D:\\WhatsApp Video 2025-10-14 at 20.50.36_5386c77e.mp4"
]

# Initialize YOLO
print("⚡ Loading YOLO...")
yolo = YOLOWrapper(auto_download=True)
print("✅ YOLO ready\n")

for video_path in videos:
    print("="*70)
    print(f"📹 {video_path.split('\\')[-1]}")
    print("="*70 + "\n")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Could not open video\n")
        continue
    
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"📊 FPS: {fps}, Frames: {total_frames}\n")
    print("🔍 Sampling frames and checking detections...\n")
    
    # Sample 20 frames throughout video
    sample_indices = [int(i * total_frames / 20) for i in range(20)]
    
    detection_summary = {}
    
    for idx in sample_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            continue
        
        # Detect
        results = yolo.detect(frame)
        detections = results.get('detections', [])
        
        if detections:
            timestamp = idx / fps
            time_str = f"{int(timestamp//60):02d}:{int(timestamp%60):02d}"
            
            print(f"📍 Frame {idx} ({time_str}):")
            for det in detections:
                event = det.get('event', 'unknown')
                conf = det.get('confidence', 0)
                class_id = det.get('class_id', -1)
                
                print(f"   • {event} (class {class_id}): {conf:.1%}")
                
                # Track summary
                key = f"{event} (class {class_id})"
                if key not in detection_summary:
                    detection_summary[key] = {'count': 0, 'max_conf': 0, 'avg_conf': []}
                
                detection_summary[key]['count'] += 1
                detection_summary[key]['max_conf'] = max(detection_summary[key]['max_conf'], conf)
                detection_summary[key]['avg_conf'].append(conf)
            
            print()
    
    cap.release()
    
    # Summary
    print("="*70)
    print("📊 DETECTION SUMMARY")
    print("="*70)
    
    if detection_summary:
        print()
        for event, stats in sorted(detection_summary.items(), key=lambda x: x[1]['count'], reverse=True):
            avg_conf = sum(stats['avg_conf']) / len(stats['avg_conf'])
            print(f"🎯 {event}")
            print(f"   Count: {stats['count']} times")
            print(f"   Max Confidence: {stats['max_conf']:.1%}")
            print(f"   Avg Confidence: {avg_conf:.1%}")
            print()
    else:
        print("\n❌ No detections found in this video")
        print("   Possible reasons:")
        print("   1. Video doesn't contain trained events (explosion, fighting, fire, accident)")
        print("   2. Events present but confidence too low")
        print("   3. YOLO model needs retraining on similar data\n")
    
    print("="*70 + "\n")

print("\n" + "="*70)
print("🎯 DIAGNOSTIC COMPLETE")
print("="*70)
print("\n💡 If you see:")
print("   • Many detections with low confidence (<50%)")
print("     → Lower threshold in agent")
print("   • Wrong event names")
print("     → Check class_mapping.py")
print("   • No detections at all")
print("     → Videos may not contain trained events")
print("="*70 + "\n")
