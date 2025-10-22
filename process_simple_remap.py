"""
SIMPLE SOLUTION - Direct class remapping for 2-day deadline
Maps class_0 (explosion) → vehicle_accident based on motion analysis
"""

import cv2
import numpy as np
from ultralytics import YOLO
import time
from pathlib import Path

# Class mapping (based on your YOLO training)
CLASS_MAP = {
    0: 'explosion',  # class_0 - currently misclassifying accidents
    1: 'fire',       # class_1
    2: 'smoke',      # class_2  
    3: 'accident'    # class_3
}

class SimpleRemapAgent:
    def __init__(self):
        print("\n🎯 SIMPLE REMAP AGENT")
        print("="*70)
        print("Strategy: Remap class_0 (explosion) to accident when:")
        print("  1. Motion is mostly horizontal (vehicles moving)")
        print("  2. Brightness is moderate (not explosion-level bright)")
        print("="*70)
        
        # Load YOLO
        print("\n⚡ Loading YOLO Model...")
        self.yolo = YOLO('models/best.pt')
        print("   ✅ YOLO loaded")
        print(f"   📋 Classes: {CLASS_MAP}")
        print("\n✅ Agent Ready!")
        print("="*70)
    
    def analyze_motion(self, frame, prev_frame):
        """Analyze motion characteristics"""
        if prev_frame is None:
            return {'horizontal': 0.0, 'vertical': 0.0, 'score': 0.0}
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
        
        # Calculate optical flow
        flow = cv2.calcOpticalFlowFarneback(
            prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0
        )
        
        # Mean motion
        horizontal = np.abs(flow[:, :, 0]).mean()
        vertical = np.abs(flow[:, :, 1]).mean()
        
        # Accident score: higher horizontal motion = more likely accident
        if vertical > 0.1:
            lateral_ratio = horizontal / (vertical + 0.01)
            score = min(1.0, lateral_ratio / 2.0)  # Normalize
        else:
            score = 0.5
        
        return {
            'horizontal': horizontal,
            'vertical': vertical,
            'score': score
        }
    
    def analyze_brightness(self, frame):
        """Analyze brightness characteristics"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        avg_brightness = gray.mean()
        
        # Real explosions: 180-255 (very bright)
        # Accidents: 80-140 (moderate)
        
        if avg_brightness < 150:
            score = 1.0  # Likely accident
        elif avg_brightness > 200:
            score = 0.0  # Likely real explosion
        else:
            # Linear interpolation
            score = (200 - avg_brightness) / 50
        
        return {
            'brightness': avg_brightness,
            'score': score
        }
    
    def should_remap_to_accident(self, class_id, frame, prev_frame):
        """Decide if class_0 (explosion) should be remapped to accident"""
        # Only remap class_0 (explosion)
        if class_id != 0:
            return False
        
        # Analyze scene
        motion = self.analyze_motion(frame, prev_frame)
        brightness = self.analyze_brightness(frame)
        
        # Combined score
        combined_score = (motion['score'] * 0.6 + brightness['score'] * 0.4)
        
        # Threshold: if score > 0.5, it's likely an accident not explosion
        return combined_score > 0.5
    
    def process_video(self, input_path, output_path):
        """Process video with remapping"""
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
            'remapped_frames': 0,
            'explosion_to_accident': 0
        }
        
        prev_frame = None
        start_time = time.time()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # YOLO detection
            results = self.yolo(frame, verbose=False)[0]
            
            # Process detections
            frame_remapped = False
            if len(results.boxes) > 0:
                for box in results.boxes:
                    conf = float(box.conf[0])
                    cls_id = int(box.cls[0])
                    original_class = CLASS_MAP.get(cls_id, f'class_{cls_id}')
                    
                    # Check if should remap
                    remap = self.should_remap_to_accident(cls_id, frame, prev_frame)
                    
                    if remap:
                        final_class = 'accident'
                        color = (0, 255, 0)  # Green for remapped
                        stats['explosion_to_accident'] += 1
                        frame_remapped = True
                    else:
                        final_class = original_class
                        color = (0, 0, 255) if original_class == 'explosion' else (255, 0, 0)
                    
                    # Track detections
                    stats['detections'][final_class] = stats['detections'].get(final_class, 0) + 1
                    
                    # Draw box
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                    
                    # Label
                    label = f"{final_class}: {conf:.2f}"
                    if remap:
                        label += " (remapped)"
                    
                    cv2.putText(frame, label, (int(x1), int(y1)-10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            if frame_remapped:
                stats['remapped_frames'] += 1
            
            # Write frame
            out.write(frame)
            stats['frames'] += 1
            prev_frame = frame.copy()
            
            # Progress
            if stats['frames'] % 100 == 0:
                elapsed = time.time() - start_time
                fps_proc = stats['frames'] / elapsed
                eta = (total_frames - stats['frames']) / (fps_proc + 0.01)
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
        print(f"   Remapped frames: {stats['remapped_frames']} ({remap_rate:.1f}%)")
        print(f"   Explosion→Accident: {stats['explosion_to_accident']} detections")
        
        print(f"\n🚨 FINAL DETECTIONS:")
        for cls, count in sorted(stats['detections'].items(), key=lambda x: x[1], reverse=True):
            percent = (count / stats['frames']) * 100
            print(f"   {cls}: {count} frames ({percent:.1f}%)")
        
        print(f"\n💾 Output: {output_path}")
        print("="*70)
        print(f"\n✅ Done! Check {Path(output_path).name}")

if __name__ == "__main__":
    agent = SimpleRemapAgent()
    agent.process_video('test.mp4', 'test_SIMPLE_REMAP.mp4')
