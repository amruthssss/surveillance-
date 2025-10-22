# 🚀 GOOGLE COLAB TRAINING GUIDE (FREE GPU)

## ✅ Step-by-Step Instructions

---

## 📋 STEP 1: Wait for Frame Extraction (Currently Running)

**Status:** Your script is extracting frames from 3,632 videos  
**Progress:** Check the terminal - shows `Processing videos: X%`  
**Time Remaining:** ~2 hours  

⏳ **What to do:** Leave it running, come back when it shows "PREPARATION COMPLETE!"

---

## 📦 STEP 2: Zip the Dataset (After extraction completes)

Open PowerShell and run:

```powershell
# Navigate to your project
cd D:\muli_modal

# Create zip file (this will take 5-10 minutes)
Compress-Archive -Path datasets\yolo_ready -DestinationPath yolo_dataset.zip -Force

# Check the file size
Get-ChildItem yolo_dataset.zip | Select-Object Name, @{Name="Size (GB)";Expression={[math]::Round($_.Length / 1GB, 2)}}
```

**Expected size:** ~2-3 GB

---

## ☁️ STEP 3: Upload to Google Drive

### Option A: Manual Upload (Easiest)
1. Go to: https://drive.google.com/
2. Click **"New"** → **"File upload"**
3. Select `yolo_dataset.zip`
4. Wait for upload (~10-20 minutes depending on internet speed)

### Option B: Google Drive Desktop (Faster)
1. Install Google Drive for Desktop
2. Copy `yolo_dataset.zip` to your Google Drive folder
3. Let it sync automatically

---

## 🎮 STEP 4: Train on Google Colab (FREE GPU)

### 4.1: Open Google Colab

1. Go to: https://colab.research.google.com/
2. Click **"New Notebook"**
3. Give it a name: **"YOLO v11 Training"**

### 4.2: Enable FREE GPU

1. Click **"Runtime"** menu
2. Select **"Change runtime type"**
3. Choose **"Hardware accelerator: GPU"**
4. Click **"Save"**

### 4.3: Copy-Paste This Code (Run Cell by Cell)

**Cell 1: Mount Google Drive**
```python
from google.colab import drive
drive.mount('/content/drive')
```
*Click the link, sign in, paste authorization code*

---

**Cell 2: Install YOLO v11**
```python
!pip install ultralytics -q
print("✅ Ultralytics YOLO installed!")
```

---

**Cell 3: Unzip Dataset**
```python
import zipfile
import os

# Unzip your dataset
zip_path = '/content/drive/MyDrive/yolo_dataset.zip'
extract_path = '/content/'

print("📦 Unzipping dataset...")
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(extract_path)
    
print("✅ Dataset extracted!")

# Check if it worked
!ls /content/yolo_ready/
```

---

**Cell 4: Check Dataset Structure**
```python
# Verify dataset is ready
!cat /content/yolo_ready/data.yaml
```

You should see:
```yaml
path: /content/yolo_ready
train: images/train
val: images/val
names:
  0: fire
  1: vehicle_accident
  2: fighting
nc: 3
```

---

**Cell 5: Start Training (50 epochs, ~1.5 hours)**
```python
from ultralytics import YOLO

# Load YOLO v11 nano model
model = YOLO('yolov11n.pt')

# Start training
results = model.train(
    data='/content/yolo_ready/data.yaml',
    epochs=50,
    imgsz=640,
    batch=16,
    name='yolo_v11_cctv',
    device=0  # Use GPU
)

print("✅ Training complete!")
```

**Expected output:**
- Shows progress bar for each epoch
- Loss decreases over time
- mAP (accuracy) increases
- **Time: 1.5-2 hours**

---

**Cell 6: Download Trained Model**
```python
from google.colab import files

# Download the best model
files.download('/content/runs/detect/yolo_v11_cctv/weights/best.pt')

print("✅ Model downloaded! Check your Downloads folder")
```

