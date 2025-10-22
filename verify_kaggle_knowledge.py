"""
Verify Kaggle Knowledge File
=============================
Check if the downloaded knowledge has patterns
"""

import pickle
from pathlib import Path

print("\n" + "="*70)
print("🔍 CHECKING KAGGLE KNOWLEDGE FILE")
print("="*70 + "\n")

knowledge_path = "models/agent_knowledge.pkl"

if not Path(knowledge_path).exists():
    print(f"❌ File not found: {knowledge_path}")
    print("\n💡 Did you download agent_knowledge.pkl from Kaggle?")
    print("   If yes, make sure it's in the models/ folder\n")
    exit(1)

# Check file size
file_size = Path(knowledge_path).stat().st_size
print(f"📦 File: {knowledge_path}")
print(f"📊 Size: {file_size:,} bytes ({file_size/1024:.2f} KB)\n")

if file_size < 1000:
    print("⚠️  WARNING: File is too small!")
    print("   Expected size: 50-100 KB with patterns")
    print("   Current size: Less than 1 KB (probably empty)\n")
    print("💡 This means the Kaggle learning didn't work properly.\n")
else:
    print("✅ File size looks good\n")

# Load and inspect
try:
    with open(knowledge_path, 'rb') as f:
        data = pickle.load(f)
    
    print("📚 KNOWLEDGE BASE CONTENTS:")
    print("="*70)
    
    if isinstance(data, dict):
        # Check for knowledge_base key
        if 'knowledge_base' in data:
            kb = data['knowledge_base']
            total_patterns = 0
            
            print("\n📊 Pattern Distribution:")
            for event_type, patterns in kb.items():
                count = len(patterns)
                total_patterns += count
                status = "✅" if count > 0 else "❌"
                print(f"   {status} {event_type}: {count} patterns")
            
            print(f"\n📈 Total Patterns: {total_patterns}")
            
            if total_patterns == 0:
                print("\n⚠️  PROBLEM: No patterns learned!")
                print("\n🔧 Possible causes:")
                print("   1. Kaggle couldn't find video folders")
                print("   2. Video format not supported")
                print("   3. Dataset path was wrong")
                print("\n💡 Solution:")
                print("   1. Check the Kaggle output log")
                print("   2. Make sure folders were found")
                print("   3. Look for 'Learning from: xxx' messages")
                print("   4. Should show '✅ Learned 1500 patterns' for each category")
            else:
                print(f"\n✅ SUCCESS: Agent learned {total_patterns} patterns!")
                
                # Show stats
                if 'learning_stats' in data:
                    print("\n📊 Learning Statistics:")
                    stats = data['learning_stats']
                    for key, value in stats.items():
                        print(f"   {key}: {value}")
                
                # Show metadata
                if 'timestamp' in data:
                    print(f"\n⏰ Learned on: {data['timestamp']}")
                
                if 'agent_classes' in data:
                    print(f"\n🎯 Agent Classes: {', '.join(data['agent_classes'])}")
                
                print("\n✅ Your agent is ready to use these learned patterns!")
        else:
            print("⚠️  Unknown knowledge base format")
            print(f"   Keys found: {list(data.keys())}")
    else:
        print(f"⚠️  Unexpected data type: {type(data)}")

except Exception as e:
    print(f"❌ Error loading knowledge file: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
print("🎯 NEXT STEPS")
print("="*70)

if file_size < 1000:
    print("""
⚠️  Your knowledge file is empty!

To fix this:
1. Go back to your Kaggle notebook
2. Check the output - look for these lines:
   📂 Learning from: explosion → explosion
   Found 50 videos
   ✅ Learned 1500 patterns
   
3. If you see "⚠️  Folder not found", the dataset path is wrong
4. Make sure dataset path is correct:
   DATASET_PATH = "/kaggle/input/your-dataset-name/data"
   
5. Run the notebook again
6. Download the NEW agent_knowledge.pkl (should be 50-100 KB)
7. Replace the file in models/ folder
""")
else:
    print("""
✅ Knowledge file looks good!

To use it:
1. Run: python test_self_learning_agent.py
2. Agent will load these patterns automatically
3. Detection will be boosted by learned knowledge
4. Agent will continue learning from new videos
""")

print("="*70 + "\n")
