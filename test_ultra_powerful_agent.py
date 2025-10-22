"""
Test Ultra-Powerful Agent - 95% Accuracy Target
===============================================
Tests the agent with:
- Ensemble voting
- Learned patterns
- All models combined
- Detailed accuracy metrics
"""

import cv2
import numpy as np
from utils.ultra_powerful_agent import UltraPowerfulAgent

print("\n" + "="*70)
print("🚀 TESTING ULTRA-POWERFUL AGENT (95% Target)")
print("="*70 + "\n")

# Test videos
videos = [
    "D:\\test.mp4",
    "D:\\WhatsApp Video 2025-10-14 at 20.50.36_5386c77e.mp4"
]

# Initialize agent
print("🎯 Initializing Ultra-Powerful Agent...\n")
agent = UltraPowerfulAgent()

# Process videos
all_events = []

for video_path in videos:
    print("\n" + "="*70)
    print(f"📹 Processing: {video_path.split('\\')[-1]}")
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
    print(f"   FPS: {fps}")
    print(f"   Frames: {total_frames}")
    print(f"   Duration: {duration:.1f}s\n")
    
    print("🔍 Detecting with ensemble voting...\n")
    
    frame_num = 0
    video_events = []
    last_event_frame = -50
    sample_rate = 3  # Process every 3rd frame (more thorough)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_num += 1
        
        if frame_num % sample_rate != 0:
            continue
        
        # Powerful detection
        result = agent.detect(frame, frame_num)
        
        # Report events (avoid duplicates)
        if result.should_alert and frame_num - last_event_frame > 20:
            timestamp = frame_num / fps
            time_str = f"{int(timestamp//60):02d}:{int(timestamp%60):02d}"
            
            event_info = {
                'frame': frame_num,
                'time': time_str,
                'event': result.display_name,
                'risk': result.risk_level,
                'confidence': result.final_confidence,
                'yolo_conf': result.yolo_confidence,
                'pattern_conf': result.pattern_confidence,
                'pattern_boost': result.pattern_boost,
                'models_agree': result.models_agree,
                'agreement_score': result.agreement_score,
                'emotion': result.emotion_result,
                'action': result.action_result,
                'voting': result.voting_results,
                'patterns_used': result.learned_patterns_used
            }
            
            video_events.append(event_info)
            all_events.append(event_info)
            last_event_frame = frame_num
            
            # Print detailed alert
            print(f"\n🚨 [{result.risk_level}] {result.display_name} DETECTED!")
            print(f"   Time: {time_str} (Frame {frame_num})")
            print(f"   Final Confidence: {result.final_confidence:.1%}")
            print(f"\n   📊 Model Breakdown:")
            print(f"      YOLO: {result.yolo_confidence:.1%}")
            print(f"      Pattern Match: {result.pattern_confidence:.1%} ({result.learned_patterns_used} patterns)")
            print(f"      Pattern Boost: +{result.pattern_boost:.1%}")
            
            if result.emotion_result:
                print(f"      Emotion: {result.emotion_result}")
            if result.action_result:
                print(f"      Action: {result.action_result}")
            
            print(f"\n   🎲 Ensemble Voting:")
            for evt, conf in sorted(result.voting_results.items(), key=lambda x: x[1], reverse=True):
                print(f"      {evt}: {conf:.1%}")
            
            print(f"\n   ✅ Models Agree: {'YES' if result.models_agree else 'NO'} (score: {result.agreement_score:.2f})")
        
        # Progress
        if frame_num % 100 == 0:
            progress = (frame_num / total_frames) * 100
            print(f"   Progress: {progress:.1f}%", end='\r')
    
    cap.release()
    
    # Video summary
    print("\n\n" + "="*70)
    print(f"✅ COMPLETED: {video_path.split('\\')[-1]}")
    print("="*70)
    
    print(f"\n📊 DETECTION RESULTS:")
    print(f"   Events Found: {len(video_events)}")
    
    if video_events:
        # Event breakdown
        event_types = {}
        for evt in video_events:
            event_types[evt['event']] = event_types.get(evt['event'], 0) + 1
        
        print(f"\n   Event Breakdown:")
        for event_type, count in event_types.items():
            print(f"      {event_type}: {count}")
        
        # Confidence analysis
        confidences = [evt['confidence'] for evt in video_events]
        avg_conf = np.mean(confidences)
        min_conf = min(confidences)
        max_conf = max(confidences)
        
        print(f"\n   Confidence Analysis:")
        print(f"      Average: {avg_conf:.1%}")
        print(f"      Range: {min_conf:.1%} - {max_conf:.1%}")
        
        # Model agreement
        agreements = [1 if evt['models_agree'] else 0 for evt in video_events]
        agreement_rate = (sum(agreements) / len(agreements)) * 100
        
        print(f"\n   Model Agreement:")
        print(f"      {sum(agreements)}/{len(agreements)} detections ({agreement_rate:.1f}%)")
        
        # Pattern boost analysis
        pattern_boosts = [evt['pattern_boost'] for evt in video_events]
        avg_boost = np.mean(pattern_boosts)
        
        print(f"\n   Pattern Learning Impact:")
        print(f"      Average Boost: +{avg_boost:.1%}")
        print(f"      Patterns Used: {sum(evt['patterns_used'] for evt in video_events)} total")
    
    print("="*70 + "\n")

