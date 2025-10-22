"""
QUICK TEST - Pattern Expansion System Demo
Tests expansion with 100 patterns per event (fast demo)
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import and modify the expander
from expand_patterns_from_web import PatternExpander

class QuickTestExpander(PatternExpander):
    def __init__(self):
        super().__init__()
        # Reduce to 100 patterns per event for quick test
        self.target_per_event = 100
        print(f"\n⚡ QUICK TEST MODE: {self.target_per_event} patterns per event")

def main():
    print("\n" + "="*70)
    print("⚡ QUICK TEST - Pattern Expansion Demo")
    print("="*70)
    print("\nThis will:")
    print("  1. Learn 100 synthetic patterns per event (10 events)")
    print("  2. Save to: models/test_expanded_patterns.pkl")
    print("  3. Show pattern structure and features")
    print("  4. Estimate time for full 10K expansion")
    print("\n" + "="*70)
    
    import time
    start_time = time.time()
    
    # Create quick test expander
    expander = QuickTestExpander()
    
    # Test with just 2 events first
    test_events = ['explosion', 'vehicle_accident']
    full_events = expander.events.copy()
    expander.events = {k: v for k, v in full_events.items() if k in test_events}
    
    print(f"\n📚 Testing with: {list(expander.events.keys())}")
    
    # Expand patterns
    expanded_patterns = expander.expand_all_patterns()
    
    # Save
    output_path = 'models/test_expanded_patterns.pkl'
    expander.save_expanded_patterns(output_path)
    
    elapsed = time.time() - start_time
    
    # Show sample pattern
    print("\n" + "="*70)
    print("📊 PATTERN SAMPLE")
    print("="*70)
    
    if 'explosion' in expanded_patterns and len(expanded_patterns['explosion']) > 0:
        sample = expanded_patterns['explosion'][0]
        print(f"\nSample pattern structure:")
        print(f"  Type: {type(sample)}")
        if isinstance(sample, dict):
            print(f"  Features: {len(sample)} keys")
            print(f"\n  First 10 features:")
            for i, (key, value) in enumerate(list(sample.items())[:10]):
                print(f"    {key}: {value:.4f}" if isinstance(value, float) else f"    {key}: {value}")
            
            # Show feature categories
            brightness_features = [k for k in sample.keys() if 'brightness' in k]
            edge_features = [k for k in sample.keys() if 'edge' in k]
            texture_features = [k for k in sample.keys() if 'texture' in k]
            gradient_features = [k for k in sample.keys() if 'gradient' in k]
            
            print(f"\n  Feature breakdown:")
            print(f"    Brightness: {len(brightness_features)} features")
            print(f"    Edge: {len(edge_features)} features")
            print(f"    Texture: {len(texture_features)} features")
            print(f"    Gradient: {len(gradient_features)} features")
            print(f"    Other: {len(sample) - len(brightness_features) - len(edge_features) - len(texture_features) - len(gradient_features)} features")
    
    # Time estimates
    print("\n" + "="*70)
    print("⏱️  TIME ESTIMATES")
    print("="*70)
    patterns_learned = sum(len(p) for p in expanded_patterns.values())
    time_per_pattern = elapsed / patterns_learned if patterns_learned > 0 else 0
    
    print(f"\nQuick test:")
    print(f"  Patterns: {patterns_learned}")
    print(f"  Time: {elapsed:.1f} seconds")
    print(f"  Speed: {time_per_pattern:.3f} sec/pattern")
    
    print(f"\nFull expansion estimates (10K per event × 10 events):")
    total_patterns = 100000
    estimated_time = time_per_pattern * total_patterns
    print(f"  Patterns: {total_patterns:,}")
    print(f"  Time: {estimated_time/60:.1f} minutes")
    print(f"  File size: ~{(patterns_learned * 0.002):.1f} MB (test) → ~{(total_patterns * 0.002):.0f} MB (full)")
    
    # Verification
    print("\n" + "="*70)
    print("✅ VERIFICATION")
    print("="*70)
    
    print("\n1. Load test patterns:")
    print("   python -c \"import pickle; data = pickle.load(open('models/test_expanded_patterns.pkl', 'rb')); print('Events:', list(data['patterns'].keys())); print('Counts:', {k: len(v) for k,v in data['patterns'].items()})\"")
    
    print("\n2. Check pattern structure:")
    print("   python -c \"import pickle; data = pickle.load(open('models/test_expanded_patterns.pkl', 'rb')); sample = data['patterns']['explosion'][0]; print('Features:', len(sample))\"")
    
    print("\n" + "="*70)
    print("🎉 QUICK TEST COMPLETE!")
    print("="*70)
    print("\n📝 NEXT STEPS:")
    print("   1. For full expansion: python expand_patterns_from_web.py")
    print("   2. To merge: python merge_patterns.py")
    print("   3. To test accuracy: python process_fixed_hybrid.py")
    print("\n💡 TIP: This test used synthetic patterns. For production,")
    print("   add Google Custom Search API (see PATTERN_EXPANSION_GUIDE.md)")

if __name__ == "__main__":
    main()
