"""
Test Powerful Agent with Video Output Display
==============================================
Shows detection results directly on the video:
- Bounding boxes around detected events
- Confidence scores and event names
- Multi-source intelligence indicators
- Real-time statistics
"""

import cv2
import numpy as np
from utils.web_learning_agent import WebLearningPowerfulAgent
import time

class VideoOutputProcessor:
    """Display detections on video output"""
    
    def __init__(self):
        self.colors = {
            'CRITICAL': (0, 0, 255),      # Red
            'HIGH': (0, 165, 255),        # Orange
            'MEDIUM': (0, 255, 255),      # Yellow
            'LOW': (0, 255, 0),           # Green
            'NORMAL': (128, 128, 128)     # Gray
        }
        
        self.event_counts = {}
        self.total_frames = 0
        self.alert_frames = 0
    
    def draw_detection_box(self, frame: np.ndarray, detection: dict) -> np.ndarray:
        """Draw bounding box around detection"""
        h, w = frame.shape[:2]
        
        # Full frame box for event (or use bbox if available)
        if 'bbox' in detection:
            x1, y1, x2, y2 = detection['bbox']
            x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        else:
            # Default to center box
            margin = 50
            x1, y1 = margin, margin
            x2, y2 = w - margin, h - margin
        
        color = self.colors.get(detection['risk_level'], (255, 255, 255))
        
        # Draw box
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
        
        return frame
    
    def draw_info_panel(self, frame: np.ndarray, result, stats: dict) -> np.ndarray:
        """Draw information panel on video"""
        h, w = frame.shape[:2]
        
        # Semi-transparent overlay panel
        overlay = frame.copy()
        panel_height = 200
        cv2.rectangle(overlay, (0, 0), (w, panel_height), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        # Title
        cv2.putText(frame, "🤖 POWERFUL AI SURVEILLANCE AGENT", (10, 30),
                   cv2.FONT_HERSHEY_BOLD, 0.8, (0, 255, 255), 2)
        
        # Detection info
        y_pos = 65
        
        if result.should_alert:
            # Event name
            color = self.colors.get(result.risk_level, (255, 255, 255))
            cv2.putText(frame, f"EVENT: {result.display_name}", (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # Risk level
            y_pos += 30
            cv2.putText(frame, f"RISK: {result.risk_level}", (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Confidence
            y_pos += 30
            conf_text = f"Confidence: {result.confidence:.1%}"
            cv2.putText(frame, conf_text, (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Source breakdown
            y_pos += 25
            cv2.putText(frame, f"YOLO: {result.yolo_confidence:.1%}", (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 255, 100), 1)
            cv2.putText(frame, f"Patterns: {result.pattern_confidence:.1%}", (200, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 255, 100), 1)
            cv2.putText(frame, f"Visual: {result.visual_confidence:.1%}", (400, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 255, 100), 1)
            
            # Sources used
            y_pos += 25
            sources_text = f"Sources: {', '.join(result.sources_used)}"
            cv2.putText(frame, sources_text, (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 255), 1)
        else:
            # Normal status
            cv2.putText(frame, "STATUS: NORMAL - No threats detected", (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Statistics (right side)
        x_pos = w - 350
        y_pos = 65
        
        cv2.putText(frame, "STATISTICS", (x_pos, y_pos),
                   cv2.FONT_HERSHEY_BOLD, 0.6, (0, 255, 255), 2)
        
        y_pos += 30
        cv2.putText(frame, f"Frames: {self.total_frames}", (x_pos, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        y_pos += 25
        cv2.putText(frame, f"Alerts: {self.alert_frames}", (x_pos, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        y_pos += 25
        alert_rate = (self.alert_frames / self.total_frames * 100) if self.total_frames > 0 else 0
        cv2.putText(frame, f"Alert Rate: {alert_rate:.1f}%", (x_pos, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        y_pos += 25
        cv2.putText(frame, f"Pattern Boost: {stats['pattern_boost_rate']:.1f}%", (x_pos, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def draw_confidence_bar(self, frame: np.ndarray, confidence: float, y_offset: int = 220) -> np.ndarray:
        """Draw confidence level bar"""
        h, w = frame.shape[:2]
        
        bar_width = 400
        bar_height = 30
        x = (w - bar_width) // 2
        y = y_offset
        
        # Background
        cv2.rectangle(frame, (x, y), (x + bar_width, y + bar_height), (50, 50, 50), -1)
        
        # Confidence bar
        fill_width = int(bar_width * confidence)
        if confidence < 0.5:
            color = (0, 255, 0)  # Green
        elif confidence < 0.75:
            color = (0, 255, 255)  # Yellow
        else:
            color = (0, 0, 255)  # Red
        
        cv2.rectangle(frame, (x, y), (x + fill_width, y + bar_height), color, -1)
        
        # Border
        cv2.rectangle(frame, (x, y), (x + bar_width, y + bar_height), (255, 255, 255), 2)
        
        # Text
        text = f"{confidence:.1%}"
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_BOLD, 0.8, 2)[0]
        text_x = x + (bar_width - text_size[0]) // 2
        text_y = y + (bar_height + text_size[1]) // 2
        cv2.putText(frame, text, (text_x, text_y),
                   cv2.FONT_HERSHEY_BOLD, 0.8, (255, 255, 255), 2)
        
        return frame
    
    def draw_event_list(self, frame: np.ndarray) -> np.ndarray:
        """Draw list of detected events"""
        h, w = frame.shape[:2]
        
        if not self.event_counts:
            return frame
        
        # Panel at bottom
        panel_height = 100 + len(self.event_counts) * 25
        y_start = h - panel_height
        
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, y_start), (w, h), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        # Title
        y_pos = y_start + 30
        cv2.putText(frame, "DETECTED EVENTS", (10, y_pos),
                   cv2.FONT_HERSHEY_BOLD, 0.7, (0, 255, 255), 2)
        
        # Event counts
        y_pos += 35
        for event, count in sorted(self.event_counts.items(), key=lambda x: x[1], reverse=True):
            cv2.putText(frame, f"  {event}: {count} times", (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            y_pos += 25
        
        return frame
    
    def process_frame(self, frame: np.ndarray, result, stats: dict) -> np.ndarray:
        """Process frame with all overlays"""
        self.total_frames += 1
        
        if result.should_alert:
            self.alert_frames += 1
            
            # Count events
            event = result.display_name
            self.event_counts[event] = self.event_counts.get(event, 0) + 1
            
            # Draw detection box
            frame = self.draw_detection_box(frame, {
                'risk_level': result.risk_level
            })
            
            # Draw confidence bar
            frame = self.draw_confidence_bar(frame, result.confidence)
        
        # Draw info panel
        frame = self.draw_info_panel(frame, result, stats)
        
        # Draw event list
        frame = self.draw_event_list(frame)
        
        return frame


def main():
    """Main video output test"""
    print("\n" + "="*70)
    print("🎥 VIDEO OUTPUT TEST - POWERFUL AI AGENT")
    print("="*70 + "\n")
    
    # Video path
    video_path = "D:\\test.mp4"
    output_path = "D:\\test_output_with_detections.mp4"
    
    print(f"📹 Input: {video_path}")
    print(f"💾 Output: {output_path}\n")
    
    # Initialize agent
    print("🤖 Initializing Powerful Agent...\n")
    agent = WebLearningPowerfulAgent(
        knowledge_path="models/agent_knowledge.pkl",
        web_knowledge_path="models/web_learned_knowledge.pkl"
    )
    
    # Initialize processor
    processor = VideoOutputProcessor()
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Could not open: {video_path}")
        return
    
    # Video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"📊 Video Properties:")
    print(f"   Resolution: {width}x{height}")
    print(f"   FPS: {fps}")
    print(f"   Total Frames: {total_frames}")
    print(f"   Duration: {total_frames/fps:.1f}s\n")
    
    # Video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    print("🔍 Processing video...\n")
    print("Press 'q' to stop early\n")
    
    frame_count = 0
    start_time = time.time()
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Detect events
            result = agent.detect(frame)
            
            # Get stats
            stats = agent.get_performance_stats()
            
            # Process frame with overlays
            output_frame = processor.process_frame(frame, result, stats)
            
            # Write frame
            out.write(output_frame)
            
            # Display frame (optional - shows preview)
            display_frame = cv2.resize(output_frame, (960, 540))  # Smaller for display
            cv2.imshow('AI Surveillance - Processing', display_frame)
            
            # Progress
            if frame_count % 30 == 0:
                progress = (frame_count / total_frames) * 100
                elapsed = time.time() - start_time
                fps_current = frame_count / elapsed if elapsed > 0 else 0
                print(f"   Progress: {progress:.1f}% | Frame: {frame_count}/{total_frames} | FPS: {fps_current:.1f}", end='\r')
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n\n⚠️  Processing stopped by user")
                break
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Processing interrupted")
    
    finally:
        cap.release()
        out.release()
        cv2.destroyAllWindows()
    
    # Final statistics
    elapsed = time.time() - start_time
    
    print("\n\n" + "="*70)
    print("✅ VIDEO PROCESSING COMPLETE")
    print("="*70)
    
    print(f"\n📊 PROCESSING STATS:")
    print(f"   Frames Processed: {frame_count}/{total_frames}")
    print(f"   Time Taken: {elapsed:.1f}s")
    print(f"   Average FPS: {frame_count/elapsed:.1f}")
    print(f"   Output Saved: {output_path}")
    
    print(f"\n🚨 DETECTION SUMMARY:")
    print(f"   Total Alerts: {processor.alert_frames}")
    print(f"   Alert Rate: {processor.alert_frames/frame_count*100:.1f}%")
    
    if processor.event_counts:
        print(f"\n📋 DETECTED EVENTS:")
        for event, count in sorted(processor.event_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"   {event}: {count} times")
    
    stats = agent.get_performance_stats()
    print(f"\n⚡ AGENT PERFORMANCE:")
    print(f"   Pattern Boost: {stats['pattern_boost_rate']:.1f}%")
    print(f"   Ensemble Rate: {stats['ensemble_rate']:.1f}%")
    print(f"   High Confidence: {stats['high_confidence_rate']:.1f}%")
    
    print("\n" + "="*70)
    print(f"🎉 Output video ready: {output_path}")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
