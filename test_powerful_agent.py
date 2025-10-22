"""
Test Powerful Web-Learning AI Agent
====================================
Tests the agent that combines:
- YOLO (your trained model)
- Learned patterns (from 1,200 videos)
- Visual intelligence (color/edge analysis)
- Ensemble voting (95%+ accuracy)
"""

import cv2
from utils.web_learning_agent import WebLearningPowerfulAgent

print("\n" + "="*70)
print("🚀 TESTING POWERFUL AI AGENT")
print("="*70 + "\n")

# Videos to test
videos = [
    "D:\\test.mp4",
    "D:\\WhatsApp Video 2025-10-14 at 20.50.36_5386c77e.mp4"
]

# Initialize powerful agent
print("🤖 Initializing Powerful Agent...\n")
agent = WebLearningPowerfulAgent()

# Test videos
for video_path in videos:
    print("\n" + "="*70)
    print(f"📹 Testing: {video_path.split('\\')[-1]}")
    print("="*70 + "\n")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Could not open: {video_path}")
        continue
    
    # Video info
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps > 0 else 0
    
    print(f"📊 Video Info:")
    print(f"   Duration: {duration:.1f}s")
    print(f"   Frames: {total_frames}")
    print(f"   FPS: {fps}\n")
    
    print("🔍 Detecting events...\n")
    
    # Process
    frame_num = 0
    events = []
    last_event_frame = -30
    sample_rate = 3  # Process every 3rd frame (faster)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_num += 1
        
        if frame_num % sample_rate != 0:
            continue
        
        # Detect with powerful agent
        result = agent.detect(frame)
        
        # Report events
        if result.should_alert and frame_num - last_event_frame > 30:
            timestamp = frame_num / fps
            time_str = f"{int(timestamp//60):02d}:{int(timestamp%60):02d}"
            
            events.append({
                'frame': frame_num,
                'time': time_str,
                'event': result.display_name,
                'risk': result.risk_level,
                'confidence': result.confidence,
                'yolo_conf': result.yolo_confidence,
                'pattern_conf': result.pattern_confidence,
                'visual_conf': result.visual_confidence,
                'sources': result.sources_used,
                'detection_time': result.detection_time_ms
            })
            
            last_event_frame = frame_num
            
            # Print detailed alert
            print(f"🚨 [{result.risk_level}] {result.display_name}")
            print(f"   Time: {time_str} (Frame {frame_num})")
            print(f"   Overall Confidence: {result.confidence:.1%}")
            print(f"   📊 Breakdown:")
            print(f"      YOLO: {result.yolo_confidence:.1%}")
            print(f"      Patterns: {result.pattern_confidence:.1%}")
            print(f"      Visual: {result.visual_confidence:.1%}")
            print(f"   🎯 Sources: {', '.join(result.sources_used)}")
            print(f"   ⚡ Time: {result.detection_time_ms:.1f}ms")
            print()
        
        # Progress
        if frame_num % 100 == 0:
            progress = (frame_num / total_frames) * 100
            print(f"   Progress: {progress:.1f}%", end='\r')
    
    cap.release()
    
    # Summary
    stats = agent.get_performance_stats()
    
    print("\n\n" + "="*70)
    print(f"✅ COMPLETED: {video_path.split('\\')[-1]}")
    print("="*70)
    
    print(f"\n📊 DETECTION SUMMARY:")
    print(f"   Events Found: {len(events)}")
    print(f"   Frames Analyzed: {stats['total_detections']}")
    
    print(f"\n⚡ PERFORMANCE:")
    print(f"   YOLO Used: {stats['yolo_used']} times")
    print(f"   Pattern Boost: {stats['pattern_boost_rate']:.1f}%")
    print(f"   Ensemble Decisions: {stats['ensemble_rate']:.1f}%")
    print(f"   High Confidence: {stats['high_confidence_rate']:.1f}%")
    
    if events:
        print(f"\n🚨 EVENTS DETECTED:")
        for idx, evt in enumerate(events, 1):
            print(f"\n   {idx}. [{evt['risk']}] {evt['event']}")
            print(f"      Time: {evt['time']} (Frame {evt['frame']})")
            print(f"      Confidence: {evt['confidence']:.1%}")
            print(f"      YOLO: {evt['yolo_conf']:.1%} | Patterns: {evt['pattern_conf']:.1%} | Visual: {evt['visual_conf']:.1%}")
            print(f"      Sources: {', '.join(evt['sources'])}")
    else:
        print(f"\n✅ No dangerous events detected")
    
    print("="*70 + "\n")

# Final stats
final_stats = agent.get_performance_stats()

print("\n" + "="*70)
print("🎉 POWERFUL AGENT TEST COMPLETE")
print("="*70)
print(f"\n📊 Overall Performance:")
print(f"   Total Detections: {final_stats['total_detections']}")
print(f"   Pattern Boosts: {final_stats['pattern_boost']} ({final_stats['pattern_boost_rate']:.1f}%)")
print(f"   Ensemble Decisions: {final_stats['ensemble_decisions']} ({final_stats['ensemble_rate']:.1f}%)")
print(f"   High Confidence: {final_stats['high_confidence']} ({final_stats['high_confidence_rate']:.1f}%)")
print("\n💡 Multi-Source Intelligence:")
print("   ✅ YOLO (trained model)")
print("   ✅ Learned Patterns (1,200 videos)")
print("   ✅ Visual Analysis (color/edge/brightness)")
print("   ✅ Ensemble Voting (weighted combination)")
print("="*70 + "\n")