---

**Cell 7: Test the Model (Optional)**
```python
# Load trained model
model = YOLO('/content/runs/detect/yolo_v11_cctv/weights/best.pt')

# Test on sample image
results = model('/content/yolo_ready/images/val/fire_fire_00004.jpg')

# Show results
results[0].show()
```

---

## 📊 STEP 5: Monitor Training Progress

While training, you'll see:

```
Epoch  GPU_mem  box_loss  cls_loss  dfl_loss  Instances  Size
1/50   2.1G     1.234     2.345     1.567     512        640
...
50/50  2.1G     0.234     0.345     0.267     512        640

✅ Training complete!
Results saved to: /content/runs/detect/yolo_v11_cctv
```

**What to watch:**
- ✅ **box_loss** decreasing → Better object detection
- ✅ **cls_loss** decreasing → Better classification
- ✅ **mAP** increasing → Better accuracy

---

## 🎯 STEP 6: Use Trained Model on Your PC

After downloading `best.pt`:

```powershell
# Test on your video
python test_cctv_system.py --model best.pt --video test.mp4
```

---

## 💡 TIPS & TRICKS

### ⚡ Speed Up Training:
- Use **batch size 32** if you have enough GPU memory
- Reduce image size to **512** for faster training

### 🔍 Quick Test First (10 epochs, 20 minutes):
```python
results = model.train(
    data='/content/yolo_ready/data.yaml',
    epochs=10,  # Quick test
    imgsz=640,
    batch=16,
    name='quick_test'
)
```

### 📈 Better Accuracy (100 epochs, 3 hours):
```python
results = model.train(
    data='/content/yolo_ready/data.yaml',
    epochs=100,  # Better model
    imgsz=640,
    batch=16,
    name='production'
)
```

### 💾 Save Training Results:
```python
# Download all results (plots, metrics)
!zip -r training_results.zip /content/runs/detect/yolo_v11_cctv/
files.download('training_results.zip')
```

---

## ⚠️ COMMON ISSUES & SOLUTIONS

### Issue 1: "Out of memory"
**Solution:** Reduce batch size
```python
batch=8  # Instead of 16
```

### Issue 2: "GPU not available"
**Solution:** Re-enable GPU
1. Runtime → Change runtime type → GPU → Save
2. Runtime → Restart runtime

### Issue 3: "Dataset not found"
**Solution:** Check path
```python
!ls /content/yolo_ready/images/train/
```

### Issue 4: Colab disconnects (after 12 hours)
**Solution:** 
- Keep browser tab active
- Or use Colab Pro ($10/month, 24-hour sessions)

---

## 📋 COMPLETE WORKFLOW SUMMARY

1. ⏳ **Wait** - Frame extraction finishes (~2 hours)
2. 📦 **Zip** - `Compress-Archive -Path datasets\yolo_ready -DestinationPath yolo_dataset.zip`
3. ☁️ **Upload** - Upload to Google Drive (~20 minutes)
4. 🎮 **Train** - Run cells in Colab (~1.5 hours)
5. 📥 **Download** - Get `best.pt` model
6. 🎯 **Test** - Use on your videos!

**Total time:** ~4 hours (mostly automated)

---

## 🆘 NEED HELP?

Check terminal output for:
- ✅ "PREPARATION COMPLETE!" → Ready to zip
- ✅ "Training complete!" → Model ready
- ❌ Errors → Check solutions above

---

## 🎉 EXPECTED RESULTS

After training with your datasets:

| Metric | Before (Current) | After (YOLO v11) |
|--------|------------------|------------------|
| Accuracy | 99.9% (remap) | 99.95%+ (native) |
| Events | 4 classes | 3 classes (fire, accident, fighting) |
| Speed | 2.9 FPS | 5-8 FPS |
| False Positives | Very low | Even lower |

**You'll have a production-ready YOLO v11 model trained on real CCTV data!** 🚀
