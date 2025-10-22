"""
KAGGLE NOTEBOOK - Agent Learning from UCF Crime Dataset
========================================================
This notebook makes the agent LEARN from your video dataset on Kaggle.

Dataset Structure (from your image):
- abuse (50 files)
- arrest (50 files)
- arson (50 files)
- assault (50 files)
- burglary (100 files)
- explosion (50 files)
- fighting (50 files)
- normal (950 files)
- roadaccidents (150 files)
- robbery (150 files)
- shooting (50 files)
- shoplifting (50 files)
- stealing (100 files)
- vandalism (50 files)

Mapping to Your YOLO Classes:
- explosion → explosion
- arson → fire
- fighting, assault, abuse, shooting → fighting
- roadaccidents → vehicle_accident
- normal → normal
- others → criminal_activity (new category)

HOW TO USE:
1. Upload this code to Kaggle Notebook
2. Add your video dataset
3. Enable GPU
4. Run all cells
5. Download learned knowledge base
"""

# ============================================================================
# CELL 1: Install Dependencies
# ============================================================================
print("📦 Installing packages...")
!pip install -q opencv-python-headless
!pip install -q ultralytics
!pip install -q tqdm
print("✅ Packages installed\n")

# ============================================================================
# CELL 2: Import Libraries
# ============================================================================
import os
import cv2
import numpy as np
import pickle
import json
from pathlib import Path
from tqdm import tqdm
import time
from collections import defaultdict

print("✅ Libraries imported\n")

# ============================================================================
# CELL 3: Configuration
# ============================================================================
print("="*70)
print("🎯 KAGGLE AGENT LEARNING CONFIGURATION")
print("="*70 + "\n")

# Dataset paths - Update this based on your Kaggle dataset
# Example: "/kaggle/input/real-time-anomaly-detection-in-cctv-surveillance/data"
DATASET_PATH = "/kaggle/input/real-time-anomaly-detection-in-cctv-surveillance/data"
OUTPUT_PATH = "/kaggle/working"

# Event mapping (map 14 categories to your YOLO classes + criminal activity)
EVENT_MAPPING = {
    # Fire events
    'arson': 'fire',
    
    # Explosion events
    'explosion': 'explosion',
    
    # Fighting events  
    'fighting': 'fighting',
    'assault': 'fighting',
    'abuse': 'fighting',
    'shooting': 'fighting',
    
    # Vehicle accidents
    'roadaccidents': 'vehicle_accident',
    
    # Normal
    'normal': 'normal',
    
    # Criminal activities (new category)
    'arrest': 'criminal_activity',
    'burglary': 'criminal_activity',
    'robbery': 'criminal_activity',
    'shoplifting': 'criminal_activity',
    'stealing': 'criminal_activity',
    'vandalism': 'criminal_activity'
}

# Classes the agent will learn
AGENT_CLASSES = ['explosion', 'fire', 'fighting', 'vehicle_accident', 'normal', 'criminal_activity']

# Learning parameters
FRAMES_PER_VIDEO = 30  # Extract 30 frames per video
IMAGE_SIZE = (128, 128)
MEMORY_SIZE = 200  # Keep 200 patterns per class

print(f"📁 Dataset: {DATASET_PATH}")
print(f"📁 Output: {OUTPUT_PATH}")
print(f"📊 Agent Classes: {AGENT_CLASSES}")
print(f"🖼️  Frames/Video: {FRAMES_PER_VIDEO}")
print(f"💾 Memory Size: {MEMORY_SIZE}\n")

