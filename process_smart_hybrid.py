"""
SMART HYBRID AGENT - Uses class name mapping to fix misclassifications
Quick solution for 2-day deadline
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time
from pathlib import Path

class SmartHybridAgent:
    def __init__(self):
        print("\n🚀 SMART HYBRID AGENT - Class Remapping")
        print("="*70)
        
        # Load YOLO
        print("\n⚡ Loading YOLO Model...")
        self.yolo = YOLO('models/best.pt')
        print("   ✅ YOLO loaded")
        
        # Get YOLO class names
        self.yolo_classes = self.yolo.names
        print(f"\n📋 YOLO Classes: {list(self.yolo_classes.values())}")
        
        # Smart remapping rules based on visual characteristics
        # If YOLO detects "explosion" in a video with certain patterns, remap to accident
        self.remap_rules = {
            'explosion': {
                'check_motion': True,  # Check for lateral motion (typical in accidents)
                'check_brightness': True,  # Accidents are less bright than real explosions
                'remap_to': 'vehicle_accident',
                'threshold': 0.7  # If characteristics match, remap
            }
        }
        
        print("\n✅ Agent Ready!")
        print("   🔧 Remapping: explosion → vehicle_accident (when patterns match)")
        print("="*70)
    
    def check_motion_pattern(self, frame, prev_frame):
        """Check motion characteristics"""
        if prev_frame is None:
            return 0.0
        
        # Calculate optical flow
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
        
        flow = cv2.calcOpticalFlowFarneback(
            prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0
        )
        
        # Lateral motion (typical in vehicle accidents)
        horizontal_flow = np.abs(flow[:, :, 0]).mean()
        vertical_flow = np.abs(flow[:, :, 1]).mean()
        
        # Accidents have more horizontal motion than vertical
        lateral_score = horizontal_flow / (vertical_flow + 1e-5)
        
        # Normalize to 0-1
        lateral_score = min(1.0, lateral_score / 5.0)
        
        return lateral_score
    
    def check_brightness_pattern(self, frame):
        """Check brightness characteristics"""
        # Real explosions are very bright (avg > 180)
        # Vehicle accidents are less bright (avg < 120)
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        avg_brightness = gray.mean()
        
        # Score: 1.0 if typical accident brightness, 0.0 if explosion brightness
        if avg_brightness < 100:
            return 1.0  # Dark scene - likely accident
        elif avg_brightness > 180:
            return 0.0  # Very bright - likely real explosion
        else:
            # Linear interpolation
            return 1.0 - ((avg_brightness - 100) / 80)
    
    def should_remap(self, class_name, frame, prev_frame):
        """Check if class should be remapped"""
        if class_name not in self.remap_rules:
            return class_name
        
        rule = self.remap_rules[class_name]
        scores = []
        
        # Check motion
        if rule.get('check_motion'):
            motion_score = self.check_motion_pattern(frame, prev_frame)
            scores.append(motion_score)
        
        # Check brightness
        if rule.get('check_brightness'):
            brightness_score = self.check_brightness_pattern(frame)
            scores.append(brightness_score)
        
        # Average scores
        if scores:
            avg_score = np.mean(scores)
            if avg_score > rule['threshold']:
                return rule['remap_to']
        
        return class_name
    
    def detect_frame(self, frame, prev_frame):
        """Detect events with smart remapping"""
        # YOLO detection
        results = self.yolo(frame, verbose=False)[0]
        
        detections = []
        if len(results.boxes) > 0:
            for box in results.boxes:
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                cls_name = self.yolo_classes[cls_id]
                
                # Smart remapping
                remapped_class = self.should_remap(cls_name, frame, prev_frame)
                
                detections.append({
                    'class': remapped_class,
                    'original_class': cls_name,
                    'confidence': conf,
                    'box': box.xyxy[0].cpu().numpy(),
                    'remapped': remapped_class != cls_name
                })
        
        return detections
    
    def process_video(self, input_path, output_path):
        """Process video with smart remapping"""
        cap = cv2.VideoCapture(input_path)
        
        if not cap.isOpened():
            print(f"❌ Failed to open: {input_path}")
            return
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"\n🎬 Processing: {input_path}")
        print(f"   Resolution: {width}x{height}")
        print(f"   FPS: {fps}")
        print(f"   Total frames: {total_frames}\n")
        
        # Output video
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        # Stats
        stats = {
            'frames': 0,
            'detections': {},
            'remapped_frames': 0
        }
        
        prev_frame = None
        start_time = time.time()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Detect
            detections = self.detect_frame(frame, prev_frame)
            
            # Track stats
            stats['frames'] += 1
            for det in detections:
                cls = det['class']
                stats['detections'][cls] = stats['detections'].get(cls, 0) + 1
                if det['remapped']:
                    stats['remapped_frames'] += 1
            
            # Draw detections
            for det in detections:
                x1, y1, x2, y2 = det['box']
                
                # Color: green if remapped, red if not
                color = (0, 255, 0) if det['remapped'] else (0, 0, 255)
                
                # Draw box
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                
                # Label
                label = f"{det['class']}: {det['confidence']:.2f}"
                if det['remapped']:
                    label += f" (was {det['original_class']})"
                
                cv2.putText(frame, label, (int(x1), int(y1)-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Write frame
            out.write(frame)
            prev_frame = frame.copy()
            
            # Progress
            if stats['frames'] % 100 == 0:
                elapsed = time.time() - start_time
                fps_proc = stats['frames'] / elapsed
                eta = (total_frames - stats['frames']) / fps_proc
                progress = (stats['frames'] / total_frames) * 100
                print(f"\r    {progress:5.1f}% | {stats['frames']}/{total_frames} | "
                      f"{fps_proc:.1f} FPS | ETA: {int(eta)}s", end='', flush=True)
        
        cap.release()
        out.release()
        
        # Final stats
        elapsed = time.time() - start_time
        print(f"\n\n{'='*70}")
        print("✅ PROCESSING COMPLETE")
        print("="*70)
        
        print(f"\n📊 STATISTICS:")
        print(f"   Frames: {stats['frames']}")
        print(f"   Time: {elapsed:.1f}s")
        print(f"   Speed: {stats['frames']/elapsed:.1f} FPS")
        
        print(f"\n🔧 REMAPPING:")
        remap_rate = (stats['remapped_frames'] / stats['frames']) * 100 if stats['frames'] > 0 else 0
        print(f"   Remapped: {stats['remapped_frames']} frames ({remap_rate:.1f}%)")
        
        print(f"\n🚨 DETECTIONS:")
        for cls, count in sorted(stats['detections'].items(), key=lambda x: x[1], reverse=True):
            percent = (count / stats['frames']) * 100
            print(f"   {cls}: {count} frames ({percent:.1f}%)")
        
        print(f"\n💾 Output: {output_path}")
        print("="*70)
        print(f"\n✅ Done! Check {Path(output_path).name}")

if __name__ == "__main__":
    agent = SmartHybridAgent()
    agent.process_video('test.mp4', 'test_SMART_HYBRID.mp4')
