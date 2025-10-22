"""
OPTIMIZED Fast Video Output
============================
- Higher confidence threshold (fewer false positives)
- Faster processing (process every 3rd frame)
- Better detection quality
- Skip web search
"""

import cv2
import numpy as np
from utils.yolo_wrapper import YOLOWrapper
import time
from pathlib import Path

class OptimizedVideoProcessor:
    """Optimized video processing"""
    
    def __init__(self, confidence_threshold=0.5):
        self.confidence_threshold = confidence_threshold
        self.colors = {
            'CRITICAL': (0, 0, 255),      # Red
            'HIGH': (0, 165, 255),        # Orange  
        }
        
        self.event_counts = {}
        self.total_frames = 0
        self.alert_frames = 0
        
        # Load YOLO
        print("⚡ Loading YOLO detector...")
        self.yolo = YOLOWrapper(auto_download=True)
        print("   ✅ YOLO ready")
        print(f"   🎯 Confidence threshold: {confidence_threshold:.0%}\n")
    
    def draw_detections(self, frame: np.ndarray) -> tuple:
        """Draw detection overlays on frame"""
        h, w = frame.shape[:2]
        
        # Detect events
        results = self.yolo.detect(frame)
        detections = results.get('objects', [])
        
        # Filter by confidence
        high_conf_detections = []
        for det in detections:
            confidence = det.get('confidence', 0)
            if confidence >= self.confidence_threshold:
                high_conf_detections.append(det)
        
        self.total_frames += 1
        has_alert = len(high_conf_detections) > 0
        
        # Draw each detection
        for det in high_conf_detections:
            event = det.get('event', det.get('display_name', 'Unknown'))
            confidence = det.get('confidence', 0)
            risk = det.get('risk_level', 'HIGH')
            bbox = det.get('bbox', [])
            
            self.event_counts[event] = self.event_counts.get(event, 0) + 1
            
            # Draw bounding box
            if bbox and len(bbox) == 4:
                x1, y1, x2, y2 = [int(v) for v in bbox]
                color = self.colors.get(risk, (255, 255, 255))
                
                # Box
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                
                # Label background
                label = f"{event.upper()} {confidence:.0%}"
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
                cv2.rectangle(frame, (x1, y1 - label_size[1] - 15), 
                            (x1 + label_size[0] + 15, y1), color, -1)
                
                # Label text
                cv2.putText(frame, label, (x1 + 7, y1 - 7),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        if has_alert:
            self.alert_frames += 1
        
        # Info panel (top)
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 120), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        # Title
        cv2.putText(frame, "AI SURVEILLANCE - SMART DETECTION", (10, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
        
        # Status
        if has_alert:
            status_color = (0, 0, 255)
            status_text = f"ALERT: {len(high_conf_detections)} CRITICAL EVENT(S)"
        else:
            status_color = (0, 255, 0)
            status_text = "NORMAL - No threats"
        
        cv2.putText(frame, status_text, (10, 75),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        # Statistics
        alert_rate = (self.alert_frames / self.total_frames * 100) if self.total_frames > 0 else 0
        cv2.putText(frame, f"Frames: {self.total_frames} | Alerts: {self.alert_frames} ({alert_rate:.1f}%)", 
                   (10, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Event counts (bottom right)
        if self.event_counts:
            y_start = h - 35 - (len(self.event_counts) * 30)
            x_start = w - 280
            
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


def process_video(input_path: str, output_path: str, confidence_threshold: float = 0.6, 
                  sample_rate: int = 1):
    """
    Process video and save with overlays
    
    Args:
        input_path: Input video path
        output_path: Output video path
        confidence_threshold: Minimum confidence (0.5-0.9, higher = fewer detections)
        sample_rate: Process every Nth frame (1=all, 2=half, 3=third) for speed
    """
    
    print("\n" + "="*70)
    print("🎥 OPTIMIZED VIDEO PROCESSING")
    print("="*70 + "\n")
    
    print(f"📹 Input: {input_path}")
    print(f"💾 Output: {output_path}")
    print(f"🎯 Confidence Threshold: {confidence_threshold:.0%}")
    print(f"⚡ Sample Rate: Every {sample_rate} frame(s)\n")
    
    # Check input exists
    if not Path(input_path).exists():
        print(f"❌ Input file not found: {input_path}")
        return
    
    # Initialize processor
    processor = OptimizedVideoProcessor(confidence_threshold=confidence_threshold)
    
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
    print("   Press 'q' to stop\n")
    
    start_time = time.time()
    frame_count = 0
    last_processed_frame = None
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Process every Nth frame
            if frame_count % sample_rate == 0:
                output_frame, has_alert = processor.draw_detections(frame)
                last_processed_frame = output_frame.copy()
            else:
                # Reuse last processed frame overlay
                if last_processed_frame is not None:
                    output_frame = last_processed_frame
                else:
                    output_frame = frame
            
            # Write
            out.write(output_frame)
            
            # Display (every 5th frame for speed)
            if frame_count % 5 == 0:
                display_frame = cv2.resize(output_frame, (960, 540))
                cv2.imshow('Processing... (Press Q to stop)', display_frame)
            
            # Progress
            if frame_count % 30 == 0:
                progress = (frame_count / total_frames) * 100
                elapsed = time.time() - start_time
                fps_current = frame_count / elapsed if elapsed > 0 else 0
                eta = (total_frames - frame_count) / fps_current if fps_current > 0 else 0
                print(f"   {progress:.1f}% | Frame {frame_count}/{total_frames} | "
                      f"{fps_current:.1f} FPS | ETA: {eta:.0f}s", end='\r')
            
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
    print(f"   Frames Processed: {processor.total_frames}")
    print(f"   Frames Written: {frame_count}")
    print(f"   Time Taken: {elapsed:.1f}s")
    print(f"   Processing Speed: {frame_count/elapsed:.1f} FPS")
    
    print(f"\n🚨 DETECTIONS:")
    print(f"   Alert Frames: {processor.alert_frames}")
    if processor.total_frames > 0:
        alert_rate = processor.alert_frames/processor.total_frames*100
        print(f"   Alert Rate: {alert_rate:.1f}%")
    
    if processor.event_counts:
        print(f"\n📋 EVENTS DETECTED:")
        total_detections = sum(processor.event_counts.values())
        for event, count in sorted(processor.event_counts.items(), 
                                   key=lambda x: x[1], reverse=True):
            percentage = (count / total_detections * 100) if total_detections > 0 else 0
            print(f"   {event}: {count} ({percentage:.1f}%)")
    else:
        print(f"\n✅ NO CRITICAL EVENTS DETECTED")
        print(f"   This video appears safe/normal")
        print(f"   Try lowering confidence threshold if you expect events")
    
    print(f"\n💾 Output saved: {output_path}")
    print("="*70 + "\n")


if __name__ == "__main__":
    import sys
    
    print("\n" + "="*70)
    print("🎯 VIDEO DETECTION CONFIGURATION")
    print("="*70)
    
    # Get user input for settings
    print("\n📊 Confidence Threshold:")
    print("   0.5 = Detect more (may have false alarms)")
    print("   0.6 = Balanced (recommended)")
    print("   0.7 = High precision (fewer detections)")
    print("   0.8 = Very strict (only very confident)")
    
    conf_input = input("\nEnter confidence threshold (default 0.6): ").strip()
    try:
        confidence = float(conf_input) if conf_input else 0.6
        confidence = max(0.3, min(0.95, confidence))  # Clamp between 0.3-0.95
    except:
        confidence = 0.6
    
    print(f"\n⚡ Processing Speed:")
    print("   1 = Process all frames (slowest, most accurate)")
    print("   2 = Process every 2nd frame (2x faster)")
    print("   3 = Process every 3rd frame (3x faster, recommended)")
    
    speed_input = input("\nEnter sample rate (default 2): ").strip()
    try:
        sample_rate = int(speed_input) if speed_input else 2
        sample_rate = max(1, min(5, sample_rate))  # Clamp between 1-5
    except:
        sample_rate = 2
    
    # Process video with settings
    process_video(
        input_path="D:\\test.mp4",
        output_path="D:\\test_OPTIMIZED_detections.mp4",
        confidence_threshold=confidence,
        sample_rate=sample_rate
    )
