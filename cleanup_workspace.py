"""
CLEANUP SCRIPT - Remove Unnecessary Files
==========================================
Keeps only essential files for the powerful agent
"""

import os
import shutil
from pathlib import Path

print("\n" + "="*70)
print("🧹 CLEANING WORKSPACE")
print("="*70 + "\n")

# Files to DELETE (not needed)
files_to_delete = [
    # Old test scripts
    "test_yolo_model.py",
    "test_video_fusion.py",
    "test_ultra_fusion.py",
    "test_two_stage_detection.py",
    "test_event_detection.py",
    "test_enhanced_agent.py",
    "test_self_learning_agent.py",
    "deep_yolo_diagnostic.py",
    "check_agent_knowledge.py",
    "test_agent_accuracy.py",
    "verify_kaggle_structure.py",
    
    # Old training scripts
    "KAGGLE_TRAIN_AGENT.py",
    "train_agent_from_kaggle.py",
    "KAGGLE_SIMPLE_YOLO.py",
    "KAGGLE_ADVANCED_TRAINING.py",
    "KAGGLE_ULTRA_SIMPLE.py",
    
    # Old documentation
    "QUICK_START.md",
    "SVM_INTEGRATION.md",
    "CLEANUP_PLAN.md",
    "SMART_FUSION_FINAL.md",
    "TRANSFORMATION_COMPLETE.md",
    "AGENT_LEARNING_GUIDE.md",
    "KAGGLE_DATASET_STRUCTURE.md",
    
    # Old agents
    "enhanced_intelligent_agent.py",
    "hybrid_ai_agent.py",
    "ultra_hybrid_ai_system.py",
    "ultra_advanced_agent.py",
    "final_ultra_system.py",
    
    # Redundant wrappers
    "utils/ultra_fusion_engine.py",
    "utils/two_stage_detector.py",
    "utils/enhanced_agent.py",
    "utils/svm_wrapper.py",  # Remove SVM
    
    # Old config
    "cleanup.ps1",
    
    # Large datasets (keep models only)
    "surveillance_dataset_kaggle.zip",
]

# Folders to DELETE
folders_to_delete = [
    "archive",
    "runs",
    "surveillance_package",
    "__pycache__",
    "utils/__pycache__",
    "config/__pycache__",
]

deleted_count = 0

print("🗑️  Deleting unnecessary files...\n")

for file in files_to_delete:
    file_path = Path(file)
    if file_path.exists():
        try:
            os.remove(file_path)
            print(f"   ✅ Deleted: {file}")
            deleted_count += 1
        except Exception as e:
            print(f"   ⚠️  Could not delete {file}: {e}")

print("\n🗑️  Deleting unnecessary folders...\n")

for folder in folders_to_delete:
    folder_path = Path(folder)
    if folder_path.exists():
        try:
            shutil.rmtree(folder_path)
            print(f"   ✅ Deleted folder: {folder}")
            deleted_count += 1
        except Exception as e:
            print(f"   ⚠️  Could not delete {folder}: {e}")

print("\n" + "="*70)
print(f"✅ CLEANUP COMPLETE - Deleted {deleted_count} items")
print("="*70)

print("\n📁 ESSENTIAL FILES REMAINING:")
print("   ✅ app.py - Main Flask application")
print("   ✅ models/best.pt - Trained YOLO model")
print("   ✅ models/agent_knowledge.pkl - Learned patterns")
print("   ✅ utils/yolo_wrapper.py - YOLO detector")
print("   ✅ utils/web_learning_agent.py - NEW POWERFUL AGENT")
print("   ✅ frontend/ - React dashboard")
print("="*70 + "\n")
