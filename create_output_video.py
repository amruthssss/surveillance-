"""
Fast Video Output with Detections
==================================
Display detection results directly on video (without web search delays)
"""

import cv2
import numpy as np
from utils.yolo_wrapper import YOLOWrapper
import time
from pathlib import Path

class FastVideoProcessor:
    """Fast video processing with detection overlays"""
    
    def __init__(self):
        self.colors = {
            'CRITICAL': (0, 0, 255),      # Red
            'HIGH': (0, 165, 255),        # Orange  
            'MEDIUM': (0, 255, 255),      # Yellow
            'LOW': (0, 255, 0),           # Green
        }
        
        self.event_counts = {}
        self.total_frames = 0
        self.alert_frames = 0
        
        # Load YOLO
        print("⚡ Loading YOLO detector...")
        self.yolo = YOLOWrapper(auto_download=True)
        print("   ✅ YOLO ready\n")
    
    def draw_detections(self, frame: np.ndarray) -> np.ndarray:
        """Draw detection overlays on frame"""
        h, w = frame.shape[:2]
        
        # Detect events
        results = self.yolo.detect(frame)
        detections = results.get('objects', [])
        
        self.total_frames += 1
        has_alert = False
        
        # Draw each detection
        for det in detections:
            event = det.get('event', det.get('display_name', 'Unknown'))
            confidence = det.get('confidence', 0)
            risk = det.get('risk_level', 'MEDIUM')
            bbox = det.get('bbox', [])
            
            has_alert = True
            self.event_counts[event] = self.event_counts.get(event, 0) + 1
            
            # Draw bounding box
            if bbox and len(bbox) == 4:
                x1, y1, x2, y2 = [int(v) for v in bbox]
                color = self.colors.get(risk, (255, 255, 255))
                
                # Box
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                
                # Label background
                label = f"{event} {confidence:.1%}"
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
                cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), 
                            (x1 + label_size[0] + 10, y1), color, -1)
                
                # Label text
                cv2.putText(frame, label, (x1 + 5, y1 - 5),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        if has_alert:
            self.alert_frames += 1
        
        # Info panel (top)
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 150), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)
        
        # Title
        cv2.putText(frame, "AI SURVEILLANCE SYSTEM", (10, 30),
                   cv2.FONT_HERSHEY_DUPLEX, 1.0, (0, 255, 255), 2)
        
        # Status
        if has_alert:
            status_color = (0, 0, 255)
            status_text = f"ALERT: {len(detections)} event(s) detected"
        else:
            status_color = (0, 255, 0)
            status_text = "STATUS: NORMAL"
        
        cv2.putText(frame, status_text, (10, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
        
        # Statistics
        cv2.putText(frame, f"Frame: {self.total_frames} | Alerts: {self.alert_frames}", (10, 110),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        alert_rate = (self.alert_frames / self.total_frames * 100) if self.total_frames > 0 else 0
        cv2.putText(frame, f"Alert Rate: {alert_rate:.1f}%", (10, 135),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        # Event counts (bottom right)
        if self.event_counts:
            y_start = h - 40 - (len(self.event_counts) * 30)
            x_start = w - 300
            
            overlay = frame.copy()
            cv2.rectangle(overlay, (x_start - 10, y_start - 35), 
                        (w, h), (0, 0, 0), -1)
            frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)
            
            cv2.putText(frame, "EVENTS DETECTED", (x_start, y_start),
                       cv2.FONT_HERSHEY_DUPLEX, 0.6, (0, 255, 255), 2)
            
            y_pos = y_start + 30
            for event, count in sorted(self.event_counts.items(), 
                                      key=lambda x: x[1], reverse=True):
                cv2.putText(frame, f"{event}: {count}", (x_start, y_pos),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                y_pos += 30
        
        return frame


def process_video(input_path: str, output_path: str):
    """Process video and save with overlays"""
    
    print("\n" + "="*70)
    print("🎥 VIDEO PROCESSING - AI DETECTION OVERLAY")
    print("="*70 + "\n")
    
    print(f"📹 Input: {input_path}")
    print(f"💾 Output: {output_path}\n")
    
    # Check input exists
    if not Path(input_path).exists():
        print(f"❌ Input file not found: {input_path}")
        return
    
    # Initialize processor
    processor = FastVideoProcessor()
    
    # Open video
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"❌ Could not open video")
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
    
    print("🔍 Processing video...")
    print("   (Press 'q' to stop early)\n")
    
    start_time = time.time()
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Process frame with detections
            output_frame = processor.draw_detections(frame)
            
            # Write
            out.write(output_frame)
            
            # Display (smaller window)
            if processor.total_frames % 2 == 0:  # Show every 2nd frame for speed
                display_frame = cv2.resize(output_frame, (960, 540))
                cv2.imshow('Processing...', display_frame)
            
            # Progress
            if processor.total_frames % 30 == 0:
                progress = (processor.total_frames / total_frames) * 100
                elapsed = time.time() - start_time
                fps_current = processor.total_frames / elapsed if elapsed > 0 else 0
                eta = (total_frames - processor.total_frames) / fps_current if fps_current > 0 else 0
                print(f"   Progress: {progress:.1f}% | Frame: {processor.total_frames}/{total_frames} | "
                      f"FPS: {fps_current:.1f} | ETA: {eta:.0f}s", end='\r')
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("\n\n⚠️  Stopped by user")
                break
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
    
    finally:
        cap.release()
        out.release()
        cv2.destroyAllWindows()
    
    # Results
    elapsed = time.time() - start_time
    
    print("\n\n" + "="*70)
    print("✅ PROCESSING COMPLETE")
    print("="*70)
    
    print(f"\n📊 STATISTICS:")
    print(f"   Frames Processed: {processor.total_frames}/{total_frames}")
    print(f"   Time Taken: {elapsed:.1f}s")
    print(f"   Average FPS: {processor.total_frames/elapsed:.1f}")
    
    print(f"\n🚨 DETECTIONS:")
    print(f"   Alert Frames: {processor.alert_frames}")
    print(f"   Alert Rate: {processor.alert_frames/processor.total_frames*100:.1f}%")
    
    if processor.event_counts:
        print(f"\n📋 EVENTS:")
        for event, count in sorted(processor.event_counts.items(), 
                                   key=lambda x: x[1], reverse=True):
            print(f"   {event}: {count} detections")
    
    print(f"\n💾 Output saved: {output_path}")
    print("="*70 + "\n")


if __name__ == "__main__":
    # Process video
    process_video(
        input_path="D:\\test.mp4",
        output_path="D:\\test_with_AI_detections.mp4"
    )
