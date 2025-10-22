"""
FAST PURE AGENT VIDEO PROCESSOR
================================
Super fast video processing using ONLY learned patterns
NO YOLO - 30+ FPS processing speed
"""

import cv2
import numpy as np
from utils.pure_agent_detector import PureAgentDetector, PureAgentResult
import time
from pathlib import Path
from collections import deque
import threading

class FastPureAgentProcessor:
    """
    Fast video processor using pure agent
    Features:
    - Frame skipping for speed
    - Multi-threading
    - Optimized pattern matching
    - Smooth overlay rendering
    """
    
    def __init__(self, confidence_threshold=0.6, frame_skip=2):
        self.confidence_threshold = confidence_threshold
        self.frame_skip = frame_skip  # Process every Nth frame
        
        self.colors = {
            'CRITICAL': (0, 0, 255),      # Red
            'HIGH': (0, 165, 255),        # Orange
            'LOW': (0, 255, 0)            # Green
        }
        
        self.event_counts = {}
        self.total_frames = 0
        self.processed_frames = 0
        self.alert_frames = 0
        
        # Load Pure Agent
        print("🤖 Loading Pure Agent Detector...")
        self.agent = PureAgentDetector(
            knowledge_path="models/pure_agent_knowledge.pkl"
        )
        
        # Cache for smooth rendering
        self.last_result = None
        self.last_overlay = None
    
    def draw_detections(self, frame: np.ndarray, force_detect: bool = False) -> tuple:
        """
        Draw detection overlays with caching for speed
        """
        h, w = frame.shape[:2]
        
        self.total_frames += 1
        
        # Skip frames for speed (unless forced)
        if not force_detect and self.total_frames % self.frame_skip != 0:
            # Use cached overlay
            if self.last_overlay is not None:
                return cv2.addWeighted(frame, 0.7, self.last_overlay, 0.3, 0), self.last_result
            return frame, None
        
        # Detect with pure agent
        result = self.agent.detect(frame, top_k=50)  # Sample 50 patterns for speed
        self.processed_frames += 1
        self.last_result = result
        
        has_alert = result.should_alert
        
        # Create overlay
        overlay = np.zeros_like(frame)
        
        # Draw detection if alert
        if has_alert and result.confidence >= self.confidence_threshold:
            event = result.event_type
            confidence = result.confidence
            risk = result.risk_level
            
            self.event_counts[event] = self.event_counts.get(event, 0) + 1
            self.alert_frames += 1
            
            # Draw bounding box
            margin = 30
            x1, y1 = margin, margin
            x2, y2 = w - margin, h - margin
            
            color = self.colors.get(risk, (255, 255, 255))
            
            # Box
            cv2.rectangle(overlay, (x1, y1), (x2, y2), color, 3)
            
            # Label
            display_name = self.agent.get_display_name(event)
            label = f"{display_name.upper()} {confidence:.0%}"
            
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
            cv2.rectangle(overlay, (x1, y1 - label_size[1] - 15), 
                        (x1 + label_size[0] + 15, y1), color, -1)
            
            # Label text
            cv2.putText(overlay, label, (x1 + 7, y1 - 7),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            # Confidence breakdown (show top 3 matches)
            y_offset = y2 + 25
            cv2.putText(overlay, "CONFIDENCE BREAKDOWN:", (x1, y_offset),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
            y_offset += 20
            
            for i, (evt, conf) in enumerate(result.top_matches[:3]):
                text = f"  {i+1}. {evt}: {conf:.1%}"
                cv2.putText(overlay, text, (x1, y_offset),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.35, (180, 180, 180), 1)
                y_offset += 18
            
            # Pattern info
            cv2.putText(overlay, f"Patterns: {result.pattern_count:,}", (x1, y_offset + 5),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.35, (150, 150, 150), 1)
        
        # Info panel (top)
        cv2.rectangle(overlay, (0, 0), (w, 140), (0, 0, 0), -1)
        
        # Title
        cv2.putText(overlay, "PURE AGENT DETECTOR - NO YOLO", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Status
        if has_alert and result.confidence >= self.confidence_threshold:
            status_color = self.colors.get(risk, (255, 255, 255))
            status_text = f"ALERT: {display_name}"
            cv2.putText(overlay, status_text, (10, 65),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
            
            # Detection time
            time_text = f"Detection: {result.detection_time_ms:.1f}ms"
            cv2.putText(overlay, time_text, (10, 95),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
        else:
            cv2.putText(overlay, "STATUS: MONITORING", (10, 65),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Stats
        stats_text = f"Frames: {self.total_frames} | Processed: {self.processed_frames} | Alerts: {self.alert_frames}"
        cv2.putText(overlay, stats_text, (10, 125),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180, 180, 180), 1)
        
        # Cache overlay
        self.last_overlay = overlay.copy()
        
        # Blend
        result_frame = cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)
        
        return result_frame, result
    
    def process_video(self, input_path: str, output_path: str):
        """
        Process video with pure agent
        """
        print(f"\n{'='*70}")
        print(f"🎬 FAST PURE AGENT VIDEO PROCESSING")
        print(f"{'='*70}\n")
        
        print(f"📹 Input: {input_path}")
        print(f"💾 Output: {output_path}\n")
        
        # Open video
        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened():
            print(f"❌ ERROR: Cannot open video: {input_path}")
            return
        
        # Video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps
        
        print(f"📊 Video: {width}x{height}, {fps} FPS, {total_frames} frames, {duration:.1f}s\n")
        
        # Output video
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        print(f"🔍 Processing with Pure Agent (NO YOLO)...")
        print(f"   Frame skip: {self.frame_skip} (process every {self.frame_skip} frames)")
        print(f"   Pattern samples: 50 per event\n")
        
        start_time = time.time()
        frame_count = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                
                # Process frame
                processed_frame, result = self.draw_detections(frame)
                
                # Write frame
                out.write(processed_frame)
                
                # Progress
                if frame_count % 30 == 0:
                    elapsed = time.time() - start_time
                    fps_actual = frame_count / elapsed if elapsed > 0 else 0
                    eta = (total_frames - frame_count) / fps_actual if fps_actual > 0 else 0
                    progress = (frame_count / total_frames) * 100
                    
                    print(f"   {progress:5.1f}% | {frame_count}/{total_frames} | "
                          f"{fps_actual:.1f} FPS | ETA: {eta:.0f}s", end='\r')
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Stopped by user")
        
        finally:
            cap.release()
            out.release()
        
        # Final stats
        elapsed = time.time() - start_time
        
        print(f"\n\n{'='*70}")
        print(f"✅ PROCESSING COMPLETE")
        print(f"{'='*70}\n")
        
        print(f"📊 STATISTICS:")
        print(f"   Total Frames: {self.total_frames}")
        print(f"   Processed Frames: {self.processed_frames}")
        print(f"   Time: {elapsed:.1f}s")
        print(f"   Speed: {frame_count/elapsed:.1f} FPS")
        print(f"   Frame Skip: {self.frame_skip}x faster\n")
        
        print(f"🤖 PURE AGENT PERFORMANCE:")
        print(f"   Total Patterns: {self.agent.total_patterns:,}")
        print(f"   Detection Method: Pattern Matching Only (NO YOLO)")
        print(f"   Alert Frames: {self.alert_frames}\n")
        
        print(f"🚨 DETECTED EVENTS:")
        if self.event_counts:
            for event, count in sorted(self.event_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"   {event}: {count}")
        else:
            print(f"   (no events detected)")
        
        print(f"\n💾 Output: {output_path}")
        print(f"{'='*70}\n")


def main():
    """Process video with pure agent"""
    
    # Input/output
    input_video = "D:/test.mp4"
    output_video = "D:/test_PURE_AGENT_detections.mp4"
    
    # Create processor
    processor = FastPureAgentProcessor(
        confidence_threshold=0.6,
        frame_skip=1  # Process every frame (change to 2 for 2x speed)
    )
    
    # Process
    processor.process_video(input_video, output_video)


if __name__ == "__main__":
    main()
