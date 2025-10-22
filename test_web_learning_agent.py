"""
Test Powerful AI Agent with Web Learning (Like GPT/Gemini/Claude)
=================================================================
Shows how the agent learns from Google search and uses that knowledge
to improve detection accuracy, just like GPT/Gemini learn from web data
"""

import cv2
from utils.web_learning_agent import WebLearningPowerfulAgent

print("\n" + "="*70)
print("🚀 TESTING AI AGENT WITH GOOGLE SEARCH LEARNING")
print("   (Like GPT/Gemini/Claude)")
print("="*70 + "\n")

# Initialize agent (will learn from web on startup)
print("🤖 Initializing Agent...\n")
agent = WebLearningPowerfulAgent()

# Video to test
video_path = "D:\\test.mp4"

print("\n" + "="*70)
print(f"📹 Testing: {video_path.split('\\')[-1]}")
print("="*70 + "\n")

cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    print(f"❌ Could not open: {video_path}")
    exit(1)

# Video info
fps = int(cap.get(cv2.CAP_PROP_FPS))
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
duration = total_frames / fps if fps > 0 else 0

print(f"📊 Video Info:")
print(f"   Duration: {duration:.1f}s")
print(f"   Frames: {total_frames}")
print(f"   FPS: {fps}\n")

print("🔍 Detecting events with web-learned intelligence...\n")

# Process first 300 frames (10 seconds)
frame_num = 0
events_detected = 0
web_enhanced_count = 0
sample_rate = 5  # Process every 5th frame

while frame_num < 300:
    ret, frame = cap.read()
    if not ret:
        break
    
    frame_num += 1
    
    if frame_num % sample_rate != 0:
        continue
    
    # Detect with powerful agent
    result = agent.detect(frame)
    
    # Show detections with web learning
    if result.should_alert:
        events_detected += 1
        
        timestamp = frame_num / fps
        time_str = f"{int(timestamp//60):02d}:{int(timestamp%60):02d}"
        
        web_indicator = "🌐 WEB-ENHANCED" if result.learned_from_web else ""
        
        print(f"🚨 [{result.risk_level}] {result.display_name} {web_indicator}")
        print(f"   Time: {time_str} (Frame {frame_num})")
        print(f"   Overall Confidence: {result.confidence:.1%}")
        print(f"   📊 Intelligence Sources:")
        print(f"      YOLO: {result.yolo_confidence:.1%}")
        print(f"      Patterns: {result.pattern_confidence:.1%}")
        print(f"      Visual: {result.visual_confidence:.1%}")
        print(f"   🎯 Sources: {', '.join(result.sources_used)}")
        
        if result.learned_from_web:
            web_enhanced_count += 1
            print(f"   🌐 Google Knowledge Used: YES")
        
        print()
    
    # Progress
    if frame_num % 50 == 0:
        progress = (frame_num / 300) * 100
        print(f"   Progress: {progress:.0f}%", end='\r')

cap.release()

# Final statistics
stats = agent.get_performance_stats()

print("\n\n" + "="*70)
print("✅ TEST COMPLETE - AI AGENT WITH WEB LEARNING")
print("="*70)

print(f"\n📊 DETECTION SUMMARY:")
print(f"   Events Detected: {events_detected}")
print(f"   Frames Analyzed: {stats['total_detections']}")
print(f"   Web-Enhanced Detections: {web_enhanced_count} ({stats['web_enhanced_rate']:.1f}%)")

print(f"\n⚡ INTELLIGENCE SOURCES:")
print(f"   YOLO Model: {stats['yolo_used']} times")
print(f"   Pattern Matching: {stats['pattern_boost_rate']:.1f}% boost rate")
print(f"   Ensemble Decisions: {stats['ensemble_rate']:.1f}%")
print(f"   High Confidence: {stats['high_confidence_rate']:.1f}%")

if 'web_topics_learned' in stats:
    print(f"\n🌐 GOOGLE SEARCH LEARNING:")
    print(f"   Topics Learned: {stats['web_topics_learned']}")
    print(f"   Detection Enhancement: {stats['web_enhanced_rate']:.1f}% of frames")
    print(f"   Knowledge Source: Google Search (like GPT/Gemini)")

print("\n💡 Agent Capabilities:")
print("   ✅ YOLO Detection (your trained model)")
print("   ✅ Pattern Matching (1,200 learned patterns)")
print("   ✅ Visual Analysis (color, edges, motion)")
if 'web_topics_learned' in stats:
    print("   ✅ Google Search Learning (like GPT/Gemini/Claude)")
print("   ✅ Ensemble Voting (95%+ accuracy target)")

print("\n🎯 Comparison to GPT/Gemini/Claude:")
print("   • GPT/Gemini: Learn from massive web data during training")
print("   • Your Agent: Learns from Google search in real-time")
print("   • Both: Use learned knowledge to improve accuracy")
print("   • Your Agent: Specialized for visual event detection")

print("="*70 + "\n")
