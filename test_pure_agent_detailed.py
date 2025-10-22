"""
IMPROVED PURE PATTERN AGENT - Shows Real Pattern Scores
Displays what patterns actually detect (not just best guess)
Shows confidence for ALL events, not just the winner
"""

import sys
import cv2
import numpy as np
import time
from pathlib import Path

# Load pure agent
sys.path.insert(0, str(Path(__file__).parent.parent))
from pure_agent_enhanced import EnhancedPureAgent

def process_video_with_scores(input_path='test.mp4', output_path='test_PURE_AGENT_SCORES.mp4'):
    """Process video showing ALL pattern scores"""
    
    print("\n" + "="*70)
    print("🧠 PURE PATTERN AGENT - DETAILED SCORES")
    print("="*70)
    print("Shows confidence for ALL events, not just winner")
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
        'high_conf_detections': {},  # Only conf > 0.6
        'all_scores': []
    }
    
    start_time = time.time()
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Get features and ALL pattern scores
        features = agent.extract_features(frame)
        pattern_scores = agent.pattern_matching(features)
        
        # Sort by confidence
        sorted_scores = sorted(pattern_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Store for analysis
        if frame_count <= 10 or frame_count % 100 == 0:
            print(f"\n   Frame {frame_count}:")
            for event, score in sorted_scores[:5]:  # Top 5
                print(f"      {event}: {score:.3f}")
        
        stats['all_scores'].append(sorted_scores)
        
        # Only count as detection if confidence > 0.6 (meaningful)
        best_event, best_score = sorted_scores[0]
        if best_score > 0.6:
            stats['high_conf_detections'][best_event] = stats['high_conf_detections'].get(best_event, 0) + 1
        
        # Draw ALL top scores on frame
        y_pos = 40
        for i, (event, score) in enumerate(sorted_scores[:6]):  # Show top 6
            if score > 0.45:  # Only show if somewhat relevant
                color = (0, 255, 0) if score > 0.6 else ((0, 165, 255) if score > 0.5 else (128, 128, 128))
                text = f"{event}: {score:.3f}"
                cv2.putText(frame, text, (20, y_pos),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                y_pos += 25
        
        # Highlight if high confidence
        if best_score > 0.6:
            cv2.rectangle(frame, (10, 10), (width-10, height-10), (0, 255, 0), 3)
            cv2.putText(frame, f"DETECTED: {best_event}", (20, height-20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        elif best_score > 0.5:
            cv2.putText(frame, f"Uncertain: {best_event}", (20, height-20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
        else:
            cv2.putText(frame, "No clear detection", (20, height-20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (128, 128, 128), 2)
        
        # Method label
        cv2.putText(frame, "PATTERN SCORES (ALL EVENTS)", (width - 350, 30),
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
    
    # Analyze all scores
    print("\n\n" + "="*70)
    print("📊 PATTERN SCORE ANALYSIS")
    print("="*70)
    
    # Average scores across all frames
    avg_scores = {}
    for frame_scores in stats['all_scores']:
        for event, score in frame_scores:
            if event not in avg_scores:
                avg_scores[event] = []
            avg_scores[event].append(score)
    
    print("\n🎯 AVERAGE PATTERN CONFIDENCE (All Frames):")
    sorted_avg = sorted([(e, np.mean(s)) for e, s in avg_scores.items()], key=lambda x: x[1], reverse=True)
    for event, avg_score in sorted_avg:
        print(f"   {event}: {avg_score:.3f}")
    
    print(f"\n✅ HIGH CONFIDENCE DETECTIONS (>0.6):")
    if stats['high_conf_detections']:
        for event, count in sorted(stats['high_conf_detections'].items(), key=lambda x: x[1], reverse=True):
            percent = (count / stats['frames']) * 100
            print(f"   {event}: {count} frames ({percent:.1f}%)")
    else:
        print("   ⚠️  No high-confidence detections!")
        print("   All pattern scores < 0.6 (patterns not confident)")
    
    print(f"\n💡 INTERPRETATION:")
    print("   Score > 0.7: Strong match (reliable)")
    print("   Score 0.6-0.7: Good match (confident)")
    print("   Score 0.5-0.6: Weak match (uncertain)")
    print("   Score < 0.5: No match (random)")
    
    print(f"\n💾 Output: {output_path}")
    print("="*70)

if __name__ == "__main__":
    process_video_with_scores()
