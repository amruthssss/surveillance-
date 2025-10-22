"""
KAGGLE YOLO TRAINING SCRIPT - OPTIMIZED FOR HIGH ACCURACY
==========================================================
Train YOLOv8 on your dataset with focus on:
1. Only relevant events (no normal scenes)
2. High accuracy configuration
3. Kaggle GPU optimization
"""

# ============================================================================
# STEP 1: INSTALL DEPENDENCIES (Run in Kaggle)
# ============================================================================
# !pip install ultralytics -q
# !pip install opencv-python-headless -q

import os
import shutil
from pathlib import Path
import cv2
import yaml
from ultralytics import YOLO

# ============================================================================
# STEP 2: ORGANIZE DATASET - ONLY RELEVANT EVENTS
# ============================================================================

RELEVANT_EVENTS = [
    'explosion',
    'fighting', 
    'roadaccidents',  # Your folder name
    'arson',          # Fire-related
    'shooting',
    'burglary',
    'assault',
    'robbery',
    'vandalism',
    'shoplifting',
    'stealing'
]

# Events to REMOVE (not useful for surveillance)
EXCLUDE_EVENTS = [
    'normal',   # No events
    'arrest',   # After-event, not the event itself
    'abuse'     # Too vague
]

print("="*70)
print("📊 DATASET ORGANIZATION")
print("="*70)
print(f"✅ Including: {len(RELEVANT_EVENTS)} event types")
print(f"❌ Excluding: {len(EXCLUDE_EVENTS)} event types")
print("="*70 + "\n")

# ============================================================================
# STEP 3: KAGGLE DATASET PATHS
# ============================================================================
# Update these paths for your Kaggle notebook:

KAGGLE_DATASET_PATH = "/kaggle/input/your-dataset-name"  # UPDATE THIS!
WORKING_DIR = "/kaggle/working"
OUTPUT_DIR = f"{WORKING_DIR}/yolo_dataset"

# ============================================================================
# STEP 4: CREATE YOLO DATASET STRUCTURE
# ============================================================================

def create_yolo_structure():
    """Create proper YOLO directory structure"""
    
    print("\n📁 Creating YOLO dataset structure...")
    
    # Create directories
    for split in ['train', 'val', 'test']:
        for folder in ['images', 'labels']:
            os.makedirs(f"{OUTPUT_DIR}/{split}/{folder}", exist_ok=True)
    
    print("✅ Directory structure created\n")

def organize_dataset():
    """
    Organize your dataset into YOLO format
    Only include relevant events
    """
    
    print("🔄 Organizing dataset...")
    print("Strategy: Split 70% train, 20% val, 10% test\n")
    
    # Class mapping (0-indexed for YOLO)
    class_mapping = {
        'explosion': 0,
        'arson': 1,  # Fire
        'fighting': 2,
        'assault': 2,  # Also fighting/violence
        'roadaccidents': 3,
        'shooting': 4,
        'burglary': 5,
        'robbery': 6,
        'vandalism': 7,
        'shoplifting': 8,
        'stealing': 8  # Same as shoplifting (theft)
    }
    
    stats = {'train': 0, 'val': 0, 'test': 0}
    
    # Process each event folder
    for event in RELEVANT_EVENTS:
        event_path = Path(KAGGLE_DATASET_PATH) / event
        
        if not event_path.exists():
            print(f"⚠️  Skipping {event} - folder not found")
            continue
        
        # Get all video/image files
        files = list(event_path.glob('*.mp4')) + list(event_path.glob('*.avi')) + \
                list(event_path.glob('*.jpg')) + list(event_path.glob('*.png'))
        
        total = len(files)
        if total == 0:
            continue
        
        print(f"📹 {event}: {total} files")
        
        # Split dataset
        train_split = int(0.7 * total)
        val_split = int(0.9 * total)
        
        for idx, file_path in enumerate(files):
            # Determine split
            if idx < train_split:
                split = 'train'
            elif idx < val_split:
                split = 'val'
            else:
                split = 'test'
            
            # Process video or image
            if file_path.suffix in ['.mp4', '.avi']:
                # Extract frames from video (sample every 30 frames)
                extract_frames_from_video(file_path, split, class_mapping[event])
            else:
                # Copy image
                copy_image_with_label(file_path, split, class_mapping[event])
            
            stats[split] += 1
    
    print(f"\n✅ Dataset organized:")
    print(f"   Train: {stats['train']} files")
    print(f"   Val: {stats['val']} files")
    print(f"   Test: {stats['test']} files")
    
    return class_mapping

