"""
FIXED Hybrid Agent - Force Pattern Override
This version increases pattern weight and enables override when patterns disagree with YOLO
"""

import cv2
import numpy as np
import pickle
from ultralytics import YOLO
from collections import defaultdict
import time

class FixedHybridAgent:
    def __init__(self):
        print("="*70)
        print("🔧 FIXED HYBRID AGENT - Pattern Override Enabled")
        print("="*70)
        
        # Load YOLO
        print("\n⚡ Loading YOLO Model...")
        self.yolo = YOLO('models/best.pt')
        print("   ✅ YOLO loaded")
        
        # Load patterns
        print("\n📚 Loading Pattern Knowledge...")
        with open('models/pure_agent_knowledge.pkl', 'rb') as f:
            knowledge_data = pickle.load(f)
            self.knowledge = knowledge_data['patterns']
        print(f"   ✅ Loaded {len(self.knowledge)} event types")
        print(f"   📋 Events: {', '.join(self.knowledge.keys())}")
        
        # Class mapping
        self.class_names = ['explosion', 'fire', 'violence', 'accident', 'shooting',
                           'burglary', 'robbery', 'vandalism', 'theft']
        
        # ADJUSTED WEIGHTS - More pattern influence!
        self.yolo_weight = 0.40     # Reduced from 0.60
        self.pattern_weight = 0.50  # Increased from 0.30
        self.emotion_weight = 0.10
        
        print(f"\n✅ Agent Ready!")
        print(f"   YOLO weight: {self.yolo_weight*100:.0f}%")
        print(f"   Pattern weight: {self.pattern_weight*100:.0f}%")
        print(f"   Pattern override: ENABLED ✅")
        print("="*70 + "\n")
    
    def extract_features(self, frame):
        """Extract features from frame for pattern matching"""
        # Resize for consistency
        frame_resized = cv2.resize(frame, (224, 224))
        
        # Flatten and normalize
        features = frame_resized.flatten().astype(np.float32)
        features = features / (np.linalg.norm(features) + 1e-7)
        
        return features
    
    def match_patterns(self, frame):
        """Match frame against learned patterns"""
        features = self.extract_features(frame)
        
        scores = {}
        for event_type, patterns_list in self.knowledge.items():
            if not patterns_list or len(patterns_list) == 0:
                scores[event_type] = 0.0
                continue
            
            # Calculate similarity with patterns
            # patterns_list is array of feature vectors
            similarities = []
            
            # Sample up to 100 patterns for speed
            import random
            sample_patterns = random.sample(patterns_list, min(100, len(patterns_list)))
            
            for pattern_features in sample_patterns:
                if isinstance(pattern_features, np.ndarray):
                    # Normalize pattern
                    pattern_norm = pattern_features / (np.linalg.norm(pattern_features) + 1e-7)
                    # Cosine similarity
                    similarity = np.dot(features, pattern_norm)
                    similarities.append(max(0, similarity))
            
            # Average top 10 similarities
            if similarities:
                top_sims = sorted(similarities, reverse=True)[:10]
                scores[event_type] = np.mean(top_sims)
            else:
                scores[event_type] = 0.0
        
        return scores
    
    def detect_frame(self, frame):
        """Detect events in frame with pattern override"""
        
        # 1. YOLO Detection
        yolo_results = self.yolo(frame, verbose=False)[0]
        yolo_scores = {cls: 0.0 for cls in self.class_names}
        
        if len(yolo_results.boxes) > 0:
            for box in yolo_results.boxes:
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                if cls_id < len(self.class_names):
                    cls_name = self.class_names[cls_id]
                    yolo_scores[cls_name] = max(yolo_scores[cls_name], conf)
        
        # 2. Pattern Matching
        pattern_scores = self.match_patterns(frame)
        
        # DEBUG: Print scores for first few frames
        if not hasattr(self, '_debug_count'):
            self._debug_count = 0
        if self._debug_count < 5:
            print(f"\n[DEBUG Frame {self._debug_count}]")
            print(f"  YOLO scores: {yolo_scores}")
            print(f"  Pattern scores: {pattern_scores}")
            self._debug_count += 1
        
        # 3. Weighted Ensemble
        final_scores = {}
        for cls in self.class_names:
            yolo_s = yolo_scores.get(cls, 0.0)
            pattern_s = pattern_scores.get(cls, 0.0)
            
            final_scores[cls] = (
                yolo_s * self.yolo_weight +
                pattern_s * self.pattern_weight
            )
        
        # 4. Find best prediction
        best_class = max(final_scores.items(), key=lambda x: x[1])
        
        # 5. PATTERN OVERRIDE LOGIC
        pattern_override = False
        yolo_best = max(yolo_scores.items(), key=lambda x: x[1])
        pattern_best = max(pattern_scores.items(), key=lambda x: x[1])
        
        # If patterns strongly disagree with YOLO, trust patterns
        if pattern_best[1] > 0.6 and yolo_best[0] != pattern_best[0]:
            best_class = pattern_best
            pattern_override = True
        
        return {
            'class': best_class[0],
            'confidence': best_class[1],
            'yolo_scores': yolo_scores,
            'pattern_scores': pattern_scores,
            'final_scores': final_scores,
            'pattern_override': pattern_override,
            'boxes': yolo_results.boxes if len(yolo_results.boxes) > 0 else None
        }
    
    def process_video(self, input_path, output_path):
        """Process video with pattern override"""
        cap = cv2.VideoCapture(input_path)
        
        if not cap.isOpened():
            print(f"❌ Failed to open: {input_path}")
            return None
        
        # Video properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Output writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        print(f"🎬 Processing: {input_path}")
        print(f"   Resolution: {width}x{height}")
        print(f"   FPS: {fps}")
        print(f"   Total frames: {total_frames}\n")
        
        # Statistics
        detections = defaultdict(int)
        frame_count = 0
        pattern_overrides = 0
        
        start_time = time.time()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Detect
            result = self.detect_frame(frame)
            
            # Count
            if result['confidence'] > 0.3:
                detections[result['class']] += 1
            
            if result['pattern_override']:
                pattern_overrides += 1
            
            # Draw on frame
            y_offset = 30
            
            # Main detection
            label = f"{result['class']}: {result['confidence']:.2f}"
            if result['pattern_override']:
                label += " [PATTERN OVERRIDE]"
                color = (0, 255, 255)  # Yellow for override
            else:
                color = (0, 255, 0)
            
            cv2.putText(frame, label, (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            y_offset += 30
            
            # Component scores
            cv2.putText(frame, f"YOLO: {result['yolo_scores'][result['class']]:.2f}", 
                       (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            y_offset += 20
            
            cv2.putText(frame, f"Pattern: {result['pattern_scores'].get(result['class'], 0):.2f}", 
                       (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            y_offset += 20
            
            # Draw boxes
            if result['boxes'] is not None:
                for box in result['boxes']:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            out.write(frame)
            
            # Progress
            if frame_count % 100 == 0:
                percent = (frame_count / total_frames) * 100
                elapsed = time.time() - start_time
                current_fps = frame_count / elapsed
                eta = (total_frames - frame_count) / current_fps
                print(f"   {percent:5.1f}% | {frame_count}/{total_frames} | "
                      f"{current_fps:.1f} FPS | ETA: {eta:.0f}s", end='\r')
        
        cap.release()
        out.release()
        
        elapsed = time.time() - start_time
        final_fps = frame_count / elapsed
        
        # Summary
        print(f"\n\n{'='*70}")
        print("✅ PROCESSING COMPLETE")
        print("="*70)
        print(f"\n📊 STATISTICS:")
        print(f"   Frames: {frame_count}")
        print(f"   Time: {elapsed:.1f}s")
        print(f"   Speed: {final_fps:.1f} FPS")
        
        print(f"\n🔧 PATTERN OVERRIDE:")
        print(f"   Override Rate: {(pattern_overrides/frame_count)*100:.1f}%")
        print(f"   Override Frames: {pattern_overrides}/{frame_count}")
        
        print(f"\n🚨 DETECTIONS:")
        for event, count in sorted(detections.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / frame_count) * 100
            print(f"   {event}: {count} frames ({percentage:.1f}%)")
        
        print(f"\n💾 Output: {output_path}")
        print("="*70)
        
        return detections


def main():
    print("\n🔧 FIXED HYBRID AGENT - With Pattern Override\n")
    
    # Check files
    import os
    if not os.path.exists('test.mp4'):
        print("❌ test.mp4 not found!")
        return
    
    # Create agent
    agent = FixedHybridAgent()
    
    # Process
    detections = agent.process_video('test.mp4', 'test_FIXED_HYBRID.mp4')
    
    print("\n✅ Done! Check test_FIXED_HYBRID.mp4")


if __name__ == "__main__":
    main()
