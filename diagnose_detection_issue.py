"""
Detailed Frame-by-Frame Analysis
==================================
Check exactly what YOLO is detecting and why
"""

import cv2
from utils.yolo_wrapper import YOLOWrapper
import numpy as np

def detailed_analysis(video_path: str):
    """Analyze each frame to understand detections"""
    
    print("\n" + "="*70)
    print("🔬 DETAILED DETECTION ANALYSIS")
    print("="*70 + "\n")
    
    print(f"📹 Video: {video_path}\n")
    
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
    
    print("🔍 Analyzing every 30th frame (1 per second)...\n")
    print("="*70)
    
    # Track all detections
    all_detections = {
        'explosion': [],
        'fire': [],
        'fighting': [],
        'vehicle_accident': []
    }
    
    frame_num = 0
    last_event_change = 0
    current_event = None
    event_segments = []
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_num += 1
        
        # Analyze every 30th frame (every second)
        if frame_num % 30 != 0:
            continue
        
        # Detect
        results = yolo.detect(frame)
        detections = results.get('objects', [])
        
        timestamp = frame_num / fps
        
        if detections:
            # Get highest confidence detection
            best_det = max(detections, key=lambda x: x.get('confidence', 0))
            event = best_det.get('event', 'unknown')
            conf = best_det.get('confidence', 0)
            
            all_detections[event].append({
                'frame': frame_num,
                'time': timestamp,
                'confidence': conf
            })
            
            # Track event changes
            if event != current_event:
                if current_event:
                    event_segments.append({
                        'event': current_event,
                        'start_frame': last_event_change,
                        'end_frame': frame_num,
                        'duration': (frame_num - last_event_change) / fps
                    })
                current_event = event
                last_event_change = frame_num
            
            print(f"Frame {frame_num:4d} ({timestamp:5.1f}s): {event.upper():20s} - {conf:5.1%}")
        else:
            if current_event:
                event_segments.append({
                    'event': current_event,
                    'start_frame': last_event_change,
                    'end_frame': frame_num,
                    'duration': (frame_num - last_event_change) / fps
                })
                current_event = None
            print(f"Frame {frame_num:4d} ({timestamp:5.1f}s): NORMAL/NO DETECTION")
    
    # Add final segment
    if current_event:
        event_segments.append({
            'event': current_event,
            'start_frame': last_event_change,
            'end_frame': frame_num,
            'duration': (frame_num - last_event_change) / fps
        })
    
    cap.release()
    
    # Summary
    print("\n" + "="*70)
    print("📊 DETECTION SUMMARY")
    print("="*70)
    
    print(f"\n📋 DETECTIONS BY EVENT TYPE:")
    for event, dets in all_detections.items():
        if dets:
            avg_conf = np.mean([d['confidence'] for d in dets])
            print(f"\n   {event.upper()}:")
            print(f"      Count: {len(dets)}")
            print(f"      Average Confidence: {avg_conf:.1%}")
            print(f"      Time Range: {dets[0]['time']:.1f}s - {dets[-1]['time']:.1f}s")
    
    print(f"\n🎬 EVENT SEGMENTS (continuous periods):")
    print(f"   Found {len(event_segments)} segment(s)")
    for i, seg in enumerate(event_segments, 1):
        start_time = seg['start_frame'] / fps
        end_time = seg['end_frame'] / fps
        print(f"\n   Segment {i}:")
        print(f"      Event: {seg['event'].upper()}")
        print(f"      Time: {start_time:.1f}s - {end_time:.1f}s")
        print(f"      Duration: {seg['duration']:.1f}s")
        print(f"      Frames: {seg['start_frame']} - {seg['end_frame']}")
    
    # Analysis
    print(f"\n" + "="*70)
    print("💡 ANALYSIS")
    print("="*70)
    
    explosion_count = len(all_detections['explosion'])
    accident_count = len(all_detections['vehicle_accident'])
    
    if explosion_count > 0 and accident_count == 0:
        print("\n⚠️  ISSUE DETECTED:")
        print("   Your video contains vehicle accidents")
        print("   But YOLO is detecting them as EXPLOSIONS")
        print("\n❌ Problem: Model is confusing vehicle accidents with explosions")
        print("\n💡 Possible Causes:")
        print("   1. Training data had explosions near vehicles")
        print("   2. Model learned 'fire + vehicle = explosion' instead of 'accident'")
        print("   3. Explosion class dominates (99.5% mAP vs 61.8% for accidents)")
        print("\n✅ Solutions:")
        print("   1. Lower explosion confidence threshold to 0.85+")
        print("   2. Retrain with more vehicle accident examples")
        print("   3. Add post-processing rule: 'if vehicle detected + explosion = accident'")
    
    elif accident_count > explosion_count:
        print("\n✅ CORRECT DETECTION:")
        print(f"   Model correctly detecting vehicle accidents")
    
    elif accident_count > 0 and explosion_count > 0:
        print("\n⚠️  MIXED DETECTIONS:")
        print(f"   Explosions: {explosion_count}")
        print(f"   Accidents: {accident_count}")
        print("   Model is uncertain - some frames detected as each")
    
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    detailed_analysis("D:\\test.mp4")
