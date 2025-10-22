"""
Learn Real Patterns from Kaggle Training Videos
Extract visual, motion, and temporal patterns from actual surveillance footage
"""

import cv2
import numpy as np
import pickle
from pathlib import Path
from collections import defaultdict
import json
from tqdm import tqdm

class VideoPatternLearner:
    def __init__(self):
        self.patterns = {
            'explosion': [],
            'fire': [],
            'violence': [],
            'accident': [],
            'shooting': [],
            'burglary': [],
            'robbery': [],
            'vandalism': [],
            'theft': []
        }
        
        self.pattern_stats = defaultdict(lambda: {
            'color_hist': [],
            'motion_vectors': [],
            'edge_density': [],
            'brightness': [],
            'contrast': [],
            'optical_flow': [],
            'temporal_changes': []
        })
    
    def extract_color_histogram(self, frame):
        """Extract color distribution patterns"""
        hist_b = cv2.calcHist([frame], [0], None, [32], [0, 256])
        hist_g = cv2.calcHist([frame], [1], None, [32], [0, 256])
        hist_r = cv2.calcHist([frame], [2], None, [32], [0, 256])
        
        hist = np.concatenate([hist_b, hist_g, hist_r])
        hist = hist.flatten()
        hist = hist / (hist.sum() + 1e-7)
        
        return hist
    
    def extract_edge_features(self, frame):
        """Extract edge density and patterns"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        edge_density = np.sum(edges > 0) / edges.size
        
        # Edge orientation histogram
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        magnitude = np.sqrt(sobelx**2 + sobely**2)
        orientation = np.arctan2(sobely, sobelx)
        
        return {
            'density': edge_density,
            'magnitude_mean': np.mean(magnitude),
            'orientation_std': np.std(orientation)
        }
    
    def extract_motion_features(self, prev_frame, curr_frame):
        """Extract optical flow and motion patterns"""
        prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
        curr_gray = cv2.cvtColor(curr_frame, cv2.COLOR_BGR2GRAY)
        
        flow = cv2.calcOpticalFlowFarneback(
            prev_gray, curr_gray, None, 
            0.5, 3, 15, 3, 5, 1.2, 0
        )
        
        magnitude, angle = cv2.cartToPolar(flow[..., 0], flow[..., 1])
        
        return {
            'magnitude_mean': np.mean(magnitude),
            'magnitude_std': np.std(magnitude),
            'magnitude_max': np.max(magnitude),
            'angle_std': np.std(angle),
            'motion_percentage': np.sum(magnitude > 1.0) / magnitude.size
        }
    
    def extract_brightness_contrast(self, frame):
        """Extract lighting patterns"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        return {
            'brightness': np.mean(gray),
            'contrast': np.std(gray),
            'brightness_std': np.std(gray)
        }
    
    def extract_temporal_changes(self, frames):
        """Extract how scene changes over time"""
        if len(frames) < 2:
            return {'change_rate': 0.0, 'variance': 0.0}
        
        diffs = []
        for i in range(len(frames) - 1):
            diff = cv2.absdiff(frames[i], frames[i+1])
            diffs.append(np.mean(diff))
        
        return {
            'change_rate': np.mean(diffs),
            'change_variance': np.std(diffs),
            'max_change': np.max(diffs)
        }
    
    def process_video(self, video_path, event_type):
        """Extract all patterns from a video"""
        cap = cv2.VideoCapture(str(video_path))
        
        if not cap.isOpened():
            return None
        
        frames = []
        prev_frame = None
        video_patterns = {
            'color_hists': [],
            'edge_features': [],
            'motion_features': [],
            'brightness_contrast': []
        }
        
        frame_count = 0
        max_frames = 30  # Sample 30 frames per video
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        sample_interval = max(1, total_frames // max_frames)
        
        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                break
            
            frame_count += 1
            
            if frame_count % sample_interval == 0:
                # Resize for consistency
                frame = cv2.resize(frame, (320, 240))
                frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
                
                # Extract features
                color_hist = self.extract_color_histogram(frame)
                edge_feat = self.extract_edge_features(frame)
                bc_feat = self.extract_brightness_contrast(frame)
                
                video_patterns['color_hists'].append(color_hist)
                video_patterns['edge_features'].append(edge_feat)
                video_patterns['brightness_contrast'].append(bc_feat)
                
                # Motion features (need previous frame)
                if prev_frame is not None:
                    motion_feat = self.extract_motion_features(prev_frame, frame)
                    video_patterns['motion_features'].append(motion_feat)
                
                prev_frame = frame.copy()
                
                if len(frames) >= max_frames:
                    break
        
        cap.release()
        
        # Extract temporal changes
        if len(frames) > 1:
            temporal_feat = self.extract_temporal_changes(frames)
            video_patterns['temporal'] = temporal_feat
        
        return video_patterns
    
    def learn_from_dataset(self, dataset_path):
        """Learn patterns from all videos in dataset"""
        
        # Event mapping (same as Kaggle notebook)
        event_mapping = {
            'explosion': 'explosion',
            'arson': 'fire',
            'fighting': 'violence',
            'assault': 'violence',
            'roadaccidents': 'accident',
            'shooting': 'shooting',
            'burglary': 'burglary',
            'robbery': 'robbery',
            'vandalism': 'vandalism',
            'shoplifting': 'theft',
            'stealing': 'theft'
        }
        
        dataset_path = Path(dataset_path)
        
        print("🎓 Learning patterns from real surveillance videos...")
        print("="*70)
        
        for folder_name, event_type in event_mapping.items():
            event_path = dataset_path / folder_name
            
            if not event_path.exists():
                print(f"⚠️  {folder_name} not found, skipping")
                continue
            
            videos = list(event_path.glob('*.mp4')) + list(event_path.glob('*.avi'))
            
            if len(videos) == 0:
                print(f"⚠️  No videos in {folder_name}")
                continue
            
            print(f"\n📹 Learning from {folder_name} ({event_type}): {len(videos)} videos")
            
            # Process each video
            for video_path in tqdm(videos, desc=f"  Processing"):
                video_patterns = self.process_video(video_path, event_type)
                
                if video_patterns:
                    self.patterns[event_type].append(video_patterns)
            
            print(f"   ✅ Learned {len(self.patterns[event_type])} patterns from {event_type}")
        
        # Compute statistics
        print("\n" + "="*70)
        print("📊 Computing pattern statistics...")
        self.compute_statistics()
        
        return self.patterns
    
    def compute_statistics(self):
        """Compute statistical signatures for each event type"""
        
        for event_type, video_patterns_list in self.patterns.items():
            if len(video_patterns_list) == 0:
                continue
            
            all_color_hists = []
            all_edge_densities = []
            all_motion_mags = []
            all_brightness = []
            all_temporal_changes = []
            
            for video_patterns in video_patterns_list:
                # Color histograms
                if video_patterns['color_hists']:
                    all_color_hists.extend(video_patterns['color_hists'])
                
                # Edge features
                if video_patterns['edge_features']:
                    all_edge_densities.extend([f['density'] for f in video_patterns['edge_features']])
                
                # Motion features
                if video_patterns['motion_features']:
                    all_motion_mags.extend([f['magnitude_mean'] for f in video_patterns['motion_features']])
                
                # Brightness
                if video_patterns['brightness_contrast']:
                    all_brightness.extend([f['brightness'] for f in video_patterns['brightness_contrast']])
                
                # Temporal changes
                if 'temporal' in video_patterns:
                    all_temporal_changes.append(video_patterns['temporal']['change_rate'])
            
            # Store statistics
            self.pattern_stats[event_type] = {
                'color_hist_mean': np.mean(all_color_hists, axis=0) if all_color_hists else None,
                'color_hist_std': np.std(all_color_hists, axis=0) if all_color_hists else None,
                'edge_density_mean': np.mean(all_edge_densities) if all_edge_densities else 0,
                'edge_density_std': np.std(all_edge_densities) if all_edge_densities else 0,
                'motion_magnitude_mean': np.mean(all_motion_mags) if all_motion_mags else 0,
                'motion_magnitude_std': np.std(all_motion_mags) if all_motion_mags else 0,
                'brightness_mean': np.mean(all_brightness) if all_brightness else 0,
                'brightness_std': np.std(all_brightness) if all_brightness else 0,
                'temporal_change_mean': np.mean(all_temporal_changes) if all_temporal_changes else 0,
                'temporal_change_std': np.std(all_temporal_changes) if all_temporal_changes else 0,
                'sample_count': len(video_patterns_list)
            }
            
            print(f"\n{event_type.upper()}:")
            print(f"  Samples: {self.pattern_stats[event_type]['sample_count']}")
            print(f"  Edge Density: {self.pattern_stats[event_type]['edge_density_mean']:.3f} ± {self.pattern_stats[event_type]['edge_density_std']:.3f}")
            print(f"  Motion: {self.pattern_stats[event_type]['motion_magnitude_mean']:.3f} ± {self.pattern_stats[event_type]['motion_magnitude_std']:.3f}")
            print(f"  Brightness: {self.pattern_stats[event_type]['brightness_mean']:.1f} ± {self.pattern_stats[event_type]['brightness_std']:.1f}")
            print(f"  Temporal Change: {self.pattern_stats[event_type]['temporal_change_mean']:.3f}")
    
    def save_knowledge(self, output_path):
        """Save learned patterns to file"""
        knowledge = {
            'patterns': self.patterns,
            'statistics': dict(self.pattern_stats)
        }
        
        with open(output_path, 'wb') as f:
            pickle.dump(knowledge, f)
        
        # Also save readable JSON summary
        summary = {}
        for event, stats in self.pattern_stats.items():
            summary[event] = {
                'sample_count': stats['sample_count'],
                'edge_density': f"{stats['edge_density_mean']:.3f} ± {stats['edge_density_std']:.3f}",
                'motion': f"{stats['motion_magnitude_mean']:.3f} ± {stats['motion_magnitude_std']:.3f}",
                'brightness': f"{stats['brightness_mean']:.1f} ± {stats['brightness_std']:.1f}",
                'temporal_change': f"{stats['temporal_change_mean']:.3f}"
            }
        
        json_path = output_path.replace('.pkl', '_summary.json')
        with open(json_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n✅ Knowledge saved:")
        print(f"   Patterns: {output_path}")
        print(f"   Summary: {json_path}")
        
        # Print file size
        import os
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"   Size: {size_mb:.2f} MB")


def main():
    # Path to your local copy of Kaggle dataset
    # Change this to where you have the dataset
    DATASET_PATH = r"D:\kaggle_dataset\data"  # Update this path
    
    # Check if dataset exists
    if not Path(DATASET_PATH).exists():
        print("❌ Dataset not found!")
        print(f"   Looking for: {DATASET_PATH}")
        print("\n💡 Options:")
        print("   1. Download dataset from Kaggle")
        print("   2. Update DATASET_PATH in this script")
        print("   3. Mount Kaggle dataset path")
        return
    
    print("="*70)
    print("🎓 VIDEO PATTERN LEARNING SYSTEM")
    print("="*70)
    print(f"\nDataset: {DATASET_PATH}")
    print("This will extract real patterns from your surveillance videos")
    print("Expected time: 10-20 minutes for 900+ videos\n")
    
    # Create learner
    learner = VideoPatternLearner()
    
    # Learn from dataset
    patterns = learner.learn_from_dataset(DATASET_PATH)
    
    # Save knowledge
    output_path = "real_video_knowledge.pkl"
    learner.save_knowledge(output_path)
    
    print("\n" + "="*70)
    print("🎉 LEARNING COMPLETE!")
    print("="*70)
    print(f"\n📊 Total Patterns Learned:")
    for event_type, patterns in learner.patterns.items():
        print(f"   {event_type}: {len(patterns)} videos")
    
    print(f"\n💡 Next Steps:")
    print(f"   1. Use 'real_video_knowledge.pkl' in hybrid agent")
    print(f"   2. Merge with web patterns for complete knowledge")
    print(f"   3. Test on your test videos")


if __name__ == "__main__":
    main()