def extract_frames_from_video(video_path, split, class_id, sample_rate=30):
    """
    Extract frames from video (only the actual event parts)
    Sample every Nth frame to avoid redundancy
    """
    cap = cv2.VideoCapture(str(video_path))
    frame_count = 0
    saved_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Sample frame
        if frame_count % sample_rate == 0:
            # Save frame
            img_name = f"{video_path.stem}_f{frame_count:04d}.jpg"
            img_path = f"{OUTPUT_DIR}/{split}/images/{img_name}"
            cv2.imwrite(img_path, frame)
            
            # Create label (full frame detection for now)
            h, w = frame.shape[:2]
            label_path = f"{OUTPUT_DIR}/{split}/labels/{video_path.stem}_f{frame_count:04d}.txt"
            
            # YOLO format: class x_center y_center width height (normalized)
            with open(label_path, 'w') as f:
                f.write(f"{class_id} 0.5 0.5 1.0 1.0\n")  # Full frame
            
            saved_count += 1
    
    cap.release()
    return saved_count

def copy_image_with_label(img_path, split, class_id):
    """Copy image and create label"""
    # Copy image
    img_name = img_path.name
    dst_path = f"{OUTPUT_DIR}/{split}/images/{img_name}"
    shutil.copy(str(img_path), dst_path)
    
    # Create label (full image)
    label_path = f"{OUTPUT_DIR}/{split}/labels/{img_path.stem}.txt"
    with open(label_path, 'w') as f:
        f.write(f"{class_id} 0.5 0.5 1.0 1.0\n")

# ============================================================================
# STEP 5: CREATE DATASET YAML
# ============================================================================

def create_dataset_yaml(class_mapping):
    """Create YAML configuration for YOLO training"""
    
    # Reverse mapping for names
    class_names = {v: k for k, v in class_mapping.items()}
    names = [class_names[i] for i in sorted(class_names.keys())]
    
    yaml_content = {
        'path': OUTPUT_DIR,
        'train': 'train/images',
        'val': 'val/images',
        'test': 'test/images',
        'nc': len(names),
        'names': names
    }
    
    yaml_path = f"{OUTPUT_DIR}/dataset.yaml"
    with open(yaml_path, 'w') as f:
        yaml.dump(yaml_content, f)
    
    print(f"\n✅ Dataset YAML created: {yaml_path}")
    print(f"   Classes ({len(names)}): {names}")
    
    return yaml_path

# ============================================================================
# STEP 6: TRAIN YOLO - OPTIMIZED FOR HIGH ACCURACY
# ============================================================================

