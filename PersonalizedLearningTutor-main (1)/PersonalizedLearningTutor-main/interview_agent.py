# interview_agent.py - Mock Interview System with OpenCV Integration

import os
import cv2
import time
import json
import base64
import numpy as np
import speech_recognition as sr
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from openai import OpenAI
from dotenv import load_dotenv
import threading

load_dotenv()

class InterviewAgent:
    """AI-powered interview agent with computer vision monitoring"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-5-mini-2025-08-07"  # Using GPT-5 mini model
        
        # Interview types
        self.interview_types = {
            'technical': 'Technical Interview',
            'hr': 'HR Interview'
        }
        
        # Technical roles
        self.technical_roles = {
            'python_developer': 'Python Developer',
            'web_developer': 'Web Developer',
            'data_scientist': 'Data Scientist',
            'machine_learning': 'Machine Learning Engineer',
            'devops': 'DevOps Engineer',
            'fullstack': 'Full Stack Developer',
            'backend': 'Backend Developer',
            'frontend': 'Frontend Developer'
        }
        
    def generate_interview_questions(self, interview_type: str, role: str = None, num_questions: int = 5) -> List[Dict]:
        """Generate interview questions based on type and role"""
        
        # Use fallback questions directly for faster loading
        # You can enable API generation by setting use_api=True if needed
        use_api = False  # Set to True to use GPT for question generation
        
        if not use_api:
            return self._get_fallback_questions(interview_type, role, num_questions)
        
        if interview_type == 'technical':
            system_prompt = f"""You are an expert technical interviewer for {role} position. 
Generate {num_questions} technical interview questions that test:
- Core technical knowledge
- Problem-solving abilities
- Practical implementation skills
- Best practices and design patterns

Return questions in JSON format:
[
    {{
        "question": "question text",
        "difficulty": "easy/medium/hard",
        "topic": "topic name",
        "expected_points": ["point 1", "point 2", "point 3"]
    }}
]"""
        else:  # HR Interview
            system_prompt = f"""You are an expert HR interviewer. 
Generate {num_questions} behavioral and HR interview questions that assess:
- Communication skills
- Cultural fit
- Work ethics
- Career goals
- Problem-solving approach
- Team collaboration

