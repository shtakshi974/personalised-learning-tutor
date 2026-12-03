# 🚀 Personalized Learning Tutor
### AI Agentic Learning Platform with Mock Interview System

An AI-powered learning platform designed to provide personalized education, interactive study materials, and AI-based mock interview practice in one place.

## ✨ Features

### 🎓 Personalized Learning Platform
- AI-generated learning roadmaps based on subject and skill level.
- Dynamic study material generation.
- Interactive quizzes with instant feedback.
- Flashcards for quick revision.

### 💬 AI Teacher Assistant
- Get instant answers to learning-related questions.
- Understand complex topics through AI-generated explanations.
- Receive personalized study tips and exam preparation guidance.

### 🎥 Video Learning Hub
- Discover educational YouTube videos.
- Get recommendations based on topics and skill levels.
- Explore programming, data science, web development, and more.

### 🎤 AI Mock Interview System
- Technical and HR interview practice.
- Role-specific questions for different job profiles.
- Voice-based answer recording and transcription.
- AI-powered evaluation of interview responses.
- OpenCV-based face detection and behaviour monitoring.
- Detailed performance reports with scores, strengths, and improvement suggestions.

**Supported Technical Roles:**
- Python Developer
- Web Developer
- Data Scientist
- Machine Learning Engineer
- DevOps Engineer
- Full Stack Developer
- Backend Developer
- Frontend Developer

### 📊 Analytics Dashboard
- Track learning progress.
- Monitor quiz scores and study time.
- View achievements and learning statistics.
- Get AI-generated improvement recommendations.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application development |
| OpenAI GPT-4o Mini | AI content generation and evaluation |
| LangGraph | Multi-agent workflow management |
| OpenCV | Face detection and interview monitoring |
| YouTube Data API | Educational video recommendations |

## 🤖 AI Agent Architecture

The project uses LangGraph to coordinate multiple AI agents:

- **Roadmap Generator Agent:** Creates personalized learning paths.
- **Content Generator Agent:** Generates study materials.
- **Quiz Generator Agent:** Creates interactive quizzes.
- **Feedback Agent:** Provides performance feedback.

The mock interview system uses AI to generate questions and evaluate candidate responses.

## 📁 Project Structure

```text
learning-platform/
│
├── app.py
├── agents.py
├── interview_agent.py
├── requirements.txt
├── .env
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
cd learning-platform
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Keys

Create a `.env` file in the project root directory.

```env
OPENAI_API_KEY=your-openai-api-key
YOUTUBE_API_KEY=your-youtube-api-key
```

*Note: YouTube API key is optional.*

### 4. Run the Application

```bash
streamlit run app.py
```

### 5. Open in Browser

Visit:

```text
http://localhost:8501
```

## 📖 How to Use

1. Select a subject you want to learn.
2. Choose your current skill level.
3. Select your preferred language.
4. Generate a personalized learning roadmap.
5. Explore AI-generated study materials.
6. Practice using quizzes and flashcards.
7. Ask questions through the AI Teacher Assistant.
8. Explore recommended educational videos.
9. Practice technical or HR interviews.
10. Review your performance through the Analytics Dashboard.

## 🎯 Interview Evaluation Criteria

The AI evaluates interview responses based on:

- Content Completeness
- Technical Accuracy
- Communication Clarity
- Problem-Solving Approach
- Presentation Skills

Users receive detailed feedback, performance scores, strengths, and areas for improvement.

## 🚀 Future Enhancements

- Video recording of mock interview sessions.
- More advanced behaviour analysis.
- Peer-to-peer mock interviews.
- Industry-specific interview question banks.
- AI-based resume analysis and feedback.
- Structured interview preparation courses.
- Mock interview leaderboards.

## 🎓 Project Objective

The main objective of this project is to make learning more personalized, interactive, and accessible while helping students improve their technical knowledge, communication skills, and interview confidence through AI-powered assistance.

## 👩‍💻 Built With

- Python
- Streamlit
- OpenAI API
- LangGraph
- OpenCV
- YouTube Data API

---

**Made with ❤️ for learners and job seekers.**

*Learn smarter. Practice better. Prepare for success!*
