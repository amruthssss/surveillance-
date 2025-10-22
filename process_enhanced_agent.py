"""
FAST VIDEO PROCESSOR - ENHANCED PURE AGENT
===========================================
Uses pure agent + selective AI models
NO YOLO, NO SVM
"""

import cv2
import numpy as np
import time
from pure_agent_enhanced import EnhancedPureAgent

class EnhancedAgentProcessor:
    """Fast video processor with enhanced pure agent"""
    
    def __init__(self):
        # Load enhanced agent
        self.agent = EnhancedPureAgent(knowledge_path="models/pure_agent_knowledge.pkl")
        
        # Statistics
        self.total_frames = 0
        self.alert_frames = 0
        self.event_counts = {}
        
        # Display settings
        self.colors = {
            'explosion': (0, 69, 255),      # Orange
            'fire': (0, 140, 255),          # Dark Orange
            'smoke': (128, 128, 128),       # Gray
            'fighting': (0, 0, 255),        # Red
            'vehicle_accident': (0, 255, 255)  # Yellow
        }
    
    def draw_detections(self, frame: np.ndarray, result: dict) -> np.ndarray:
        """Draw detection results on frame"""
        h, w = frame.shape[:2]
        overlay = frame.copy()
        
        event = result['event_type']
        confidence = result['confidence']
        
        if result['should_alert']:
            # Draw colored border
            color = self.colors.get(event, (255, 255, 255))
            thickness = 8
            cv2.rectangle(overlay, (thickness, thickness), 
                         (w-thickness, h-thickness), color, thickness)
            
            # Event label
            label = f"{event.upper().replace('_', ' ')}"
            font = cv2.FONT_HERSHEY_DUPLEX  # Changed from FONT_HERSHEY_BOLD
            scale = 1.2
            thick = 3
            
            # Get text size
            (tw, th), _ = cv2.getTextSize(label, font, scale, thick)
            
            # Draw background
            cv2.rectangle(overlay, (10, 10), (tw + 30, th + 40), color, -1)
            cv2.putText(overlay, label, (20, th + 25), font, scale, (255, 255, 255), thick)
            
            # Confidence bar
            bar_width = int((w - 40) * confidence)
            cv2.rectangle(overlay, (20, th + 50), (20 + bar_width, th + 70), color, -1)
            cv2.rectangle(overlay, (20, th + 50), (w - 20, th + 70), (255, 255, 255), 2)
            
            # Confidence text
            conf_text = f"{confidence*100:.1f}%"
            cv2.putText(overlay, conf_text, (w - 120, th + 67), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Show model contributions
            y_offset = th + 100
            
            # Pattern confidence
            pattern_text = f"Pattern: {result['pattern_confidence']*100:.1f}%"
            cv2.putText(overlay, pattern_text, (20, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            y_offset += 25
            
            # Emotion boost
            if result['emotion_boost'] > 0:
                emotion_text = f"Emotion: {result['emotion']} (+{result['emotion_boost']*100:.1f}%)"
                cv2.putText(overlay, emotion_text, (20, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                y_offset += 25
            
            # Action boost
            if result['action_boost'] > 0:
                action_text = f"Action: (+{result['action_boost']*100:.1f}%)"
                cv2.putText(overlay, action_text, (20, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Blend overlay
        frame = cv2.addWeighted(overlay, 0.9, frame, 0.1, 0)
        
        return frame
    
    def process_video(self, input_path: str, output_path: str):
        """Process video with enhanced agent"""
        print(f"\n{'='*70}")
        print("🎬 ENHANCED AGENT VIDEO PROCESSING")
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
        print("🔍 Processing...")
        start_time = time.time()
        frame_count = 0
        last_result = None
        
        # Sample rate for speed (process every Nth frame)
        sample_rate = 2  # Process every 2nd frame
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            self.total_frames += 1
            frame_count += 1
            
            # Process only sampled frames
            if frame_count % sample_rate == 0:
                result = self.agent.detect(frame)
                last_result = result
                
                # Count events
                if result['should_alert']:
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
        
        print(f"\n🤖 ENHANCED AGENT PERFORMANCE:")
        stats = self.agent.get_stats()
        print(f"   Pattern Match Rate: {stats['pattern_match_rate']:.1f}%")
        print(f"   Emotion Assist Rate: {stats['emotion_assist_rate']:.1f}%")
        print(f"   Action Assist Rate: {stats['action_assist_rate']:.1f}%")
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
    processor = EnhancedAgentProcessor()
    
    # Process test video
    input_video = "D:/test.mp4"
    output_video = "D:/test_ENHANCED_AGENT.mp4"
    
    processor.process_video(input_video, output_video)