Return questions in JSON format:
[
    {{
        "question": "question text",
        "difficulty": "easy/medium/hard",
        "topic": "topic name",
        "expected_points": ["point 1", "point 2", "point 3"]
    }}
]"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Generate {num_questions} interview questions"}
                ],
                # temperature=0.7
            )
            
            content = response.choices[0].message.content
            # Extract JSON from response
            import re
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                questions = json.loads(json_match.group())
                return questions
            else:
                return self._get_fallback_questions(interview_type, role, num_questions)
                
        except Exception as e:
            print(f"Error generating questions: {e}")
            return self._get_fallback_questions(interview_type, role, num_questions)
    
    def _get_fallback_questions(self, interview_type: str, role: str, num_questions: int) -> List[Dict]:
        """Fallback questions if API fails"""
        
        if interview_type == 'technical':
            technical_questions = {
                'python_developer': [
                    {
                        "question": "Explain the difference between list and tuple in Python. When would you use each?",
                        "difficulty": "easy",
                        "topic": "Python Basics",
                        "expected_points": ["Mutability", "Performance", "Use cases", "Memory"]
                    },
                    {
                        "question": "What are decorators in Python? Provide an example and explain their use case.",
                        "difficulty": "medium",
                        "topic": "Advanced Python",
                        "expected_points": ["Function wrapping", "Syntax", "Common uses", "Example"]
                    },
                    {
                        "question": "Explain Python's GIL and how it affects multi-threading. How would you handle CPU-intensive tasks?",
                        "difficulty": "hard",
                        "topic": "Concurrency",
                        "expected_points": ["GIL explanation", "Impact", "Solutions", "Multiprocessing"]
                    }
                ],
                'web_developer': [
                    {
                        "question": "Explain the difference between GET and POST HTTP methods.",
                        "difficulty": "easy",
                        "topic": "HTTP Basics",
                        "expected_points": ["Purpose", "Data handling", "Security", "Use cases"]
                    },
                    {
                        "question": "What is RESTful API? Explain REST principles and best practices.",
                        "difficulty": "medium",
                        "topic": "API Design",
                        "expected_points": ["REST principles", "HTTP methods", "Stateless", "Resource naming"]
                    },
                    {
                        "question": "How would you optimize a web application's loading time?",
                        "difficulty": "hard",
                        "topic": "Performance",
                        "expected_points": ["Caching", "Minification", "CDN", "Lazy loading"]
                    }
                ],
                'data_scientist': [
                    {
                        "question": "What is the difference between supervised and unsupervised learning?",
                        "difficulty": "easy",
                        "topic": "ML Fundamentals",
                        "expected_points": ["Labeled data", "Algorithms", "Use cases", "Examples"]
                    },
                    {
                        "question": "Explain overfitting and underfitting. How do you prevent them?",
                        "difficulty": "medium",
                        "topic": "Model Training",
                        "expected_points": ["Definition", "Detection", "Prevention", "Regularization"]
                    },
                    {
                        "question": "How would you handle imbalanced datasets in classification problems?",
                        "difficulty": "hard",
                        "topic": "Data Processing",
                        "expected_points": ["SMOTE", "Class weights", "Resampling", "Metrics"]
                    }
                ]
            }
            
            return technical_questions.get(role, technical_questions['python_developer'])[:num_questions]
        
        else:  # HR questions
            hr_questions = [
                {
                    "question": "Tell me about yourself and your background.",
                    "difficulty": "easy",
                    "topic": "Introduction",
                    "expected_points": ["Education", "Experience", "Skills", "Goals"]
                },
                {
                    "question": "Why do you want to work for this company?",
                    "difficulty": "easy",
                    "topic": "Motivation",
                    "expected_points": ["Research", "Alignment", "Enthusiasm", "Career fit"]
                },
                {
                    "question": "Describe a challenging project you worked on and how you overcame obstacles.",
                    "difficulty": "medium",
                    "topic": "Problem Solving",
                    "expected_points": ["Context", "Challenge", "Action", "Result"]
                },
                {
                    "question": "How do you handle conflicts with team members?",
                    "difficulty": "medium",
                    "topic": "Teamwork",
                    "expected_points": ["Communication", "Empathy", "Resolution", "Example"]
                },
                {
                    "question": "Where do you see yourself in 5 years?",
                    "difficulty": "easy",
                    "topic": "Career Goals",
                    "expected_points": ["Growth", "Learning", "Leadership", "Company alignment"]
                }
            ]
            
            return hr_questions[:num_questions]
    
    def analyze_answer(self, question: Dict, answer: str, interview_type: str) -> Dict:
        """Analyze candidate's answer using AI"""
        
        system_prompt = f"""You are an expert interview evaluator. Analyze the candidate's answer and provide detailed feedback.

Question: {question['question']}
Expected Points: {', '.join(question['expected_points'])}
Difficulty: {question['difficulty']}

Evaluate based on:
1. Content completeness (0-10)
2. Technical accuracy (0-10) [for technical interviews]
3. Communication clarity (0-10)
4. Problem-solving approach (0-10)
5. Confidence and presentation (0-10)

Return analysis in JSON format:
{{
    "scores": {{
        "content": score,
        "technical": score,
        "communication": score,
        "problem_solving": score,
        "presentation": score
    }},
    "total_score": total,
    "feedback": "detailed feedback",
    "strengths": ["strength 1", "strength 2"],
    "improvements": ["improvement 1", "improvement 2"],
    "ideal_answer": "what an ideal answer would include"
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Candidate's Answer: {answer}"}
                ],
                # temperature=0.3
            )
            
            content = response.choices[0].message.content
            # Extract JSON
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                analysis = json.loads(json_match.group())
                return analysis
            else:
                return self._get_fallback_analysis(answer)
                
        except Exception as e:
            print(f"Error analyzing answer: {e}")
            return self._get_fallback_analysis(answer)
    
    def _get_fallback_analysis(self, answer: str) -> Dict:
        """Fallback analysis if API fails"""
        
        word_count = len(answer.split())
        
        # Simple scoring based on answer length and presence
        if word_count < 20:
            score = 30
            feedback = "Answer is too brief. Provide more detailed explanations."
        elif word_count < 50:
            score = 60
            feedback = "Good attempt, but could be more comprehensive."
        else:
            score = 75
            feedback = "Well-structured answer with good detail."
        
        return {
            "scores": {
                "content": score * 0.2,
                "technical": score * 0.2,
                "communication": score * 0.2,
                "problem_solving": score * 0.2,
                "presentation": score * 0.2
            },
            "total_score": score,
            "feedback": feedback,
            "strengths": ["Clear communication", "Good effort"],
            "improvements": ["Add more technical depth", "Provide specific examples"],
            "ideal_answer": "An ideal answer would include specific examples, technical details, and practical applications."
        }
    
    def analyze_video_behavior(self, frame) -> Dict:
        """Analyze candidate's behavior through video frame"""
        
        try:
            # Face detection
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            analysis = {
                "face_detected": len(faces) > 0,
                "eye_contact": False,
                "posture": "Good",
                "attention": "Focused"
            }
            
            if len(faces) > 0:
                for (x, y, w, h) in faces:
                    roi_gray = gray[y:y+h, x:x+w]
                    eyes = eye_cascade.detectMultiScale(roi_gray)
                    
                    if len(eyes) >= 2:
                        analysis["eye_contact"] = True
                    
                    # Simple posture check based on face position
                    frame_center = frame.shape[1] // 2
                    face_center = x + w // 2
                    
                    if abs(face_center - frame_center) < 50:
                        analysis["posture"] = "Excellent"
                    elif abs(face_center - frame_center) < 100:
                        analysis["posture"] = "Good"
                    else:
                        analysis["posture"] = "Needs Improvement"
            
            return analysis
        except Exception as e:
            print(f"Error in video analysis: {e}")
            return {
                "face_detected": False,
                "eye_contact": False,
                "posture": "Unknown",
                "attention": "Unknown"
            }
    
    def start_camera_window(self):
        """Start camera in separate OpenCV window"""
        try:
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                print("Error: Could not open camera")
                return None
            
            # Set camera properties
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            return cap
        except Exception as e:
            print(f"Error starting camera: {e}")
            return None
    
    def record_audio(self, duration: int = 10) -> Optional[sr.AudioData]:
        """Record audio from microphone
        
        Args:
            duration: Maximum recording duration in seconds (default: 10)
            
        Returns:
            AudioData object or None if error
        """
        recognizer = sr.Recognizer()
        
        # Adjust settings for better pause handling
        recognizer.pause_threshold = 2.0  # Allow 2 seconds of silence before considering phrase complete
        recognizer.phrase_threshold = 0.3  # Minimum length of phrase
        recognizer.non_speaking_duration = 1.0  # How long to wait before considering silence
        
        try:
            with sr.Microphone() as source:
                print("🎤 Adjusting for ambient noise... Please wait.")
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print(f"🎤 Recording started... Speak now (max {duration} seconds)")
                
                # Record audio with proper timeout handling
                # timeout = None means wait indefinitely for speech to start
                # phrase_time_limit = duration means maximum recording time
                audio_data = recognizer.listen(
                    source, 
                    timeout=10,  # Wait up to 10 seconds for speech to start
                    phrase_time_limit=duration  # Maximum duration of recording
                )
                print("✅ Recording completed!")
                
                return audio_data
        except sr.WaitTimeoutError:
            print("⏱️ Recording timeout - no speech detected in 10 seconds")
            return None
        except Exception as e:
            print(f"❌ Error recording audio: {e}")
            return None
    
    def transcribe_audio(self, audio_data: sr.AudioData, method: str = "google") -> Dict:
        """Transcribe audio to text using various methods
        
        Args:
            audio_data: AudioData object from record_audio()
            method: Transcription method - "google", "whisper", "sphinx" (default: "google")
            
        Returns:
            Dictionary with transcription result and metadata
        """
        if audio_data is None:
            return {
                "success": False,
                "text": "",
                "error": "No audio data provided",
                "method": method
            }
        
        recognizer = sr.Recognizer()
        
        try:
            if method == "google":
                # Using Google Speech Recognition (free, requires internet)
                print("🔄 Transcribing with Google Speech Recognition...")
                text = recognizer.recognize_google(audio_data)
                
            elif method == "whisper":
                # Using OpenAI Whisper (requires openai-whisper library)
                print("🔄 Transcribing with OpenAI Whisper...")
                text = recognizer.recognize_whisper(audio_data)
                
            elif method == "sphinx":
                # Using CMU Sphinx (offline, less accurate)
                print("🔄 Transcribing with CMU Sphinx...")
                text = recognizer.recognize_sphinx(audio_data)
                
            else:
                return {
                    "success": False,
                    "text": "",
                    "error": f"Unknown transcription method: {method}",
                    "method": method
                }
            
            print(f"✅ Transcription successful: {text}")
            return {
                "success": True,
                "text": text,
                "error": None,
                "method": method
            }
            
        except sr.UnknownValueError:
            error_msg = "Could not understand audio - please speak clearly"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "text": "",
                "error": error_msg,
                "method": method
            }
        except sr.RequestError as e:
            error_msg = f"API request error: {e}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "text": "",
                "error": error_msg,
                "method": method
            }
        except Exception as e:
            error_msg = f"Transcription error: {e}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "text": "",
                "error": error_msg,
                "method": method
            }
    
    def record_and_transcribe(self, duration: int = 10, method: str = "google") -> Dict:
        """Convenience method to record and transcribe in one call
        
        Args:
            duration: Maximum recording duration in seconds
            method: Transcription method to use
            
        Returns:
            Dictionary with transcription result
        """
        audio_data = self.record_audio(duration)
        return self.transcribe_audio(audio_data, method)
    
    def show_camera_feed(self, cap):
        """Display camera feed in OpenCV window"""
        try:
            ret, frame = cap.read()
            if ret:
                # Analyze behavior
                behavior = self.analyze_video_behavior(frame)
                
                # Draw analysis on frame
                # Face detection rectangle
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.3, 5)
                
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Display behavior info
                cv2.putText(frame, f"Face: {'Detected' if behavior['face_detected'] else 'Not Detected'}", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Eye Contact: {'Yes' if behavior['eye_contact'] else 'No'}", 
                           (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Posture: {behavior['posture']}", 
                           (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Attention: {behavior['attention']}", 
                           (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                cv2.imshow('Interview Camera Monitor', frame)
                
                return behavior
            return None
        except Exception as e:
            print(f"Error showing camera feed: {e}")
            return None
    
    def generate_final_report(self, interview_data: Dict) -> Dict:
        """Generate comprehensive interview report"""
        
        total_questions = len(interview_data['questions'])
        total_score = sum([q.get('analysis', {}).get('total_score', 0) for q in interview_data['questions']])
        average_score = total_score / total_questions if total_questions > 0 else 0
        
        # Categorize performance
        if average_score >= 80:
            performance = "Excellent"
            recommendation = "Strong candidate - Highly recommended for next round"
        elif average_score >= 70:
            performance = "Good"
            recommendation = "Good candidate - Recommended with minor improvements"
        elif average_score >= 60:
            performance = "Average"
            recommendation = "Average candidate - Consider for further evaluation"
        else:
            performance = "Needs Improvement"
            recommendation = "Needs significant improvement - Additional training recommended"
        
        # Aggregate strengths and improvements
        all_strengths = []
        all_improvements = []
        
        for q in interview_data['questions']:
            analysis = q.get('analysis', {})
            all_strengths.extend(analysis.get('strengths', []))
            all_improvements.extend(analysis.get('improvements', []))
        
        # Remove duplicates
        unique_strengths = list(set(all_strengths))[:5]
        unique_improvements = list(set(all_improvements))[:5]
        
        report = {
            "interview_type": interview_data['interview_type'],
            "role": interview_data.get('role', 'N/A'),
            "date": interview_data['timestamp'],
            "total_questions": total_questions,
            "average_score": round(average_score, 2),
            "performance": performance,
            "recommendation": recommendation,
            "strengths": unique_strengths,
            "improvements": unique_improvements,
            "detailed_scores": {
                "content": round(sum([q.get('analysis', {}).get('scores', {}).get('content', 0) for q in interview_data['questions']]) / total_questions, 2),
                "technical": round(sum([q.get('analysis', {}).get('scores', {}).get('technical', 0) for q in interview_data['questions']]) / total_questions, 2),
                "communication": round(sum([q.get('analysis', {}).get('scores', {}).get('communication', 0) for q in interview_data['questions']]) / total_questions, 2),
                "problem_solving": round(sum([q.get('analysis', {}).get('scores', {}).get('problem_solving', 0) for q in interview_data['questions']]) / total_questions, 2),
                "presentation": round(sum([q.get('analysis', {}).get('scores', {}).get('presentation', 0) for q in interview_data['questions']]) / total_questions, 2)
            },
            "behavior_analysis": interview_data.get('behavior_stats', {})
        }
        
        return report


class InterviewSession:
    """Manage interview session state"""
    
    def __init__(self, interview_type: str, role: str = None):
        self.interview_type = interview_type
        self.role = role
        self.agent = InterviewAgent()
        self.questions = []
        self.current_question_index = 0
        self.answers = []
        self.behavior_stats = {
            "face_detected_count": 0,
            "eye_contact_count": 0,
            "total_frames": 0
        }
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.start_time = time.time()
        self.camera_capture = None
        self.camera_active = False
        
        # Speech recognition attributes
        self.is_recording = False
        self.current_transcription = ""
        self.recording_thread = None
    
    def initialize_questions(self, num_questions: int = 5):
        """Initialize interview questions"""
        self.questions = self.agent.generate_interview_questions(
            self.interview_type,
            self.role,
            num_questions
        )
    
    def get_current_question(self) -> Dict:
        """Get current question"""
        if self.current_question_index < len(self.questions):
            return self.questions[self.current_question_index]
        return None
    
    def submit_answer(self, answer: str):
        """Submit answer for current question"""
        current_q = self.get_current_question()
        if current_q:
            # Analyze answer
            analysis = self.agent.analyze_answer(
                current_q,
                answer,
                self.interview_type
            )
            
            self.questions[self.current_question_index]['answer'] = answer
            self.questions[self.current_question_index]['analysis'] = analysis
            
            self.current_question_index += 1
    
    def update_behavior_stats(self, behavior_data: Dict):
        """Update behavior statistics"""
        self.behavior_stats["total_frames"] += 1
        if behavior_data.get("face_detected"):
            self.behavior_stats["face_detected_count"] += 1
        if behavior_data.get("eye_contact"):
            self.behavior_stats["eye_contact_count"] += 1
    
    def get_progress(self) -> Dict:
        """Get interview progress"""
        return {
            "current": self.current_question_index,
            "total": len(self.questions),
            "percentage": (self.current_question_index / len(self.questions) * 100) if len(self.questions) > 0 else 0
        }
    
    def is_completed(self) -> bool:
        """Check if interview is completed"""
        return self.current_question_index >= len(self.questions)
    
    def get_final_report(self) -> Dict:
        """Get final interview report"""
        duration = time.time() - self.start_time
        
        interview_data = {
            "interview_type": self.interview_type,
            "role": self.role,
            "questions": self.questions,
            "timestamp": self.timestamp,
            "duration": duration,
            "behavior_stats": self.behavior_stats
        }
        
        return self.agent.generate_final_report(interview_data)
    
    def start_camera(self):
        """Start camera in separate window"""
        if not self.camera_active:
            self.camera_capture = self.agent.start_camera_window()
            if self.camera_capture:
                self.camera_active = True
                return True
        return False
    
    def update_camera(self):
        """Update camera feed and get behavior analysis"""
        if self.camera_active and self.camera_capture:
            behavior = self.agent.show_camera_feed(self.camera_capture)
            if behavior:
                self.update_behavior_stats(behavior)
            
            # Check if window is closed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                self.stop_camera()
            
            return behavior
        return None
    
    def stop_camera(self):
        """Stop camera and close window"""
        if self.camera_capture:
            self.camera_capture.release()
            cv2.destroyAllWindows()
            self.camera_active = False
            self.camera_capture = None
    
    def start_voice_recording(self, duration: int = 10, method: str = "google"):
        """Start voice recording in background thread
        
        Args:
            duration: Maximum recording duration in seconds
            method: Transcription method to use
        """
        if self.is_recording:
            return {"success": False, "message": "Already recording"}
        
        def record_thread():
            self.is_recording = True
            result = self.agent.record_and_transcribe(duration, method)
            self.is_recording = False
            
            if result['success']:
                self.current_transcription = result['text']
            else:
                self.current_transcription = f"[Error: {result['error']}]"
        
        self.recording_thread = threading.Thread(target=record_thread)
        self.recording_thread.start()
        
        return {"success": True, "message": "Recording started"}
    
    def get_transcription(self) -> str:
        """Get current transcription text"""
        return self.current_transcription
    
    def is_recording_active(self) -> bool:
        """Check if recording is in progress"""
        return self.is_recording
    
    def wait_for_recording(self):
        """Wait for recording thread to complete"""
        if self.recording_thread and self.recording_thread.is_alive():
            self.recording_thread.join()
    
    def submit_voice_answer(self):
        """Submit the transcribed voice answer"""
        if self.current_transcription:
            self.submit_answer(self.current_transcription)
            # Clear transcription for next question
            self.current_transcription = ""
            return True
        return False
