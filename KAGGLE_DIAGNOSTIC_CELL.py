"""
Kaggle Dataset Structure Diagnostic
====================================
Add this cell to your Kaggle notebook FIRST to see the actual folder structure
"""

# Run this FIRST in Kaggle to see your dataset structure
import os
from pathlib import Path

print("="*70)
print("🔍 DATASET STRUCTURE DIAGNOSTIC")
print("="*70 + "\n")

# Check /kaggle/input
kaggle_input = Path("/kaggle/input")

print("📁 Available datasets in /kaggle/input:\n")
for item in sorted(kaggle_input.iterdir()):
    if item.is_dir():
        print(f"   📦 {item.name}")
        
        # Show first level subfolders
        try:
            subfolders = sorted([d for d in item.iterdir() if d.is_dir()])
            if subfolders:
                print(f"      Contains: {len(subfolders)} folders")
                for subfolder in subfolders[:10]:  # Show first 10
                    # Count files in each subfolder
                    files = list(subfolder.glob("*"))
                    print(f"         📂 {subfolder.name} ({len(files)} files)")
                if len(subfolders) > 10:
                    print(f"         ... and {len(subfolders)-10} more folders")
        except Exception as e:
            print(f"      (Could not read contents)")
        print()

print("="*70)
print("💡 INSTRUCTIONS:")
print("="*70)
print("\n1. Look at the output above")
print("2. Find your dataset name (e.g., 'real-time-anomaly-detection-in-cctv-surveillance')")
print("3. Note the folder structure")
print("4. Update DATASET_PATH in the learning script\n")
print("Example paths:")
print("   /kaggle/input/your-dataset-name")
print("   /kaggle/input/your-dataset-name/data")
print("   /kaggle/input/your-dataset-name/videos")
print("\n" + "="*70 + "\n")
