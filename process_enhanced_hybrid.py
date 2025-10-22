"""
Enhanced Hybrid Agent with Real Video Pattern Learning
Combines: YOLO + Real Video Patterns + Web Patterns + Emotion
"""

import cv2
import numpy as np
import pickle
from pathlib import Path
import torch
from ultralytics import YOLO
from collections import defaultdict
import json

class EnhancedHybridAgent:
    def __init__(self, 
                 yolo_model_path='models/best.pt',
                 video_patterns_path='real_video_knowledge.pkl',
                 web_patterns_path='pure_agent_knowledge.pkl'):
        
        print("🚀 Initializing Enhanced Hybrid Agent...")
        
        # Load YOLO
        print("   Loading YOLO model...")
        self.yolo = YOLO(yolo_model_path)
        
        # Load real video patterns
        print("   Loading real video patterns...")
        self.video_knowledge = None
        if Path(video_patterns_path).exists():
            with open(video_patterns_path, 'rb') as f:
                self.video_knowledge = pickle.load(f)
            print(f"   ✅ Loaded patterns from {len(self.video_knowledge['statistics'])} event types")
        else:
            print(f"   ⚠️  Video patterns not found: {video_patterns_path}")
        
        # Load web patterns (optional backup)
        print("   Loading web patterns...")
        self.web_knowledge = None
        if Path(web_patterns_path).exists():
            with open(web_patterns_path, 'rb') as f:
                self.web_knowledge = pickle.load(f)
            print(f"   ✅ Loaded {len(self.web_knowledge)} web patterns")
        else:
            print(f"   ℹ️  Web patterns not found (optional)")
        
        # Class names
        self.class_names = ['explosion', 'fire', 'violence', 'accident', 'shooting', 
                           'burglary', 'robbery', 'vandalism', 'theft']
        
        # Weights for ensemble
        self.yolo_weight = 0.50  # Reduced from 60%
        self.video_pattern_weight = 0.40  # Increased real patterns
        self.web_pattern_weight = 0.10  # Reduced web patterns
        
        print(f"\n✅ Agent initialized!")
        print(f"   YOLO weight: {self.yolo_weight*100:.0f}%")
        print(f"   Video patterns: {self.video_pattern_weight*100:.0f}%")
        print(f"   Web patterns: {self.web_pattern_weight*100:.0f}%")
    
    def extract_frame_features(self, frame):
        """Extract features from current frame"""
        features = {}
        
        # Color histogram
        hist_b = cv2.calcHist([frame], [0], None, [32], [0, 256])
        hist_g = cv2.calcHist([frame], [1], None, [32], [0, 256])
        hist_r = cv2.calcHist([frame], [2], None, [32], [0, 256])
        features['color_hist'] = np.concatenate([hist_b, hist_g, hist_r]).flatten()
        features['color_hist'] = features['color_hist'] / (features['color_hist'].sum() + 1e-7)
        
        # Edge features
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        features['edge_density'] = np.sum(edges > 0) / edges.size
        
        # Brightness/contrast
        features['brightness'] = np.mean(gray)
        features['contrast'] = np.std(gray)
        
        return features
    
    def extract_motion_features(self, prev_frame, curr_frame):
        """Extract motion features"""
        if prev_frame is None:
            return {'magnitude_mean': 0, 'motion_percentage': 0}
        
        prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
        curr_gray = cv2.cvtColor(curr_frame, cv2.COLOR_BGR2GRAY)
        
        flow = cv2.calcOpticalFlowFarneback(
            prev_gray, curr_gray, None, 
            0.5, 3, 15, 3, 5, 1.2, 0
        )
        
        magnitude, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
        
        return {
            'magnitude_mean': np.mean(magnitude),
            'motion_percentage': np.sum(magnitude > 1.0) / magnitude.size
        }
    
    def match_video_patterns(self, frame, prev_frame=None):
        """Match frame against real video patterns"""
        if not self.video_knowledge:
            return None
        
        # Extract features from current frame
        features = self.extract_frame_features(frame)
        motion = self.extract_motion_features(prev_frame, frame) if prev_frame is not None else None
        
        # Compare with each event type
        scores = {}
        stats = self.video_knowledge['statistics']
        
        for event_type in self.class_names:
            if event_type not in stats or stats[event_type]['sample_count'] == 0:
                scores[event_type] = 0.0
                continue
            
            event_stats = stats[event_type]
            score_components = []
            
            # Color similarity
            if event_stats['color_hist_mean'] is not None:
                color_sim = 1 - np.linalg.norm(
                    features['color_hist'] - event_stats['color_hist_mean']
                ) / 2.0
                score_components.append(max(0, color_sim))
            
            # Edge density similarity
            edge_diff = abs(features['edge_density'] - event_stats['edge_density_mean'])
            edge_score = max(0, 1 - edge_diff / (event_stats['edge_density_std'] + 0.1))
            score_components.append(edge_score)
            
            # Brightness similarity
            bright_diff = abs(features['brightness'] - event_stats['brightness_mean'])
            bright_score = max(0, 1 - bright_diff / (event_stats['brightness_std'] + 10))
            score_components.append(bright_score)
            
            # Motion similarity (if available)
            if motion and event_stats['motion_magnitude_mean'] > 0:
                motion_diff = abs(motion['magnitude_mean'] - event_stats['motion_magnitude_mean'])
                motion_score = max(0, 1 - motion_diff / (event_stats['motion_magnitude_std'] + 0.5))
                score_components.append(motion_score * 1.5)  # Weight motion more
            
            # Average score
            scores[event_type] = np.mean(score_components) if score_components else 0.0
        
        return scores
    
    def detect_frame(self, frame, prev_frame=None):
        """Detect events in frame using hybrid approach"""
        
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
        
        # 2. Video Pattern Matching
        video_scores = self.match_video_patterns(frame, prev_frame)
        if video_scores is None:
            video_scores = {cls: 0.0 for cls in self.class_names}
        
        # 3. Web Pattern Matching (optional)
        web_scores = {cls: 0.0 for cls in self.class_names}
        
        # 4. Ensemble with weighted voting
        final_scores = {}
        for cls in self.class_names:
            final_scores[cls] = (
                yolo_scores[cls] * self.yolo_weight +
                video_scores[cls] * self.video_pattern_weight +
                web_scores[cls] * self.web_pattern_weight
            )
        
        # Find best prediction
        best_class = max(final_scores.items(), key=lambda x: x[1])
        
        # Pattern validation check
        pattern_confidence = video_scores.get(best_class[0], 0)
        yolo_confidence = yolo_scores.get(best_class[0], 0)
        
        # If patterns strongly disagree with YOLO, flag for review
        pattern_override = False
        if pattern_confidence > 0.7 and yolo_confidence < 0.5:
            # Patterns are confident, YOLO is not - trust patterns
            pattern_override = True
        
        return {
            'class': best_class[0],
            'confidence': best_class[1],
            'yolo_scores': yolo_scores,
            'video_pattern_scores': video_scores,
            'web_pattern_scores': web_scores,
            'final_scores': final_scores,
            'pattern_override': pattern_override,
            'boxes': yolo_results.boxes if len(yolo_results.boxes) > 0 else None
        }
    
    def process_video(self, video_path, output_path=None):
        """Process video and detect events"""
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            print(f"❌ Failed to open video: {video_path}")
            return None
        
        # Video properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Output video
        out = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        print(f"\n🎬 Processing: {Path(video_path).name}")
        print(f"   Resolution: {width}x{height}")
        print(f"   FPS: {fps}")
        print(f"   Total frames: {total_frames}")
        
        # Detection statistics
        detections = defaultdict(int)
        frame_count = 0
        prev_frame = None
        
        import time
        start_time = time.time()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Detect
            result = self.detect_frame(frame, prev_frame)
            
            # Count detection
            if result['confidence'] > 0.3:
                detections[result['class']] += 1
            
            # Draw results
            if out:
                # Draw detection info
                y_offset = 30
                
                # Main detection
                label = f"{result['class']}: {result['confidence']:.2f}"
                if result['pattern_override']:
                    label += " [PATTERN]"
                cv2.putText(frame, label, (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                y_offset += 30
                
                # Component scores
                cv2.putText(frame, f"YOLO: {result['yolo_scores'][result['class']]:.2f}", 
                           (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                y_offset += 20
                
                cv2.putText(frame, f"Pattern: {result['video_pattern_scores'][result['class']]:.2f}", 
                           (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                y_offset += 20
                
                # Draw bounding boxes
                if result['boxes'] is not None:
                    for box in result['boxes']:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                out.write(frame)
            
            prev_frame = frame.copy()
            
            if frame_count % 100 == 0:
                print(f"   Processed {frame_count}/{total_frames} frames...", end='\r')
        
        elapsed = time.time() - start_time
        actual_fps = frame_count / elapsed
        
        cap.release()
        if out:
            out.release()
        
        # Summary
        print(f"\n\n✅ Processing complete!")
        print(f"   Frames processed: {frame_count}")
        print(f"   Time: {elapsed:.1f}s")
        print(f"   FPS: {actual_fps:.1f}")
        
        print(f"\n📊 Detections:")
        for event, count in sorted(detections.items(), key=lambda x: x[1], reverse=True):
            print(f"   {event}: {count} frames")
        
        if output_path:
            print(f"\n💾 Output saved: {output_path}")
        
        return detections


def main():
    import sys
    
    print("="*70)
    print("🤖 ENHANCED HYBRID AGENT - Real Video Patterns")
    print("="*70)
    
    # Check if real video patterns exist
    if not Path('real_video_knowledge.pkl').exists():
        print("\n❌ Real video patterns not found!")
        print("\n💡 First run: python learn_from_kaggle_videos.py")
        print("   This will learn patterns from your Kaggle dataset")
        return
    
    # Initialize agent
    agent = EnhancedHybridAgent(
        yolo_model_path='models/best.pt',
        video_patterns_path='real_video_knowledge.pkl',
        web_patterns_path='pure_agent_knowledge.pkl'
    )
    
    # Process test video
    test_video = 'test.mp4'
    if not Path(test_video).exists():
        print(f"\n❌ Test video not found: {test_video}")
        return
    
    output_video = 'test_ENHANCED_HYBRID.mp4'
    
    detections = agent.process_video(test_video, output_video)
    
    print("\n" + "="*70)
    print("🎉 DONE!")
    print("="*70)


if __name__ == "__main__":
    main()
