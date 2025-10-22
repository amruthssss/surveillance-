"""
MERGE PATTERNS - Combine Expanded + Existing Patterns
Safely merges new patterns into existing knowledge base
"""

import pickle
import numpy as np
from pathlib import Path
import shutil
from datetime import datetime

class PatternMerger:
    def __init__(self):
        print("\n🔄 PATTERN MERGER")
        print("="*70)
    
    def load_patterns(self, path):
        """Load patterns from pickle file"""
        try:
            with open(path, 'rb') as f:
                data = pickle.load(f)
            
            # Handle different formats
            if 'patterns' in data:
                patterns = data['patterns']
            else:
                patterns = data
            
            print(f"\n✅ Loaded: {path}")
            
            # Count patterns
            total = 0
            for event, pattern_list in patterns.items():
                count = len(pattern_list)
                total += count
                print(f"   {event}: {count:,} patterns")
            
            print(f"   TOTAL: {total:,} patterns")
            
            return data
        
        except Exception as e:
            print(f"\n❌ Error loading {path}: {e}")
            return None
    
    def merge_patterns(self, existing_data, expanded_data):
        """Merge expanded patterns into existing"""
        print("\n🔀 MERGING PATTERNS...")
        
        # Extract pattern dictionaries
        existing_patterns = existing_data.get('patterns', existing_data)
        expanded_patterns = expanded_data.get('patterns', expanded_data)
        
        # Merged patterns
        merged_patterns = {}
        merge_stats = {}
        
        # Get all unique event types
        all_events = set(list(existing_patterns.keys()) + list(expanded_patterns.keys()))
        
        for event in all_events:
            existing_list = existing_patterns.get(event, [])
            expanded_list = expanded_patterns.get(event, [])
            
            # Combine lists
            merged_list = existing_list + expanded_list
            merged_patterns[event] = merged_list
            
            merge_stats[event] = {
                'existing': len(existing_list),
                'expanded': len(expanded_list),
                'total': len(merged_list)
            }
            
            print(f"\n   {event.upper()}")
            print(f"      Existing: {len(existing_list):,}")
            print(f"      Expanded: {len(expanded_list):,}")
            print(f"      Merged:   {len(merged_list):,}")
        
        # Create merged knowledge structure
        merged_data = {
            'patterns': merged_patterns,
            'total_learned': sum(len(p) for p in merged_patterns.values()),
            'version': 'merged_v2.0',
            'description': 'Merged existing + expanded patterns',
            'merge_date': datetime.now().isoformat(),
            'merge_stats': merge_stats
        }
        
        # Copy over any additional metadata
        for key in existing_data.keys():
            if key not in merged_data and key != 'patterns':
                merged_data[key] = existing_data[key]
        
        return merged_data
    
    def backup_existing(self, existing_path):
        """Create backup of existing patterns"""
        backup_path = existing_path.replace('.pkl', f'_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pkl')
        shutil.copy(existing_path, backup_path)
        print(f"\n💾 Backup created: {backup_path}")
        return backup_path
    
    def save_merged(self, merged_data, output_path):
        """Save merged patterns"""
        with open(output_path, 'wb') as f:
            pickle.dump(merged_data, f)
        
        import os
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        
        print(f"\n✅ Saved: {output_path}")
        print(f"   Size: {size_mb:.2f} MB")
        print(f"   Total patterns: {merged_data['total_learned']:,}")
    
    def merge_and_save(self, existing_path, expanded_path, output_path, backup=True):
        """Complete merge workflow"""
        print("\n" + "="*70)
        print("🔄 MERGING PATTERN KNOWLEDGE")
        print("="*70)
        
        # Backup existing
        if backup and Path(existing_path).exists():
            self.backup_existing(existing_path)
        
        # Load both
        print("\n📂 LOADING PATTERNS...")
        existing_data = self.load_patterns(existing_path)
        expanded_data = self.load_patterns(expanded_path)
        
        if existing_data is None or expanded_data is None:
            print("\n❌ Cannot merge - loading failed")
            return False
        
        # Merge
        merged_data = self.merge_patterns(existing_data, expanded_data)
        
        # Save
        print("\n💾 SAVING MERGED PATTERNS...")
        self.save_merged(merged_data, output_path)
        
        print("\n" + "="*70)
        print("✅ MERGE COMPLETE!")
        print("="*70)
        
        # Final summary
        print("\n📊 FINAL SUMMARY:")
        total_existing = sum(len(p) for p in existing_data.get('patterns', existing_data).values())
        total_expanded = sum(len(p) for p in expanded_data.get('patterns', expanded_data).values())
        total_merged = merged_data['total_learned']
        
        print(f"   Existing patterns:  {total_existing:,}")
        print(f"   Expanded patterns:  {total_expanded:,}")
        print(f"   Merged total:       {total_merged:,}")
        print(f"   Increase:           +{total_merged - total_existing:,} ({((total_merged - total_existing) / total_existing * 100):.1f}%)")
        
        return True


def main():
    print("\n" + "="*70)
    print("🔄 PATTERN MERGER")
    print("="*70)
    
    # Paths
    existing_path = 'models/pure_agent_knowledge.pkl'
    expanded_path = 'models/expanded_patterns.pkl'
    output_path = 'models/pure_agent_knowledge.pkl'  # Replace existing
    
    # Check if files exist
    if not Path(existing_path).exists():
        print(f"\n❌ Existing patterns not found: {existing_path}")
        print("   Run the original learning script first")
        return
    
    if not Path(expanded_path).exists():
        print(f"\n❌ Expanded patterns not found: {expanded_path}")
        print("   Run: python expand_patterns_from_web.py")
        return
    
    print(f"\n📂 Files:")
    print(f"   Existing: {existing_path}")
    print(f"   Expanded: {expanded_path}")
    print(f"   Output:   {output_path}")
    
    print("\n⚠️  WARNING:")
    print("   This will REPLACE the existing patterns file")
    print("   A backup will be created automatically")
    
    response = input("\n   Continue? (yes/no): ").strip().lower()
    
    if response != 'yes':
        print("\n❌ Merge cancelled")
        return
    
    # Create merger
    merger = PatternMerger()
    
    # Merge
    success = merger.merge_and_save(
        existing_path=existing_path,
        expanded_path=expanded_path,
        output_path=output_path,
        backup=True
    )
    
    if success:
        print("\n📝 NEXT STEPS:")
        print("   1. Test with hybrid agent:")
        print("      python process_fixed_hybrid.py")
        print("   2. Check if pattern scores improved")
        print("   3. Compare accuracy with previous version")
        print("\n💡 TIP: Use backup if something goes wrong")


if __name__ == "__main__":
    main()
