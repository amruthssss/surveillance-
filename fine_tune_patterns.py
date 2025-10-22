"""
PATTERN FINE-TUNING SYSTEM
==========================
Learn patterns from YOUR actual training videos/images
(Not synthetic - real data!)

This will improve pattern matching accuracy by learning
from the same data your YOLO was trained on.
"""

import cv2
import numpy as np
import pickle
from pathlib import Path
import time
from typing import Dict, List
import os

class PatternFineTuner:
    """
    Fine-tune patterns from real training data
    """
    
    def __init__(self, existing_patterns_path: str = "models/pure_agent_knowledge.pkl"):
        print("\n" + "="*70)
        print("🎓 PATTERN FINE-TUNING SYSTEM")
        print("="*70)
        print("Learning from YOUR real training data")
        print("="*70 + "\n")
        
        # Load existing patterns
        print("📚 Loading existing 50K web patterns...")
        try:
            with open(existing_patterns_path, 'rb') as f:
                data = pickle.load(f)
                self.patterns = data['patterns']
            print(f"   ✅ Loaded {sum(len(p) for p in self.patterns.values()):,} existing patterns")
        except:
            print("   ⚠️  No existing patterns, starting fresh")
            self.patterns = {
                'explosion': [],
                'fire': [],
                'smoke': [],
                'fighting': [],
                'vehicle_accident': []
            }
        
        self.real_data_patterns = {event: [] for event in self.patterns.keys()}
        self.total_learned = 0
    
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
        
        # STATISTICAL FEATURES
        features['global_mean'] = np.mean(gray)
        features['global_std'] = np.std(gray)
        features['global_max'] = np.max(gray)
        features['global_min'] = np.min(gray)
        features['edge_density'] = np.sum(edges > 0) / edges.size
        features['texture_variance'] = np.var(laplacian)
        features['brightness_variance'] = np.var(gray)
        
        return features
    
    def learn_from_images(self, image_dir: str, event_type: str, max_images: int = 1000):
        """
        Learn patterns from images in a directory
        
        Args:
            image_dir: Directory containing images (e.g., "path/to/explosion_images")
            event_type: Event type ('explosion', 'fire', 'fighting', 'vehicle_accident')
            max_images: Maximum number of images to process
        """
        print(f"\n{'='*70}")
        print(f"🎓 LEARNING: {event_type.upper()}")
        print(f"{'='*70}")
        print(f"📁 Directory: {image_dir}")
        
        if not os.path.exists(image_dir):
            print(f"   ❌ Directory not found!")
            return
        
        # Get image files
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
        image_files = []
        for ext in image_extensions:
            image_files.extend(Path(image_dir).glob(f'*{ext}'))
            image_files.extend(Path(image_dir).glob(f'*{ext.upper()}'))
        
        total_images = min(len(image_files), max_images)
        
        if total_images == 0:
            print(f"   ❌ No images found!")
            return
        
        print(f"   📊 Found {len(image_files)} images")
        print(f"   🎯 Will process {total_images} images")
        
        patterns_learned = []
        start_time = time.time()
        
        for i, img_path in enumerate(image_files[:total_images]):
            try:
                # Read image
                img = cv2.imread(str(img_path))
                if img is None:
                    continue
                
                # Extract features
                features = self.extract_features(img)
                patterns_learned.append(features)
                self.total_learned += 1
                
                # Progress
                if (i + 1) % 50 == 0 or (i + 1) == total_images:
                    elapsed = time.time() - start_time
                    rate = (i + 1) / elapsed
                    eta = (total_images - (i + 1)) / rate if rate > 0 else 0
                    progress = ((i + 1) / total_images) * 100
                    print(f"   {progress:5.1f}% | {i+1}/{total_images} | "
                          f"{rate:.0f} img/s | ETA: {eta:.0f}s", end='\r')
            
            except Exception as e:
                continue
        
        print()  # New line
        
        # Store patterns
        self.real_data_patterns[event_type].extend(patterns_learned)
        
        elapsed = time.time() - start_time
        print(f"\n✅ LEARNING COMPLETE")
        print(f"   📊 Learned: {len(patterns_learned):,} patterns")
        print(f"   ⏱️  Time: {elapsed:.1f}s")
        print(f"   🚀 Rate: {len(patterns_learned)/elapsed:.0f} images/second")
        print(f"{'='*70}\n")
    
    def learn_from_video(self, video_path: str, event_type: str, max_frames: int = 500):
        """
        Learn patterns from video frames
        
        Args:
            video_path: Path to video file
            event_type: Event type
            max_frames: Maximum frames to sample
        """
        print(f"\n{'='*70}")
        print(f"🎓 LEARNING FROM VIDEO: {event_type.upper()}")
        print(f"{'='*70}")
        print(f"📹 Video: {video_path}")
        
        if not os.path.exists(video_path):
            print(f"   ❌ Video not found!")
            return
        
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Sample frames evenly
        sample_interval = max(1, total_frames // max_frames)
        
        print(f"   📊 Total frames: {total_frames}")
        print(f"   🎯 Will sample {max_frames} frames (every {sample_interval} frames)")
        
        patterns_learned = []
        start_time = time.time()
        frame_count = 0
        sampled = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Sample frame
            if frame_count % sample_interval == 0 and sampled < max_frames:
                features = self.extract_features(frame)
                patterns_learned.append(features)
                sampled += 1
                self.total_learned += 1
                
                # Progress
                if sampled % 50 == 0 or sampled == max_frames:
                    progress = (sampled / max_frames) * 100
                    print(f"   {progress:5.1f}% | {sampled}/{max_frames} frames sampled", end='\r')
        
        cap.release()
        print()  # New line
        
        # Store patterns
        self.real_data_patterns[event_type].extend(patterns_learned)
        
        elapsed = time.time() - start_time
        print(f"\n✅ LEARNING COMPLETE")
        print(f"   📊 Learned: {len(patterns_learned):,} patterns")
        print(f"   ⏱️  Time: {elapsed:.1f}s")
        print(f"{'='*70}\n")
    
    def merge_and_save(self, output_path: str = "models/fine_tuned_agent_knowledge.pkl"):
        """
        Merge web patterns with real data patterns and save
        """
        print(f"\n{'='*70}")
        print("💾 MERGING PATTERNS")
        print(f"{'='*70}\n")
        
        merged_patterns = {}
        
        for event_type in self.patterns.keys():
            web_patterns = self.patterns[event_type]
            real_patterns = self.real_data_patterns[event_type]
            
            # Merge (real data patterns get priority)
            # Keep top 8K web patterns + all real patterns
            merged = real_patterns + web_patterns[:8000]
            merged_patterns[event_type] = merged
            
            print(f"   {event_type}:")
            print(f"      Web patterns: {len(web_patterns):,}")
            print(f"      Real patterns: {len(real_patterns):,}")
            print(f"      Merged: {len(merged):,}")
        
        total_merged = sum(len(p) for p in merged_patterns.values())
        
        # Save
        knowledge = {
            'patterns': merged_patterns,
            'metadata': {
                'total_patterns': total_merged,
                'web_patterns': sum(len(self.patterns[e]) for e in self.patterns),
                'real_patterns': sum(len(self.real_data_patterns[e]) for e in self.real_data_patterns),
                'version': '2.0_fine_tuned'
            }
        }
        
        with open(output_path, 'wb') as f:
            pickle.dump(knowledge, f)
        
        file_size = os.path.getsize(output_path) / (1024 * 1024)
        
        print(f"\n💾 KNOWLEDGE SAVED: {output_path}")
        print(f"   📦 Size: {file_size:.2f} MB")
        print(f"   📊 Total Patterns: {total_merged:,}")
        print(f"   🌐 Web Patterns: {knowledge['metadata']['web_patterns']:,}")
        print(f"   📹 Real Patterns: {knowledge['metadata']['real_patterns']:,}")
        print(f"{'='*70}\n")


def main():
    """
    Example usage - Update paths to your training data
    """
    print("\n" + "="*70)
    print("🎓 PATTERN FINE-TUNING FROM REAL DATA")
    print("="*70)
    print("This will learn from YOUR actual training images/videos")
    print("="*70 + "\n")
    
    tuner = PatternFineTuner()
    
    print("📋 TRAINING DATA LOCATIONS:")
    print("   Update these paths to point to your training data:")
    print("   - Image folders: D:/dataset/explosion, D:/dataset/fire, etc.")
    print("   - Video files: D:/videos/accident1.mp4, etc.")
    print()
    
    # Example: Learn from images
    # UNCOMMENT AND UPDATE PATHS:
    #
    # tuner.learn_from_images("D:/dataset/explosion_images", "explosion", max_images=500)
    # tuner.learn_from_images("D:/dataset/fire_images", "fire", max_images=500)
    # tuner.learn_from_images("D:/dataset/fighting_images", "fighting", max_images=500)
    # tuner.learn_from_images("D:/dataset/accident_images", "vehicle_accident", max_images=500)
    
    # Example: Learn from videos
    # UNCOMMENT AND UPDATE PATHS:
    #
    # tuner.learn_from_video("D:/videos/explosion_compilation.mp4", "explosion", max_frames=300)
    # tuner.learn_from_video("D:/videos/accidents.mp4", "vehicle_accident", max_frames=300)
    
    print("\n⚠️  NO TRAINING DATA PATHS PROVIDED")
    print("Please edit this script and add paths to your training data\n")
    
    # Save merged patterns
    # tuner.merge_and_save("models/fine_tuned_agent_knowledge.pkl")


if __name__ == "__main__":
    main()
