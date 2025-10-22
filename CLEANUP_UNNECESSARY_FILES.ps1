# ============================================================================
# CLEANUP UNNECESSARY FILES - Keep Only What's Needed
# ============================================================================

Write-Host "╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║       CLEANING UP UNNECESSARY FILES                          ║" -ForegroundColor Cyan
Write-Host "║       Keeping only essential files for your project          ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Files to DELETE (not needed anymore)
$filesToDelete = @(
    # Old training scripts (not needed - we have final versions)
    "train_model.py",
    "train_cpu_optimized.py",
    "train_on_rtx.py",
    "train_rtx.py",
    
    # Old download scripts (already downloaded)
    "download_datasets.py",
    "download_fire_explosion_videos.py",
    "download_kaggle_accidents.py",
    "download_smoke_datasets.py",
    "kaggle_complete_downloader.py",
    "download_all_events.py",
    
    # Old extraction scripts (already extracted)
    "extract_accident_frames.py",
    "extract_all_events.py",
    "smart_frame_filter.py",
    "smart_event_extractor.py",
    
    # Old cleanup scripts (already cleaned)
    "cleanup_bad_frames.py",
    "cleanup_datasets.py",
    "smart_dataset_cleaner.py",
    "COMPLETE_CLEANUP.py",
    "CLEANUP_GUIDE.py",
    "final_cleanup.ps1",
    
    # Old organization scripts (already organized)
    "organize_accident_dataset.py",
    "organize_for_training.py",
    "prepare_dataset.py",
    "merge_datasets.py",
    
    # Old label creation (already created)
    "create_missing_labels.py",
    "gemini_auto_labeler.py",
    
    # Old detector versions (superseded by new ones)
    "accurate_detector.py",
    "enhanced_detection.py",
    "enhanced_ultimate_detector.py",
    "hybrid_ensemble_detector.py",
    "multi_event_detector.py",
    "pure_intelligent_detector.py",
    "smart_yolo_detector.py",
    "trained_accident_detector.py",
    "yolo_intelligent_detector.py",
    
    # Old learning scripts (not using these)
    "learn_from_accident_videos.py",
    "multi_event_youtube_learner.py",
    "real_internet_learner.py",
    "youtube_video_learner.py",
    "comprehensive_learning_system.py",
    "run_3hour_learning.py",
    
    # Old guides and plans (reference only - not needed for running)
    "10_DAY_MASTERPLAN.md",
    "AFTER_TRAINING_GUIDE.md",
    "CLEAR_ACTION_PLAN.py",
    "FREE_LEARNING_README.md",
    "gpu_laptop_guide.py",
    "KAGGLE_EMERGENCY_FIX.md",
    "KAGGLE_FIX_APPLIED.md",
    "KAGGLE_QUICK_GUIDE.md",
    "KAGGLE_TROUBLESHOOTING.md",
    "MINIMAL_TRANSFER_GUIDE.py",
    "NO_GPU_NO_PROBLEM.py",
    "PROJECT_ANALYSIS_AND_NEXT_STEPS.py",
    "project_roadmap.py",
    "QUICK_START.md",
    "quick_start.py",
    "RTX_NO_TRANSFER.py",
    "RTX_TRAINING_GUIDE.py",
    "START_HERE.md",
    "TODAY_COMPLETE_SUMMARY.py",
    "TONIGHT_TOMORROW_PLAN.md",
    "TRAINING_PROGRESS_TRACKER.md",
    "YOLO_ACCURACY_BOOST_EXPLAINED.py",
    
    # Old Kaggle files (superseded by notebook)
    "KAGGLE_QUICK_FIX.py",
    "KAGGLE_MINIMAL_WORKING.py",
    "KAGGLE_COMPLETE_TRAINING.py",
    "PYTORCH_FIX.py",
    "ADVANCED_SETUP_GUIDE.py",
    "KAGGLE_TRAINING_GUIDE.py",
    "KAGGLE_TRAINING_NOTEBOOK.py",
    
    # Text files (not needed)
    "ADVANCED_TRAINING.txt",
    "KAGGLE_CLEAN_ADVANCED.txt",
    "KAGGLE_COPY_PASTE.txt",
    "KAGGLE_ONE_CELL.txt",
    "KAGGLE_QUICK_STEPS.txt",
    "KAGGLE_READY_CODE.txt",
    
    # Old integration files
    "flask_integration.py",
    "run_pipeline.py",
    "setup_my_api_keys.py",
    
    # Old check scripts
    "check_dataset_quality.py",
    "check_learned_data.py",
    
    # Old output videos (test files - not needed)
    "output_accurate_test.mp4",
    "output_pure_intelligent_test.mp4",
    "output_pure_intelligent_WhatsApp Video 2025-10-14 at 20.50.36_5386c77e.mp4",
    "output_smart_test.mp4",
    "output_trained_test.mp4",
    "output_yolo_test.mp4",
    
    # Old zip (we have kaggle version)
    "surveillance_dataset.zip",
    
    # Downloaded info (not needed)
    "downloaded_datasets_info.json"
)

# Folders to DELETE
$foldersToDelete = @(
    "datasets_cleaned",     # Old cleaned version
    "filtered_dataset",     # Old filtered version
    "kaggle_downloads",     # Already processed
    "labeled_dataset",      # Old version
    "learned_data",         # Old learning data
    "__pycache__"           # Python cache
)

# Count deletions
$deletedFiles = 0
$deletedFolders = 0

