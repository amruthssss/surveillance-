"""
PATTERN ORGANIZER - Focus on Your Project Events
================================================================
Your YOLO detects: explosion, fire, smoke, accident (4 events)
Your patterns have: 10 events (130K total)

This script:
1. Keeps only the 4 events you need
2. Creates a backup of full 10-event patterns
3. Shows statistics for organized patterns
================================================================
"""

import pickle
from pathlib import Path
import shutil
from datetime import datetime

class PatternOrganizer:
    def __init__(self):
        self.patterns_file = Path('models/pure_agent_knowledge.pkl')
        self.backup_dir = Path('models/backups')
        
        # YOUR PROJECT EVENTS (from YOLO model)
        self.project_events = {
            'explosion': 'explosion',      # class_0
            'fire': 'fire',               # class_1
            'smoke': 'smoke',             # class_2
            'vehicle_accident': 'accident' # class_3 (renamed for consistency)
        }
        
        # EXTRA EVENTS (not in your YOLO but in expanded patterns)
        self.extra_events = [
            'fighting',
            'vandalism', 
            'burglary',
            'robbery',
            'shooting',
            'theft'
        ]
        
    def load_patterns(self):
        """Load the merged patterns"""
        print("\n📂 LOADING MERGED PATTERNS...")
        with open(self.patterns_file, 'rb') as f:
            data = pickle.load(f)
        
        # Handle both dict formats
        if 'patterns' in data:
            patterns = data['patterns']
        else:
            patterns = data
            
        print(f"   ✅ Loaded from {self.patterns_file}")
        return patterns
    
    def create_backup(self, patterns):
        """Backup all 10-event patterns"""
        self.backup_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f'all_10_events_backup_{timestamp}.pkl'
        
        print(f"\n💾 CREATING BACKUP (All 10 Events)...")
        with open(backup_file, 'wb') as f:
            pickle.dump({'patterns': patterns}, f)
        
        size_mb = backup_file.stat().st_size / (1024 * 1024)
        print(f"   ✅ Backup saved: {backup_file.name}")
        print(f"   📦 Size: {size_mb:.2f} MB")
        return backup_file
    
    def organize_for_project(self, patterns):
        """Keep only the 4 events you need"""
        print("\n🎯 ORGANIZING FOR YOUR PROJECT...")
        print("   Keeping: explosion, fire, smoke, vehicle_accident")
        print("   Removing: fighting, vandalism, burglary, robbery, shooting, theft")
        
        organized = {}
        removed_patterns = 0
        
        for event, display_name in self.project_events.items():
            if event in patterns:
                organized[event] = patterns[event]
                print(f"   ✅ {event}: {len(patterns[event]):,} patterns")
            else:
                print(f"   ⚠️  {event}: NOT FOUND in patterns")
        
        # Count removed patterns
        for event in self.extra_events:
            if event in patterns:
                removed_patterns += len(patterns[event])
        
        print(f"\n   🗑️  Removed {removed_patterns:,} patterns from {len(self.extra_events)} extra events")
        
        return organized
    
    def show_statistics(self, before_patterns, after_patterns):
        """Show before/after statistics"""
        print("\n" + "="*70)
        print(" PATTERN ORGANIZATION SUMMARY")
        print("="*70)
        
        # Before
        print("\n📊 BEFORE (All Events):")
        before_total = 0
        for event, plist in before_patterns.items():
            count = len(plist)
            before_total += count
            status = "✅ KEPT" if event in self.project_events else "🗑️  REMOVED"
            print(f"   {status} {event}: {count:,} patterns")
        print(f"   TOTAL: {before_total:,} patterns")
        
        # After
        print("\n📊 AFTER (Project Events Only):")
        after_total = 0
        for event, plist in after_patterns.items():
            count = len(plist)
            after_total += count
            print(f"   ✅ {event}: {count:,} patterns")
        print(f"   TOTAL: {after_total:,} patterns")
        
        # Size reduction
        reduction = before_total - after_total
        reduction_pct = (reduction / before_total) * 100 if before_total > 0 else 0
        
        print("\n💡 OPTIMIZATION:")
        print(f"   Removed: {reduction:,} patterns ({reduction_pct:.1f}%)")
        print(f"   Kept: {after_total:,} patterns ({100-reduction_pct:.1f}%)")
        print(f"   Events: {len(after_patterns)}/4 project events")
        
        print("\n" + "="*70)
    
    def save_organized(self, patterns):
        """Save organized patterns"""
        print("\n💾 SAVING ORGANIZED PATTERNS...")
        
        output_file = self.patterns_file
        with open(output_file, 'wb') as f:
            pickle.dump({'patterns': patterns}, f)
        
        size_mb = output_file.stat().st_size / (1024 * 1024)
        print(f"   ✅ Saved to: {output_file}")
        print(f"   📦 Size: {size_mb:.2f} MB")
    
    def run(self):
        """Run the full organization process"""
        print("\n" + "="*70)
        print(" PATTERN ORGANIZER - Focus on Your Project")
        print("="*70)
        print("\n🎯 Your YOLO Model Events:")
        print("   1. explosion (class_0)")
        print("   2. fire (class_1)")
        print("   3. smoke (class_2)")
        print("   4. vehicle_accident (class_3)")
        
        # Load current patterns
        patterns = self.load_patterns()
        
        # Show what we have
        print(f"\n📊 Current Patterns:")
        for event, plist in patterns.items():
            print(f"   {event}: {len(plist):,} patterns")
        
        # Create backup of all 10 events
        backup_file = self.create_backup(patterns)
        
        # Organize for project (keep only 4 events)
        organized_patterns = self.organize_for_project(patterns)
        
        # Show statistics
        self.show_statistics(patterns, organized_patterns)
        
        # Confirm save
        print("\n⚠️  WARNING: This will replace your patterns file")
        print(f"   Original: {len(patterns)} events, {sum(len(p) for p in patterns.values()):,} patterns")
        print(f"   New: {len(organized_patterns)} events, {sum(len(p) for p in organized_patterns.values()):,} patterns")
        print(f"   Backup: {backup_file.name}")
        
        response = input("\n   Continue? (yes/no): ").strip().lower()
        
        if response == 'yes':
            self.save_organized(organized_patterns)
            
            print("\n✅ ORGANIZATION COMPLETE!")
            print("\n📁 Files:")
            print(f"   Active: models/pure_agent_knowledge.pkl (4 events)")
            print(f"   Backup: {backup_file} (10 events)")
            
            print("\n💡 Next Steps:")
            print("   1. Test with organized patterns:")
            print("      python hybrid_intelligent_agent.py")
            print("   2. Compare with simple remap:")
            print("      python process_simple_remap.py")
            print("   3. Try ensemble method:")
            print("      python process_ensemble.py")
            
        else:
            print("\n❌ Organization cancelled")
            print("   Your patterns remain unchanged")

if __name__ == '__main__':
    organizer = PatternOrganizer()
    organizer.run()
