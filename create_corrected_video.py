"""
Fixed Video Processor with Smart Detection Correction
======================================================
Fixes the explosion/accident confusion issue
"""

import cv2
import numpy as np
from utils.web_learning_agent import WebLearningPowerfulAgent
import time
from pathlib import Path

class SmartVideoProcessor:
    """Video processor with Powerful AI Agent"""
    
    def __init__(self, confidence_threshold=0.6):
        self.confidence_threshold = confidence_threshold
        self.colors = {
            'CRITICAL': (0, 0, 255),      # Red
            'HIGH': (0, 165, 255),        # Orange  
        }
        
        self.event_counts = {}
        self.total_frames = 0
        self.alert_frames = 0
        
        # Load Powerful Agent (with video + web knowledge)
        print("🤖 Loading Powerful AI Agent...")
        self.agent = WebLearningPowerfulAgent(
            knowledge_path="models/agent_knowledge.pkl",
            web_knowledge_path="models/web_learned_knowledge.pkl"
        )
    
    def draw_detections(self, frame: np.ndarray) -> tuple:
        """Draw detection overlays using Powerful Agent"""
        h, w = frame.shape[:2]
        
        # Use Powerful Agent for detection
        result = self.agent.detect(frame)
        
        self.total_frames += 1
        has_alert = result.should_alert
        
        # Draw detection if alert
        if has_alert and result.confidence >= self.confidence_threshold:
            event = result.event_type
            display_name = result.display_name
            confidence = result.confidence
            risk = result.risk_level
            
            self.event_counts[event] = self.event_counts.get(event, 0) + 1
            self.alert_frames += 1
            
            # Draw bounding box (full frame or specific bbox if available)
            margin = 30
            x1, y1 = margin, margin
            x2, y2 = w - margin, h - margin
            
            color = self.colors.get(risk, (255, 255, 255))
            
            # Box
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
            
            # Label
            label = f"{display_name.upper()} {confidence:.0%}"
            
            # Show intelligence sources
            sources = ', '.join(result.sources_used[:2])  # Show first 2 sources
            
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
            cv2.rectangle(frame, (x1, y1 - label_size[1] - 15), 
                        (x1 + label_size[0] + 15, y1), color, -1)
            
            # Label text
            cv2.putText(frame, label, (x1 + 7, y1 - 7),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            # Source info (small text below box)
            source_text = f"AI: {sources}"
            cv2.putText(frame, source_text, (x1, y2 + 20),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        
        # Info panel (top)
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 160), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        # Title
        cv2.putText(frame, "POWERFUL AI AGENT - MULTI-SOURCE INTELLIGENCE", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Status
        if has_alert:
            status_color = (0, 165, 255)
            status_text = f"DETECTED: {display_name}"
            
            # Show confidence breakdown
            conf_text = f"Conf: {confidence:.0%} (YOLO:{result.yolo_confidence:.0%} Pattern:{result.pattern_confidence:.0%} Visual:{result.visual_confidence:.0%})"
            cv2.putText(frame, conf_text, (10, 100),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 255), 1)
        else:
            status_color = (0, 255, 0)
            status_text = "NORMAL - No events"
        
        cv2.putText(frame, status_text, (10, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        # Statistics
        alert_rate = (self.alert_frames / self.total_frames * 100) if self.total_frames > 0 else 0
        cv2.putText(frame, f"Frames: {self.total_frames} | Alerts: {self.alert_frames} ({alert_rate:.1f}%)", 
                   (10, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Agent stats
        stats = self.agent.get_performance_stats()
        cv2.putText(frame, f"Pattern Boost: {stats['pattern_boost_rate']:.0f}% | Ensemble: {stats['ensemble_rate']:.0f}%", 
                   (10, 155), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 100), 1)
        
        # Event counts (bottom right)
        if self.event_counts:
            y_start = h - 35 - (len(self.event_counts) * 30)
            x_start = w - 300
            
            overlay = frame.copy()
            cv2.rectangle(overlay, (x_start - 10, y_start - 40), 
                        (w, h), (0, 0, 0), -1)
            frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
            
            cv2.putText(frame, "DETECTED EVENTS", (x_start, y_start),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            y_pos = y_start + 30
            for event, count in sorted(self.event_counts.items(), 
                                      key=lambda x: x[1], reverse=True):
                cv2.putText(frame, f"{event}: {count}", (x_start, y_pos),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                y_pos += 30
        
        return frame, has_alert


def process_video(input_path: str, output_path: str):
    """Process video with Powerful Agent"""
    
    print("\n" + "="*70)
    print("� POWERFUL AI AGENT VIDEO PROCESSING")
    print("="*70 + "\n")
    
    print(f"📹 Input: {input_path}")
    print(f"💾 Output: {output_path}\n")
    
    if not Path(input_path).exists():
        print(f"❌ Input file not found")
        return
    
    processor = SmartVideoProcessor(confidence_threshold=0.65)
    
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"❌ Could not open video")
        return
    
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"📊 Video: {width}x{height}, {fps} FPS, {total_frames} frames, {total_frames/fps:.1f}s\n")
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    print("🔍 Processing with smart correction...")
    print("   (Lower confidence explosions → Vehicle accidents)\n")
    
    start_time = time.time()
    frame_count = 0
    sample_rate = 2  # Process every 2nd frame for speed
    last_frame = None
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Process every Nth frame
            if frame_count % sample_rate == 0:
                output_frame, _ = processor.draw_detections(frame)
                last_frame = output_frame.copy()
            else:
                output_frame = last_frame if last_frame is not None else frame
            
            out.write(output_frame)
            
            # Display
            if frame_count % 5 == 0:
                display_frame = cv2.resize(output_frame, (960, 540))
                cv2.imshow('Smart Processing (Q to stop)', display_frame)
            
            # Progress
            if frame_count % 30 == 0:
                progress = (frame_count / total_frames) * 100
                elapsed = time.time() - start_time
                fps_current = frame_count / elapsed if elapsed > 0 else 0
                eta = (total_frames - frame_count) / fps_current if fps_current > 0 else 0
                print(f"   {progress:.1f}% | {frame_count}/{total_frames} | "
                      f"{fps_current:.1f} FPS | ETA: {eta:.0f}s", end='\r')
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n\n⚠️  Stopped")
                break
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
    
    finally:
        cap.release()
        out.release()
        cv2.destroyAllWindows()
    
    elapsed = time.time() - start_time
    
    print("\n\n" + "="*70)
    print("✅ PROCESSING COMPLETE")
    print("="*70)
    
    print(f"\n📊 STATISTICS:")
    print(f"   Frames: {processor.total_frames}")
    print(f"   Time: {elapsed:.1f}s")
    print(f"   Speed: {frame_count/elapsed:.1f} FPS")
    
    print(f"\n🤖 AI AGENT PERFORMANCE:")
    stats = processor.agent.get_performance_stats()
    print(f"   Pattern Boost Rate: {stats['pattern_boost_rate']:.1f}%")
    print(f"   Ensemble Decision Rate: {stats['ensemble_rate']:.1f}%")
    print(f"   High Confidence Rate: {stats['high_confidence_rate']:.1f}%")
    print(f"   Knowledge Base: {processor.agent.total_patterns:,} patterns")
    
    print(f"\n🚨 FINAL DETECTIONS:")
    print(f"   Alert Frames: {processor.alert_frames}")
    
    if processor.event_counts:
        print(f"\n📋 EVENTS:")
        for event, count in sorted(processor.event_counts.items(), 
                                   key=lambda x: x[1], reverse=True):
            print(f"   {event}: {count}")
    
    print(f"\n💾 Output: {output_path}")
    print("="*70 + "\n")


if __name__ == "__main__":
    process_video(
        input_path="D:\\test.mp4",
        output_path="D:\\test_CORRECTED_detections.mp4"
    )