Write-Host "🗑️  Deleting unnecessary files..." -ForegroundColor Yellow
Write-Host ""

# Delete files
foreach ($file in $filesToDelete) {
    $fullPath = Join-Path "D:\muli_modal" $file
    if (Test-Path $fullPath) {
        Remove-Item $fullPath -Force
        Write-Host "  ✓ Deleted: $file" -ForegroundColor Gray
        $deletedFiles++
    }
}

Write-Host ""
Write-Host "🗑️  Deleting unnecessary folders..." -ForegroundColor Yellow
Write-Host ""

# Delete folders
foreach ($folder in $foldersToDelete) {
    $fullPath = Join-Path "D:\muli_modal" $folder
    if (Test-Path $fullPath) {
        Remove-Item $fullPath -Recurse -Force
        Write-Host "  ✓ Deleted: $folder\" -ForegroundColor Gray
        $deletedFolders++
    }
}

Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host "✅ CLEANUP COMPLETE!" -ForegroundColor Green
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Summary:" -ForegroundColor Cyan
Write-Host "   • Deleted Files: $deletedFiles" -ForegroundColor White
Write-Host "   • Deleted Folders: $deletedFolders" -ForegroundColor White
Write-Host ""
Write-Host "📁 KEPT ESSENTIAL FILES:" -ForegroundColor Green
Write-Host ""
Write-Host "   🎯 Main Application:" -ForegroundColor Yellow
Write-Host "      • app.py                    (Flask backend)" -ForegroundColor White
Write-Host "      • requirements.txt          (Dependencies)" -ForegroundColor White
Write-Host "      • .env                      (Environment vars)" -ForegroundColor White
Write-Host ""
Write-Host "   🤖 AI Models & Integration:" -ForegroundColor Yellow
Write-Host "      • enhanced_intelligent_agent.py" -ForegroundColor White
Write-Host "      • yolo_agent_integration.py" -ForegroundColor White
Write-Host "      • test_yolo_model.py" -ForegroundColor White
Write-Host ""
Write-Host "   📚 Training Scripts:" -ForegroundColor Yellow
Write-Host "      • KAGGLE_ADVANCED_TRAINING.py   (For editing)" -ForegroundColor White
Write-Host "      • KAGGLE_TRAINING_CELLS.ipynb   (Notebook)" -ForegroundColor White
Write-Host "      • prepare_yolo_dataset.py" -ForegroundColor White
Write-Host "      • train_yolo_gpu.py" -ForegroundColor White
Write-Host "      • create_kaggle_zip.py" -ForegroundColor White
Write-Host "      • create_transfer_package.py" -ForegroundColor White
Write-Host ""
Write-Host "   📦 Dataset & Package:" -ForegroundColor Yellow
Write-Host "      • surveillance_dataset_kaggle.zip   (3.4 GB)" -ForegroundColor White
Write-Host "      • surveillance_package\             (Training package)" -ForegroundColor White
Write-Host "      • datasets\                         (Original 57K images)" -ForegroundColor White
Write-Host ""
Write-Host "   🎨 Frontend & Templates:" -ForegroundColor Yellow
Write-Host "      • frontend\                 (React app)" -ForegroundColor White
Write-Host "      • templates\               (HTML templates)" -ForegroundColor White
Write-Host "      • static\                  (CSS/JS/Assets)" -ForegroundColor White
Write-Host ""
Write-Host "   Configuration and Services:" -ForegroundColor Yellow
Write-Host "      • config\                  (Config files)" -ForegroundColor White
Write-Host "      • services\                (Email/SMS/OTP)" -ForegroundColor White
Write-Host "      • utils\                   (Utility functions)" -ForegroundColor White
Write-Host "      • workers\                 (Background workers)" -ForegroundColor White
Write-Host ""
Write-Host "   Testing and Deployment:" -ForegroundColor Yellow
Write-Host "      • tests\                   (Test files)" -ForegroundColor White
Write-Host "      • deployment\              (Docker files)" -ForegroundColor White
Write-Host "      • scripts\                 (Helper scripts)" -ForegroundColor White
Write-Host ""
Write-Host "   📖 Documentation:" -ForegroundColor Yellow
Write-Host "      • README.md" -ForegroundColor White
Write-Host "      • PROJECT_STRUCTURE.md" -ForegroundColor White
Write-Host ""
Write-Host "   🎯 Models:" -ForegroundColor Yellow
Write-Host "      • models\yolov8n.pt        (YOLOv8 pretrained)" -ForegroundColor White
Write-Host "      • models\emotion_model.h5  (Emotion detection)" -ForegroundColor White
Write-Host "      • models\*.pth             (Other models)" -ForegroundColor White
Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host ""
Write-Host "🚀 Your folder is now clean and organized!" -ForegroundColor Green
Write-Host "   Only essential files remain for:" -ForegroundColor White
Write-Host "   • Training YOLO on Kaggle" -ForegroundColor Cyan
Write-Host "   • Running your surveillance app" -ForegroundColor Cyan
Write-Host "   • Testing and deployment" -ForegroundColor Cyan
Write-Host ""
Write-Host "💡 Next Steps:" -ForegroundColor Yellow
Write-Host "   1. Train YOLO on Kaggle using KAGGLE_TRAINING_CELLS.ipynb" -ForegroundColor White
Write-Host "   2. Download best.pt model" -ForegroundColor White
Write-Host "   3. Test with: python test_yolo_model.py" -ForegroundColor White
Write-Host "   4. Run app: python app.py" -ForegroundColor White
Write-Host ""
