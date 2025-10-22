"""
HYBRID INTELLIGENT AGENT
=========================
Combines:
1. Custom YOLO (trained on your data - primary detector)
2. 50K Web Patterns (secondary validator/refiner)
3. Emotion Detection (for fighting scenarios)
4. Ensemble Intelligence (best of all sources)
"""

import numpy as np
import cv2
import pickle
import time
from pathlib import Path
from typing import Dict, List, Tuple
import torch
import tensorflow as tf
from ultralytics import YOLO

class HybridIntelligentAgent:
    """
    Hybrid system combining YOLO + Pattern Matching + AI models
    """
    
    def __init__(self, 
                 yolo_path: str = "models/best.pt",
                 pattern_path: str = "models/pure_agent_knowledge.pkl"):
        print("\n" + "="*70)
        print("🧠 HYBRID INTELLIGENT AGENT")
        print("="*70)
        print("Custom YOLO + 50K Patterns + Emotion AI")
        print("="*70 + "\n")
        
        # Load Custom YOLO (PRIMARY DETECTOR)
        print("⚡ Loading Your Custom YOLO Model...")
        self.yolo = YOLO(yolo_path)
        print(f"   ✅ YOLO loaded: {yolo_path}")
        print(f"   🎯 Trained on YOUR data (77.5% mAP)")
        
        # Load Pattern Knowledge (SECONDARY VALIDATOR)
        print("\n📚 Loading 50K Pattern Knowledge...")
        with open(pattern_path, 'rb') as f:
            data = pickle.load(f)
            self.patterns = data['patterns']
            self.event_types = list(self.patterns.keys())
        
        total_patterns = sum(len(patterns) for patterns in self.patterns.values())
        print(f"   ✅ Loaded {total_patterns:,} patterns")
        print(f"   🎯 Events: {', '.join(self.event_types)}")
        
        # Load Emotion Model (FIGHTING ASSIST)
        self.emotion_model = None
        try:
            print("\n😊 Loading Emotion Model...")
            self.emotion_model = tf.keras.models.load_model('models/emotion_model.h5', compile=False)
            print("   ✅ Emotion model loaded")
        except Exception as e:
            print(f"   ⚠️  Emotion model not available")
        
        # Class mapping for YOLO
        self.class_names = {
            0: 'explosion',
            1: 'fire', 
            2: 'fighting',
            3: 'vehicle_accident'
        }
        
        # Statistics
        self.stats = {
            'total_detections': 0,
            'yolo_primary': 0,
            'pattern_validated': 0,
            'pattern_corrected': 0,
            'emotion_assists': 0,
            'high_confidence': 0
        }
        
        print("\n" + "="*70)
        print("✅ HYBRID AGENT READY")
        print("="*70)
        print("💡 Detection Strategy:")
        print("   1️⃣  YOLO detects (primary - 60% weight)")
        print("   2️⃣  Patterns validate (secondary - 30% weight)")
        print("   3️⃣  Emotion assists (fighting - 10% weight)")
        print("   4️⃣  Ensemble decision (intelligent fusion)")
        print("="*70 + "\n")
    
    def extract_features(self, frame: np.ndarray) -> Dict:
        """Extract 256+ features from frame"""
        features = {}
        
        # Convert to grayscale
        if len(frame.shape) == 3:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame
        
        h, w = gray.shape
        
        # BRIGHTNESS FEATURES (64)
        for i in range(8):
            for j in range(8):
                region = gray[i*h//8:(i+1)*h//8, j*w//8:(j+1)*w//8]
                features[f'brightness_{i}_{j}'] = np.mean(region)
        
        # EDGE FEATURES (32)
        edges = cv2.Canny(gray, 50, 150)
        for i in range(4):
            for j in range(8):
                region = edges[i*h//4:(i+1)*h//4, j*w//8:(j+1)*w//8]
                features[f'edge_{i}_{j}'] = np.sum(region > 0) / region.size
        
        # TEXTURE FEATURES (32)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        for i in range(4):
            for j in range(8):
                region = laplacian[i*h//4:(i+1)*h//4, j*w//8:(j+1)*w//8]
                features[f'texture_{i}_{j}'] = np.var(region)
        
        # GRADIENT FEATURES (32)
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient_mag = np.sqrt(sobelx**2 + sobely**2)
        for i in range(4):
            for j in range(8):
                region = gradient_mag[i*h//4:(i+1)*h//4, j*w//8:(j+1)*w//8]
                features[f'gradient_{i}_{j}'] = np.mean(region)
        
        return features
    
    def pattern_matching(self, frame_features: Dict, target_event: str = None) -> Dict[str, float]:
        """
        Match frame against learned patterns
        If target_event provided, focus on validating that specific event
        """
        event_scores = {}
        
        # Convert features to array
        feature_keys = sorted(frame_features.keys())
        frame_vector = np.array([frame_features[k] for k in feature_keys])
        
        # Determine which events to check
        events_to_check = [target_event] if target_event and target_event in self.event_types else self.event_types
        
        for event_type in events_to_check:
            patterns = self.patterns[event_type]
            
            similarities = []
            
            # Sample 100 patterns for speed
            sample_size = min(100, len(patterns))
            sampled_patterns = np.random.choice(len(patterns), sample_size, replace=False)
            
            for pattern_idx in sampled_patterns:
                pattern = patterns[pattern_idx]
                
                # Create pattern vector
                pattern_vector = np.array([pattern.get(k, 0) for k in feature_keys])
                
                # Cosine similarity
                dot_product = np.dot(frame_vector, pattern_vector)
                norm_frame = np.linalg.norm(frame_vector)
                norm_pattern = np.linalg.norm(pattern_vector)
                
                if norm_frame > 0 and norm_pattern > 0:
                    similarity = dot_product / (norm_frame * norm_pattern)
                    similarity = (similarity + 1) / 2  # Normalize to 0-1
                    similarities.append(similarity)
            
            # Use top 20% similarities
            if similarities:
                similarities = sorted(similarities, reverse=True)
                top_n = max(1, len(similarities) // 5)
                event_scores[event_type] = np.mean(similarities[:top_n])
            else:
                event_scores[event_type] = 0.0
        
        return event_scores
    
    def detect_emotion(self, frame: np.ndarray) -> Tuple[str, float]:
        """Detect emotion (helps identify fighting)"""
        if self.emotion_model is None:
            return None, 0.0
        
        try:
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if len(frame.shape) == 3 else frame
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            if len(faces) > 0:
                x, y, w, h = faces[0]
                face = gray[y:y+h, x:x+w]
                face = cv2.resize(face, (48, 48))
                face = face.reshape(1, 48, 48, 1) / 255.0
                
                predictions = self.emotion_model.predict(face, verbose=0)
                emotions = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
                emotion_idx = np.argmax(predictions[0])
                confidence = predictions[0][emotion_idx]
                
                return emotions[emotion_idx], confidence
        except:
            pass
        
        return None, 0.0
    
    def detect(self, frame: np.ndarray) -> Dict:
        """
        Hybrid detection with YOLO + Patterns + Emotion
        """
        start_time = time.time()
        self.stats['total_detections'] += 1
        
        # STEP 1: YOLO Detection (PRIMARY - 60% weight)
        results = self.yolo(frame, verbose=False)
        
        yolo_event = None
        yolo_conf = 0.0
        yolo_box = None
        
        if len(results) > 0 and len(results[0].boxes) > 0:
            # Get highest confidence detection
            boxes = results[0].boxes
            confidences = boxes.conf.cpu().numpy()
            classes = boxes.cls.cpu().numpy()
            
            if len(confidences) > 0:
                best_idx = np.argmax(confidences)
                yolo_conf = float(confidences[best_idx])
                class_id = int(classes[best_idx])
                yolo_event = self.class_names.get(class_id, 'unknown')
                yolo_box = boxes.xyxy[best_idx].cpu().numpy()
                self.stats['yolo_primary'] += 1
        
        # STEP 2: Pattern Matching (SECONDARY - 30% weight)
        features = self.extract_features(frame)
        
        # If YOLO detected something, validate it
        if yolo_event and yolo_event != 'unknown':
            # Check pattern match for YOLO's event
            pattern_scores = self.pattern_matching(features, target_event=yolo_event)
            pattern_conf = pattern_scores.get(yolo_event, 0.0)
            
            # Also check all events to see if patterns suggest different event
            all_pattern_scores = self.pattern_matching(features)
            best_pattern_event = max(all_pattern_scores, key=all_pattern_scores.get)
            best_pattern_conf = all_pattern_scores[best_pattern_event]
            
            # Pattern validation
            if pattern_conf > 0.4:
                self.stats['pattern_validated'] += 1
            
            # Pattern correction (if patterns strongly disagree with YOLO)
            if best_pattern_event != yolo_event and best_pattern_conf > pattern_conf + 0.15:
                # Patterns suggest different event with high confidence
                self.stats['pattern_corrected'] += 1
                pattern_suggests_correction = True
            else:
                pattern_suggests_correction = False
        else:
            # No YOLO detection, use patterns only
            all_pattern_scores = self.pattern_matching(features)
            best_pattern_event = max(all_pattern_scores, key=all_pattern_scores.get)
            best_pattern_conf = all_pattern_scores[best_pattern_event]
            pattern_conf = best_pattern_conf
            pattern_suggests_correction = False
        
        # STEP 3: Emotion Detection (FIGHTING ASSIST - 10% weight)
        emotion, emotion_conf = self.detect_emotion(frame)
        emotion_boost = 0.0
        
        if emotion in ['angry', 'fear', 'disgust'] and emotion_conf > 0.6:
            if yolo_event == 'fighting':
                emotion_boost = 0.1
                self.stats['emotion_assists'] += 1
        
        # STEP 4: Ensemble Decision
        if yolo_event and yolo_event != 'unknown':
            # Weighted voting
            yolo_weight = 0.6
            pattern_weight = 0.3
            emotion_weight = 0.1
            
            # Calculate final confidence
            final_conf = (yolo_conf * yolo_weight) + (pattern_conf * pattern_weight) + (emotion_boost * emotion_weight)
            
            # If patterns strongly suggest correction, consider it
            if pattern_suggests_correction and best_pattern_conf > 0.5:
                final_event = best_pattern_event
                final_conf = (yolo_conf * 0.3) + (best_pattern_conf * 0.6) + (emotion_boost * 0.1)
                decision_source = "Pattern Override"
            else:
                final_event = yolo_event
                decision_source = "YOLO Primary"
        else:
            # No YOLO, use patterns
            final_event = best_pattern_event if best_pattern_conf > 0.4 else None
            final_conf = best_pattern_conf
            decision_source = "Pattern Only"
        
        # High confidence tracking
        if final_conf > 0.7:
            self.stats['high_confidence'] += 1
        
        # Detection time
        detection_time = (time.time() - start_time) * 1000
        
        return {
            'event_type': final_event,
            'confidence': final_conf,
            'yolo_confidence': yolo_conf,
            'yolo_event': yolo_event,
            'pattern_confidence': pattern_conf if yolo_event else best_pattern_conf,
            'pattern_event': best_pattern_event if not yolo_event else yolo_event,
            'emotion_boost': emotion_boost,
            'emotion': emotion if emotion else 'N/A',
            'decision_source': decision_source,
            'bounding_box': yolo_box if yolo_box is not None else None,
            'detection_time_ms': detection_time,
            'should_alert': final_event is not None and final_conf > 0.5
        }
    
    def get_stats(self) -> Dict:
        """Get detection statistics"""
        total = max(self.stats['total_detections'], 1)
        return {
            **self.stats,
            'yolo_primary_rate': (self.stats['yolo_primary'] / total) * 100,
            'pattern_validated_rate': (self.stats['pattern_validated'] / total) * 100,
            'pattern_corrected_rate': (self.stats['pattern_corrected'] / total) * 100,
            'emotion_assist_rate': (self.stats['emotion_assists'] / total) * 100,
            'high_confidence_rate': (self.stats['high_confidence'] / total) * 100
        }


if __name__ == "__main__":
    print("Hybrid Intelligent Agent Module")
    print("Use process_hybrid_agent.py to test")
