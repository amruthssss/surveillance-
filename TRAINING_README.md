# YOLO v11 Training Guide (for your project)

Goal: Train YOLO v11 on event datasets to improve detection accuracy for: explosion, fire, smoke, vehicle_accident (and optionally other events).

Prerequisites
- Python 3.8+ (your repo already uses Python)
- GPU + CUDA (recommended). CPU-only will be very slow.
- Install dependencies:

```powershell
pip install -r requirements.txt
# If ultralytics not in requirements:
pip install ultralytics
```

Prepare datasets
1. Collect labeled images for these events (recommended free datasets):
   - UCF Crime (acts like anomalies)
   - VIRAT
   - CAVIAR
   - Custom images from your expanded patterns (convert carefully)

2. Structure datasets as class folders: `dataset/<event_name>/*.jpg`
3. Create `events.txt` with one event label per line (order will determine class ids):
```
explosion
fire
smoke
vehicle_accident
fighting
vandalism
burglary
robbery
shooting
theft
```

4. Convert to YOLO dataset format (images + labels + data.yaml):

```powershell
python scripts/convert_to_yolo.py --src dataset --dst data/yolo_dataset --labels events.txt
```

Train YOLO v11

```powershell
python scripts/train_yolo_v11.py --data data/yolo_dataset/data.yaml --epochs 50 --batch 16 --img 640
```

Tips
- Start with small epochs (10-20) and inspect results.
- Use augmentation (albumentations) for more robustness.
- If you have imbalanced classes, use class weights or oversample minority classes.
- Use `--device 0` for GPU, or `--device cpu` for CPU.

Evaluate
- After training, check `runs/train/<name>/results.csv` and `best.pt`.
- Use `ultralytics` validation: `python -c "from ultralytics import YOLO; YOLO('runs/train/exp/weights/best.pt').val(data='data/yolo_dataset/data.yaml')"`

Deploy
- Replace `models/best.pt` with new `best.pt` or update `process_*` scripts to point to the new weights.

Notes
- If you want, I can: generate a small script to auto-download suggested datasets (where available), or create augmentation config and training hyperparameters tuned for your data.
