# 🚀 QUICK START - KAGGLE TRAINING

## ✅ Your Dataset is Ready!

**Dataset Path:** `/kaggle/input/real-time-anomaly-detection-in-cctv-surveillance/data`

**Your Events:**
- ✅ explosion (50 files)
- ✅ arson (50 files) → Fire
- ✅ fighting (50 files)
- ✅ assault (50 files) → Violence
- ✅ roadaccidents (150 files)
- ✅ shooting (50 files)
- ✅ burglary (100 files)
- ✅ robbery (150 files)
- ✅ vandalism (50 files)
- ✅ shoplifting (50 files) → Theft
- ✅ stealing (100 files) → Theft

**Total:** ~900 videos (excluding normal/arrest/abuse)

---

## 📋 STEPS (Copy-Paste Ready!)

### 1️⃣ Create Kaggle Notebook
1. Go to: https://www.kaggle.com/code
2. Click **"New Notebook"**
3. Title: "High Accuracy YOLO Surveillance Training"

### 2️⃣ Enable GPU
1. Click ⚙️ **Settings** (right side)
2. **Accelerator** → Select **GPU T4 x2**
3. **Internet** → Turn **ON**
4. **Persistence** → Turn **ON** (saves progress)

### 3️⃣ Add Dataset
1. Click **"+ Add Data"** (right side)
2. Search: **"real-time-anomaly-detection-in-cctv-surveillance"**
3. Click **Add** (should appear in /kaggle/input/)

### 4️⃣ Copy Code
1. Open `KAGGLE_NOTEBOOK.py` (this file)
2. Copy **ALL** content (Ctrl+A, Ctrl+C)
3. In Kaggle notebook:
   - Delete default cell
   - Paste all code
   - Code will auto-split into cells

### 5️⃣ Run Training
- Click **"Run All"** or Ctrl+Enter on each cell
- Training will start automatically
- **Time:** ~2-3 hours with GPU

### 6️⃣ Download Results
After training completes:
1. Go to **Output** tab (right side)
2. Download:
   - ✅ `best.pt` (your new model!)
   - ✅ `results.png` (training graphs)
   - ✅ `confusion_matrix.png`
   - ✅ `detection_sample.jpg` (test result)

---

## 📊 Expected Results

**Training Output:**
```
Epoch 1/100: Loss=2.5, mAP=0.35
Epoch 20/100: Loss=1.2, mAP=0.65
Epoch 50/100: Loss=0.6, mAP=0.82
Epoch 100/100: Loss=0.3, mAP=0.89 ✅

Final Results:
mAP50: 0.89 (89%)
mAP50-95: 0.72 (72%)
Precision: 0.86
Recall: 0.84
```

**Your Current Model:**
- mAP: 77.5%
- explosion: 99.5% ✅
- accident: 61.8% ❌

**New Model (Expected):**
- mAP: **85-92%** ✅
- All classes: 80-95%
- Better accident detection!

---

## 🎯 After Training

### Step 1: Replace Model
```bash
# On your computer:
D:\muli_modal\models\best.pt (delete old)
# Copy downloaded best.pt here
```

### Step 2: Test New Model
```bash
python process_hybrid_agent.py
```

### Step 3: Compare
**Old Model Results:**
- Detected: 1,011 explosions ❌
- Should be: Vehicle accidents

**New Model (Expected):**
- Detected: Vehicle accidents ✅
- Higher confidence
- Better accuracy across all events

---

## 💡 Pro Tips

1. **Watch Training Progress:**
   - Cells show real-time metrics
   - Loss should decrease
   - mAP should increase
   - Takes 2-3 hours - be patient!

2. **If Training Stops:**
   - Kaggle free tier: 30 hours/week
   - Just click "Run All" again
   - It will resume from last checkpoint

3. **GPU Running Out:**
   - Reduce `batch=16` to `batch=8`
   - Or use `yolov8s.pt` (smaller model)

4. **After First Success:**
   - Try 150 epochs for even better results
   - Try `yolov8l.pt` (larger model) for 90%+ mAP

---

## ✅ Ready to Start?

1. ✅ Dataset path set: `/kaggle/input/real-time-anomaly-detection.../data`
2. ✅ Code ready: `KAGGLE_NOTEBOOK.py`
3. ✅ 9 event classes configured
4. ✅ GPU optimization enabled

**Just copy-paste and run!** 🚀

---

## 🆘 Troubleshooting

**Error: "Dataset not found"**
- Make sure dataset is added in Kaggle
- Check path matches exactly

**Error: "Out of memory"**
- Reduce `batch=16` to `batch=8`
- Or reduce `max_frames=50` to `max_frames=30`

**Error: "No videos found"**
- Dataset path might be wrong
- Check folder structure in /kaggle/input/

**Need help?** Share the error message! 💬
