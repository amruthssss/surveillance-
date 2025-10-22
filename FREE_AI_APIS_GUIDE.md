# 🆓 Free AI APIs for Video Analysis - Complete Guide

## 🎯 Best Free Options for Your Surveillance Project

---

## 1. 🤖 **Hugging Face Inference API** (BEST FOR YOUR USE CASE)

### ✅ Advantages:
- **Completely FREE** for public models
- **No rate limits** for most models
- **Huge model library** (100K+ models)
- **Video understanding models** available
- **Easy to use** Python SDK

### 📊 What You Can Use:

#### **A. Video Classification Models**
```python
from huggingface_hub import InferenceClient

client = InferenceClient(token="YOUR_FREE_TOKEN")

# Video classification
result = client.video_classification(
    "path/to/video.mp4",
    model="MCG-NJU/videomae-base-finetuned-kinetics"
)
# Returns: action labels with confidence
```

**Available Models:**
- `MCG-NJU/videomae-base` - Action recognition
- `facebook/timesformer-base` - Temporal video understanding
- `microsoft/xclip-base-patch32` - Video-text matching

#### **B. Object Detection (Frame-by-Frame)**
```python
# Use YOLO models on Hugging Face
result = client.object_detection(
    image="frame.jpg",
    model="hustvl/yolos-tiny"
)
```

#### **C. Image Classification (For Each Frame)**
```python
# Classify individual frames
result = client.image_classification(
    image="frame.jpg",
    model="google/vit-base-patch16-224"
)
```

### 💡 How to Use for Surveillance:

```python
"""
Hugging Face Video Analysis Agent
Free alternative to Gemini API
"""

from huggingface_hub import InferenceClient
import cv2
from pathlib import Path

class HuggingFaceAgent:
    def __init__(self, token):
        self.client = InferenceClient(token=token)
        
        # Models (all free!)
        self.action_model = "MCG-NJU/videomae-base-finetuned-kinetics"
        self.detection_model = "hustvl/yolos-tiny"
    
    def analyze_video_clip(self, video_path):
        """Analyze 5-10 second clip"""
        result = self.client.video_classification(
            video_path,
            model=self.action_model
        )
        return result
    
    def detect_in_frame(self, frame_path):
        """Detect objects in single frame"""
        result = self.client.object_detection(
            frame_path,
            model=self.detection_model
        )
        return result

# Usage
agent = HuggingFaceAgent(token="hf_YOUR_FREE_TOKEN")

# Analyze clip
results = agent.analyze_video_clip("incident_clip.mp4")
print(results)
# [{'label': 'car_accident', 'score': 0.85}, ...]
```

### 🎁 Free Tier:
- **Requests**: Unlimited for public models
- **Cost**: $0
- **Rate Limit**: Fair use (thousands per day)
- **Storage**: Free model hosting

### 🔗 Get Started:
1. Sign up: https://huggingface.co/join
2. Get token: https://huggingface.co/settings/tokens
3. Install: `pip install huggingface-hub`

---

## 2. 🔷 **Replicate API** (Free Credits)

### ✅ Advantages:
- **$5 free credits** on signup
- **No credit card** required
- **Many video models** available
- **Easy API** interface

### 📊 Available Models:

```python
import replicate

# Video understanding
output = replicate.run(
    "salesforce/blip:2e1dddc8621f72155f24cf2e0adbde548458d3cab9f00c0139eea840d0ac4746",
    input={"image": "frame.jpg"}
)

# Action recognition
output = replicate.run(
    "facebookresearch/video-mae:...",
    input={"video": "clip.mp4"}
)
```

### 💰 Pricing:
- **Free**: $5 credit (covers ~500 video analyses)
- **After free**: ~$0.01 per prediction
- **Good for**: Testing and development

### 🔗 Get Started:
- Sign up: https://replicate.com/
- Get API token
- `pip install replicate`

---

## 3. 🌐 **Together AI** (Free Credits)

### ✅ Advantages:
- **$25 free credits** on signup
- **Open source models** only
- **Video models** available
- **Fast inference**

### 📊 Models:
```python
import together

together.api_key = "YOUR_FREE_KEY"

# Video analysis with open models
response = together.Video.create(
    model="meta-llama/Llama-3.2-90B-Vision-Instruct",
    video_url="video.mp4",
    prompt="Describe what's happening in this video"
)
```