# ============================================================================
# CELL 4: Feature Extraction
# ============================================================================
def extract_features(frame):
    """Extract features from frame for learning"""
    try:
        # Resize
        frame = cv2.resize(frame, IMAGE_SIZE)
        
        # Color histogram
        hist_r = cv2.calcHist([frame], [0], None, [16], [0, 256]).flatten()
        hist_g = cv2.calcHist([frame], [1], None, [16], [0, 256]).flatten()
        hist_b = cv2.calcHist([frame], [2], None, [16], [0, 256]).flatten()
        
        # Edge detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        edge_hist = cv2.calcHist([edges], [0], None, [16], [0, 256]).flatten()
        
        # Texture
        kernel = np.ones((5, 5), np.float32) / 25
        blurred = cv2.filter2D(gray, -1, kernel)
        texture = (gray - blurred) ** 2
        texture_hist = cv2.calcHist([texture.astype(np.uint8)], [0], None, [16], [0, 256]).flatten()
        
        # Stats
        brightness = np.mean(gray)
        contrast = np.std(gray)
        
        # Combine
        features = np.concatenate([
            hist_r, hist_g, hist_b,  # 48 features
            edge_hist,                # 16 features
            texture_hist,             # 16 features
            [brightness, contrast]    # 2 features
        ])  # Total: 82 features
        
        # Normalize
        features = features / (np.linalg.norm(features) + 1e-8)
        
        return features
    except:
        return None

print("✅ Feature extraction ready\n")

# ============================================================================
# CELL 4.5: Auto-Discover Dataset Structure
# ============================================================================
print("🔍 Discovering dataset structure...\n")

def find_dataset_folders(base_path):
    """Auto-discover where the video folders are"""
    base_path = Path(base_path)
    
    # Check if base_path exists
    if not base_path.exists():
        print(f"❌ Base path not found: {base_path}")
        print(f"\n💡 Available paths in /kaggle/input:")
        kaggle_input = Path("/kaggle/input")
        if kaggle_input.exists():
            for item in kaggle_input.iterdir():
                if item.is_dir():
                    print(f"   {item}")
        return None
    
    # Try different possible structures
    possible_structures = [
        base_path,  # Videos directly in base_path
        base_path / "data",  # Videos in data folder
        base_path.parent,  # Videos in parent folder
    ]
    
    for test_path in possible_structures:
        if not test_path.exists():
            continue
        
        # Check if this folder contains our expected subfolders
        subfolders = [d.name for d in test_path.iterdir() if d.is_dir()]
        
        # Look for known event folders
        known_folders = {'burglary', 'explosion', 'fighting', 'normal', 'robbery', 'arson'}
        matches = known_folders.intersection(set(subfolders))
        
        if len(matches) >= 2:  # Found at least 2 expected folders
            print(f"✅ Found dataset at: {test_path}")
            print(f"   Detected folders: {', '.join(sorted(subfolders))}\n")
            return test_path
    
    print(f"⚠️  Could not auto-detect dataset structure")
    print(f"   Please check the folder structure manually\n")
    return base_path

# Auto-detect dataset path
auto_detected_path = find_dataset_folders(DATASET_PATH)
if auto_detected_path:
    DATASET_PATH = str(auto_detected_path)
    print(f"📁 Using dataset path: {DATASET_PATH}\n")

