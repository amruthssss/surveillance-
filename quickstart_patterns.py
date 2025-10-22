"""
Quick Start - Pattern Learning System
Guides you through the complete process
"""

from pathlib import Path
import sys

def check_requirements():
    """Check if all requirements are met"""
    print("="*70)
    print("🔍 CHECKING REQUIREMENTS")
    print("="*70 + "\n")
    
    checks = {
        'yolo_model': Path('models/best.pt'),
        'test_video': Path('test.mp4'),
        'web_patterns': Path('pure_agent_knowledge.pkl'),
        'learning_script': Path('learn_from_kaggle_videos.py'),
        'agent_script': Path('process_enhanced_hybrid.py')
    }
    
    all_good = True
    
    for name, path in checks.items():
        if path.exists():
            if name == 'web_patterns':
                size_mb = path.stat().st_size / (1024*1024)
                print(f"✅ {name}: {path} ({size_mb:.1f} MB)")
            else:
                print(f"✅ {name}: {path}")
        else:
            print(f"❌ {name}: {path} NOT FOUND")
            all_good = False
    
    return all_good

def check_dataset():
    """Check if Kaggle dataset is available locally"""
    print("\n" + "="*70)
    print("📂 CHECKING KAGGLE DATASET")
    print("="*70 + "\n")
    
    possible_paths = [
        Path(r"D:\kaggle_dataset\data"),
        Path(r"C:\kaggle_dataset\data"),
        Path(r"E:\kaggle_dataset\data"),
        Path.home() / "kaggle_dataset" / "data"
    ]
    
    found_path = None
    for path in possible_paths:
        if path.exists():
            print(f"✅ Found dataset: {path}")
            
            # Check folders
            folders = [f.name for f in path.iterdir() if f.is_dir()]
            print(f"   Folders: {len(folders)}")
            
            # Check if has expected events
            expected = ['explosion', 'arson', 'fighting', 'roadaccidents']
            has_events = all(any(e in f for f in folders) for e in expected)
            
            if has_events:
                print(f"   ✅ Contains expected event types")
                found_path = path
                break
            else:
                print(f"   ⚠️  Missing expected folders")
    
    if not found_path:
        print("❌ Kaggle dataset not found locally")
        print("\n💡 You need to download the dataset first:")
        print("   1. Go to Kaggle dataset page")
        print("   2. Click 'Download' button")
        print("   3. Extract to one of these locations:")
        for path in possible_paths[:3]:
            print(f"      - {path}")
        print("\n   OR use Kaggle API:")
        print("      pip install kaggle")
        print("      kaggle datasets download -d [dataset-name]")
        return None
    
    return found_path

def check_learned_patterns():
    """Check if patterns are already learned"""
    print("\n" + "="*70)
    print("🎓 CHECKING LEARNED PATTERNS")
    print("="*70 + "\n")
    
    pattern_file = Path('real_video_knowledge.pkl')
    
    if pattern_file.exists():
        size_mb = pattern_file.stat().st_size / (1024*1024)
        print(f"✅ Found learned patterns: {pattern_file}")
        print(f"   Size: {size_mb:.2f} MB")
        
        # Check summary
        summary_file = Path('real_video_knowledge_summary.json')
        if summary_file.exists():
            import json
            with open(summary_file) as f:
                summary = json.load(f)
            print(f"   Event types: {len(summary)}")
            print(f"   Classes: {', '.join(summary.keys())}")
        
        return True
    else:
        print("❌ Patterns not learned yet")
        print("   Need to run: python learn_from_kaggle_videos.py")
        return False

def main():
    print("="*70)
    print("🚀 PATTERN LEARNING SYSTEM - QUICK START")
    print("="*70 + "\n")
    
    # Step 1: Check basic requirements
    print("STEP 1: Checking basic files...")
    if not check_requirements():
        print("\n❌ Missing required files!")
        print("   Please ensure you have all necessary files")
        return
    
    # Step 2: Check dataset
    print("\n\nSTEP 2: Checking Kaggle dataset...")
    dataset_path = check_dataset()
    
    # Step 3: Check if patterns already learned
    print("\n\nSTEP 3: Checking learned patterns...")
    has_patterns = check_learned_patterns()
    
    # Provide instructions
    print("\n" + "="*70)
    print("📋 WHAT TO DO NEXT")
    print("="*70 + "\n")
    
    if not dataset_path:
        print("1️⃣ DOWNLOAD KAGGLE DATASET")
        print("   You need the dataset locally to learn patterns")
        print("   See: PATTERN_LEARNING_GUIDE.md for instructions\n")
        print("   After downloading, run this script again")
        
    elif not has_patterns:
        print("1️⃣ LEARN PATTERNS FROM VIDEOS")
        print(f"   Dataset found at: {dataset_path}")
        print("\n   Run this command:")
        print("   ┌─────────────────────────────────────────────┐")
        print("   │ python learn_from_kaggle_videos.py         │")
        print("   └─────────────────────────────────────────────┘")
        print("\n   This will take 10-20 minutes")
        print("   It will create: real_video_knowledge.pkl")
        
    else:
        print("✅ ALL READY!")
        print("\n2️⃣ RUN ENHANCED HYBRID AGENT")
        print("   Patterns already learned, ready to use!")
        print("\n   Run this command:")
        print("   ┌─────────────────────────────────────────────┐")
        print("   │ python process_enhanced_hybrid.py          │")
        print("   └─────────────────────────────────────────────┘")
        print("\n   This will:")
        print("   - Use YOLO (50%) + Real Patterns (40%) + Web Patterns (10%)")
        print("   - Process test.mp4")
        print("   - Create test_ENHANCED_HYBRID.mp4")
        print("   - Show improved accuracy on vehicle accidents!")
    
    print("\n" + "="*70)
    print("📚 For detailed guide, see: PATTERN_LEARNING_GUIDE.md")
    print("="*70)

if __name__ == "__main__":
    main()
