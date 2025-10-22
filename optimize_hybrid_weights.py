"""
Hybrid Weight Optimizer - Find Best Weights for Maximum Accuracy
Tests different weight combinations to maximize detection accuracy
"""

import sys
from pathlib import Path

# Check if hybrid agent exists
if not Path('process_hybrid_agent.py').exists():
    print("❌ process_hybrid_agent.py not found!")
    print("   Make sure you're in the correct directory")
    sys.exit(1)

# Check if YOLO model exists
if not Path('models/best.pt').exists():
    print("❌ models/best.pt not found!")
    sys.exit(1)

# Check if patterns exist
if not Path('models/pure_agent_knowledge.pkl').exists():
    print("❌ models/pure_agent_knowledge.pkl not found!")
    sys.exit(1)

print("="*70)
print("⚡ HYBRID WEIGHT OPTIMIZER")
print("="*70)
print("\nThis will test different weight combinations to find the best accuracy")
print("for YOUR specific test video.\n")

# Find test videos
import os
videos = [f for f in os.listdir('.') if f.endswith('.mp4')]

if not videos:
    print("❌ No test video found!")
    print("\n💡 Add a test video (name it test.mp4) and run again")
    sys.exit(1)

print(f"✅ Found {len(videos)} video(s):")
for v in videos:
    size_mb = os.path.getsize(v) / (1024*1024)
    print(f"   - {v} ({size_mb:.1f} MB)")

test_video = 'test.mp4' if 'test.mp4' in videos else videos[0]
print(f"\n🎬 Using: {test_video}")

print("\n" + "="*70)
print("🧪 TESTING WEIGHT COMBINATIONS")
print("="*70)

# Weight combinations to test
weight_configs = [
    {'yolo': 0.60, 'pattern': 0.30, 'emotion': 0.10, 'name': 'Default'},
    {'yolo': 0.50, 'pattern': 0.40, 'emotion': 0.10, 'name': 'Pattern Boost'},
    {'yolo': 0.40, 'pattern': 0.50, 'emotion': 0.10, 'name': 'Pattern Priority'},
    {'yolo': 0.70, 'pattern': 0.20, 'emotion': 0.10, 'name': 'YOLO Priority'},
    {'yolo': 0.45, 'pattern': 0.45, 'emotion': 0.10, 'name': 'Balanced'},
]

print(f"\nWill test {len(weight_configs)} configurations:\n")

for i, config in enumerate(weight_configs, 1):
    print(f"{i}. {config['name']}")
    print(f"   YOLO: {config['yolo']*100:.0f}%")
    print(f"   Pattern: {config['pattern']*100:.0f}%")
    print(f"   Emotion: {config['emotion']*100:.0f}%\n")

print("="*70)
print("⏱️  Estimated time: 2-3 minutes per configuration")
print(f"📊 Total time: {len(weight_configs) * 2}-{len(weight_configs) * 3} minutes")
print("="*70)

response = input("\n▶️  Start testing? (y/n): ")
if response.lower() != 'y':
    print("Cancelled.")
    sys.exit(0)

print("\n🚀 Starting tests...\n")

# Import hybrid agent
try:
    from hybrid_intelligent_agent import HybridIntelligentAgent
    import cv2
    from collections import defaultdict
    import time
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\n💡 Make sure all dependencies are installed:")
    print("   pip install opencv-python ultralytics")
    sys.exit(1)

results = []

for i, config in enumerate(weight_configs, 1):
    print(f"\n{'='*70}")
    print(f"TEST {i}/{len(weight_configs)}: {config['name']}")
    print(f"{'='*70}")
    print(f"Weights: YOLO {config['yolo']*100:.0f}% | Pattern {config['pattern']*100:.0f}% | Emotion {config['emotion']*100:.0f}%\n")
    
    try:
        # Create agent with custom weights
        agent = HybridIntelligentAgent(
            yolo_model_path='models/best.pt',
            knowledge_path='models/pure_agent_knowledge.pkl'
        )
        
        # Update weights
        agent.yolo_weight = config['yolo']
        agent.pattern_weight = config['pattern']
        agent.emotion_weight = config['emotion']
        
        # Process video
        cap = cv2.VideoCapture(test_video)
        
        if not cap.isOpened():
            print(f"   ❌ Failed to open {test_video}")
            continue
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        detections = defaultdict(int)
        frame_count = 0
        prev_frame = None
        
        start_time = time.time()
        
        print(f"   Processing {total_frames} frames...")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Detect
            result = agent.detect_frame(frame, prev_frame)
            
            # Count detections
            if result['confidence'] > 0.3:
                detections[result['class']] += 1
            
            prev_frame = frame
            
            if frame_count % 100 == 0:
                print(f"   Processed {frame_count}/{total_frames}...", end='\r')
        
        cap.release()
        
        elapsed = time.time() - start_time
        fps = frame_count / elapsed
        
        print(f"\n   ✅ Complete in {elapsed:.1f}s ({fps:.1f} FPS)")
        print(f"\n   📊 Detections:")
        
        for event, count in sorted(detections.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / frame_count) * 100
            print(f"      {event}: {count} frames ({percentage:.1f}%)")
        
        results.append({
            'config': config,
            'detections': dict(detections),
            'total_frames': frame_count,
            'time': elapsed,
            'fps': fps
        })
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        continue

# Show results comparison
print("\n" + "="*70)
print("📊 RESULTS COMPARISON")
print("="*70 + "\n")

for i, result in enumerate(results, 1):
    config = result['config']
    dets = result['detections']
    
    print(f"{i}. {config['name']} (YOLO {config['yolo']*100:.0f}% | Pattern {config['pattern']*100:.0f}%)")
    print(f"   FPS: {result['fps']:.1f}")
    print(f"   Top detections:")
    
    sorted_dets = sorted(dets.items(), key=lambda x: x[1], reverse=True)
    for event, count in sorted_dets[:3]:
        percentage = (count / result['total_frames']) * 100
        print(f"      - {event}: {count} frames ({percentage:.1f}%)")
    print()

# Recommendation
print("="*70)
print("💡 RECOMMENDATION")
print("="*70 + "\n")

print("Based on your test video, which configuration gave you:")
print("1. Most correct detections?")
print("2. Fewest false positives?")
print("3. Best overall accuracy?\n")

print("📝 To use a specific configuration:")
print("   Edit hybrid_intelligent_agent.py")
print("   Update these lines:\n")
print("   self.yolo_weight = 0.XX")
print("   self.pattern_weight = 0.XX")
print("   self.emotion_weight = 0.XX\n")

print("💾 Save results to file? (y/n): ", end='')
response = input()

if response.lower() == 'y':
    import json
    output_file = 'weight_optimization_results.json'
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n✅ Results saved to: {output_file}")

print("\n" + "="*70)
print("🎉 OPTIMIZATION COMPLETE!")
print("="*70)
