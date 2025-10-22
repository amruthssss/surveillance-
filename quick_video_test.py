"""
Quick Video Test - Smart Fusion Engine
Tests on sample frames for faster results
"""

import cv2
import numpy as np
import time

print("\n" + "="*70)
print("🎬 QUICK VIDEO TEST - SMART FUSION ENGINE")
print("="*70 + "\n")

# Video file paths
video_files = [
    "D:\\test.mp4",
    "D:\\WhatsApp Video 2025-10-14 at 20.50.36_5386c77e.mp4"
]

# Initialize Smart Fusion Engine
print("🚀 Initializing Smart Fusion Engine...")
from utils.smart_fusion_engine import SmartFusionEngine

fusion = SmartFusionEngine(
    learning_interval=10,
    boost_threshold=0.6
)
print("✅ Smart Fusion Engine ready\n")

# Process each video (sample frames only)
for video_path in video_files:
    print("="*70)
    print(f"📹 Testing: {video_path.split('\\\\')[-1]}")
    print("="*70 + "\n")
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"❌ Failed to open video: {video_path}\n")
        continue
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    print(f"📊 Video Info:")
    print(f"   Resolution: {width}x{height}")
    print(f"   FPS: {fps:.2f}")
    print(f"   Total Frames: {total_frames}")
    print(f"   Duration: {total_frames/fps:.2f}s\n")
    
    # Sample frames (every 30 frames = 1 second intervals)
    sample_interval = 30
    sample_count = min(20, total_frames // sample_interval)  # Max 20 samples
    
    print(f"🎯 Testing {sample_count} sample frames (1 per second)...\n")
    
    detections_summary = {}
    threat_levels = {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0, 'SAFE': 0}
    processing_times = []
    
    for i in range(sample_count):
        # Jump to frame
        frame_num = i * sample_interval
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        ret, frame = cap.read()
        
        if not ret:
            break
        
        # Run detection
        start = time.time()
        results = fusion.analyze_frame(frame)
        processing_time = (time.time() - start) * 1000
        processing_times.append(processing_time)
        
        # Track results
        threat_levels[results.threat_level] = threat_levels.get(results.threat_level, 0) + 1
        
        if results.should_alert:
            threat = results.primary_threat
            detections_summary[threat] = detections_summary.get(threat, 0) + 1
        
        # Show progress
        status = "🚨" if results.should_alert else "✅"
        print(f"   Frame {frame_num:4d}: {status} {results.primary_threat:15s} "
              f"[{results.threat_level:8s}] Conf: {results.boosted_confidence:.1%} "
              f"({processing_time:.0f}ms)")
    
    cap.release()
    
    # Results
    avg_time = np.mean(processing_times)
    avg_fps = 1000 / avg_time if avg_time > 0 else 0
    
    print("\n" + "-"*70)
    print("📊 RESULTS")
    print("-"*70)
    print(f"   Samples Tested: {sample_count}")
    print(f"   Avg Processing: {avg_time:.2f}ms per frame")
    print(f"   Estimated FPS: {avg_fps:.1f}")
    
    print(f"\n   🎯 Threat Levels:")
    for level, count in threat_levels.items():
        if count > 0:
            pct = (count / sample_count) * 100
            print(f"      {level:10s}: {count:2d} frames ({pct:.0f}%)")
    
    if detections_summary:
        print(f"\n   🚨 Detections Found:")
        for threat, count in sorted(detections_summary.items(), key=lambda x: x[1], reverse=True):
            pct = (count / sample_count) * 100
            print(f"      {threat:15s}: {count:2d} frames ({pct:.0f}%)")
    else:
        print(f"\n   ✅ No threats detected in sample frames")
    
    print("-"*70 + "\n")

# Final summary
print("="*70)
print("✅ QUICK VIDEO TEST COMPLETE")
print("="*70)
print("\n💡 NOTES:")
print("   - This was a quick test on sample frames")
print("   - For full analysis, use test_video_fusion.py")
print("   - Average FPS shows real-time processing capability")
print("\n🎯 NEXT STEPS:")
print("   1. If performance is good: Run full video analysis")
print("   2. Deploy in production: python app.py")
print("   3. Configure camera and start monitoring")
print("\n" + "="*70 + "\n")