### 💰 Pricing:
- **Free**: $25 credit
- **Good for**: ~2,500 video analyses
- **Best for**: Initial testing

### 🔗 Get Started:
- Sign up: https://api.together.xyz/

---

## 4. 🧠 **DeepInfra** (Free Tier)

### ✅ Advantages:
- **Free tier**: 10M tokens/month
- **Video models**: LLaMA Vision, CLIP
- **Open source** focus
- **Good documentation**

### 📊 Usage:
```python
import requests

response = requests.post(
    "https://api.deepinfra.com/v1/inference/meta-llama/Llama-3.2-90B-Vision-Instruct",
    headers={"Authorization": "Bearer YOUR_TOKEN"},
    json={
        "video": "base64_video_data",
        "prompt": "Analyze this surveillance footage"
    }
)
```

### 💰 Pricing:
- **Free**: 10M tokens/month
- **Enough for**: Several hundred video analyses
- **Good for**: Production testing

### 🔗 Get Started:
- Sign up: https://deepinfra.com/

---

## 5. 🎨 **Stability AI** (Free Credits)

### ✅ Advantages:
- **$3 free credits**
- **Stable Video Diffusion** models
- **Image analysis** free tier

### 📊 Usage:
```python
# Free image analysis (frame-by-frame)
import stability_sdk

# Analyze frames for anomalies
result = stability_sdk.analyze_image(
    image="frame.jpg",
    model="stable-diffusion"
)
```

### 💰 Pricing:
- **Free**: $3 credit
- **Good for**: ~300 frame analyses

---

## 6. 🔥 **Fireworks AI** (Free Trial)

### ✅ Advantages:
- **$1 free credit**
- **Very fast** inference
- **Vision models** available

### 📊 Models:
- LLaMA 3.2 Vision
- CLIP models
- Open source focus

---

## 7. 🆓 **LocalAI** (100% Free, Self-Hosted)

### ✅ BEST FOR PRIVACY & COST:

```bash
# Install LocalAI
curl https://localai.io/install.sh | sh

# Run models locally
localai run llama-vision
```

### ✅ Advantages:
- **Completely free**
- **No rate limits**
- **No internet needed**
- **Privacy (local)**

### Models You Can Run:
- LLaMA 3.2 Vision (11B) - Video understanding
- CLIP - Image/video analysis
- YOLO - Object detection
- Custom fine-tuned models

### 💻 Requirements:
- 16GB RAM (8GB for smaller models)
- GPU recommended (RTX 3060+)
- 10-50GB disk space

---

## 📊 Comparison Table

| Service | Free Amount | Rate Limit | Video Support | Best For |
|---------|-------------|------------|---------------|----------|
| **Hugging Face** | Unlimited | Fair use | ✅ Yes | **RECOMMENDED** |
| **Replicate** | $5 credit | Pay-per-use | ✅ Yes | Testing |
| **Together AI** | $25 credit | 100 RPM | ✅ Yes | Development |
| **DeepInfra** | 10M tokens | 60 RPM | ✅ Yes | Production test |
| **LocalAI** | Unlimited | None | ✅ Yes | **Privacy/Cost** |
| **Gemini** | Limited | 15 RPM | ✅ Yes | Advanced NLP |

---

## 🎯 Best Strategy for Your Project

### **Recommended Approach:**

```
PRIMARY: YOLO + Real Video Patterns (Local)
├── ✅ Free forever
├── ✅ Fast (9-10 FPS)
├── ✅ No API calls
└── ✅ Best for real-time

SECONDARY: Hugging Face API (Free)
├── ✅ Verify high-confidence detections
├── ✅ Generate descriptions
├── ✅ Unlimited free usage
└── ✅ Good enough for college project

OPTIONAL: LocalAI (Self-Hosted)
├── ✅ 100% free, no limits
├── ✅ Privacy-focused
├── ✅ Advanced NLP if needed
└── ⚠️ Requires GPU
```

---

## 💻 Implementation: Hybrid with Hugging Face