# Overall statistics
stats = agent.get_stats()

print("\n" + "="*70)
print("🎉 ULTRA-POWERFUL AGENT TEST COMPLETE")
print("="*70)

print(f"\n📊 OVERALL PERFORMANCE:")
print(f"   Total Frames: {stats['total_frames']}")
print(f"   Events Detected: {stats['events_detected']}")
print(f"   Detection Rate: {stats['detection_rate']:.1f}%")

print(f"\n🎯 ACCURACY INDICATORS:")
print(f"   High Confidence Rate: {stats['high_confidence_rate']:.1f}%")
print(f"   Model Agreement Rate: {stats['model_agreement_rate']:.1f}%")
print(f"   Pattern Boost Rate: {stats['pattern_boost_rate']:.1f}%")

print(f"\n🧠 LEARNING IMPACT:")
print(f"   Pattern Boosts: {stats['pattern_boosts']} times")
print(f"   Model Agreements: {stats['model_agreements']} times")

if all_events:
    print(f"\n📈 ALL EVENTS SUMMARY:")
    print(f"   Total Events: {len(all_events)}")
    
    # Group by event type
    event_summary = {}
    for evt in all_events:
        event_type = evt['event']
        if event_type not in event_summary:
            event_summary[event_type] = {
                'count': 0,
                'avg_confidence': [],
                'avg_yolo': [],
                'avg_pattern': []
            }
        
        event_summary[event_type]['count'] += 1
        event_summary[event_type]['avg_confidence'].append(evt['confidence'])
        event_summary[event_type]['avg_yolo'].append(evt['yolo_conf'])
        event_summary[event_type]['avg_pattern'].append(evt['pattern_conf'])
    
    print(f"\n   Per-Event Analysis:")
    for event_type, data in event_summary.items():
        avg_conf = np.mean(data['avg_confidence'])
        avg_yolo = np.mean(data['avg_yolo'])
        avg_pattern = np.mean(data['avg_pattern'])
        
        print(f"\n   {event_type}:")
        print(f"      Count: {data['count']}")
        print(f"      Avg Confidence: {avg_conf:.1%}")
        print(f"      Avg YOLO: {avg_yolo:.1%}")
        print(f"      Avg Pattern: {avg_pattern:.1%}")
        print(f"      Pattern Contribution: +{(avg_conf - avg_yolo):.1%}")

print("\n" + "="*70)
print("💡 ACCURACY IMPROVEMENT TIPS:")
print("="*70)
print("\n1. More Training Data:")
print("   - Add more videos to Kaggle learning")
print("   - Focus on underperforming event types")
print("\n2. Adjust Thresholds:")
print("   - Lower for more detections (may increase false positives)")
print("   - Raise for fewer detections (may miss some events)")
print("\n3. Continuous Learning:")
print("   - Agent learns from every video it processes")
print("   - Accuracy improves over time")
print("\n4. Ensemble Weights:")
print("   - Increase YOLO weight for speed")
print("   - Increase pattern weight for learned events")
print("="*70 + "\n")
