"""
Quick Video Analysis
====================
Analyze what's actually in the video before processing
"""

import cv2
from utils.yolo_wrapper import YOLOWrapper

def analyze_video(video_path: str, num_samples: int = 50):
    """Sample frames throughout video to see what's detected"""
    
    print("\n" + "="*70)
    print("🔍 VIDEO CONTENT ANALYSIS")
    print("="*70 + "\n")
    
    print(f"📹 Analyzing: {video_path}\n")
    
    # Load detector
    print("⚡ Loading YOLO...")
    yolo = YOLOWrapper(auto_download=True)
    print("   ✅ Ready\n")
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("❌ Could not open video")
        return
    
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    duration = total_frames / fps
    
    print(f"📊 Video Info:")
    print(f"   Duration: {duration:.1f}s")
    print(f"   Total Frames: {total_frames}")
    print(f"   FPS: {fps}\n")
    
    # Sample frames evenly throughout video
    frame_indices = [int(i * total_frames / num_samples) for i in range(num_samples)]
    
    print(f"🎯 Sampling {num_samples} frames throughout video...\n")
    
    detections_by_conf = {
        'high': [],    # > 0.8
        'medium': [],  # 0.6-0.8
        'low': []      # < 0.6
    }
    
    event_counts = {}
    frames_with_detections = 0
    
    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            continue
        
        # Detect
        results = yolo.detect(frame)
        detections = results.get('objects', [])
        
        if detections:
            frames_with_detections += 1
            
        for det in detections:
            event = det.get('event', 'unknown')
            conf = det.get('confidence', 0)
            
            event_counts[event] = event_counts.get(event, 0) + 1
            
            if conf > 0.8:
                detections_by_conf['high'].append((idx, event, conf))
            elif conf > 0.6:
                detections_by_conf['medium'].append((idx, event, conf))
            else:
                detections_by_conf['low'].append((idx, event, conf))
    
    cap.release()
    
    # Results
    print("="*70)
    print("📊 ANALYSIS RESULTS")
    print("="*70)
    
    print(f"\n🎬 DETECTION COVERAGE:")
    print(f"   Frames Analyzed: {num_samples}")
    print(f"   Frames with Detections: {frames_with_detections}")
    print(f"   Detection Rate: {frames_with_detections/num_samples*100:.1f}%")
    
    if event_counts:
        print(f"\n📋 DETECTED EVENTS:")
        for event, count in sorted(event_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"   {event}: {count} times ({count/num_samples*100:.1f}% of samples)")
    
    print(f"\n🎯 CONFIDENCE DISTRIBUTION:")
    print(f"   High Confidence (>80%): {len(detections_by_conf['high'])} detections")
    print(f"   Medium Confidence (60-80%): {len(detections_by_conf['medium'])} detections")
    print(f"   Low Confidence (<60%): {len(detections_by_conf['low'])} detections")
    
    # Show sample detections
    if detections_by_conf['high']:
        print(f"\n✅ HIGH CONFIDENCE SAMPLES (top 5):")
        for idx, event, conf in detections_by_conf['high'][:5]:
            timestamp = idx / fps
            print(f"   Frame {idx} ({timestamp:.1f}s): {event} - {conf:.1%}")
    
    if detections_by_conf['medium']:
        print(f"\n⚠️  MEDIUM CONFIDENCE SAMPLES (top 3):")
        for idx, event, conf in detections_by_conf['medium'][:3]:
            timestamp = idx / fps
            print(f"   Frame {idx} ({timestamp:.1f}s): {event} - {conf:.1%}")
    
    # Conclusion
    print(f"\n" + "="*70)
    print("💡 CONCLUSION:")
    print("="*70)
    
    if frames_with_detections / num_samples > 0.8:
        print("\n✅ This video contains CONTINUOUS event footage")
        print("   Most/all frames show the detected event")
        print("   This is NORMAL for event-only videos")
    elif frames_with_detections / num_samples > 0.3:
        print("\n⚠️  This video contains INTERMITTENT events")
        print("   Events occur throughout but not continuously")
    else:
        print("\n✅ This video is MOSTLY NORMAL")
        print("   Few or no events detected")
    
    print("\n💡 Recommendation:")
    if frames_with_detections / num_samples > 0.8:
        print("   This appears to be an 'event compilation' video")
        print("   All detections are likely CORRECT")
        print("   Use confidence 0.7+ to filter lower quality detections")
    else:
        print("   Use confidence 0.6+ for balanced detection")
    
    print("="*70 + "\n")


if __name__ == "__main__":
    analyze_video("D:\\test.mp4", num_samples=100)
