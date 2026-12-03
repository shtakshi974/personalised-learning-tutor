# 🚀 AI Agentic Learning Platform with Mock Interview System

**A comprehensive AI-powered learning platform with mock interview capabilities using OpenCV and GPT-4o Mini**

## ✨ Features

### 🎓 Learning Platform
- **AI-Generated Roadmaps**: Personalized learning paths based on your subject and level
- **Dynamic Content Generation**: Comprehensive study materials created by AI agents
- **Interactive Quizzes**: Auto-generated assessments with instant feedback
- **Flashcards**: Key concept summaries for quick revision

### 💬 AI Teacher Assistant
- **24/7 Learning Support**: Chat with AI teacher for explanations and guidance
- **Study Tips**: Get personalized study strategies
- **Exam Preparation**: Receive targeted exam prep advice

### 🎥 Video Learning Hub
- **AI-Curated Videos**: Automatically find best YouTube educational content
- **Level-Based Recommendations**: Content matched to your skill level
- **Multiple Topics**: Support for programming, data science, web dev, and more

### 🎤 Mock Interview System (NEW!)

#### **Voice-Enabled Interview Experience** 🎙️
- **Speech-to-Text Recording**: Answer questions by voice instead of typing
  - 🎤 One-click voice recording
  - 📝 Live transcription display
  - ✏️ Editable transcription before submission
  - ⚡ 50-70% faster than typing
  - 🎯 More realistic interview experience

- **Technical Interviews**: Role-specific technical questions for:
  - 🐍 Python Developer
  - 🌐 Web Developer
  - 📊 Data Scientist
  - 🤖 Machine Learning Engineer
  - ⚙️ DevOps Engineer
  - 💻 Full Stack Developer
  - 🔧 Backend Developer
  - 🎨 Frontend Developer

- **HR Interviews**: Behavioral and soft skills assessment
  - Communication skills evaluation
  - Cultural fit assessment
  - Career goals analysis
  - Problem-solving approach

- **OpenCV Camera Monitoring**: Real-time behavior analysis
  - 📹 Face detection with live feedback
  - 👁️ Eye contact tracking
  - 📐 Posture analysis
  - 🎯 Attention monitoring
  - 🤖 Auto-shutdown after interview completion

- **AI-Powered Evaluation**: GPT-5 Mini analysis of answers
  - Content completeness scoring (0-10)
  - Technical accuracy assessment (0-10)
  - Communication clarity evaluation (0-10)
  - Problem-solving approach analysis (0-10)
  - Presentation skills rating (0-10)

- **Comprehensive Reports**: Detailed feedback after interview
  - Overall score and performance rating
  - Question-by-question breakdown
  - Strengths and improvement areas
  - Ideal answer comparisons
  - Downloadable report

### 📊 Analytics Dashboard
- **Performance Tracking**: Monitor your learning progress
- **Quiz History**: Track all quiz attempts and scores
- **Study Time Logs**: See time spent on each topic
- **Achievement System**: Earn badges and achievements
- **AI Insights**: Get personalized learning recommendations

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- Webcam (for mock interview feature)
- OpenAI API key

### Setup Instructions

1. **Clone or download the repository**
```bash
cd learning-platform
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**

Create a `.env` file in the project root:
```env
OPENAI_API_KEY="your-openai-api-key-here"
YOUTUBE_API_KEY="your-youtube-api-key-here"  # Optional
```

4. **Run the application**
```bash
streamlit run app.py
```

5. **Access the platform**
Open your browser and navigate to: `http://localhost:8501`

## 📖 Usage Guide

### Starting a Learning Session

1. **Choose Your Subject**: Enter any topic you want to learn (e.g., "Python Programming", "Machine Learning")
2. **Select Level**: Choose your current skill level (Beginner, Intermediate, Advanced, Expert)
3. **Pick Language**: Select your preferred language (English, Hindi, Spanish, etc.)
4. **Generate Roadmap**: AI creates a personalized learning path
5. **Study Content**: Review AI-generated comprehensive study materials
6. **Take Quiz**: Test your knowledge with dynamic questions
7. **Get Feedback**: Receive personalized feedback and recommendations

### Using Mock Interview Feature

1. **Navigate to Mock Interview**: Click "🎤 Mock Interview" in the sidebar
2. **Choose Interview Type**: 
   - Select "Technical Interview" for role-specific technical questions
   - Select "HR Interview" for behavioral questions
3. **Select Role** (for technical): Choose your target role
4. **Set Number of Questions**: Choose 3-10 questions
5. **Start Interview**: Begin your mock interview session
6. **Enable Camera** (optional): Activate OpenCV monitoring for behavior analysis
7. **Answer Questions**: Type detailed answers for each question
8. **Submit Answers**: AI analyzes your responses in real-time
9. **Review Report**: Get comprehensive feedback with scores and recommendations

### Using AI Teacher Chat