```python
"""
Enhanced Hybrid Agent with Hugging Face API
Free alternative to paid APIs
"""

from huggingface_hub import InferenceClient
import cv2
import time
from pathlib import Path

class HybridWithHuggingFace:
    def __init__(self, hf_token):
        # Primary: Local YOLO + Patterns (fast, free)
        self.local_agent = EnhancedHybridAgent()
        
        # Secondary: Hugging Face (free verification)
        self.hf_client = InferenceClient(token=hf_token)
        self.video_model = "MCG-NJU/videomae-base-finetuned-kinetics"
        
        # Rate limiting (be nice to free service)
        self.last_api_call = 0
        self.min_interval = 2  # 2 seconds between calls
    
    def detect_with_verification(self, frame, prev_frame=None, video_clip_path=None):
        # 1. Fast local detection
        result = self.local_agent.detect_frame(frame, prev_frame)
        
        # 2. If high confidence + have video clip, verify with HF
        if result['confidence'] > 0.7 and video_clip_path:
            now = time.time()
            if now - self.last_api_call > self.min_interval:
                try:
                    # Use Hugging Face to verify
                    hf_result = self.hf_client.video_classification(
                        video_clip_path,
                        model=self.video_model
                    )
                    
                    result['hf_verification'] = {
                        'predictions': hf_result,
                        'timestamp': now
                    }
                    
                    self.last_api_call = now
                except Exception as e:
                    print(f"HF verification skipped: {e}")
        
        return result
    
    def process_video_with_verification(self, video_path):
        """Process video with periodic HF verification"""
        cap = cv2.VideoCapture(video_path)
        
        frame_count = 0
        prev_frame = None
        clip_buffer = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Local detection every frame
            result = self.local_agent.detect_frame(frame, prev_frame)
            
            # Save to clip buffer
            clip_buffer.append(frame)
            if len(clip_buffer) > 150:  # Keep 5 seconds at 30fps
                clip_buffer.pop(0)
            
            # High confidence? Verify with HF
            if result['confidence'] > 0.7 and len(clip_buffer) == 150:
                # Save clip temporarily
                temp_clip = 'temp_clip.mp4'
                self.save_clip(clip_buffer, temp_clip)
                
                # Verify with Hugging Face
                result = self.detect_with_verification(
                    frame, prev_frame, temp_clip
                )
            
            prev_frame = frame
            frame_count += 1
        
        cap.release()
    
    def save_clip(self, frames, output_path):
        """Save frame buffer as video clip"""
        if not frames:
            return
        
        height, width = frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, 30, (width, height))
        
        for frame in frames:
            out.write(frame)
        
        out.release()

# Usage
agent = HybridWithHuggingFace(hf_token="hf_YOUR_FREE_TOKEN")
agent.process_video_with_verification("test.mp4")
```

---

## 🎓 For Your 10-Day College Project

### **Priority Recommendation:**

**1. PRIMARY SYSTEM (Must Have):**
```
✅ YOLO + Real Video Patterns
   - Learn from Kaggle videos
   - Process test.mp4
   - Show accurate detection
   - Cost: $0
   - Time: 2-3 hours setup
```

**2. DEMO ENHANCEMENT (Nice to Have):**
```
✅ Add Hugging Face Verification
   - Free API, no limits
   - Show AI-powered verification
   - Generate event descriptions
   - Cost: $0
   - Time: 1 hour integration
```

**3. PRESENTATION POINTS:**
```
✅ "Hybrid AI System":
   - Local YOLO (fast detection)
   - Pattern learning (domain knowledge)
   - Cloud AI verification (Hugging Face)
   - Zero API costs
   
✅ "Scalable Architecture":
   - Primary: Local (fast, free)
   - Secondary: API (verification)
   - Can switch APIs easily
```

---

## 📁 Files to Create

Would you like me to create:

1. ✅ **huggingface_agent.py** - Free Hugging Face integration
2. ✅ **hybrid_with_hf.py** - YOLO + Patterns + HF verification
3. ✅ **localai_setup.md** - Self-host AI models guide
4. ℹ️ **api_comparison.py** - Test all free APIs

Which would help you most? 🚀

---

## 🎯 Bottom Line

**For your project:**
1. ✅ Use **YOLO + Real Patterns** as main system (free, fast, accurate)
2. ✅ Add **Hugging Face API** for demo "wow factor" (free, unlimited)
3. ⚠️ Skip Gemini (rate limits kill it)
4. 💡 Mention "scalable to LocalAI for enterprise" in presentation

**This gives you:**
- Real-time detection ✅
- Zero cost ✅
- AI-powered verification ✅
- Impressive demo ✅
- Complete in 10 days ✅
