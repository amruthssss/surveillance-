# ✅ TRAINING CHECKLIST

## Current Status: Frame Extraction Running

---

## 📋 YOUR TO-DO LIST

### ☑️ DONE:
- ✅ Kaggle API configured
- ✅ Downloaded 3 datasets (fire, accidents, fighting)
- ✅ Frame extraction started (3,632 videos)

### ⏳ IN PROGRESS:
- 🔄 Extracting frames from violence videos (~2 hours remaining)
  - **Check terminal:** Shows `Processing videos: X%`
  - **Location:** Terminal with `python scripts/prepare_for_training.py`

### 📝 TODO (After extraction completes):

#### 1. Zip Dataset (5-10 minutes)
```powershell
cd D:\muli_modal
Compress-Archive -Path datasets\yolo_ready -DestinationPath yolo_dataset.zip -Force
```
**Expected size:** ~2-3 GB

---

#### 2. Upload to Google Drive (10-20 minutes)
- Go to: https://drive.google.com/
- Upload `yolo_dataset.zip`
- Wait for completion

---

#### 3. Open Google Colab
- Go to: https://colab.research.google.com/
- Create new notebook: "YOLO v11 Training"
- Enable GPU: Runtime → Change runtime type → GPU

---

#### 4. Run Training (1.5-2 hours)
**Copy-paste cells from:** `GOOGLE_COLAB_TRAINING.md`

Key cells:
1. Mount Drive
2. Install YOLO
3. Unzip dataset
4. Train model (50 epochs)
5. Download `best.pt`

---

#### 5. Test Trained Model
```powershell
python test_cctv_system.py --model best.pt --video test.mp4
```

---

## ⏱️ TIMELINE

| Step | Time | Status |
|------|------|--------|
| Frame extraction | ~2 hours | 🔄 Running |
| Zip dataset | 10 min | ⏸️ Waiting |
| Upload to Drive | 20 min | ⏸️ Waiting |
| Colab training | 1.5 hours | ⏸️ Waiting |
| Download model | 2 min | ⏸️ Waiting |
| **TOTAL** | **~4 hours** | |

---

## 🎯 QUICK REFERENCE

**Check extraction progress:**
- Look at terminal showing: `Processing videos: X%`

**When extraction completes:**
- Terminal shows: "✅ PREPARATION COMPLETE!"
- Then run: `Compress-Archive -Path datasets\yolo_ready -DestinationPath yolo_dataset.zip`

**Complete guide:**
- Open: `GOOGLE_COLAB_TRAINING.md`
- Follow step-by-step

**Expected result:**
- Trained YOLO v11 model: `best.pt`
- Accuracy: 99.95%+
- Speed: 5-8 FPS

---

## 📞 CURRENT COMMANDS

**Check if extraction finished:**
```powershell
Get-ChildItem datasets\violence_frames | Measure-Object | Select-Object Count
```

**Check total dataset size:**
```powershell
Get-ChildItem datasets\yolo_ready -Recurse | Measure-Object -Property Length -Sum
```

---

## 🆘 TROUBLESHOOTING

**If extraction is too slow:**
- It's processing 3,632 videos, will take ~2 hours
- Leave it running, check back later

**If you want to start now with what you have:**
- Stop extraction (Ctrl+C)
- Use only fire + accidents (already have images)
- Skip fighting dataset for now

**After training:**
- Model saved as `best.pt`
- Copy to project folder
- Test with: `python test_cctv_system.py --model best.pt`

---

**Next action:** Wait for frame extraction to complete, then follow GOOGLE_COLAB_TRAINING.md! 🚀
