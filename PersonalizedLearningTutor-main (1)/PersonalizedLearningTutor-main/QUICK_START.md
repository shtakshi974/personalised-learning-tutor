# 🚀 Quick Start Guide - Voice-Enabled Mock Interview

## Prerequisites
- ✅ Python 3.13.5 installed
- ✅ Virtual environment activated
- ✅ Microphone connected and working
- ✅ OpenAI API key configured

## Installation Steps

### 1. Activate Virtual Environment
```bash
# Windows
cd d:\Downloads\learning-platform\learning-platform
.venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

**New packages installed**:
- `SpeechRecognition>=3.10.0` - Speech recognition engine
- `pyaudio>=0.2.14` - Microphone audio input
- `streamlit-webrtc>=0.47.0` - Web audio streaming

### 3. Configure Microphone Permissions
- **Windows**: Settings → Privacy → Microphone → Allow apps
- **Browser**: Allow microphone access when prompted
- **Test**: Run `python -c "import pyaudio; pyaudio.PyAudio()"`

### 4. Run the Application
```bash
streamlit run app.py
```

The app will open at: `http://localhost:8501`

## 🎤 Testing Voice Recording

### Quick Test:
1. Go to "Mock Interview" section
2. Select any interview type
3. Click "Start Interview"
4. Click "🎤 Record Answer"
5. Speak: "This is a test"
6. Check if transcription appears

### If Recording Fails:
```bash
# Test microphone
python -c "import speech_recognition as sr; r = sr.Recognizer(); print('Microphone test passed!')"
```

## 🎯 Usage Flow

```
1. Start Interview
   ↓
2. Start Camera (optional)
   ↓
3. Read Question
   ↓
4. Click "Record Answer"
   ↓
5. Speak your answer (max 30 seconds)
   ↓
6. Review transcription
   ↓
7. Edit if needed
   ↓
8. Submit Answer
   ↓
9. Repeat for all questions
   ↓
10. View Final Report (camera auto-closes)
```

## 🔧 Troubleshooting

### Microphone Issues
```bash
# Check if PyAudio is installed correctly
python -c "import pyaudio; p = pyaudio.PyAudio(); print(f'Found {p.get_device_count()} audio devices')"

# List all microphones
python -c "import speech_recognition as sr; print(sr.Microphone.list_microphone_names())"
```

### Speech Recognition Issues
- Ensure internet connection (Google Speech API requires it)
- Speak clearly in English
- Reduce background noise
- Use a good quality microphone

### Camera Issues
- Press 'q' in camera window to close manually
- Camera auto-closes when interview completes
- Restart app if camera freezes

## 📁 Project Structure

```
learning-platform/
├── app.py                          # Main Streamlit application
├── interview_agent.py              # Interview + Speech logic
├── agents.py                       # LangGraph agents
├── requirements.txt                # Dependencies
├── .env                           # API keys (create this)
├── SPEECH_TO_TEXT_GUIDE.md        # Complete feature guide
├── QUICK_START.md                 # This file
└── .venv/                         # Virtual environment
```

## 🔑 Environment Variables

Create `.env` file:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

## ✅ Verification Checklist

Before starting interview:
- [ ] Virtual environment activated
- [ ] All packages installed (`pip list | grep -i speech`)
- [ ] Microphone connected and working
- [ ] Camera connected (optional)
- [ ] Browser microphone permissions granted
- [ ] OpenAI API key configured
- [ ] Streamlit app running

## 🎓 Example Commands

### Start Application
```bash
cd d:\Downloads\learning-platform\learning-platform
.venv\Scripts\activate
streamlit run app.py
```

### Update Dependencies
```bash
pip install --upgrade -r requirements.txt
```

### Test Speech Recognition
```python
import speech_recognition as sr

recognizer = sr.Recognizer()
with sr.Microphone() as source:
    print("Speak something...")
    audio = recognizer.listen(source, timeout=5)
    text = recognizer.recognize_google(audio)
    print(f"You said: {text}")
```

### Test Camera
```python
import cv2

cap = cv2.VideoCapture(0)
if cap.isOpened():
    print("Camera working!")
    cap.release()
else:
    print("Camera not found!")
```

## 📊 Performance Tips

### For Best Voice Recognition:
1. Use a headset microphone (reduces echo)
2. Close to microphone (12-18 inches)
3. Quiet room (no background noise)
4. Normal speaking pace
5. Clear pronunciation

### For Best Camera Analysis:
1. Good lighting (face well-lit)
2. Camera at eye level
3. Look at camera during recording
4. Sit upright (good posture)
5. Stable position (don't move around)

## 🆘 Common Errors & Solutions

### Error: "No module named 'speech_recognition'"
**Solution**: `pip install SpeechRecognition`

### Error: "No module named 'pyaudio'"
**Solution**: `pip install pyaudio`

### Error: "Could not open camera"
**Solution**: 
- Check if camera is connected
- Close other apps using camera
- Restart application

### Error: "API request error"
**Solution**:
- Check internet connection
- Verify OpenAI API key in `.env`
- Check API quota/credits

### Error: "Microphone permission denied"
**Solution**:
- Allow microphone in browser settings
- Check Windows privacy settings
- Restart browser

## 🎉 Ready to Start!

Everything is set up! Now:
1. Run `streamlit run app.py`
2. Navigate to "Mock Interview"
3. Start your first voice-powered interview
4. Practice and improve!

**Happy Interviewing!** 🚀🎤

---

For detailed feature documentation, see: `SPEECH_TO_TEXT_GUIDE.md`