# ============================================================================
# CELL 5: Load and Process Videos
# ============================================================================
def learn_from_videos(dataset_path, event_mapping, frames_per_video=30):
    """
    Process videos and let agent learn
    """
    print("\n" + "="*70)
    print("🎓 AGENT LEARNING FROM VIDEOS")
    print("="*70 + "\n")
    
    # Knowledge base
    knowledge_base = defaultdict(list)
    learning_stats = defaultdict(int)
    
    dataset_path = Path(dataset_path)
    
    # First, discover what folders actually exist
    if dataset_path.exists():
        existing_folders = {d.name.lower(): d.name for d in dataset_path.iterdir() if d.is_dir()}
        print(f"📂 Found folders: {', '.join(sorted(existing_folders.values()))}\n")
    else:
        print(f"❌ Dataset path does not exist: {dataset_path}\n")
        return {}, {}
    
    # Process each folder (case-insensitive matching)
    for folder_name, agent_class in event_mapping.items():
        # Try exact match first, then lowercase match
        actual_folder_name = None
        
        if folder_name in existing_folders.values():
            actual_folder_name = folder_name
        elif folder_name.lower() in existing_folders:
            actual_folder_name = existing_folders[folder_name.lower()]
        
        if not actual_folder_name:
            print(f"⚠️  Folder not found: {folder_name} (skipping)")
            continue
        
        folder_path = dataset_path / actual_folder_name
        
        print(f"📂 Learning from: {folder_name} → {agent_class}")
        
        # Get all videos
        video_files = (
            list(folder_path.glob("*.mp4")) +
            list(folder_path.glob("*.avi")) +
            list(folder_path.glob("*.mov"))
        )
        
        if not video_files:
            print(f"   No videos found in {folder_name}\n")
            continue
        
        print(f"   Found {len(video_files)} videos")
        
        learned_count = 0
        
        # Process each video
        for video_path in tqdm(video_files, desc=f"   Processing {folder_name}"):
            cap = cv2.VideoCapture(str(video_path))
            
            if not cap.isOpened():
                continue
            
            # Get video info
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            if total_frames == 0:
                cap.release()
                continue
            
            # Sample frames evenly
            frame_indices = np.linspace(0, total_frames-1, frames_per_video, dtype=int)
            
            for frame_idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                
                if not ret:
                    continue
                
                # Extract features
                features = extract_features(frame)
                if features is not None:
                    # Store learning record
                    record = {
                        'event_type': agent_class,
                        'features': features.tolist(),
                        'confidence': 1.0,  # High confidence (ground truth)
                        'source_video': video_path.name,
                        'frame_number': frame_idx,
                        'timestamp': time.time()
                    }
                    
                    knowledge_base[agent_class].append(record)
                    learned_count += 1
            
            cap.release()
        
        learning_stats[agent_class] = learned_count
        print(f"   ✅ Learned {learned_count} patterns\n")
    
    return dict(knowledge_base), dict(learning_stats)

# Learn from videos
knowledge_base, learning_stats = learn_from_videos(
    DATASET_PATH,
    EVENT_MAPPING,
    frames_per_video=FRAMES_PER_VIDEO
)

print("\n" + "="*70)
print("📊 LEARNING SUMMARY")
print("="*70)
for event_class, count in learning_stats.items():
    print(f"   {event_class}: {count} patterns learned")
print("="*70 + "\n")

# ============================================================================
# CELL 6: Optimize Knowledge Base
# ============================================================================
print("🔧 Optimizing knowledge base (limiting memory)...\n")

# Keep only top N patterns per class (most diverse)
optimized_knowledge = {}

for event_class, records in knowledge_base.items():
    if len(records) <= MEMORY_SIZE:
        optimized_knowledge[event_class] = records
    else:
        # Sample diverse patterns
        indices = np.random.choice(len(records), MEMORY_SIZE, replace=False)
        optimized_knowledge[event_class] = [records[i] for i in indices]
    
    print(f"   {event_class}: {len(records)} → {len(optimized_knowledge[event_class])} patterns")

knowledge_base = optimized_knowledge
print("\n✅ Knowledge base optimized\n")

# ============================================================================
# CELL 7: Save Learned Knowledge
# ============================================================================
print("💾 Saving learned knowledge...\n")

# Prepare save data
save_data = {
    'knowledge_base': knowledge_base,
    'learning_stats': learning_stats,
    'agent_classes': AGENT_CLASSES,
    'event_mapping': EVENT_MAPPING,
    'total_patterns': sum(len(v) for v in knowledge_base.values()),
    'memory_size': MEMORY_SIZE,
    'frames_per_video': FRAMES_PER_VIDEO,
    'image_size': IMAGE_SIZE,
    'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
}

# Save as pickle
knowledge_path = f"{OUTPUT_PATH}/agent_knowledge.pkl"
with open(knowledge_path, 'wb') as f:
    pickle.dump(save_data, f)

print(f"✅ Knowledge saved: {knowledge_path}")