1. **Navigate to AI Teacher**: Click "💬 AI Teacher Chat" in the sidebar
2. **Ask Questions**: Type any learning-related question
3. **Get Explanations**: Receive detailed explanations from AI teacher
4. **Quick Actions**: Use quick action buttons for common requests

### Exploring Video Content

1. **Navigate to Video Learning**: Click "🎥 Video Learning" in the sidebar
2. **Enter Subject**: Type the topic you want to learn
3. **Select Level**: Choose your skill level
4. **Browse Videos**: AI finds and displays relevant educational videos
5. **Watch & Learn**: Click to watch videos directly in the platform

### Tracking Progress

1. **Navigate to Analytics**: Click "📊 Analytics Dashboard" in the sidebar
2. **View Metrics**: See study time, quiz scores, and achievements
3. **Check Insights**: Read AI-generated learning recommendations
4. **Track Streaks**: Monitor your study consistency

## 🤖 AI Models Used

- **GPT-4o Mini**: Main model for interview evaluation and content generation
  - Fast response times
  - Cost-effective for free tier users
  - High-quality analysis and feedback

- **LangGraph Agents**: Multi-agent workflow for learning content
  - Roadmap Generator Agent
  - Content Generator Agent
  - Quiz Generator Agent
  - Feedback Agent

- **OpenCV**: Computer vision for interview monitoring
  - Face detection using Haar Cascades
  - Eye contact tracking
  - Posture analysis

## 🎯 Interview Scoring Criteria

Each interview answer is evaluated on:

1. **Content Completeness (0-10)**: Coverage of expected topics
2. **Technical Accuracy (0-10)**: Correctness of technical information (for technical interviews)
3. **Communication Clarity (0-10)**: Clear and organized expression
4. **Problem-Solving Approach (0-10)**: Logical thinking and methodology
5. **Presentation (0-10)**: Confidence and professional demeanor

**Overall Performance Ratings:**
- **90-100%**: Excellent - Highly recommended
- **75-89%**: Good - Recommended with minor improvements
- **60-74%**: Average - Needs improvement
- **Below 60%**: Needs Improvement - Additional training recommended

## 📁 Project Structure

```
learning-platform/
├── app.py                  # Main Streamlit application
├── agents.py              # LangGraph agents for learning workflow
├── interview_agent.py     # Mock interview system with OpenCV
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (API keys)
└── README.md             # This file
```

## 🔧 Configuration

### OpenAI API Key
Get your API key from [OpenAI Platform](https://platform.openai.com/)

### YouTube API Key (Optional)
Get your API key from [Google Cloud Console](https://console.cloud.google.com/)

### Camera Settings
The mock interview system uses your default webcam. Ensure:
- Webcam is connected and working
- Browser has camera permissions
- Good lighting for better face detection

## 🚀 Advanced Features

### Custom Question Generation
The interview system generates questions based on:
- **Technical Interviews**: Role-specific technical concepts, best practices, and implementation details
- **HR Interviews**: Behavioral questions using STAR method, cultural fit assessment

### Behavior Analysis
OpenCV monitors:
- **Face Detection**: Ensures candidate is present and visible
- **Eye Contact**: Tracks if candidate maintains eye contact
- **Posture**: Analyzes body position and confidence
- **Attention**: Monitors engagement and focus

### AI Feedback
GPT-4o Mini provides:
- **Detailed Analysis**: Comprehensive evaluation of each answer
- **Strengths**: What you did well
- **Improvements**: Areas to focus on
- **Ideal Answers**: What a perfect answer would include
- **Overall Recommendations**: Next steps for improvement

## 🎓 Learning Best Practices

1. **Consistent Practice**: Use the platform regularly for better retention
2. **Complete Roadmaps**: Follow the AI-generated learning paths
3. **Take Quizzes**: Test yourself frequently to identify gaps
4. **Mock Interviews**: Practice interviews before real ones
5. **Review Feedback**: Carefully read AI feedback and implement suggestions
6. **Track Progress**: Use analytics to monitor your improvement

## 🤝 Support & Troubleshooting

### Common Issues

**Camera not working:**
- Check browser permissions
- Ensure webcam is properly connected
- Try refreshing the page

**API Errors:**
- Verify your OpenAI API key is correct
- Check API usage limits
- Ensure internet connection is stable

**Slow Performance:**
- Check internet speed
- Close unnecessary browser tabs
- Reduce number of interview questions

## 📝 License

This project is created for educational purposes.

## 🌟 Future Enhancements

- [ ] Voice-based interview option
- [ ] Video recording of interview sessions
- [ ] More granular behavior analysis
- [ ] Peer-to-peer mock interviews
- [ ] Industry-specific question banks
- [ ] Resume analysis and feedback
- [ ] Interview preparation courses
- [ ] Mock interview leaderboards

## 👨‍💻 Credits

Built with:
- **Streamlit**: Web framework
- **OpenAI**: AI models
- **LangGraph**: Agent orchestration
- **OpenCV**: Computer vision
- **Python**: Core programming language

---

**Made with ❤️ for learners and job seekers**

*Start your learning journey and ace your interviews with AI-powered assistance!*