def train_yolo(yaml_path):
    """
    Train YOLOv8 with optimized settings for high accuracy
    """
    
    print("\n" + "="*70)
    print("🚀 STARTING YOLO TRAINING - HIGH ACCURACY MODE")
    print("="*70 + "\n")
    
    # Load pretrained YOLOv8 model
    model = YOLO('yolov8m.pt')  # Medium model (good balance)
    # For even higher accuracy, use: 'yolov8l.pt' or 'yolov8x.pt'
    
    # Training configuration - OPTIMIZED FOR ACCURACY
    results = model.train(
        data=yaml_path,
        
        # Model size
        imgsz=640,              # Image size (640 is good for surveillance)
        
        # Training duration
        epochs=100,             # More epochs = better learning
        patience=15,            # Early stopping patience
        
        # Batch size (adjust based on Kaggle GPU)
        batch=16,               # Larger batch = more stable
        
        # Optimization
        optimizer='AdamW',      # Better than SGD for most cases
        lr0=0.001,             # Initial learning rate
        lrf=0.01,              # Final learning rate
        momentum=0.937,
        weight_decay=0.0005,
        
        # Data augmentation (helps accuracy!)
        hsv_h=0.015,           # HSV-Hue augmentation
        hsv_s=0.7,             # HSV-Saturation
        hsv_v=0.4,             # HSV-Value
        degrees=10.0,          # Rotation
        translate=0.1,         # Translation
        scale=0.5,             # Scale
        shear=0.0,             # Shear
        perspective=0.0,       # Perspective
        flipud=0.0,            # Flip up-down
        fliplr=0.5,            # Flip left-right
        mosaic=1.0,            # Mosaic augmentation (very effective!)
        mixup=0.1,             # Mixup augmentation
        copy_paste=0.1,        # Copy-paste augmentation
        
        # Loss weights
        box=7.5,               # Box loss weight
        cls=0.5,               # Class loss weight
        dfl=1.5,               # DFL loss weight
        
        # Validation
        val=True,
        save=True,
        save_period=10,        # Save every 10 epochs
        
        # Output
        project=f'{WORKING_DIR}/runs/detect',
        name='surveillance_model',
        exist_ok=True,
        
        # Performance
        workers=8,             # Data loading workers
        device=0,              # GPU 0
        verbose=True,
        
        # Advanced
        amp=True,              # Automatic Mixed Precision (faster)
        fraction=1.0,          # Use all training data
        close_mosaic=10        # Disable mosaic in last N epochs
    )
    
    print("\n" + "="*70)
    print("✅ TRAINING COMPLETE!")
    print("="*70)
    
    # Get best model path
    best_model = f"{WORKING_DIR}/runs/detect/surveillance_model/weights/best.pt"
    
    return best_model, results

# ============================================================================
# STEP 7: EVALUATE MODEL
# ============================================================================

def evaluate_model(model_path, yaml_path):
    """Evaluate trained model on test set"""
    
    print("\n" + "="*70)
    print("📊 EVALUATING MODEL")
    print("="*70 + "\n")
    
    model = YOLO(model_path)
    
    # Validate on test set
    metrics = model.val(
        data=yaml_path,
        split='test',
        imgsz=640,
        batch=16,
        verbose=True
    )
    
    print(f"\n✅ EVALUATION RESULTS:")
    print(f"   mAP50: {metrics.box.map50:.3f}")
    print(f"   mAP50-95: {metrics.box.map:.3f}")
    print(f"   Precision: {metrics.box.mp:.3f}")
    print(f"   Recall: {metrics.box.mr:.3f}")
    
    return metrics

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main training pipeline"""
    
    print("\n" + "="*70)
    print("🎯 KAGGLE YOLO TRAINING - HIGH ACCURACY")
    print("="*70)
    print("Optimized for surveillance event detection")
    print("="*70 + "\n")
    
    # Step 1: Create structure
    create_yolo_structure()
    
    # Step 2: Organize dataset
    class_mapping = organize_dataset()
    
    # Step 3: Create YAML
    yaml_path = create_dataset_yaml(class_mapping)
    
    # Step 4: Train
    best_model, results = train_yolo(yaml_path)
    
    # Step 5: Evaluate
    metrics = evaluate_model(best_model, yaml_path)
    
    print("\n" + "="*70)
    print("🎉 ALL DONE!")
    print("="*70)
    print(f"📦 Best model saved: {best_model}")
    print(f"📊 mAP50: {metrics.box.map50:.3f}")
    print("="*70 + "\n")
    
    print("📥 DOWNLOAD YOUR MODEL:")
    print("   Go to Kaggle Output section and download 'best.pt'")
    print("   Replace D:\\muli_modal\\models\\best.pt with this new model")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
