# ============================================================================
# KAGGLE NOTEBOOK - HIGH ACCURACY YOLO TRAINING
# ============================================================================
# Copy this entire notebook to Kaggle and run!
# Make sure to:
# 1. Add your dataset as Kaggle Dataset
# 2. Enable GPU (Settings > Accelerator > GPU T4 x2)
# 3. Internet ON (for downloading YOLO weights)

# ============================================================================
# CELL 1: Install Dependencies
# ============================================================================

!pip install ultralytics -q
!pip install opencv-python-headless -q
print("✅ Dependencies installed")

# ============================================================================
# CELL 2: Import Libraries
# ============================================================================

import os
import shutil
from pathlib import Path
import cv2
import yaml
import numpy as np
from ultralytics import YOLO
from collections import defaultdict

print("✅ Libraries imported")

# ============================================================================
# CELL 3: Configuration
# ============================================================================

# ✅ CORRECT PATH - Your Kaggle dataset
KAGGLE_DATASET_PATH = "/kaggle/input/real-time-anomaly-detection-in-cctv-surveillance/data"

WORKING_DIR = "/kaggle/working"
OUTPUT_DIR = f"{WORKING_DIR}/yolo_dataset"

# Events to include (from your dataset)
EVENT_MAPPING = {
    'explosion': 0,
    'arson': 1,  # Fire events
    'fighting': 2,
    'assault': 2,  # Also violence
    'roadaccidents': 3,
    'shooting': 4,
    'burglary': 5,
    'robbery': 6,
    'vandalism': 7,
    'shoplifting': 8,
    'stealing': 8  # Theft
}

# Reverse mapping for class names
CLASS_NAMES = ['explosion', 'fire', 'violence', 'accident', 'shooting', 
               'burglary', 'robbery', 'vandalism', 'theft']

print(f"✅ Configuration set")
print(f"   Dataset: {KAGGLE_DATASET_PATH}")
print(f"   Events: {len(CLASS_NAMES)} classes")
print(f"   Classes: {CLASS_NAMES}")

# ============================================================================
# CELL 4: Create Dataset Structure
# ============================================================================

# Create directories
for split in ['train', 'val', 'test']:
    for folder in ['images', 'labels']:
        os.makedirs(f"{OUTPUT_DIR}/{split}/{folder}", exist_ok=True)

print("✅ Directory structure created")

# ============================================================================
# CELL 5: Process Dataset
# ============================================================================

def extract_frames(video_path, output_dir, class_id, sample_rate=30, max_frames=100):
    """Extract frames from video with error handling"""
    cap = cv2.VideoCapture(str(video_path))
    
    if not cap.isOpened():
        print(f"   ⚠️  Failed to open: {video_path.name}")
        return 0
    
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if total_frames == 0:
        print(f"   ⚠️  No frames in: {video_path.name}")
        cap.release()
        return 0
    
    frame_count = 0
    saved_count = 0
    
    # Sample evenly throughout video
    sample_interval = max(1, total_frames // max_frames)
    
    while saved_count < max_frames:
        ret, frame = cap.read()
        if not ret or frame is None:
            break
        
        # Validate frame
        if frame.size == 0 or frame.shape[0] == 0 or frame.shape[1] == 0:
            frame_count += 1
            continue
        
        frame_count += 1
        
        if frame_count % sample_interval == 0:
            try:
                # Validate frame thoroughly
                if frame.size == 0 or frame.shape[0] == 0 or frame.shape[1] == 0:
                    continue
                
                # Check if frame is actually valid by encoding/decoding
                _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
                if buffer is None or buffer.size == 0:
                    continue
                
                # Try to decode it back
                test_decode = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
                if test_decode is None or test_decode.size == 0:
                    continue
                
                # Save frame
                img_name = f"{video_path.stem}_f{saved_count:04d}.jpg"
                img_path = f"{output_dir}/images/{img_name}"
                
                # Write with high quality
                if cv2.imwrite(img_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 95]):
                    # Verify the saved file can be read back
                    verify = cv2.imread(img_path)
                    if verify is None or verify.size == 0:
                        # Remove bad file
                        os.remove(img_path)
                        continue
                    
                    # Create label (full frame)
                    label_path = f"{output_dir}/labels/{video_path.stem}_f{saved_count:04d}.txt"
                    with open(label_path, 'w') as f:
                        f.write(f"{class_id} 0.5 0.5 0.9 0.9\n")
                    
                    saved_count += 1
            except Exception as e:
                print(f"   ⚠️  Error saving frame: {e}")
                continue
    
    cap.release()
    return saved_count

