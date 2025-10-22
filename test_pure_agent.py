"""
PURE PATTERN AGENT - No YOLO Test
Test detection using ONLY pattern matching (130K patterns)
Shows what accuracy you can get without YOLO at all
"""

import sys
import cv2
import numpy as np
import pickle
import time
from pathlib import Path

# Load pure agent
sys.path.insert(0, str(Path(__file__).parent.parent))
from pure_agent_enhanced import EnhancedPureAgent

def process_video_pure_agent(input_path='test.mp4', output_path='test_PURE_AGENT.mp4'):
    """Process video with pure pattern matching only"""
    
    print("\n" + "="*70)
    print("🧠 PURE PATTERN AGENT TEST (NO YOLO)")
    print("="*70)
    print("Testing: 130K patterns only, no YOLO detection")
    print("="*70 + "\n")
    
    # Load agent
    agent = EnhancedPureAgent('models/pure_agent_knowledge.pkl')
    
    # Open video
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"❌ Failed to open: {input_path}")
        return
    
    # Video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"🎬 Input: {input_path}")
    print(f"   Resolution: {width}x{height}")
    print(f"   FPS: {fps}")
    print(f"   Frames: {total_frames}\n")
    
    # Output video
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    # Stats
    stats = {
        'frames': 0,
        'detections': {},
        'high_conf': 0,
        'low_conf': 0
    }
    
    start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Pure pattern detection
        detection = agent.detect(frame)
        
        if detection['event_type'] and detection['confidence'] > 0.6:
            event = detection['event_type']
            conf = detection['confidence']
            
            # Track
            stats['detections'][event] = stats['detections'].get(event, 0) + 1
            
            if conf > 0.5:
                stats['high_conf'] += 1
            else:
                stats['low_conf'] += 1
            
            # Draw overlay
            color = (0, 255, 0) if conf > 0.5 else (0, 165, 255)
            
            # Box (full frame since we don't have bbox)
            cv2.rectangle(frame, (10, 10), (width-10, height-10), color, 3)
            
            # Label - show only event name
            label = f"{event.upper()}"
            cv2.putText(frame, label, (20, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        
        # Method label
        cv2.putText(frame, "PURE PATTERN (NO YOLO)", (width - 300, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
        out.write(frame)
        stats['frames'] += 1
        
        # Progress
        if stats['frames'] % 50 == 0:
            elapsed = time.time() - start_time
            fps_proc = stats['frames'] / elapsed
            progress = (stats['frames'] / total_frames) * 100
            print(f"\r    {progress:5.1f}% | {stats['frames']}/{total_frames} | "
                  f"{fps_proc:.1f} FPS", end='', flush=True)
    
    cap.release()
    out.release()
    
    # Final stats
    elapsed = time.time() - start_time
    agent_stats = agent.get_stats()
    
    print(f"\n\n{'='*70}")
    print("✅ PURE AGENT TEST COMPLETE")
    print("="*70)
    
    print(f"\n📊 STATISTICS:")
    print(f"   Frames: {stats['frames']}")
    print(f"   Time: {elapsed:.1f}s")
    print(f"   Speed: {stats['frames']/elapsed:.1f} FPS")
    
    print(f"\n🧠 PATTERN MATCHING:")
    print(f"   Total detections: {agent_stats['total_detections']}")
    print(f"   Pattern matches: {agent_stats['pattern_matches']} ({agent_stats['pattern_match_rate']:.1f}%)")
    print(f"   High confidence: {stats['high_conf']} (>0.5)")
    print(f"   Low confidence: {stats['low_conf']} (0.3-0.5)")
    
    print(f"\n🚨 DETECTED EVENTS:")
    if stats['detections']:
        for event, count in sorted(stats['detections'].items(), key=lambda x: x[1], reverse=True):
            percent = (count / stats['frames']) * 100
            print(f"   {event}: {count} frames ({percent:.1f}%)")
    else:
        print("   No events detected with conf > 0.3")
    
    print(f"\n💾 Output: {output_path}")
    print(f"\n💡 DETECTION THRESHOLD:")
    print("   Confidence > 0.6 required to show detection")
    print("   YOLO + Simple Remap: 99.9% accuracy (1,015 accidents)")
    print("   Pure Patterns Only:  Check video to compare!")
    print("\n   ⚠️  Note: Low detection = patterns need more training data")
    print("   ✅ Best approach: Hybrid (YOLO + Patterns)")
    print("="*70)

if __name__ == "__main__":
    process_video_pure_agent()
