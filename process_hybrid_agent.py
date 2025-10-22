"""
HYBRID INTELLIGENT VIDEO PROCESSOR
===================================
Fast & accurate video processing with:
- Custom YOLO (primary)
- 50K patterns (validator)
- Emotion AI (assist)
"""

import cv2
import numpy as np
import time
from hybrid_intelligent_agent import HybridIntelligentAgent

class HybridVideoProcessor:
    """Fast video processor with hybrid intelligence"""
    
    def __init__(self):
        # Load hybrid agent
        self.agent = HybridIntelligentAgent(
            yolo_path="models/best.pt",
            pattern_path="models/pure_agent_knowledge.pkl"
        )
        
        # Statistics
        self.total_frames = 0
        self.alert_frames = 0
        self.event_counts = {}
        
        # Colors for display
        self.colors = {
            'explosion': (0, 69, 255),         # Orange
            'fire': (0, 140, 255),             # Dark Orange
            'smoke': (128, 128, 128),          # Gray
            'fighting': (0, 0, 255),           # Red
            'vehicle_accident': (0, 255, 255)  # Yellow
        }
    
    def draw_detections(self, frame: np.ndarray, result: dict) -> np.ndarray:
        """Draw hybrid detection results"""
        h, w = frame.shape[:2]
        overlay = frame.copy()
        
        if not result['should_alert'] or result['event_type'] is None:
            return frame
        
        event = result['event_type']
        confidence = result['confidence']
        color = self.colors.get(event, (255, 255, 255))
        
        # Draw bounding box if available
        if result['bounding_box'] is not None:
            x1, y1, x2, y2 = result['bounding_box'].astype(int)
            cv2.rectangle(overlay, (x1, y1), (x2, y2), color, 3)
        else:
            # Draw border
            thickness = 6
            cv2.rectangle(overlay, (thickness, thickness), 
                         (w-thickness, h-thickness), color, thickness)
        
        # Event label with decision source
        label = f"{event.upper().replace('_', ' ')}"
        source_label = result['decision_source']
        
        font = cv2.FONT_HERSHEY_SIMPLEX
        scale = 0.8
        thick = 2
        
        # Background for label
        (tw, th), _ = cv2.getTextSize(label, font, scale, thick)
        cv2.rectangle(overlay, (10, 10), (tw + 20, th + 50), color, -1)
        cv2.putText(overlay, label, (15, th + 20), font, scale, (255, 255, 255), thick)
        
        # Decision source
        cv2.putText(overlay, source_label, (15, th + 42), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Confidence breakdown
        y_offset = th + 75
        
        # Overall confidence bar
        bar_width = int((w - 40) * confidence)
        cv2.rectangle(overlay, (20, y_offset), (20 + bar_width, y_offset + 15), color, -1)
        cv2.rectangle(overlay, (20, y_offset), (w - 20, y_offset + 15), (255, 255, 255), 2)
        conf_text = f"Overall: {confidence*100:.1f}%"
        cv2.putText(overlay, conf_text, (w - 150, y_offset + 12), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        y_offset += 25
        
        # YOLO confidence
        yolo_text = f"YOLO: {result['yolo_confidence']*100:.1f}% ({result['yolo_event'] or 'N/A'})"
        cv2.putText(overlay, yolo_text, (20, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        y_offset += 20
        
        # Pattern confidence
        pattern_text = f"Pattern: {result['pattern_confidence']*100:.1f}%"
        cv2.putText(overlay, pattern_text, (20, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        y_offset += 20
        
        # Emotion if present
        if result['emotion_boost'] > 0:
            emotion_text = f"Emotion: {result['emotion']} (+{result['emotion_boost']*100:.1f}%)"
            cv2.putText(overlay, emotion_text, (20, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        # Blend
        frame = cv2.addWeighted(overlay, 0.85, frame, 0.15, 0)
        
        return frame
    
    def process_video(self, input_path: str, output_path: str):
        """Process video with hybrid intelligence"""
        print(f"\n{'='*70}")
        print("🎬 HYBRID INTELLIGENT VIDEO PROCESSING")
        print(f"{'='*70}\n")
        print(f"📹 Input: {input_path}")
        print(f"💾 Output: {output_path}\n")
        
        # Open video
        cap = cv2.VideoCapture(input_path)
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"📊 Video: {width}x{height}, {fps} FPS, {total_frames} frames\n")
        
        # Create writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        # Processing
        print("🔍 Processing with Hybrid Intelligence...")
        print("   Strategy: YOLO (60%) + Patterns (30%) + Emotion (10%)\n")
        
        start_time = time.time()
        frame_count = 0
        last_result = None
        
        # Sample rate (process every 2nd frame for speed)
        sample_rate = 2
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            self.total_frames += 1
            frame_count += 1
            
            # Process sampled frames
            if frame_count % sample_rate == 0:
                result = self.agent.detect(frame)
                last_result = result
                
                # Count events
                if result['should_alert'] and result['event_type']:
                    self.alert_frames += 1
                    event = result['event_type']
                    self.event_counts[event] = self.event_counts.get(event, 0) + 1
            
            # Draw using last result
            if last_result:
                frame = self.draw_detections(frame, last_result)
            
            out.write(frame)
            
            # Progress
            if frame_count % 30 == 0:
                elapsed = time.time() - start_time
                fps_current = frame_count / elapsed
                eta = (total_frames - frame_count) / fps_current
                progress = (frame_count / total_frames) * 100
                print(f"   {progress:5.1f}% | {frame_count}/{total_frames} | "
                      f"{fps_current:.1f} FPS | ETA: {eta:.0f}s", end='\r')
        
        cap.release()
        out.release()
        
        elapsed = time.time() - start_time
        
        print(f"\n\n{'='*70}")
        print("✅ PROCESSING COMPLETE")
        print(f"{'='*70}\n")
        
        print(f"📊 STATISTICS:")
        print(f"   Frames: {self.total_frames}")
        print(f"   Time: {elapsed:.1f}s")
        print(f"   Speed: {frame_count/elapsed:.1f} FPS")
        
        print(f"\n🤖 HYBRID AGENT PERFORMANCE:")
        stats = self.agent.get_stats()
        print(f"   YOLO Primary Rate: {stats['yolo_primary_rate']:.1f}%")
        print(f"   Pattern Validated Rate: {stats['pattern_validated_rate']:.1f}%")
        print(f"   Pattern Corrected Rate: {stats['pattern_corrected_rate']:.1f}%")
        print(f"   Emotion Assist Rate: {stats['emotion_assist_rate']:.1f}%")
        print(f"   High Confidence Rate: {stats['high_confidence_rate']:.1f}%")
        
        print(f"\n🚨 DETECTIONS:")
        print(f"   Alert Frames: {self.alert_frames}")
        
        if self.event_counts:
            print(f"\n📋 EVENTS:")
            for event, count in sorted(self.event_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"   {event}: {count}")
        
        print(f"\n💾 Output: {output_path}")
        print(f"{'='*70}\n")


if __name__ == "__main__":
    processor = HybridVideoProcessor()
    
    # Process test video
    input_video = "D:/test.mp4"
    output_video = "D:/test_HYBRID_INTELLIGENT.mp4"
    
    processor.process_video(input_video, output_video)
