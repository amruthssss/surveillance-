# API KEY SETUP GUIDE
**For downloading YOLO v11 training datasets**

---

## 🔑 OPTION 1: KAGGLE API (Recommended - Largest Datasets)

### Step 1: Get Kaggle API Key
1. Go to: https://www.kaggle.com/account
2. Scroll down to **API** section
3. Click **"Create New API Token"**
4. Downloads `kaggle.json` file

### Step 2: Place API Key
**Windows:**
```
C:\Users\<YourUsername>\.kaggle\kaggle.json
```

**Example:**
```
C:\Users\YourName\.kaggle\kaggle.json
```

### Step 3: Create the folder (PowerShell)
```powershell
# Create .kaggle folder
mkdir $env:USERPROFILE\.kaggle

# Move downloaded kaggle.json there
Move-Item Downloads\kaggle.json $env:USERPROFILE\.kaggle\
```

### Step 4: Install Kaggle CLI
```powershell
pip install kaggle
```

### Step 5: Download Datasets
```powershell
# Fire dataset (~1 GB, 10,000 images)
kaggle datasets download -d phylake1337/fire-dataset
Expand-Archive fire-dataset.zip -DestinationPath datasets\fire\

# Accident dataset (~500 MB, 5,000 images)
kaggle datasets download -d anshtanwar/car-crash-dataset
Expand-Archive car-crash-dataset.zip -DestinationPath datasets\accidents\

# Fighting/Violence dataset (~2 GB)
kaggle datasets download -d mohamedmustafa/real-life-violence-situations-dataset
Expand-Archive real-life-violence-situations-dataset.zip -DestinationPath datasets\fighting\
```

---

## 🔑 OPTION 2: ROBOFLOW API (Easiest - Pre-labeled YOLO Format)

### Step 1: Get Roboflow API Key
1. Sign up FREE: https://app.roboflow.com/
2. Go to: https://app.roboflow.com/settings/api
3. Copy your **API Key** (looks like: `aBcDeFgHiJkLmNoPqRsTuVwXyZ123456`)

### Step 2: Use API Key in Code
**Create file:** `d:\muli_modal\.env`
```
ROBOFLOW_API_KEY=your_api_key_here
```

**Or pass directly to download script:**
```python
# In your Python script
ROBOFLOW_API_KEY = "aBcDeFgHiJkLmNoPqRsTuVwXyZ123456"
```

### Step 3: Download via Roboflow CLI
```powershell
pip install roboflow

# Then in Python:
python
```
```python
from roboflow import Roboflow
rf = Roboflow(api_key="YOUR_API_KEY_HERE")

# Fire & Smoke dataset
project = rf.workspace().project("fire-and-smoke-detection")
dataset = project.version(1).download("yolov8")

# Traffic Accident dataset
project = rf.workspace().project("accident-detection-system")
dataset = project.version(1).download("yolov8")
```

---

## 🔑 OPTION 3: NO API KEY NEEDED (GitHub Datasets)

### Fire-Smoke Dataset
```powershell
cd datasets
git clone https://github.com/DeepQuestAI/Fire-Smoke-Dataset
```

### Accident Dataset
```powershell
cd datasets
git clone https://github.com/ankitdhall/accident-detection
```

---

## 📁 WHERE TO PLACE DOWNLOADED DATASETS

After downloading, organize like this:
```
d:\muli_modal\datasets\
├── fire\
│   ├── images\
│   │   ├── train\
│   │   └── val\
│   └── labels\
│       ├── train\
│       └── val\
├── accidents\
│   └── (same structure)
└── fighting\
    └── (same structure)
```

---

## 🚀 QUICK START (KAGGLE - RECOMMENDED)

### For Your Project, Run These Commands:

```powershell
# 1. Setup Kaggle API
mkdir $env:USERPROFILE\.kaggle
# Move kaggle.json to C:\Users\<YourName>\.kaggle\

# 2. Install Kaggle CLI
pip install kaggle

# 3. Download ONLY what you need (fire + accidents)
kaggle datasets download -d phylake1337/fire-dataset
kaggle datasets download -d anshtanwar/car-crash-dataset

# 4. Extract
Expand-Archive fire-dataset.zip -DestinationPath datasets\fire\
Expand-Archive car-crash-dataset.zip -DestinationPath datasets\accidents\

# 5. Convert to YOLO format
python scripts/convert_to_yolo.py --src datasets\fire --dst datasets\combined_yolo
python scripts/convert_to_yolo.py --src datasets\accidents --dst datasets\combined_yolo

# 6. Train YOLO v11
python scripts/train_yolo_v11.py --data datasets\combined_yolo\data.yaml --epochs 50
```

---

## ⚠️ WHICH OPTION TO CHOOSE?

| Option | Best For | API Setup | Dataset Quality | Size |
|--------|----------|-----------|-----------------|------|
| **Kaggle** | ⭐ Large datasets | Easy (1 file) | ⭐⭐⭐ Excellent | 3.5 GB |
| **Roboflow** | Pre-labeled YOLO | Medium (account) | ⭐⭐ Good | 500 MB |
| **GitHub** | Quick start | None | ⭐ Limited | 100 MB |

**Recommendation for your project:**
👉 **Use Kaggle** - Best quality datasets, largest selection, easy API setup

---

## 🆘 TROUBLESHOOTING

### Kaggle: "kaggle.json not found"
```powershell
# Check if file exists
Test-Path $env:USERPROFILE\.kaggle\kaggle.json

# If False, create folder and move file
mkdir $env:USERPROFILE\.kaggle
Move-Item Downloads\kaggle.json $env:USERPROFILE\.kaggle\
```

### Kaggle: "Permission denied"
```powershell
# Fix permissions (Windows)
icacls "$env:USERPROFILE\.kaggle\kaggle.json" /grant:r "$env:USERNAME:F"
```

### Roboflow: "Invalid API key"
- Check if you copied the full key (no spaces)
- Go to: https://app.roboflow.com/settings/api
- Generate new key if needed

---

## 📞 NEED HELP?

1. Check your API key location:
   ```powershell
   Get-ChildItem $env:USERPROFILE\.kaggle\
   ```

2. Test Kaggle API:
   ```powershell
   kaggle datasets list
   ```

3. If still stuck, download manually:
   - Kaggle: Click "Download" button on dataset page
   - Extract to `d:\muli_modal\datasets\`