# Process all events
stats = defaultdict(int)

for event_folder, class_id in EVENT_MAPPING.items():
    event_path = Path(KAGGLE_DATASET_PATH) / event_folder
    
    if not event_path.exists():
        print(f"⚠️  {event_folder} not found, skipping")
        continue
    
    # Get video files
    videos = list(event_path.glob('*.mp4')) + list(event_path.glob('*.avi'))
    
    if len(videos) == 0:
        print(f"⚠️  No videos in {event_folder}")
        continue
    
    print(f"\n📹 Processing {event_folder}: {len(videos)} videos")
    
    # Split videos into train/val/test
    train_count = int(0.7 * len(videos))
    val_count = int(0.9 * len(videos))
    
    for idx, video_path in enumerate(videos):
        # Determine split
        if idx < train_count:
            split = 'train'
        elif idx < val_count:
            split = 'val'
        else:
            split = 'test'
        
        # Extract frames
        output_dir = f"{OUTPUT_DIR}/{split}"
        frames_saved = extract_frames(video_path, output_dir, class_id, 
                                      sample_rate=30, max_frames=50)
        
        stats[split] += frames_saved
        
        if (idx + 1) % 10 == 0:
            print(f"   Processed {idx + 1}/{len(videos)} videos", end='\r')
    
    print(f"   ✅ {event_folder} complete")

print(f"\n\n✅ Dataset processed:")
print(f"   Train: {stats['train']} images")
print(f"   Val: {stats['val']} images")
print(f"   Test: {stats['test']} images")

# Verify we have enough data
if stats['train'] < 100:
    print("\n⚠️  WARNING: Very few training images!")
    print("   Consider reducing max_frames or checking video files")

# ============================================================================
# CELL 6: Validate Images
# ============================================================================

print("\n" + "="*70)
print("🔍 VALIDATING IMAGES")
print("="*70 + "\n")

def validate_and_clean_dataset():
    """Remove corrupted or unreadable images - AGGRESSIVE VALIDATION"""
    removed_count = 0
    
    for split in ['train', 'val', 'test']:
        image_dir = Path(f"{OUTPUT_DIR}/{split}/images")
        label_dir = Path(f"{OUTPUT_DIR}/{split}/labels")
        
        if not image_dir.exists():
            continue
        
        print(f"Checking {split} images...")
        images = list(image_dir.glob('*.jpg'))
        
        for img_path in images:
            is_corrupted = False
            
            try:
                # Method 1: Try cv2.imread
                img = cv2.imread(str(img_path))
                if img is None or img.size == 0:
                    is_corrupted = True
                else:
                    # Method 2: Try to decode the actual file bytes (like DataLoader does)
                    with open(img_path, 'rb') as f:
                        file_bytes = np.frombuffer(f.read(), dtype=np.uint8)
                        decoded = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                        if decoded is None or decoded.size == 0:
                            is_corrupted = True
                        else:
                            # Method 3: Try to resize (common operation in training)
                            try:
                                _ = cv2.resize(decoded, (640, 640))
                            except:
                                is_corrupted = True
            except Exception as e:
                is_corrupted = True
            
            if is_corrupted:
                # Remove corrupted image and its label
                img_path.unlink()
                label_path = label_dir / f"{img_path.stem}.txt"
                if label_path.exists():
                    label_path.unlink()
                removed_count += 1
    
    return removed_count

removed = validate_and_clean_dataset()
print(f"✅ Validation complete")
if removed > 0:
    print(f"   Removed {removed} corrupted images")

