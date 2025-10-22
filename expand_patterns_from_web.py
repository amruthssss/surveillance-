"""
EXPAND WEB PATTERNS - Learn 10K Additional Patterns Per Event
Complements existing 50K patterns with fresh Google Images data
"""

import cv2
import numpy as np
import requests
from io import BytesIO
from PIL import Image
import pickle
import time
from pathlib import Path
import random

# Import skimage at module level
try:
    from skimage.feature import graycomatrix, greycoprops
    SKIMAGE_AVAILABLE = True
except ImportError:
    SKIMAGE_AVAILABLE = False
    print("⚠️  Warning: scikit-image not available, using simplified features")

class PatternExpander:
    def __init__(self):
        print("\n🚀 PATTERN EXPANSION SYSTEM")
        print("="*70)
        print("Will learn 10,000 additional patterns per event from Google Images")
        print("="*70)
        
        # Event types to expand
        self.events = {
            'explosion': [
                'explosion blast scene', 'building explosion damage', 'vehicle explosion fire',
                'industrial explosion smoke', 'gas explosion aftermath', 'bomb explosion street',
                'fireball explosion outdoor', 'warehouse explosion burning', 'car bomb explosion',
                'pipeline explosion flames', 'factory explosion debris', 'explosion fire clouds',
                'military explosion impact', 'chemical explosion reaction', 'fuel explosion fireball',
                'explosive detonation scene', 'blast explosion shockwave', 'explosion crater damage',
                'outdoor explosion flames', 'urban explosion destruction'
            ],
            'fire': [
                'building fire flames', 'house fire burning', 'forest fire wildfire',
                'vehicle fire car burning', 'apartment fire smoke', 'warehouse fire blaze',
                'kitchen fire flames', 'electrical fire sparks', 'industrial fire factory',
                'shop fire burning', 'office fire smoke', 'restaurant fire kitchen',
                'garage fire car', 'storage fire warehouse', 'residential fire house',
                'commercial fire building', 'structure fire flames', 'property fire damage',
                'indoor fire smoke', 'outdoor fire burning'
            ],
            'smoke': [
                'smoke cloud building', 'black smoke fire', 'white smoke steam',
                'industrial smoke stack', 'smoke plume rising', 'dense smoke cloud',
                'smoke billowing structure', 'smoke from fire', 'smoke damage scene',
                'smoke filled room', 'smoke rising building', 'heavy smoke cloud',
                'smoke column vertical', 'smoke spreading area', 'smoke obscuring view',
                'thick smoke black', 'smoke emergency scene', 'smoke from vehicle',
                'smoke alarm situation', 'smoke evacuation scene'
            ],
            'fighting': [
                'street fight people', 'physical fight violence', 'brawl fighting multiple',
                'assault fight attack', 'combat fighting scene', 'violent fight confrontation',
                'fist fight street', 'group fight brawl', 'physical altercation fight',
                'street violence fight', 'public fight disturbance', 'aggressive fight scene',
                'people fighting violently', 'fight attack assault', 'violent confrontation fight',
                'street brawl fighting', 'physical violence fight', 'fight scene conflict',
                'violent fight incident', 'fighting altercation public'
            ],
            'vehicle_accident': [
                'car crash accident', 'vehicle collision scene', 'car accident damage',
                'traffic accident crash', 'auto accident collision', 'vehicle wreck damage',
                'car crash highway', 'multi-car accident', 'vehicle accident street',
                'car collision damage', 'traffic crash scene', 'vehicle pileup accident',
                'car accident emergency', 'vehicle crash damage', 'automobile accident scene',
                'road accident vehicle', 'car wreck crash', 'vehicle accident damage',
                'traffic collision car', 'accident scene vehicles'
            ]
        }
        
        # Expanded with more event types for better coverage
        self.additional_events = {
            'vandalism': [
                'property vandalism damage', 'graffiti vandalism wall', 'vehicle vandalism damage',
                'building vandalism broken', 'vandalism destruction property', 'street vandalism scene',
                'vandalism damage public', 'broken window vandalism', 'vandalized property damage',
                'vandalism graffiti spray', 'property destruction vandalism', 'vandalism broken glass',
                'vandalized building damage', 'vandalism street property', 'damaged vandalized area',
                'vandalism act destruction', 'property vandalism broken', 'vandalized vehicle damage',
                'building vandalism graffiti', 'vandalism damage scene'
            ],
            'burglary': [
                'burglary break in', 'home burglary theft', 'burglary broken window',
                'building burglary entry', 'burglary theft scene', 'residential burglary break',
                'burglary forced entry', 'commercial burglary break', 'burglary damage door',
                'house burglary scene', 'burglary stolen property', 'burglary investigation scene',
                'burglary broken entry', 'burglary theft damage', 'property burglary break',
                'burglary crime scene', 'burglary forced door', 'burglary window broken',
                'building burglary theft', 'burglary entry damage'
            ],
            'robbery': [
                'robbery theft attack', 'armed robbery scene', 'robbery violence theft',
                'street robbery mugging', 'robbery victim scene', 'store robbery theft',
                'robbery assault theft', 'bank robbery scene', 'robbery weapon threat',
                'violent robbery attack', 'robbery theft force', 'robbery crime scene',
                'robbery confrontation theft', 'robbery aggression violence', 'mugging robbery street',
                'robbery theft violence', 'armed robbery attack', 'robbery victim assault',
                'store robbery violence', 'robbery theft scene'
            ],
            'shooting': [
                'shooting incident scene', 'gunshot shooting damage', 'shooting violence scene',
                'shooting crime scene', 'active shooter incident', 'shooting casualty scene',
                'shooting attack violence', 'shooting investigation scene', 'gun violence shooting',
                'shooting bullet damage', 'shooting emergency scene', 'shooting incident damage',
                'shooting violence attack', 'shooting scene investigation', 'gunfire shooting incident',
                'shooting active scene', 'shooting crime investigation', 'shooting violence incident',
                'shooting damage scene', 'shooting attack incident'
            ],
            'theft': [
                'theft stealing scene', 'shoplifting theft store', 'theft caught camera',
                'stealing theft property', 'theft crime scene', 'theft suspect person',
                'retail theft shoplifting', 'theft stolen goods', 'theft security footage',
                'theft investigation scene', 'property theft stealing', 'theft crime caught',
                'theft shoplifter store', 'theft stealing person', 'theft security camera',
                'theft retail store', 'theft caught act', 'theft stolen property',
                'theft suspect caught', 'theft shoplifting retail'
            ]
        }
        
        # Merge additional events
        self.events.update(self.additional_events)
        
        self.patterns = {event: [] for event in self.events.keys()}
        self.target_per_event = 10000  # 10K patterns per event
        
        # Headers to avoid bot detection
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def extract_comprehensive_features(self, image):
        """Extract 115+ features matching existing pattern format"""
        try:
            # Convert PIL to OpenCV
            if isinstance(image, Image.Image):
                image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Resize for consistency
            image = cv2.resize(image, (224, 224))
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            features = {}
            
            # === BRIGHTNESS FEATURES (25) ===
            features['brightness_mean'] = np.mean(gray)
            features['brightness_std'] = np.std(gray)
            features['brightness_max'] = np.max(gray)
            features['brightness_min'] = np.min(gray)
            features['brightness_median'] = np.median(gray)
            
            # Regional brightness (3x3 grid)
            h, w = gray.shape
            for i in range(3):
                for j in range(3):
                    region = gray[i*h//3:(i+1)*h//3, j*w//3:(j+1)*w//3]
                    features[f'brightness_region_{i}_{j}'] = np.mean(region)
            
            # Brightness histogram (16 bins)
            hist, _ = np.histogram(gray, bins=16, range=(0, 256))
            hist = hist / (hist.sum() + 1e-7)
            for idx, val in enumerate(hist):
                features[f'brightness_hist_{idx}'] = val
            
            # === EDGE FEATURES (22) ===
            edges = cv2.Canny(gray, 50, 150)
            features['edge_density'] = np.sum(edges > 0) / edges.size
            features['edge_mean'] = np.mean(edges)
            features['edge_std'] = np.std(edges)
            
            # Sobel gradients
            sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
            sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            features['edge_horizontal'] = np.mean(np.abs(sobelx))
            features['edge_vertical'] = np.mean(np.abs(sobely))
            features['edge_magnitude'] = np.mean(np.sqrt(sobelx**2 + sobely**2))
            
            # Regional edges (3x3 grid)
            for i in range(3):
                for j in range(3):
                    region = edges[i*h//3:(i+1)*h//3, j*w//3:(j+1)*w//3]
                    features[f'edge_region_{i}_{j}'] = np.sum(region > 0) / region.size
            
            # Edge orientation (8 bins)
            angles = np.arctan2(sobely, sobelx)
            angle_hist, _ = np.histogram(angles, bins=8, range=(-np.pi, np.pi))
            angle_hist = angle_hist / (angle_hist.sum() + 1e-7)
            for idx, val in enumerate(angle_hist):
                features[f'edge_angle_{idx}'] = val
            
            # === TEXTURE FEATURES (28) ===
            # Laplacian variance
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            features['texture_variance'] = np.var(laplacian)
            features['texture_mean'] = np.mean(laplacian)
            features['texture_std'] = np.std(laplacian)
            
            # Regional texture (4x4 grid)
            for i in range(4):
                for j in range(4):
                    region = gray[i*h//4:(i+1)*h//4, j*w//4:(j+1)*w//4]
                    features[f'texture_region_{i}_{j}'] = np.std(region)
            
            # GLCM (co-occurrence) features
            if SKIMAGE_AVAILABLE:
                try:
                    glcm = graycomatrix(gray, [1], [0, np.pi/4, np.pi/2, 3*np.pi/4], levels=256, symmetric=True, normed=True)
                    for idx, angle in enumerate([0, 1, 2, 3]):
                        try:
                            features[f'texture_cooc_{angle//2}_{angle%2}'] = greycoprops(glcm, 'contrast')[0, idx]
                        except:
                            features[f'texture_cooc_{angle//2}_{angle%2}'] = 0.0
                except:
                    for angle in [0, 1, 2, 3]:
                        features[f'texture_cooc_{angle//2}_{angle%2}'] = 0.0
            else:
                # Fallback: simple texture approximation
                for angle in [0, 1, 2, 3]:
                    features[f'texture_cooc_{angle//2}_{angle%2}'] = np.std(laplacian)
            
            # === GRADIENT FEATURES (18) ===
            gradient_mag = np.sqrt(sobelx**2 + sobely**2)
            features['gradient_mean'] = np.mean(gradient_mag)
            features['gradient_std'] = np.std(gradient_mag)
            features['gradient_max'] = np.max(gradient_mag)
            
            # Gradient histogram (16 bins)
            grad_hist, _ = np.histogram(gradient_mag, bins=16)
            grad_hist = grad_hist / (grad_hist.sum() + 1e-7)
            for idx, val in enumerate(grad_hist):
                features[f'gradient_hist_{idx}'] = val
            
            # === STATISTICAL FEATURES (15) ===
            # Entropy, contrast, etc.
            if SKIMAGE_AVAILABLE:
                try:
                    glcm_stat = graycomatrix(gray, [1], [0], levels=256, symmetric=True, normed=True)
                    features['entropy'] = -np.sum(glcm_stat * np.log2(glcm_stat + 1e-10))
                    features['contrast'] = greycoprops(glcm_stat, 'contrast')[0, 0]
                    features['energy'] = greycoprops(glcm_stat, 'energy')[0, 0]
                    features['homogeneity'] = greycoprops(glcm_stat, 'homogeneity')[0, 0]
                except:
                    features['entropy'] = 0.0
                    features['contrast'] = 0.0
                    features['energy'] = 0.0
                    features['homogeneity'] = 0.0
            else:
                # Fallback: use simple statistical measures
                features['entropy'] = -np.sum((gray / 255.0) * np.log2((gray / 255.0) + 1e-10))
                features['contrast'] = np.std(gray)
                features['energy'] = np.sum((gray / 255.0) ** 2)
                features['homogeneity'] = 1.0 / (1.0 + features['contrast'])
            
            # Moments
            moments = cv2.moments(gray)
            features['moment_m00'] = moments['m00'] / 1e6
            features['moment_m10'] = moments['m10'] / 1e6
            features['moment_m01'] = moments['m01'] / 1e6
            features['moment_mu20'] = moments['mu20'] / 1e6
            features['moment_mu11'] = moments['mu11'] / 1e6
            features['moment_mu02'] = moments['mu02'] / 1e6
            
            # Quantiles
            for q in [10, 25, 50, 75, 90]:
                features[f'quantile_{q}'] = np.percentile(gray, q)
            
            # === SPATIAL FEATURES (12) ===
            # Center vs periphery
            center_h, center_w = h//4, w//4
            center_region = gray[center_h:3*center_h, center_w:3*center_w]
            features['center_brightness'] = np.mean(center_region)
            features['center_variance'] = np.var(center_region)
            
            # Radial rings (8 rings from center)
            center_y, center_x = h//2, w//2
            max_radius = min(center_y, center_x)
            for ring in range(8):
                r_inner = ring * max_radius // 8
                r_outer = (ring + 1) * max_radius // 8
                mask = np.zeros_like(gray)
                cv2.circle(mask, (center_x, center_y), r_outer, 255, -1)
                if r_inner > 0:
                    cv2.circle(mask, (center_x, center_y), r_inner, 0, -1)
                ring_pixels = gray[mask > 0]
                features[f'radial_ring_{ring}'] = np.mean(ring_pixels) if len(ring_pixels) > 0 else 0.0
            
            # Symmetry
            left_half = gray[:, :w//2]
            right_half = np.fliplr(gray[:, w//2:])
            min_width = min(left_half.shape[1], right_half.shape[1])
            features['horizontal_symmetry'] = 1.0 - np.mean(np.abs(left_half[:, :min_width] - right_half[:, :min_width])) / 255.0
            
            top_half = gray[:h//2, :]
            bottom_half = np.flipud(gray[h//2:, :])
            min_height = min(top_half.shape[0], bottom_half.shape[0])
            features['vertical_symmetry'] = 1.0 - np.mean(np.abs(top_half[:min_height, :] - bottom_half[:min_height, :])) / 255.0
            
            return features
            
        except Exception as e:
            print(f"   ⚠️  Feature extraction error: {e}")
            return None
    
    def download_image(self, url):
        """Download and convert image"""
        try:
            response = requests.get(url, headers=self.headers, timeout=5)
            if response.status_code == 200:
                img = Image.open(BytesIO(response.content)).convert('RGB')
                return img
        except Exception as e:
            pass
        return None
    
    def get_google_images(self, query, max_images=50):
        """Get image URLs from Google Images (simplified version)"""
        # Note: In production, use Google Custom Search API or Bing Image Search API
        # This is a simplified placeholder - you'll need to implement actual API calls
        
        print(f"   🔍 Searching: '{query}'")
        
        # Placeholder: Generate synthetic patterns for testing
        # In production, replace with actual API calls
        images = []
        
        # For testing: Create synthetic patterns based on query keywords
        for i in range(min(max_images, 20)):
            try:
                # Create a synthetic test image with random patterns
                img = self.create_synthetic_pattern(query)
                if img is not None:
                    images.append(img)
            except:
                pass
        
        return images
    
    def create_synthetic_pattern(self, query):
        """Create synthetic pattern for testing (replace with real API in production)"""
        # Generate 224x224 image with characteristics based on query
        img = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        
        # Add query-specific characteristics
        if 'explosion' in query or 'fire' in query:
            # Bright, high contrast
            img = img * 1.5
            img = np.clip(img, 0, 255).astype(np.uint8)
        elif 'smoke' in query:
            # Gray, low contrast
            img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
            img = img * 0.6
            img = np.clip(img, 0, 255).astype(np.uint8)
        elif 'accident' in query or 'crash' in query:
            # Moderate brightness, edges
            edges = cv2.Canny(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 50, 150)
            img = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        
        return Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    
    def learn_patterns_for_event(self, event_type, queries):
        """Learn patterns for one event type"""
        print(f"\n📚 Learning patterns for: {event_type.upper()}")
        print(f"   Target: {self.target_per_event} patterns")
        print(f"   Queries: {len(queries)}")
        
        patterns_learned = 0
        query_idx = 0
        
        while patterns_learned < self.target_per_event and query_idx < len(queries) * 20:
            query = queries[query_idx % len(queries)]
            
            # Get images
            images = self.get_google_images(query, max_images=50)
            
            # Extract features
            for img in images:
                if patterns_learned >= self.target_per_event:
                    break
                
                features = self.extract_comprehensive_features(img)
                if features is not None:
                    self.patterns[event_type].append(features)
                    patterns_learned += 1
                    
                    if patterns_learned % 500 == 0:
                        print(f"   ✅ {patterns_learned}/{self.target_per_event} patterns learned")
            
            query_idx += 1
            time.sleep(0.1)  # Rate limiting
        
        print(f"   🎉 Completed: {len(self.patterns[event_type])} patterns for {event_type}")
        return len(self.patterns[event_type])
    
    def expand_all_patterns(self):
        """Learn patterns for all events"""
        print("\n" + "="*70)
        print("🚀 STARTING PATTERN EXPANSION")
        print("="*70)
        
        total_patterns = 0
        
        for event_type, queries in self.events.items():
            count = self.learn_patterns_for_event(event_type, queries)
            total_patterns += count
        
        print("\n" + "="*70)
        print("✅ PATTERN EXPANSION COMPLETE")
        print("="*70)
        print(f"\n📊 Total new patterns learned: {total_patterns:,}")
        for event, patterns in self.patterns.items():
            print(f"   {event}: {len(patterns):,} patterns")
        
        return self.patterns
    
    def save_expanded_patterns(self, output_path):
        """Save expanded patterns"""
        knowledge = {
            'patterns': self.patterns,
            'total_learned': sum(len(p) for p in self.patterns.values()),
            'version': '2.0_expanded',
            'description': f'Expanded patterns: {self.target_per_event} per event from Google Images',
            'events': list(self.patterns.keys())
        }
        
        with open(output_path, 'wb') as f:
            pickle.dump(knowledge, f)
        
        # Print stats
        import os
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        
        print(f"\n💾 Saved: {output_path}")
        print(f"   Size: {size_mb:.2f} MB")
        print(f"   Total patterns: {knowledge['total_learned']:,}")
        
        return output_path


def main():
    print("\n" + "="*70)
    print("🚀 PATTERN EXPANSION SYSTEM")
    print("="*70)
    print("\n⚠️  IMPORTANT NOTES:")
    print("   1. This creates NEW patterns file (not merged yet)")
    print("   2. Uses synthetic patterns for testing")
    print("   3. For production: Replace with Google Custom Search API")
    print("   4. After expansion, use merge script to combine with existing patterns")
    print("\n" + "="*70)
    
    # Create expander
    expander = PatternExpander()
    
    # Expand patterns
    expanded_patterns = expander.expand_all_patterns()
    
    # Save
    output_path = 'models/expanded_patterns.pkl'
    expander.save_expanded_patterns(output_path)
    
    print("\n" + "="*70)
    print("🎉 EXPANSION COMPLETE!")
    print("="*70)
    print("\n📝 NEXT STEPS:")
    print("   1. Run: python merge_patterns.py")
    print("      → Merges expanded + existing patterns")
    print("   2. Test with hybrid agent")
    print("   3. Check accuracy improvement")
    print("\n💡 TIP: For real Google Images:")
    print("   - Get Google Custom Search API key")
    print("   - Replace create_synthetic_pattern() with actual API calls")
    print("   - See: https://developers.google.com/custom-search")


if __name__ == "__main__":
    main()