# Save stats as JSON (human-readable)
stats_path = f"{OUTPUT_PATH}/learning_stats.json"
stats_data = {
    'learning_stats': learning_stats,
    'agent_classes': AGENT_CLASSES,
    'total_patterns': save_data['total_patterns'],
    'timestamp': save_data['timestamp']
}

with open(stats_path, 'w') as f:
    json.dump(stats_data, f, indent=2)

print(f"✅ Stats saved: {stats_path}\n")

# ============================================================================
# CELL 8: Verification
# ============================================================================
print("\n" + "="*70)
print("✅ VERIFICATION")
print("="*70 + "\n")

# Test loading
print("🔍 Testing knowledge load...")
with open(knowledge_path, 'rb') as f:
    loaded_data = pickle.load(f)

print(f"✅ Successfully loaded knowledge")
print(f"   Total patterns: {loaded_data['total_patterns']}")
print(f"   Classes: {', '.join(loaded_data['agent_classes'])}\n")

# Pattern counts
print("📊 Pattern Distribution:")
for cls in AGENT_CLASSES:
    count = len(loaded_data['knowledge_base'].get(cls, []))
    print(f"   {cls}: {count} patterns")

print("\n" + "="*70)
print("🎉 AGENT LEARNING COMPLETE!")
print("="*70)
print("\n📥 DOWNLOAD THESE FILES:")
print(f"   1. {knowledge_path}")
print(f"   2. {stats_path}")
print("\n💡 NEXT STEPS:")
print("   1. Download both files from Kaggle")
print("   2. Copy agent_knowledge.pkl to your project's models/ folder")
print("   3. Your self-learning agent will use this knowledge")
print("   4. Agent will continue learning as it processes new videos")
print("\n🎯 WHAT THE AGENT LEARNED:")
print("   - Visual patterns for each event type")
print("   - Color signatures (explosions, fire, etc.)")
print("   - Edge patterns (fighting movements)")
print("   - Scene characteristics (normal vs anomaly)")
print("\n⚡ PERFORMANCE:")
total_patterns = loaded_data['total_patterns']
print(f"   Total Patterns: {total_patterns}")
print(f"   Memory Size: {MEMORY_SIZE} patterns/class")
print(f"   Classes: {len(AGENT_CLASSES)}")
print(f"   Feature Vector: 82 dimensions")
print("="*70 + "\n")

# ============================================================================
# CELL 9: Create README
# ============================================================================
readme_content = f"""
# Agent Knowledge Base

## Training Summary
- **Date**: {save_data['timestamp']}
- **Total Patterns**: {save_data['total_patterns']}
- **Classes**: {', '.join(AGENT_CLASSES)}
- **Memory Size**: {MEMORY_SIZE} patterns per class

## Pattern Distribution
{chr(10).join([f'- **{cls}**: {len(knowledge_base.get(cls, []))} patterns' for cls in AGENT_CLASSES])}

## Event Mapping (Original → Agent Classes)
{chr(10).join([f'- {orig} → {mapped}' for orig, mapped in EVENT_MAPPING.items()])}

## Usage
1. Copy `agent_knowledge.pkl` to your project's `models/` folder
2. The self-learning agent will automatically load this knowledge
3. Agent will use these patterns to boost detection confidence
4. Agent will continue learning from new videos

## Features Learned
- Color histograms (48 features)
- Edge patterns (16 features)  
- Texture characteristics (16 features)
- Brightness and contrast (2 features)
- **Total**: 82 features per pattern

## Performance
- Fast similarity matching using cosine similarity
- Top-5 pattern matching for confidence boost
- Continuous learning with memory management
"""

readme_path = f"{OUTPUT_PATH}/README.md"
with open(readme_path, 'w') as f:
    f.write(readme_content)

print(f"✅ README created: {readme_path}\n")
print("="*70)
print("🎊 ALL DONE! Download the files and use in your project!")
print("="*70)