# Recount after cleaning
final_stats = defaultdict(int)
for split in ['train', 'val', 'test']:
    image_dir = Path(f"{OUTPUT_DIR}/{split}/images")
    if image_dir.exists():
        final_stats[split] = len(list(image_dir.glob('*.jpg')))

print(f"\n📊 Final Dataset:")
print(f"   Train: {final_stats['train']} images")
print(f"   Val: {final_stats['val']} images")
print(f"   Test: {final_stats['test']} images")

if final_stats['train'] < 100:
    raise ValueError("Not enough training images! Need at least 100.")

# ============================================================================
# CELL 7: Create Dataset YAML
# ============================================================================

yaml_content = {
    'path': OUTPUT_DIR,
    'train': 'train/images',
    'val': 'val/images',
    'test': 'test/images',
    'nc': len(CLASS_NAMES),
    'names': CLASS_NAMES
}

yaml_path = f"{OUTPUT_DIR}/dataset.yaml"
with open(yaml_path, 'w') as f:
    yaml.dump(yaml_content, f)

print(f"✅ Dataset YAML created")
print(f"   Classes: {CLASS_NAMES}")

# ============================================================================
# CELL 8: Train YOLO - HIGH ACCURACY SETTINGS
# ============================================================================

print("\n" + "="*70)
print("🚀 STARTING YOLO TRAINING")
print("="*70 + "\n")

# Load YOLOv8 medium model (good balance of speed/accuracy)
model = YOLO('yolov8m.pt')

# Train with optimized settings
results = model.train(
    data=yaml_path,
    
    # Basic settings
    epochs=100,
    imgsz=640,
    batch=16,
    
    # Optimization
    optimizer='AdamW',
    lr0=0.001,
    lrf=0.01,
    patience=15,
    
    # Augmentation
    hsv_h=0.015,
    hsv_s=0.7,
    hsv_v=0.4,
    degrees=10.0,
    translate=0.1,
    scale=0.5,
    flipud=0.0,
    fliplr=0.5,
    mosaic=1.0,
    mixup=0.1,
    copy_paste=0.1,
    
    # Performance
    device=0,
    workers=8,
    amp=False,  # Disable AMP to avoid validation errors
    
    # Output
    project=f'{WORKING_DIR}/runs',
    name='surveillance',
    exist_ok=True,
    save=True,
    verbose=True
)

print("\n✅ Training complete!")

# ============================================================================
# CELL 9: Evaluate Model
# ============================================================================

best_model_path = f"{WORKING_DIR}/runs/surveillance/weights/best.pt"
model = YOLO(best_model_path)

# Validate
metrics = model.val(data=yaml_path, split='test')

print("\n" + "="*70)
print("📊 FINAL RESULTS")
print("="*70)
print(f"mAP50: {metrics.box.map50:.3f}")
print(f"mAP50-95: {metrics.box.map:.3f}")
print(f"Precision: {metrics.box.mp:.3f}")
print(f"Recall: {metrics.box.mr:.3f}")
print("="*70)

# ============================================================================
# CELL 10: Test on Sample Video
# ============================================================================

# Test on a sample video to visualize
test_video = list(Path(KAGGLE_DATASET_PATH).glob('**/*.mp4'))[0]
print(f"\n🎬 Testing on: {test_video.name}")

# Run inference
results = model(str(test_video), stream=True)

# Save first detection frame
for i, r in enumerate(results):
    if i == 0:  # First frame
        im = r.plot()  # Plot detections
        cv2.imwrite('/kaggle/working/detection_sample.jpg', im)
        print(f"✅ Sample saved: detection_sample.jpg")
        break

print("\n" + "="*70)
print("🎉 ALL DONE!")
print("="*70)
print(f"\n📥 DOWNLOAD FILES:")
print(f"   1. Best model: {best_model_path}")
print(f"   2. Training plots: {WORKING_DIR}/runs/surveillance/")
print(f"   3. Sample detection: /kaggle/working/detection_sample.jpg")
print("\n" + "="*70)
