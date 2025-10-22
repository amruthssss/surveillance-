"""
Quick System Check - Verify Everything is Ready
Run this FIRST to see what you have and what you need
"""

from pathlib import Path
import os
import sys

print("="*70)
print("⚡ QUICK SYSTEM CHECK")
print("="*70 + "\n")

# Check Python version
print("1️⃣ Python Version:")
print(f"   ✅ {sys.version.split()[0]}\n")

# Check files
print("2️⃣ Required Files:")

files_to_check = {
    'YOLO Model': 'models/best.pt',
    'Web Patterns': 'models/pure_agent_knowledge.pkl',
    'Hybrid Agent': 'process_hybrid_agent.py',
    'Weight Optimizer': 'optimize_hybrid_weights.py',
}

all_good = True
for name, path in files_to_check.items():
    if Path(path).exists():
        if 'pkl' in path or 'pt' in path:
            size_mb = Path(path).stat().st_size / (1024*1024)
            print(f"   ✅ {name}: {path} ({size_mb:.1f} MB)")
        else:
            print(f"   ✅ {name}: {path}")
    else:
        print(f"   ❌ {name}: {path} NOT FOUND")
        all_good = False

print()

# Check for test videos
print("3️⃣ Test Videos:")

video_locations = [
    '.',
    'data',
    'datasets',
    'tests',
]

found_videos = []
for location in video_locations:
    if Path(location).exists():
        videos = list(Path(location).glob('*.mp4'))
        if videos:
            found_videos.extend([(v, location) for v in videos])

if found_videos:
    print(f"   ✅ Found {len(found_videos)} video(s):")
    for video, location in found_videos[:5]:  # Show first 5
        size_mb = video.stat().st_size / (1024*1024)
        print(f"      - {video.name} ({size_mb:.1f} MB) in {location}/")
    if len(found_videos) > 5:
        print(f"      ... and {len(found_videos) - 5} more")
else:
    print("   ⚠️  No test videos found")
    all_good = False

print()

# Check dependencies
print("4️⃣ Python Packages:")

packages = {
    'opencv-python': 'cv2',
    'ultralytics': 'ultralytics',
    'numpy': 'numpy',
    'torch': 'torch',
}

for package, import_name in packages.items():
    try:
        exec(f"import {import_name}")
        print(f"   ✅ {package}")
    except ImportError:
        print(f"   ❌ {package} NOT INSTALLED")
        all_good = False

print()

# Summary
print("="*70)
print("📊 SUMMARY")
print("="*70 + "\n")

if all_good:
    print("✅ Everything looks good! You're ready to go!\n")
    
    print("🚀 NEXT STEPS (Choose One):\n")
    
    print("OPTION 1: Quick Test (5 minutes)")
    print("─────────────────────────────────")
    if found_videos:
        test_video = found_videos[0][0]
        print(f"1. Copy test video:")
        print(f'   Copy-Item "{test_video}" -Destination "test.mp4"')
        print()
    print("2. Run hybrid agent:")
    print("   python process_hybrid_agent.py")
    print()
    print("3. Check output: test_HYBRID_INTELLIGENT.mp4\n")
    
    print("OPTION 2: Optimize Weights (15 minutes)")
    print("─────────────────────────────────────────")
    print("1. Run optimizer:")
    print("   python optimize_hybrid_weights.py")
    print()
    print("2. Find best configuration")
    print()
    print("3. Update weights in hybrid agent\n")
    
    print("OPTION 3: Kaggle Training (2-3 hours)")
    print("──────────────────────────────────────")
    print("1. Open Kaggle notebook")
    print("2. Copy KAGGLE_NOTEBOOK.py")
    print("3. Enable GPU and run")
    print("4. Download best.pt when done\n")
    
else:
    print("⚠️  Some issues found. Let's fix them:\n")
    
    if not Path('models/best.pt').exists():
        print("❌ YOLO Model Missing:")
        print("   - Check if models/ folder exists")
        print("   - Look for best.pt in subdirectories")
        print("   - May need to train or download model\n")
    
    if not Path('models/pure_agent_knowledge.pkl').exists():
        print("❌ Web Patterns Missing:")
        print("   Run: python learn_agent_web.py")
        print("   This will create pure_agent_knowledge.pkl\n")
    
    if not Path('process_hybrid_agent.py').exists():
        print("❌ Hybrid Agent Missing:")
        print("   File should be in your workspace")
        print("   Check if you have hybrid_intelligent_agent.py instead\n")
    
    if not found_videos:
        print("❌ No Test Videos:")
        print("   - Add any .mp4 file as test video")
        print("   - Or download free sample from Pexels")
        print("   - Save as: test.mp4\n")
    
    # Check for missing packages
    missing_packages = []
    for package, import_name in packages.items():
        try:
            exec(f"import {import_name}")
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing Packages:")
        print("   Install with:")
        print(f"   pip install {' '.join(missing_packages)}\n")

print("="*70)
print("💡 For detailed guide, see: 2DAY_FAST_TRACK.md")
print("="*70)
