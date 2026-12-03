# # app.py - Enhanced UI with Animations and Dynamic MCQs

import streamlit as st
from dotenv import load_dotenv
import os
import time # For simulating agent delay where real agent call is pending
import random
from openai import OpenAI
import requests
import json
from urllib.parse import urlparse, parse_qs
import re
from datetime import datetime, timedelta

# Import LangGraph workflow and State
# NOTE: Make sure your agents.py has the necessary LangGraph setup and the 'learning_workflow' object.
try:
    from agents import learning_workflow, LearningGraphState, generate_roadmap, generate_content, generate_quiz, generate_feedback, generate_flashcards
except ImportError:
    st.error("Error: Could not import 'learning_workflow' or 'LearningGraphState' from agents.py.")
    st.stop()

# Import Interview Agent
try:
    from interview_agent import InterviewAgent, InterviewSession
    INTERVIEW_AVAILABLE = True
except ImportError as e:
    INTERVIEW_AVAILABLE = False
    import_error_message = str(e)
    st.warning(f"Interview module not available. Error: {import_error_message}")
except Exception as e:
    INTERVIEW_AVAILABLE = False
    import_error_message = str(e)
    st.error(f"Unexpected error loading interview module: {import_error_message}")


# Load environment variables (for API keys)
load_dotenv()

# --- Configuration and Initialization ---

st.set_page_config(
    page_title="🚀 AI Agentic Learning Platform: Topic Mastery",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- Enhanced CSS Styling with Animations ---
def inject_custom_css():
    """Inject modern CSS with beautiful animations and design"""
    st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Root Variables for Beautiful Purple-Blue Theme */
    :root {
        --primary-color: #8b5cf6;
        --primary-dark: #7c3aed;
        --secondary-color: #06b6d4;
        --secondary-dark: #0891b2;
        --accent-color: #f59e0b;
        --accent-light: #fbbf24;
        --success-color: #10b981;
        --error-color: #ef4444;
        --warning-color: #f59e0b;
        --text-primary: #e5e7eb !important;
        --text-secondary: #d1d5db !important;
        --text-light: #9ca3af !important;
        --bg-primary: #1f2937 !important;
        --bg-secondary: #374151 !important;
        --bg-tertiary: #4b5563 !important;
        --border-light: #8b5cf6;
        --border-medium: #7c3aed;
        --shadow-sm: 0 1px 2px 0 rgba(139, 92, 246, 0.1);
        --shadow-md: 0 4px 6px -1px rgba(139, 92, 246, 0.2), 0 2px 4px -2px rgba(139, 92, 246, 0.1);
        --shadow-lg: 0 10px 15px -3px rgba(139, 92, 246, 0.2), 0 4px 6px -4px rgba(139, 92, 246, 0.1);
        --shadow-xl: 0 20px 25px -5px rgba(139, 92, 246, 0.3), 0 8px 10px -6px rgba(139, 92, 246, 0.2);
        --gradient-primary: linear-gradient(135deg, #1f2937 0%, #374151 100%);
        --gradient-secondary: linear-gradient(135deg, #374151 0%, #4b5563 100%);
        --gradient-accent: linear-gradient(135deg, #8b5cf6 0%, #06b6d4 100%);
        --gradient-success: linear-gradient(135deg, #10b981 0%, #34d399 100%);
    }
    
    /* Global Reset and Base Styles */
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    /* Main App Container with Animated Background */
    .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
        min-height: 100vh;
        color: #e5e7eb !important;
        position: relative;
        overflow-x: hidden;
    }
    
    /* Animated Background Gradient */
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Floating Particles Background */
    .stApp::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-image: 
            radial-gradient(circle at 20% 50%, rgba(139, 92, 246, 0.15) 0%, transparent 50%),
            radial-gradient(circle at 80% 80%, rgba(6, 182, 212, 0.15) 0%, transparent 50%),
            radial-gradient(circle at 40% 20%, rgba(245, 158, 11, 0.1) 0%, transparent 50%);
        z-index: 0;
        pointer-events: none;
        animation: particleFloat 20s ease-in-out infinite;
    }
    
    @keyframes particleFloat {
        0%, 100% { transform: translateY(0px); opacity: 0.5; }
        50% { transform: translateY(-20px); opacity: 0.8; }
    }
    
    /* Ensure content is above background */
    .main > div {
        position: relative;
        z-index: 1;
    }
    
    /* Force all text to be visible */
    .stApp, .stApp * {
        color: #e5e7eb !important;
    }
    
    /* Main Content Area */
    .main .block-container {
        background: rgba(31, 41, 55, 0.95) !important;
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem auto;
        max-width: 1200px;
        box-shadow: 0 20px 25px -5px rgba(139, 92, 246, 0.3), 0 8px 10px -6px rgba(139, 92, 246, 0.2);
        border: 2px solid #8b5cf6;
        backdrop-filter: blur(10px);
        animation: slideInUp 0.6s ease-out;
    }
    
    /* Custom Animations */
    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(-30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    @keyframes bounce {
        0%, 20%, 53%, 80%, 100% {
            animation-timing-function: cubic-bezier(0.215, 0.610, 0.355, 1.000);
            transform: translate3d(0,0,0);
        }
        40%, 43% {
            animation-timing-function: cubic-bezier(0.755, 0.050, 0.855, 0.060);
            transform: translate3d(0, -10px, 0);
        }
        70% {
            animation-timing-function: cubic-bezier(0.755, 0.050, 0.855, 0.060);
            transform: translate3d(0, -5px, 0);
        }
        90% {
            transform: translate3d(0, -2px, 0);
        }
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    @keyframes shimmer {
        0% { background-position: -200px 0; }
        100% { background-position: calc(200px + 100%) 0; }
    }
    
    @keyframes gradient-shift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Hero Section */
    .hero-section {
        background: var(--gradient-primary);
        padding: 4rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
        animation: fadeIn 1s ease-out;
    }
    
    .hero-section::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.1'%3E%3Ccircle cx='30' cy='30' r='2'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E") repeat;
        animation: shimmer 3s linear infinite;
    }
    
    .hero-title {
        font-family: 'Poppins', sans-serif;
        font-size: 3.5rem;
        font-weight: 800;
        color: white;
        margin-bottom: 1rem;
        text-shadow: 0 4px 8px rgba(0,0,0,0.2);
        position: relative;
        z-index: 2;
    }
    
    .hero-subtitle {
        font-size: 1.3rem;
        color: rgba(255,255,255,0.9);
        font-weight: 400;
        position: relative;
        z-index: 2;
        max-width: 600px;
        margin: 0 auto;
    }
    
    /* Card Styles */
    .modern-card {
        background: var(--bg-primary);
        border-radius: 16px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: var(--shadow-lg);
        border: 1px solid var(--border-light);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
        animation: slideInUp 0.6s ease-out;
    }
    
    .modern-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.15);
        border-color: var(--primary-color);
    }
    
    .modern-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--gradient-primary);
        transform: scaleX(0);
        transition: transform 0.4s ease;
    }
    
    .modern-card:hover::before {
        transform: scaleX(1);
    }
    
    /* Progress Steps */
    .progress-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 2rem;
        background: var(--bg-secondary);
        border-radius: 16px;
        margin: 2rem 0;
        position: relative;
        overflow: hidden;
    }
    
    .progress-container::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 10%;
        right: 10%;
        height: 2px;
        background: var(--border-medium);
        transform: translateY(-50%);
        z-index: 1;
    }
    
    .progress-step {
        display: flex;
        flex-direction: column;
        align-items: center;
        position: relative;
        z-index: 2;
        transition: all 0.4s ease;
    }
    
    .step-circle {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
        transition: all 0.4s ease;
        position: relative;
        overflow: hidden;
    }
    
    .step-circle.pending {
        background: white;
        color: var(--text-light);
        border: 3px solid var(--border-medium);
    }
    
    .step-circle.active {
        background: var(--gradient-primary);
        color: white;
        border: 3px solid var(--primary-color);
        animation: pulse 2s infinite;
        box-shadow: 0 0 20px rgba(99, 102, 241, 0.4);
    }
    
    .step-circle.completed {
        background: var(--gradient-success);
        color: white;
        border: 3px solid var(--success-color);
        animation: bounce 0.8s ease-out;
    }
    
    .step-title {
        font-size: 0.9rem;
        font-weight: 600;
        text-align: center;
        color: var(--text-secondary);
        transition: color 0.3s ease;
    }
    
    .progress-step.active .step-title {
        color: var(--primary-color);
        font-weight: 700;
    }
    
    .progress-step.completed .step-title {
        color: var(--success-color);
    }
    
    /* Enhanced Buttons */
    .stButton > button {
        background: var(--gradient-primary) !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        color: white !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: var(--shadow-md) !important;
        position: relative !important;
        overflow: hidden !important;
        text-transform: none !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: var(--shadow-lg) !important;
        background: var(--gradient-secondary) !important;
    }
    
    .stButton > button:active {
        transform: translateY(0) !important;
    }
    
    .stButton > button[data-testid="baseButton-primary"] {
        background: var(--gradient-accent) !important;
    }
    
    .stButton > button[data-testid="baseButton-secondary"] {
        background: linear-gradient(135deg, #6b7280 0%, #9ca3af 100%) !important;
    }
    
    /* Form Inputs */
    .stTextInput > div > div > input {
        border-radius: 12px !important;
        border: 2px solid var(--border-light) !important;
        padding: 0.875rem 1rem !important;
        font-size: 1rem !important;
        transition: all 0.3s ease !important;
        background: var(--bg-primary) !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: var(--primary-color) !important;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1) !important;
        outline: none !important;
    }
    
    .stSelectbox > div > div {
        border-radius: 12px !important;
        border: 2px solid var(--border-light) !important;
        transition: all 0.3s ease !important;
    }
    
    .stSelectbox > div > div:focus-within {
        border-color: var(--primary-color) !important;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1) !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: var(--bg-secondary);
        border-radius: 12px;
        padding: 0.5rem;
        border: 1px solid var(--border-light);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 500 !important;
        transition: all 0.3s ease !important;
        color: var(--text-secondary) !important;
        background: transparent !important;
        border: none !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: var(--gradient-primary) !important;
        color: white !important;
        box-shadow: var(--shadow-sm) !important;
    }
    
    /* Success/Error/Info Messages */
    .stSuccess {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(16, 185, 129, 0.05) 100%) !important;
        border: 1px solid rgba(16, 185, 129, 0.2) !important;
        border-left: 4px solid var(--success-color) !important;
        border-radius: 12px !important;
        animation: slideInRight 0.5s ease-out !important;
    }
    
    .stError {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(239, 68, 68, 0.05) 100%) !important;
        border: 1px solid rgba(239, 68, 68, 0.2) !important;
        border-left: 4px solid var(--error-color) !important;
        border-radius: 12px !important;
        animation: slideInRight 0.5s ease-out !important;
    }
    
    .stInfo {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(99, 102, 241, 0.05) 100%) !important;
        border: 1px solid rgba(99, 102, 241, 0.2) !important;
        border-left: 4px solid var(--primary-color) !important;
        border-radius: 12px !important;
        animation: slideInRight 0.5s ease-out !important;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background: var(--bg-primary) !important;
        border-right: 1px solid var(--border-light) !important;
    }
    
    /* Sidebar Header */
    .sidebar-header {
        background: var(--gradient-primary);
        color: white;
        padding: 1.5rem;
        border-radius: 16px;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: var(--shadow-md);
    }
    
    /* Chat Interface */
    .chat-container {
        background: var(--bg-primary);
        border-radius: 20px;
        border: 1px solid var(--border-light);
        overflow: hidden;
        box-shadow: var(--shadow-lg);
        margin: 1rem 0;
    }
    
    .chat-header {
        background: var(--gradient-primary);
        color: white;
        padding: 1.5rem;
        text-align: center;
        font-weight: 600;
        font-size: 1.1rem;
    }
    
    .chat-messages {
        padding: 1.5rem;
        max-height: 400px;
        overflow-y: auto;
        background: var(--bg-secondary);
    }
    
    .user-message {
        background: var(--gradient-accent);
        color: white;
        padding: 1rem 1.25rem;
        border-radius: 18px 18px 6px 18px;
        margin: 1rem 0;
        margin-left: 20%;
        box-shadow: var(--shadow-md);
        animation: slideInRight 0.4s ease-out;
        font-weight: 500;
    }
    
    .bot-message {
        background: white;
        color: var(--text-primary);
        padding: 1rem 1.25rem;
        border-radius: 18px 18px 18px 6px;
        margin: 1rem 0;
        margin-right: 20%;
        border: 1px solid var(--border-light);
        box-shadow: var(--shadow-sm);
        animation: slideInRight 0.4s ease-out;
        position: relative;
    }
    
    .bot-message::before {
        content: '🤖';
        position: absolute;
        top: -8px;
        left: 16px;
        background: var(--gradient-primary);
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.9rem;
        box-shadow: var(--shadow-sm);
    }
    
    /* Loading Animation */
    .loading-container {
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 3rem;
        flex-direction: column;
    }
    
    .loading-spinner {
        width: 60px;
        height: 60px;
        border: 4px solid var(--border-light);
        border-top: 4px solid var(--primary-color);
        border-radius: 50%;
        animation: spin 1s linear infinite;
        margin-bottom: 1rem;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    .loading-text {
        color: var(--text-secondary);
        font-size: 1.1rem;
        font-weight: 500;
        animation: pulse 2s ease-in-out infinite;
    }
    
    /* Progress Bar */
    .progress-bar-container {
        background: var(--bg-secondary);
        border-radius: 12px;
        padding: 1rem;
        margin: 1rem 0;
        border: 1px solid var(--border-light);
    }
    
    .progress-bar {
        height: 8px;
        background: var(--gradient-primary);
        border-radius: 4px;
        transition: width 0.8s ease;
        position: relative;
        overflow: hidden;
    }
    
    .progress-bar::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        bottom: 0;
        right: 0;
        background-image: linear-gradient(
            -45deg,
            rgba(255, 255, 255, .2) 25%,
            transparent 25%,
            transparent 50%,
            rgba(255, 255, 255, .2) 50%,
            rgba(255, 255, 255, .2) 75%,
            transparent 75%,
            transparent
        );
        background-size: 50px 50px;
        animation: move 2s linear infinite;
    }
    
    @keyframes move {
        0% { background-position: 0 0; }
        100% { background-position: 50px 50px; }
    }
    
    /* Status Cards */
    .status-card {
        padding: 1.5rem;
        border-radius: 16px;
        margin: 1rem 0;
        border-left: 4px solid;
        animation: slideInUp 0.5s ease-out;
        position: relative;
        overflow: hidden;
    }
    
    .status-card.success {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(16, 185, 129, 0.05) 100%);
        border-left-color: var(--success-color);
        border: 1px solid rgba(16, 185, 129, 0.2);
    }
    
    .status-card.error {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(239, 68, 68, 0.05) 100%);
        border-left-color: var(--error-color);
        border: 1px solid rgba(239, 68, 68, 0.2);
    }
    
    .status-card.info {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(99, 102, 241, 0.05) 100%);
        border-left-color: var(--primary-color);
        border: 1px solid rgba(99, 102, 241, 0.2);
    }
    
    /* Feature Grid */
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 1.5rem;
        margin: 2rem 0;
    }
    
    .feature-card {
        background: white;
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        box-shadow: var(--shadow-md);
        border: 1px solid var(--border-light);
        transition: all 0.4s ease;
        position: relative;
        overflow: hidden;
    }
    
    .feature-card:hover {
        transform: translateY(-8px);
        box-shadow: var(--shadow-xl);
    }
    
    .feature-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--gradient-primary);
    }
    
    .feature-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
        display: block;
        filter: drop-shadow(0 4px 8px rgba(0,0,0,0.1));
    }
    
    .feature-title {
        font-size: 1.3rem;
        font-weight: 600;
        color: var(--text-primary);
        margin-bottom: 0.5rem;
    }
    
    .feature-description {
        color: var(--text-secondary);
        font-size: 0.95rem;
        line-height: 1.6;
    }
    
    /* Quiz Styles */
    .quiz-container {
        background: var(--bg-primary);
        border-radius: 16px;
        padding: 2rem;
        margin: 1rem 0;
        border: 1px solid var(--border-light);
        box-shadow: var(--shadow-md);
    }
    
    .quiz-question {
        background: var(--bg-secondary);
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1.5rem 0;
        border: 1px solid var(--border-light);
        transition: all 0.3s ease;
    }
    
    .quiz-question:hover {
        border-color: var(--primary-color);
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
    }
    
    /* Radio Button Styling */
    .stRadio > div {
        background: var(--bg-secondary) !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        border: 1px solid var(--border-light) !important;
    }
    
    /* Typography */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        color: var(--text-primary);
        line-height: 1.4;
    }
    
    h1 { font-size: 2.5rem; margin-bottom: 1rem; }
    h2 { font-size: 2rem; margin-bottom: 0.875rem; }
    h3 { font-size: 1.5rem; margin-bottom: 0.75rem; }
    h4 { font-size: 1.25rem; margin-bottom: 0.625rem; }
    
    p {
        color: var(--text-secondary);
        line-height: 1.7;
        margin-bottom: 1rem;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .hero-title {
            font-size: 2.5rem;
        }
        
        .main .block-container {
            padding: 1rem;
            margin: 0.5rem;
        }
        
        .progress-container {
            padding: 1rem;
            flex-direction: column;
            gap: 1rem;
        }
        
        .progress-container::before {
            display: none;
        }
        
        .feature-grid {
            grid-template-columns: 1fr;
        }
        
        .user-message,
        .bot-message {
            margin-left: 0;
            margin-right: 0;
        }
    }
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--bg-secondary);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--border-medium);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--primary-color);
    }
    
    /* Smooth Transitions for All Elements */
    * {
        transition: background-color 0.3s ease, border-color 0.3s ease, color 0.3s ease;
    }
    
    /* Force Dark Theme for All Streamlit Elements */
    .stApp, .stApp * {
        color: #ffeb3b !important;
    }
    
    /* Streamlit specific elements */
    .stTextInput > div > div > input {
        background-color: #374151 !important;
        color: #e5e7eb !important;
        border: 2px solid #8b5cf6 !important;
    }
    
    .stSelectbox > div > div > div {
        background-color: #374151 !important;
        color: #e5e7eb !important;
        border: 2px solid #8b5cf6 !important;
    }
    
    .stTextArea > div > div > textarea {
        background-color: #374151 !important;
        color: #e5e7eb !important;
        border: 2px solid #8b5cf6 !important;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #8b5cf6, #7c3aed) !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #7c3aed, #6d28d9) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 15px rgba(139, 92, 246, 0.4) !important;
    }
    
    /* Progress bars */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #8b5cf6, #06b6d4) !important;
    }
    
    /* Markdown text */
    .stMarkdown, .stMarkdown * {
        color: #e5e7eb !important;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #e5e7eb !important;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: #1f2937 !important;
    }
    
    /* Form elements */
    .stForm {
        background-color: rgba(45, 45, 45, 0.8) !important;
        border: 2px solid #ffeb3b !important;
        border-radius: 15px !important;
        padding: 2rem !important;
    }
    
    /* Labels */
    label {
        color: #ffeb3b !important;
        font-weight: 500 !important;
    }
    
    /* Help text */
    .stTextInput > label + div > div > div + div {
        color: #fff176 !important;
    }
    
    /* Checkbox */
    .stCheckbox {
        color: #ffeb3b !important;
    }
    
    /* Error messages */
    .stAlert {
        background-color: #2d2d2d !important;
        color: #ffeb3b !important;
        border: 2px solid #ffeb3b !important;
    }
    
    /* Success messages */
    .stSuccess {
        background-color: #2d2d2d !important;
        color: #4caf50 !important;
        border: 2px solid #4caf50 !important;
    }
    
    /* Info messages */
    .stInfo {
        background-color: #2d2d2d !important;
        color: #ffeb3b !important;
        border: 2px solid #ffeb3b !important;
    }
    
    /* Main title styling */
    .main-title {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #1f2937, #374151);
        border-radius: 15px;
        margin-bottom: 2rem;
        border: 2px solid #8b5cf6;
    }
    
    .main-title h1 {
        font-size: 3rem !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg, #8b5cf6, #06b6d4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem !important;
        text-shadow: 0 0 20px rgba(139, 92, 246, 0.5);
    }
    
    .subtitle {
        font-size: 1.2rem !important;
        color: #d1d5db !important;
        font-weight: 400 !important;
        opacity: 1 !important;
    }
    
    /* Phase container styling */
    .phase-container {
        background: linear-gradient(135deg, #1f2937, #374151);
        padding: 2rem;
        border-radius: 15px;
        border: 2px solid #8b5cf6;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .phase-container h2 {
        background: linear-gradient(135deg, #8b5cf6, #06b6d4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 2rem !important;
        margin-bottom: 1rem !important;
    }
    
    .phase-description {
        color: #d1d5db !important;
        font-size: 1.1rem !important;
        opacity: 1 !important;
    }
    
    /* Content container */
    .content-container {
        background: rgba(75, 85, 99, 0.8);
        padding: 2rem;
        border-radius: 15px;
        border: 1px solid #8b5cf6;
        margin: 1rem 0;
    }
    
    .content-container * {
        color: #e5e7eb !important;
    }
    
    /* Loading progress container */
    .progress-container {
        background: linear-gradient(135deg, #1f2937, #374151);
        padding: 2rem;
        border-radius: 15px;
        border: 2px solid #8b5cf6;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .progress-container h3 {
        color: #8b5cf6 !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        margin-bottom: 1.5rem !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Chatbot specific styling - Cyan/Teal Theme */
    .chatbot-container {
        background: linear-gradient(135deg, #1f2937, #374151) !important;
        border: 2px solid #06b6d4 !important;
        border-radius: 15px !important;
        padding: 1rem !important;
        margin-bottom: 1rem !important;
    }
    
    .chat-header {
        text-align: center;
        color: #06b6d4 !important;
        font-size: 1.3rem !important;
        font-weight: 600 !important;
        padding: 1rem;
        background: rgba(6, 182, 212, 0.1);
        border-radius: 10px;
        margin-bottom: 1rem;
        border: 1px solid #06b6d4;
    }
    
    .user-message {
        background: linear-gradient(135deg, #06b6d4, #0891b2) !important;
        color: #ffffff !important;
        padding: 12px 16px !important;
        border-radius: 15px 15px 5px 15px !important;
        margin: 8px 0 !important;
        max-width: 80% !important;
        font-weight: 500 !important;
        box-shadow: 0 4px 8px rgba(6, 182, 212, 0.3) !important;
    }
    
    .bot-message {
        background: rgba(75, 85, 99, 0.9) !important;
        color: #e5e7eb !important;
        padding: 12px 16px !important;
        border-radius: 15px 15px 15px 5px !important;
        margin: 8px 0 !important;
        max-width: 85% !important;
        border: 1px solid rgba(6, 182, 212, 0.3) !important;
        font-weight: 400 !important;
        line-height: 1.5 !important;
    }
    
    .user-avatar {
        background: #06b6d4 !important;
        color: #ffffff !important;
        width: 35px !important;
        height: 35px !important;
        border-radius: 50% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-weight: 600 !important;
        margin-left: 8px !important;
    }
    
    .bot-avatar {
        background: rgba(6, 182, 212, 0.2) !important;
        color: #06b6d4 !important;
        width: 35px !important;
        height: 35px !important;
        border-radius: 50% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-weight: 600 !important;
        margin-right: 8px !important;
        border: 2px solid #06b6d4 !important;
    }
    
    .chat-input-container {
        background: rgba(45, 45, 45, 0.8) !important;
        border: 2px solid #ffeb3b !important;
        border-radius: 12px !important;
        padding: 8px !important;
        margin-top: 1rem !important;
    }
    
    /* Override Streamlit input styling in chatbot */
    .stTextInput input {
        background-color: #2d2d2d !important;
        color: #ffeb3b !important;
        border: 2px solid #ffeb3b !important;
        border-radius: 8px !important;
        padding: 12px !important;
        font-size: 1rem !important;
        font-weight: 500 !important;
    }
    
    .stTextInput input:focus {
        border-color: #ffc107 !important;
        box-shadow: 0 0 0 3px rgba(255, 235, 59, 0.2) !important;
        outline: none !important;
    }
    
    .stTextInput input::placeholder {
        color: #fff176 !important;
        opacity: 0.8 !important;
        font-style: italic !important;
    }
    
    /* Better button styling for chatbot */
    .stButton button[kind="secondary"] {
        background-color: rgba(255, 235, 59, 0.1) !important;
        color: #ffeb3b !important;
        border: 2px solid #ffeb3b !important;
        font-weight: 500 !important;
    }
    
    .stButton button[kind="secondary"]:hover {
        background-color: rgba(255, 235, 59, 0.2) !important;
        border-color: #ffc107 !important;
        transform: translateY(-1px) !important;
    }
    
    /* Chat messages container */
    .chat-messages {
        max-height: 400px;
        overflow-y: auto;
        padding: 1rem;
        background: rgba(26, 26, 26, 0.5);
        border-radius: 10px;
        border: 1px solid rgba(255, 235, 59, 0.3);
        margin-bottom: 1rem;
    }
    
    /* Scrollbar for chat */
    .chat-messages::-webkit-scrollbar {
        width: 6px;
    }
    
    .chat-messages::-webkit-scrollbar-track {
        background: rgba(45, 45, 45, 0.5);
        border-radius: 3px;
    }
    
    .chat-messages::-webkit-scrollbar-thumb {
        background: #06b6d4;
        border-radius: 3px;
    }
    
    .chat-messages::-webkit-scrollbar-thumb:hover {
        background: #0891b2;
    }
    
    /* Horizontal progress steps */
    .progress-steps {
        display: flex;
        justify-content: space-between;
        align-items: center;
        max-width: 800px;
        margin: 0 auto;
        gap: 1rem;
    }
    
    .progress-step {
        flex: 1;
        text-align: center;
        padding: 1rem;
        border-radius: 12px;
        transition: all 0.3s ease;
        border: 2px solid transparent;
    }
    
    .progress-step.completed {
        background: linear-gradient(135deg, #10b981, #34d399);
        border-color: #10b981;
        transform: scale(1.02);
    }
    
    .progress-step.active {
        background: linear-gradient(135deg, #8b5cf6, #7c3aed);
        border-color: #8b5cf6;
        transform: scale(1.05);
        box-shadow: 0 0 20px rgba(139, 92, 246, 0.4);
    }
    
    .progress-step:not(.completed):not(.active) {
        background: rgba(75, 85, 99, 0.3);
        border-color: #4b5563;
    }
    
    .step-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }
    
    .step-title {
        color: #e5e7eb !important;
        font-size: 0.9rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .progress-step.completed .step-title {
        color: #ffffff !important;
    }
    
    .progress-step.active .step-title {
        color: #ffffff !important;
    }
    
    /* Responsive design for progress */
    @media (max-width: 768px) {
        .progress-steps {
            flex-direction: column;
            gap: 1rem;
        }
        
        .progress-step {
            width: 100%;
            max-width: 300px;
        }
    }
    
    </style>
    """, unsafe_allow_html=True)

# 1. Initialize Session State for Workflow Management
# This ensures data persists across Streamlit reruns
def initialize_session_state():
    defaults = {
        'current_step': 1,
        'user_input': {},
        'roadmap_output': None,
        'refined_roadmap_output': None,
        'content_output': None,
        'quiz_data': None,
        'user_answers': {},
        'quiz_score': 0,
        'quiz_passed': False,
        'flashcard_output': None,
        'graph_run_status': 'Ready', # Status for displaying graph activity
        'total_steps': 4,
        'progress_percentage': 25,
        'show_chatbot': False,  # New state for chatbot
        'chat_messages': [],    # Store chat messages
        'chat_input': '',       # Current chat input
        'show_chatbot_page': False,  # Show chatbot on main page
        # Interview states
        'interview_session': None,
        'interview_active': False,
        'current_answer': '',
        'video_feed': None,
        'camera_active': False,
    }
    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value
    
    # Add alias for backward compatibility
    if 'current_phase' not in st.session_state:
        st.session_state['current_phase'] = st.session_state['current_step'] - 1

initialize_session_state()

# --- Advanced Analytics & Dashboard Functions ---

def initialize_analytics_data():
    """Initialize analytics data in session state"""
    analytics_defaults = {
        'learning_sessions': [],  # Track each learning session
        'quiz_history': [],  # Track all quiz attempts
        'study_time_log': {},  # Track time spent on each topic
        'achievements': [],  # Track earned badges/achievements
        'performance_metrics': {
            'total_study_time': 0,
            'quizzes_completed': 0,
            'average_score': 0,
            'streak_count': 0,
            'topics_mastered': 0
        },
        'weekly_progress': [],  # Track weekly learning progress
        'learning_insights': []  # AI-generated insights
    }
    
    for key, default_value in analytics_defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value

def log_learning_session(subject, duration_minutes, activity_type):
    """Log a learning session for analytics"""
    session_data = {
        'timestamp': time.time(),
        'subject': subject,
        'duration': duration_minutes,
        'activity_type': activity_type,  # 'content', 'quiz', 'video', 'chat'
        'date': time.strftime('%Y-%m-%d')
    }
    
    st.session_state['learning_sessions'].append(session_data)
    
    # Update study time log
    if subject not in st.session_state['study_time_log']:
        st.session_state['study_time_log'][subject] = 0
    st.session_state['study_time_log'][subject] += duration_minutes
    
    # Update total study time
    st.session_state['performance_metrics']['total_study_time'] += duration_minutes

def log_quiz_attempt(subject, score, total_questions, time_taken):
    """Log quiz attempt for performance analytics"""
    quiz_data = {
        'timestamp': time.time(),
        'subject': subject,
        'score': score,
        'total_questions': total_questions,
        'percentage': (score / total_questions) * 100,
        'time_taken': time_taken,
        'date': time.strftime('%Y-%m-%d')
    }
    
    st.session_state['quiz_history'].append(quiz_data)
    st.session_state['performance_metrics']['quizzes_completed'] += 1
    
    # Calculate average score
    total_score = sum([q['percentage'] for q in st.session_state['quiz_history']])
    st.session_state['performance_metrics']['average_score'] = total_score / len(st.session_state['quiz_history'])
    
    # Check for achievements
    check_achievements(score, total_questions)

def check_achievements(score, total_questions):
    """Check and award achievements based on performance"""
    percentage = (score / total_questions) * 100
    
    achievements_to_check = [
        {'id': 'first_quiz', 'name': '🎯 First Quiz', 'description': 'Completed your first quiz!', 'condition': lambda: len(st.session_state['quiz_history']) == 1},
        {'id': 'perfect_score', 'name': '💯 Perfect Score', 'description': 'Achieved 100% on a quiz!', 'condition': lambda: percentage == 100},
        {'id': 'quiz_master', 'name': '🏆 Quiz Master', 'description': 'Completed 10 quizzes!', 'condition': lambda: len(st.session_state['quiz_history']) >= 10},
        {'id': 'high_achiever', 'name': '⭐ High Achiever', 'description': 'Maintained 90%+ average!', 'condition': lambda: st.session_state['performance_metrics']['average_score'] >= 90},
        {'id': 'study_streak', 'name': '🔥 Study Streak', 'description': 'Studied for 7 consecutive days!', 'condition': lambda: calculate_study_streak() >= 7},
        {'id': 'time_master', 'name': '⏰ Time Master', 'description': 'Studied for 10+ hours!', 'condition': lambda: st.session_state['performance_metrics']['total_study_time'] >= 600}
    ]
    
    for achievement in achievements_to_check:
        if achievement['id'] not in [a['id'] for a in st.session_state['achievements']]:
            if achievement['condition']():
                achievement['earned_date'] = time.strftime('%Y-%m-%d')
                st.session_state['achievements'].append(achievement)
                st.success(f"🎉 Achievement Unlocked: {achievement['name']} - {achievement['description']}")

def calculate_study_streak():
    """Calculate current study streak"""
    if not st.session_state['learning_sessions']:
        return 0
    
    # Get unique study dates
    study_dates = list(set([session['date'] for session in st.session_state['learning_sessions']]))
    study_dates.sort(reverse=True)
    
    if not study_dates:
        return 0
    
    # Calculate consecutive days
    streak = 0
    today = time.strftime('%Y-%m-%d')
    
    from datetime import datetime, timedelta
    current_date = datetime.strptime(today, '%Y-%m-%d')
    
    for date_str in study_dates:
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        if (current_date - date_obj).days == streak:
            streak += 1
            current_date = date_obj
        else:
            break
    
    return streak

def generate_learning_insights():
    """Generate AI-powered learning insights"""
    if not st.session_state['quiz_history'] or not st.session_state['learning_sessions']:
        return ["Complete a few quizzes and study sessions to get personalized insights!"]
    
    insights = []
    
    # Performance insights
    avg_score = st.session_state['performance_metrics']['average_score']
    if avg_score >= 90:
        insights.append("🌟 Excellent performance! You're mastering the concepts well.")
    elif avg_score >= 75:
        insights.append("📈 Good progress! Focus on areas where you scored below 80%.")
    else:
        insights.append("💪 Keep practicing! Review fundamentals and take more quizzes.")
    
    # Study time insights
    total_time = st.session_state['performance_metrics']['total_study_time']
    if total_time > 300:  # 5+ hours
        insights.append("⏰ Great dedication! You're investing serious time in learning.")
    elif total_time > 120:  # 2+ hours
        insights.append("📚 Good study habits! Try to maintain consistent daily practice.")
    else:
        insights.append("🎯 Increase study time for better retention and understanding.")
    
    # Streak insights
    streak = calculate_study_streak()
    if streak >= 7:
        insights.append(f"🔥 Amazing {streak}-day streak! Consistency is key to mastery.")
    elif streak >= 3:
        insights.append(f"✨ {streak}-day streak! Keep up the momentum.")
    else:
        insights.append("📅 Try studying a little bit every day to build momentum.")
    
    return insights

def render_analytics_dashboard():
    """Render the complete analytics dashboard"""
    st.markdown("""
        <div style="text-align: center; padding: 3rem 0; background: linear-gradient(135deg, #1f2937, #374151); 
                    border-radius: 20px; margin-bottom: 3rem; border: 3px solid #8b5cf6;">
            <h1 style="color: #8b5cf6; margin: 0; font-size: 3rem;">📊 Learning Analytics Dashboard</h1>
            <p style="color: #06b6d4; margin: 1rem 0 0 0; font-size: 1.2rem;">Track Your Progress & Performance</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Performance Overview Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_time = st.session_state['performance_metrics']['total_study_time']
        st.markdown(f"""
            <div style="background: linear-gradient(135deg, #8b5cf6, #06b6d4); padding: 1.5rem; border-radius: 12px; text-align: center; color: white;">
                <h3 style="margin: 0; font-size: 2rem;">{total_time}</h3>
                <p style="margin: 0.5rem 0 0 0;">Minutes Studied</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        quizzes = st.session_state['performance_metrics']['quizzes_completed']
        st.markdown(f"""
            <div style="background: linear-gradient(135deg, #10b981, #34d399); padding: 1.5rem; border-radius: 12px; text-align: center; color: white;">
                <h3 style="margin: 0; font-size: 2rem;">{quizzes}</h3>
                <p style="margin: 0.5rem 0 0 0;">Quizzes Completed</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        avg_score = st.session_state['performance_metrics']['average_score']
        st.markdown(f"""
            <div style="background: linear-gradient(135deg, #f59e0b, #fbbf24); padding: 1.5rem; border-radius: 12px; text-align: center; color: white;">
                <h3 style="margin: 0; font-size: 2rem;">{avg_score:.1f}%</h3>
                <p style="margin: 0.5rem 0 0 0;">Average Score</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        streak = calculate_study_streak()
        st.markdown(f"""
            <div style="background: linear-gradient(135deg, #ef4444, #f87171); padding: 1.5rem; border-radius: 12px; text-align: center; color: white;">
                <h3 style="margin: 0; font-size: 2rem;">{streak}</h3>
                <p style="margin: 0.5rem 0 0 0;">Day Streak</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Charts and Analytics
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <h3 style="color: #8b5cf6;">📈 Quiz Performance Trend</h3>
        """, unsafe_allow_html=True)
        
        if st.session_state['quiz_history']:
            # Create performance chart data
            quiz_data = st.session_state['quiz_history'][-10:]  # Last 10 quizzes
            scores = [q['percentage'] for q in quiz_data]
            dates = [q['date'] for q in quiz_data]
            
            # Simple text-based chart
            st.markdown("""
                <div style="background: #374151; padding: 1rem; border-radius: 8px;">
            """, unsafe_allow_html=True)
            
            for i, (date, score) in enumerate(zip(dates, scores)):
                bar_width = int(score / 2)  # Scale for display
                color = "#10b981" if score >= 80 else "#f59e0b" if score >= 60 else "#ef4444"
                st.markdown(f"""
                    <div style="margin: 0.5rem 0;">
                        <span style="color: #d1d5db; font-size: 0.9rem;">{date}</span><br>
                        <div style="background: {color}; width: {bar_width}%; height: 20px; border-radius: 4px; display: inline-block;"></div>
                        <span style="color: #d1d5db; margin-left: 0.5rem;">{score:.1f}%</span>
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("Complete some quizzes to see your performance trend!")
    
    with col2:
        st.markdown("""
            <h3 style="color: #06b6d4;">⏰ Study Time by Subject</h3>
        """, unsafe_allow_html=True)
        
        if st.session_state['study_time_log']:
            st.markdown("""
                <div style="background: #374151; padding: 1rem; border-radius: 8px;">
            """, unsafe_allow_html=True)
            
            total_time = sum(st.session_state['study_time_log'].values())
            for subject, time_spent in st.session_state['study_time_log'].items():
                percentage = (time_spent / total_time) * 100 if total_time > 0 else 0
                st.markdown(f"""
                    <div style="margin: 0.5rem 0;">
                        <span style="color: #d1d5db;">{subject}</span><br>
                        <div style="background: #8b5cf6; width: {percentage}%; height: 20px; border-radius: 4px; display: inline-block;"></div>
                        <span style="color: #d1d5db; margin-left: 0.5rem;">{time_spent} min ({percentage:.1f}%)</span>
                    </div>
                """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("Start learning to see your study time breakdown!")
    
    st.markdown("---")
    
    # Achievements Section
    st.markdown("""
        <h3 style="color: #f59e0b;">🏆 Achievements & Badges</h3>
    """, unsafe_allow_html=True)
    
    if st.session_state['achievements']:
        cols = st.columns(min(len(st.session_state['achievements']), 4))
        for i, achievement in enumerate(st.session_state['achievements']):
            with cols[i % 4]:
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, #374151, #4b5563); padding: 1rem; border-radius: 8px; text-align: center; border: 2px solid #f59e0b;">
                        <h4 style="color: #f59e0b; margin: 0;">{achievement['name']}</h4>
                        <p style="color: #d1d5db; font-size: 0.9rem; margin: 0.5rem 0;">{achievement['description']}</p>
                        <small style="color: #9ca3af;">Earned: {achievement['earned_date']}</small>
                    </div>
                """, unsafe_allow_html=True)
    else:
        st.info("Complete quizzes and study sessions to earn achievements!")
    
    st.markdown("---")
    
    # AI Insights Section
    st.markdown("""
        <h3 style="color: #10b981;">🤖 AI-Powered Learning Insights</h3>
    """, unsafe_allow_html=True)
    
    insights = generate_learning_insights()
    for insight in insights:
        st.markdown(f"""
            <div style="background: rgba(16, 185, 129, 0.1); padding: 1rem; border-radius: 8px; margin: 0.5rem 0; border-left: 4px solid #10b981;">
                <p style="color: #d1d5db; margin: 0;">{insight}</p>
            </div>
        """, unsafe_allow_html=True)

# --- YouTube Video Integration Functions ---

def search_youtube_videos(query, max_results=3):
    """Search YouTube videos using YouTube Data API v3"""
    try:
        api_key = os.getenv('YOUTUBE_API_KEY')
        if not api_key:
            # Fallback: Use predefined educational videos
            return get_fallback_videos(query)
        
        base_url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            'part': 'snippet',
            'q': f"{query} tutorial learn education",
            'maxResults': max_results,
            'type': 'video',
            'videoDuration': 'medium',  # 4-20 minutes
            'videoDefinition': 'high',
            'key': api_key,
            'order': 'relevance',
            'regionCode': 'IN'  # For Indian content preference
        }
        
        response = requests.get(base_url, params=params)
        if response.status_code == 200:
            data = response.json()
            videos = []
            
            for item in data.get('items', []):
                video = {
                    'id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'][:200] + '...',
                    'thumbnail': item['snippet']['thumbnails']['medium']['url'],
                    'channel': item['snippet']['channelTitle'],
                    'published': item['snippet']['publishedAt'][:10]
                }
                videos.append(video)
            
            return videos
        else:
            return get_fallback_videos(query)
            
    except Exception as e:
        st.error(f"Error fetching videos: {str(e)}")
        return get_fallback_videos(query)

def get_fallback_videos(query):
    """Fallback educational videos when API is not available"""
    educational_videos = {
        'python': [
            {'id': 'rfscVS0vtbw', 'title': 'Learn Python - Full Course for Beginners', 'channel': 'freeCodeCamp.org'},
            {'id': 'HGOBQPFzWKo', 'title': 'Python Tutorial for Beginners', 'channel': 'Mosh'},
            {'id': 'eWRfhZUzrAc', 'title': 'Python Full Course', 'channel': 'Bro Code'}
        ],
        'machine learning': [
            {'id': 'Gv9_4yMHFhI', 'title': 'Machine Learning Course', 'channel': 'freeCodeCamp.org'},
            {'id': '7eh4d6sabA0', 'title': 'Machine Learning Explained', 'channel': 'Zach Star'},
            {'id': 'aircAruvnKk', 'title': 'Neural Networks Explained', 'channel': '3Blue1Brown'}
        ],
        'data science': [
            {'id': 'ua-CiDNNj30', 'title': 'Data Science Course', 'channel': 'freeCodeCamp.org'},
            {'id': 'N6BghzuFLIg', 'title': 'Data Science Explained', 'channel': 'Simplilearn'},
            {'id': 'XtLYqCaDMWA', 'title': 'Data Science Tutorial', 'channel': 'Intellipaat'}
        ],
        'web development': [
            {'id': 'pQN-pnXPaVg', 'title': 'HTML CSS JavaScript Course', 'channel': 'freeCodeCamp.org'},
            {'id': 'G3e-cpL7ofc', 'title': 'HTML & CSS Tutorial', 'channel': 'SuperSimpleDev'},
            {'id': 'PkZNo7MFNFg', 'title': 'JavaScript Course', 'channel': 'freeCodeCamp.org'}
        ]
    }
    
    # Find matching videos based on query
    query_lower = query.lower()
    for topic, videos in educational_videos.items():
        if topic in query_lower or any(word in query_lower for word in topic.split()):
            return videos[:3]
    
    # Default videos if no match found
    return educational_videos['python'][:3]

def generate_video_recommendations(subject, level="Beginner"):
    """Generate AI-powered video recommendations"""
    try:
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        prompt = f"""Generate 3 specific YouTube search queries for learning {subject} at {level} level.
        Make queries specific and educational. Format as comma-separated list.
        Example: "Python basics tutorial, Python variables explained, Python functions guide"
        
        Subject: {subject}
        Level: {level}
        
        Search queries:"""
        
        response = client.chat.completions.create(
            model="gpt-5-mini-2025-08-07",
            messages=[{"role": "user", "content": prompt}],
        )
        
        queries = response.choices[0].message.content.strip().split(',')
        return [query.strip() for query in queries[:3]]
        
    except Exception as e:
        # Fallback queries
        return [f"{subject} tutorial", f"{subject} basics", f"{subject} explained"]

def embed_youtube_video(video_id, title="Educational Video"):
    """Create YouTube video embed HTML"""
    return f"""
    <div style="margin: 1rem 0; padding: 1rem; background: rgba(75, 85, 99, 0.3); border-radius: 12px; border: 1px solid #8b5cf6;">
        <h4 style="color: #8b5cf6; margin-bottom: 1rem;">🎥 {title}</h4>
        <div style="position: relative; width: 100%; height: 0; padding-bottom: 56.25%; border-radius: 8px; overflow: hidden;">
            <iframe 
                src="https://www.youtube.com/embed/{video_id}?rel=0&modestbranding=1&fs=1&cc_load_policy=1" 
                style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; border: none;"
                allowfullscreen>
            </iframe>
        </div>
    </div>
    """

def render_video_learning_section(subject, level="Beginner"):
    """Render the video learning section with AI recommendations"""
    st.markdown("""
        <div class="phase-container">
            <h2>🎥 Video Learning Hub</h2>
            <p class="phase-description">AI-curated video content to enhance your learning experience</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Generate AI recommendations
    with st.spinner('🤖 AI Agent is finding the best videos for you...'):
        queries = generate_video_recommendations(subject, level)
        time.sleep(1)  # Simulate processing time
    
    st.success(f"✅ Found educational content for {subject}!")
    
    # Display videos for each query
    for i, query in enumerate(queries, 1):
        st.markdown(f"""
            <div style="margin: 2rem 0; padding: 1.5rem; background: linear-gradient(135deg, #1f2937, #374151); 
                        border-radius: 15px; border: 2px solid #06b6d4;">
                <h3 style="color: #06b6d4; margin-bottom: 1rem;">📚 Learning Module {i}</h3>
                <p style="color: #d1d5db; margin-bottom: 1rem;">Query: "{query}"</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Search and display videos
        videos = search_youtube_videos(query, max_results=2)
        
        if videos:
            cols = st.columns(2)
            for j, video in enumerate(videos[:2]):
                with cols[j]:
                    # Video thumbnail and info
                    st.markdown(f"""
                        <div style="background: rgba(75, 85, 99, 0.4); padding: 1rem; border-radius: 10px; 
                                    border: 1px solid rgba(139, 92, 246, 0.3); margin-bottom: 1rem;">
                            <h5 style="color: #8b5cf6; margin-bottom: 0.5rem;">{video.get('title', 'Educational Video')}</h5>
                            <p style="color: #9ca3af; font-size: 0.9rem; margin-bottom: 0.5rem;">📺 {video.get('channel', 'Educational Channel')}</p>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Embed video
                    video_html = embed_youtube_video(video['id'], video.get('title', 'Educational Video'))
                    st.markdown(video_html, unsafe_allow_html=True)
        
        st.markdown("---")
    
    # Additional features
    st.markdown("""
        <div style="background: linear-gradient(135deg, #1f2937, #374151); padding: 2rem; 
                    border-radius: 15px; border: 2px solid #8b5cf6; margin-top: 2rem;">
            <h3 style="color: #8b5cf6; text-align: center;">🚀 Enhanced Learning Features</h3>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem; margin-top: 1rem;">
                <div style="text-align: center; padding: 1rem; background: rgba(139, 92, 246, 0.1); border-radius: 8px;">
                    <h4 style="color: #06b6d4;">🎯 AI Curated</h4>
                    <p style="color: #d1d5db; font-size: 0.9rem;">Videos selected by AI based on your learning goals</p>
                </div>
                <div style="text-align: center; padding: 1rem; background: rgba(6, 182, 212, 0.1); border-radius: 8px;">
                    <h4 style="color: #10b981;">📊 Quality Filtered</h4>
                    <p style="color: #d1d5db; font-size: 0.9rem;">High-quality educational content from trusted channels</p>
                </div>
                <div style="text-align: center; padding: 1rem; background: rgba(16, 185, 129, 0.1); border-radius: 8px;">
                    <h4 style="color: #f59e0b;">⏱️ Optimized Length</h4>
                    <p style="color: #d1d5db; font-size: 0.9rem;">Medium-length videos for focused learning sessions</p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

# Old render_progress_indicator function removed - now using show_horizontal_progress

def reset_learning_session():
    """Reset the learning session to start fresh"""
    keys_to_remove = [
        'current_step', 'user_input', 'roadmap_output', 'content_output', 
        'quiz_data', 'flashcard_output', 'content', 'roadmap', 'quiz',
        'user_answers', 'quiz_score', 'quiz_passed', 'graph_run_status'
    ]
    for key in keys_to_remove:
        if key in st.session_state:
            del st.session_state[key]
    
    # Reset to initial state
    st.session_state['current_step'] = 1

def show_loading_animation(message):
    """Shows a loading animation with message"""
    return f"""
    <div style="text-align: center; padding: 2rem;">
        <div class="loading-spinner"></div>
        <p style="margin-top: 1rem; color: #8b5cf6; font-weight: 700; font-size: 1.1rem;"><strong>{message}</strong></p>
    </div>
    """

def show_horizontal_progress(current_phase):
    """Display horizontal progress indicators with proper styling"""
    steps = [
        {"title": "Input", "icon": "📝"},
        {"title": "Roadmap", "icon": "🗺️"},
        {"title": "Content", "icon": "📚"},
        {"title": "Assessment", "icon": "❓"}
    ]
    
    # Ensure current_phase doesn't exceed the number of steps
    current_phase = min(current_phase, len(steps))
    
    # Calculate progress percentage
    progress_percentage = (current_phase / len(steps)) * 100
    
    st.markdown("### 📈 Learning Journey Progress")
    
    # Progress bar
    st.progress(progress_percentage / 100)
    st.markdown(f"**Progress: {progress_percentage:.0f}% Complete**")
    st.markdown("")
    
    # Create columns for horizontal layout
    cols = st.columns(len(steps))
    
    for i, (col, step) in enumerate(zip(cols, steps), 1):
        with col:
            if i <= current_phase:
                # Completed step
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #10b981, #059669); border-radius: 15px; border: 2px solid #10b981;">
                    <div style="font-size: 2rem; margin-bottom: 0.5rem;">{step["icon"]}</div>
                    <div style="color: white; font-weight: bold; font-size: 0.9rem;">{step["title"]}</div>
                    <div style="color: #d1fae5; font-size: 0.8rem; margin-top: 0.3rem;">✅ Completed</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                # Pending step
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #6b7280, #4b5563); border-radius: 15px; border: 2px solid #6b7280; opacity: 0.6;">
                    <div style="font-size: 2rem; margin-bottom: 0.5rem;">{step["icon"]}</div>
                    <div style="color: white; font-weight: bold; font-size: 0.9rem;">{step["title"]}</div>
                    <div style="color: #d1d5db; font-size: 0.8rem; margin-top: 0.3rem;">⏳ Pending</div>
                </div>
                """, unsafe_allow_html=True)
    
    # Show completion message if all phases are done
    if current_phase >= len(steps):
        st.success("🎉 **Congratulations! You've completed your learning journey!**")
        st.balloons()
    
    # Add connecting line animation
    st.markdown("""
    <style>
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.7); }
        70% { box-shadow: 0 0 0 10px rgba(59, 130, 246, 0); }
        100% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0); }
    }
    </style>
    """, unsafe_allow_html=True)

# --- Chatbot Functions ---

def get_teacher_response(user_message, subject=None):
    """Generate teacher response using GPT-5 mini model"""
    
    # Determine subject context
    if subject is None and st.session_state.get('user_input'):
        subject = st.session_state['user_input'].get('subject', 'General Studies')
    elif subject is None:
        subject = 'General Studies'
    
    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Create system prompt for teacher persona
        system_prompt = f"""You are a Senior Teacher Assistant specializing in {subject}. You are an experienced, knowledgeable, and supportive educator who:

- Provides clear, detailed explanations of concepts
- Offers practical study strategies and learning techniques
- Gives encouragement and motivation to students
- Uses examples and analogies to make complex topics understandable
- Adapts explanations to different learning levels
- Provides exam preparation tips and assessment strategies
- Offers career guidance related to the subject
- Uses emojis and formatting to make responses engaging
- Always maintains a supportive, patient, and professional tone

Your expertise is in {subject}, but you can help with general learning strategies too. Always be helpful, encouraging, and educational in your responses."""
        
        # Generate response using GPT-4 mini
        response = client.chat.completions.create(
            model="gpt-5-mini-2025-08-07",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
           
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        # Fallback response if API fails
        return f"""I apologize, but I'm having trouble connecting right now. However, I'm here to help you with **{subject}**! 🎓

📚 **I can assist you with:**
- Concept explanations and clarifications
- Study strategies and learning techniques
- Problem-solving approaches
- Exam preparation tips
- Career guidance

💡 **Please try asking your question again, and I'll do my best to help you succeed in your learning journey!**

Error details (for troubleshooting): {str(e)}"""

# --- Fallback Functions ---

def fallback_roadmap(user_input):
    """Generate a fallback roadmap when LangGraph is not available"""
    subject = user_input.get('subject', 'the topic')
    level = user_input.get('level', 'Beginner')
    
    return f"""# 🗺️ Learning Roadmap for {subject}

## 📚 **Subject**: {subject}
## 🎯 **Level**: {level}

### Phase 1: Foundation Building (Week 1-2)
- **Core Concepts**: Understanding the fundamentals of {subject}
- **Basic Terminology**: Learn key terms and definitions
- **Initial Setup**: Get familiar with tools and resources
- **Practice**: Simple exercises to build confidence

### Phase 2: Skill Development (Week 3-4)
- **Intermediate Concepts**: Build upon foundation knowledge
- **Hands-on Practice**: Work with real examples
- **Problem Solving**: Apply concepts to practical scenarios
- **Project Work**: Start a small project

### Phase 3: Advanced Application (Week 5-6)
- **Advanced Topics**: Explore complex concepts
- **Integration**: Combine different aspects of {subject}
- **Real-world Applications**: Understand industry use cases
- **Portfolio Development**: Create showcase projects

### 🎯 **Learning Objectives**
1. Master fundamental concepts of {subject}
2. Develop practical skills through hands-on experience
3. Build confidence in applying knowledge
4. Create a portfolio of work

### 📈 **Success Metrics**
- Complete all practice exercises
- Pass knowledge assessments
- Successfully complete final project
- Demonstrate understanding through application

*Let's begin your learning journey!*"""

def fallback_content(user_input):
    """Generate fallback content when LangGraph is not available"""
    subject = user_input.get('subject', 'the topic')
    level = user_input.get('level', 'Beginner')
    
    return f"""# 📚 Learning Content: {subject}

## Welcome to Your {subject} Learning Journey!

### 🎯 **What You'll Learn**
This comprehensive guide will take you through the essential concepts of **{subject}** at the **{level}** level.

### 📖 **Module 1: Introduction to {subject}**

#### **Core Concepts**
{subject} is a fundamental area of study that encompasses various important principles and applications. As a {level.lower()} learner, you'll start with the basics and gradually build up your knowledge.

**Key Points:**
- Understanding the basic principles
- Learning fundamental terminology
- Exploring practical applications
- Building a strong foundation

#### **Why Learn {subject}?**
- **Career Opportunities**: Opens doors to various professional paths
- **Problem Solving**: Develops critical thinking skills
- **Innovation**: Enables creative solutions to real-world problems
- **Personal Growth**: Expands your knowledge and capabilities

### 📖 **Module 2: Fundamental Principles**

#### **Getting Started**
Begin with these core concepts:

1. **Basic Terminology**: Learn the essential vocabulary
2. **Core Principles**: Understand the fundamental rules and guidelines
3. **Common Patterns**: Recognize typical structures and approaches
4. **Best Practices**: Follow established conventions and standards

#### **Practical Applications**
- Real-world examples and use cases
- Step-by-step tutorials and guides
- Hands-on exercises and projects
- Interactive demonstrations

### 📖 **Module 3: Building Your Skills**

#### **Practice Exercises**
1. **Beginner Level**: Simple exercises to build confidence
2. **Intermediate Level**: More complex challenges
3. **Advanced Level**: Real-world problem solving

#### **Projects and Applications**
- Create your first {subject} project
- Apply concepts to practical scenarios
- Build a portfolio of work
- Demonstrate your learning

### 🎯 **Next Steps**
1. Complete the knowledge assessment
2. Practice with hands-on exercises
3. Work on a personal project
4. Continue learning advanced topics

**Remember**: Learning is a journey, not a destination. Take your time, practice regularly, and don't hesitate to ask questions!"""

def generate_fallback_quiz(user_input):
    """Generate fallback quiz when LangGraph is not available"""
    subject = user_input.get('subject', 'the topic')
    
    return f"""# ❓ Knowledge Assessment: {subject}

## Test Your Understanding!

Answer the following questions to assess your learning progress. Take your time and think carefully about each question.

### **Question 1**
What is the most important foundational concept in {subject}?

**A)** Understanding basic terminology and definitions  
**B)** Memorizing all advanced techniques  
**C)** Learning only practical applications  
**D)** Skipping theoretical knowledge  

---

### **Question 2**
When learning {subject}, what should be your first priority?

**A)** Advanced project development  
**B)** Building a strong foundation  
**C)** Learning only shortcuts  
**D)** Avoiding practice exercises  

---

### **Question 3**
What is the best approach to mastering {subject}?

**A)** Consistent practice and application  
**B)** Only reading theoretical materials  
**C)** Rushing through all topics quickly  
**D)** Avoiding challenging problems  

---

### **Question 4**
Why is hands-on practice important in {subject}?

**A)** It's not important at all  
**B)** It helps reinforce theoretical knowledge  
**C)** It's only for advanced learners  
**D)** It's too time-consuming  

---

### **Question 5**
What should you do when facing a difficult concept in {subject}?

**A)** Skip it completely  
**B)** Give up immediately  
**C)** Break it down into smaller parts  
**D)** Memorize without understanding  

---

### **Question 6**
How can you apply {subject} knowledge effectively?

**A)** By working on real-world projects  
**B)** By only studying theory  
**C)** By avoiding practical work  
**D)** By learning everything at once  

---

### **Question 7**
What is the benefit of creating a portfolio in {subject}?

**A)** It's unnecessary  
**B)** It demonstrates your skills and progress  
**C)** It's too much work  
**D)** It's only for professionals  

---

### **Question 8**
When should you seek help while learning {subject}?

**A)** Never ask for help  
**B)** Only when completely stuck  
**C)** Whenever you need clarification  
**D)** Only from textbooks  

---

### **Question 9**
What makes a good learning strategy for {subject}?

**A)** Combining theory with practice  
**B)** Only theoretical study  
**C)** Avoiding challenging topics  
**D)** Learning everything simultaneously  

---

### **Question 10**
How should you measure your progress in {subject}?

**A)** Only by test scores  
**B)** By practical application and understanding  
**C)** By speed of completion  
**D)** By comparison with others  

---

## 📝 **Reflection Questions**
After answering the quiz, consider:
1. Which concepts do you feel most confident about?
2. What areas need more practice and study?
3. How can you apply this knowledge practically?

**Good luck with your assessment!**"""

def fallback_feedback(user_input):
    """Generate fallback feedback when LangGraph is not available"""
    subject = user_input.get('subject', 'the topic')
    level = user_input.get('level', 'Beginner')
    
    return f"""# 🔄 Learning Feedback & Review

## 🎉 Congratulations on Completing Your {subject} Learning Journey!

### 📊 **Your Learning Progress**

**Subject**: {subject}  
**Level**: {level}  
**Status**: Learning Journey Completed ✅

### 🌟 **What You've Accomplished**

#### ✅ **Completed Modules**
1. **Roadmap Creation** - You started with a clear learning path
2. **Content Mastery** - You studied comprehensive learning materials
3. **Knowledge Assessment** - You tested your understanding
4. **Feedback & Review** - You're reflecting on your progress

#### 🎯 **Skills Developed**
- Fundamental understanding of {subject}
- Practical application abilities
- Problem-solving skills
- Critical thinking development

### 💡 **Key Insights & Recommendations**

#### **Strengths Identified**
- **Commitment**: You completed the full learning journey
- **Engagement**: You actively participated in all phases
- **Growth Mindset**: You embraced challenges and learning opportunities

#### **Areas for Continued Growth**
1. **Deepen Understanding**: Continue exploring advanced topics in {subject}
2. **Practical Application**: Work on more complex real-world projects
3. **Community Engagement**: Join learning communities and forums
4. **Teaching Others**: Share your knowledge to reinforce learning

### 🚀 **Next Steps for Your Learning Journey**

#### **Immediate Actions (Next 1-2 weeks)**
- [ ] Review and practice key concepts
- [ ] Start a personal project applying {subject} knowledge
- [ ] Connect with other learners in the field
- [ ] Set up a regular study schedule

#### **Medium-term Goals (Next 1-3 months)**
- [ ] Explore advanced topics in {subject}
- [ ] Build a portfolio of projects
- [ ] Seek mentorship or guidance
- [ ] Consider formal certifications

#### **Long-term Vision (3-12 months)**
- [ ] Become proficient in practical applications
- [ ] Contribute to {subject} community
- [ ] Mentor other beginners
- [ ] Explore related fields and specializations

### 📚 **Recommended Resources**

#### **For Continued Learning**
- Advanced courses and tutorials
- Professional communities and forums
- Industry blogs and publications
- Hands-on workshops and bootcamps

#### **For Practice**
- Open-source projects
- Personal challenge projects
- Coding competitions (if applicable)
- Real-world problem solving

### 🎯 **Learning Tips for Success**

1. **Stay Consistent**: Regular practice is better than intensive cramming
2. **Stay Curious**: Always ask "why" and "how" to deepen understanding
3. **Stay Connected**: Engage with the learning community
4. **Stay Challenged**: Push yourself with increasingly difficult problems

### 💬 **Final Message**

You've taken an important step in your learning journey. Remember that mastery is a continuous process, and every expert was once a beginner. Keep practicing, stay curious, and don't hesitate to seek help when needed.

**Your dedication to learning {subject} will open new opportunities and help you achieve your goals!**

---

*Ready to continue your learning adventure? Consider exploring related topics or diving deeper into advanced {subject} concepts!*"""

def render_chatbot():
    """Render the complete chatbot interface"""
    
    st.markdown("""
    
        <div class="chatbot-container">
            <div class="chat-header">
                🎓 Senior Teacher Assistant
                <br><small style="color: #fff176; font-size: 0.9rem;">Your Personal Learning Mentor</small>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Initialize with welcome message if no messages exist
    if not st.session_state['chat_messages']:
        subject = st.session_state.get('user_input', {}).get('subject', 'your chosen subject')
        welcome_msg = f"""Welcome! I'm your Senior Teacher Assistant! 👨‍🏫

I'm here to help you excel in **{subject}** and provide guidance as an experienced educator. 

**I can help you with:**
📚 Concept explanations and clarifications
🎯 Study strategies and learning techniques
💡 Problem-solving approaches
📝 Exam preparation and tips
🚀 Career guidance and opportunities
❓ Answering your questions about {subject}

Feel free to ask me anything! How can I assist your learning journey today?"""
        
        st.session_state['chat_messages'].append({
            'type': 'bot',
            'content': welcome_msg,
            'timestamp': time.time()
        })
    
    # Chat messages container with improved styling
    st.markdown('<div class="chat-messages">', unsafe_allow_html=True)
    
    # Display chat messages
    for message in st.session_state['chat_messages']:
        if message['type'] == 'user':
            st.markdown(f"""
                <div style="display: flex; justify-content: flex-end; align-items: center; margin: 1rem 0; gap: 8px;">
                    <div class="user-message">
                        {message['content']}
                    </div>
                    <div class="user-avatar">👤</div>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
                <div style="display: flex; justify-content: flex-start; align-items: flex-start; margin: 1rem 0; gap: 8px;">
                    <div class="bot-avatar">🎓</div>
                    <div class="bot-message">
                        {message['content']}
                    </div>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Chat input section with better styling
    st.markdown("""
        <div style="margin-top: 1.5rem; padding-top: 1rem; border-top: 2px solid rgba(255, 235, 59, 0.3);">
            <h4 style="color: #ffeb3b; margin-bottom: 1rem;">💬 Send a Message</h4>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([4, 1])
    with col1:
        user_input = st.text_input(
            "Type your message...",
            key="chat_input_field",
            placeholder="Ask me anything about your studies...",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.button("Send 📤", key="send_chat")
    
    # Handle message sending
    if send_button and user_input.strip():
        # Add user message
        st.session_state['chat_messages'].append({
            'type': 'user',
            'content': user_input.strip(),
            'timestamp': time.time()
        })
        
        # Show typing indicator
        with st.spinner("Teacher is thinking..."):
            time.sleep(1)  # Simulate thinking time
            
            # Generate and add bot response
            bot_response = get_teacher_response(user_input.strip())
            st.session_state['chat_messages'].append({
                'type': 'bot',
                'content': bot_response,
                'timestamp': time.time()
            })
        
        # Clear input and rerun
        st.rerun()
    
    # Quick action buttons with better styling
    st.markdown("""
        <div style="margin-top: 2rem; padding: 1.5rem; background: rgba(45, 45, 45, 0.6); border-radius: 12px; border: 1px solid rgba(255, 235, 59, 0.3);">
            <h3 style="color: #ffeb3b; margin-bottom: 1rem; text-align: center;">🚀 Quick Actions</h3>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📚 Study Tips", use_container_width=True, type="secondary"):
            quick_message = "Can you give me some study tips?"
            st.session_state['chat_messages'].append({
                'type': 'user',
                'content': quick_message,
                'timestamp': time.time()
            })
            bot_response = get_teacher_response(quick_message)
            st.session_state['chat_messages'].append({
                'type': 'bot',
                'content': bot_response,
                'timestamp': time.time()
            })
            st.rerun()
    
    with col2:
        if st.button("🎯 Exam Prep", use_container_width=True, type="secondary"):
            quick_message = "How should I prepare for my exam?"
            st.session_state['chat_messages'].append({
                'type': 'user',
                'content': quick_message,
                'timestamp': time.time()
            })
            bot_response = get_teacher_response(quick_message)
            st.session_state['chat_messages'].append({
                'type': 'bot',
                'content': bot_response,
                'timestamp': time.time()
            })
            st.rerun()
    
    # Clear chat option with better styling
    st.markdown("""
        <div style="margin-top: 1.5rem; padding-top: 1rem; border-top: 1px solid rgba(255, 235, 59, 0.3);">
        </div>
    """, unsafe_allow_html=True)
    
    if st.button("🗑️ Clear Chat History", use_container_width=True, type="secondary"):
        st.session_state['chat_messages'] = []
        st.rerun()

def render_video_learning_page():
    """Render the video learning page with AI-powered video recommendations"""
    st.markdown("""
        <div style="text-align: center; padding: 3rem 0; background: linear-gradient(135deg, #1f2937, #374151); 
                    border-radius: 20px; margin-bottom: 3rem; border: 3px solid #8b5cf6;">
            <h1 style="color: #8b5cf6; margin: 0; font-size: 3rem;">🎥 Video Learning Hub</h1>
            <p style="color: #06b6d4; margin: 1rem 0 0 0; font-size: 1.2rem;">AI-Powered Educational Video Discovery</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Learning subject input
    col1, col2 = st.columns([2, 1])
    
    with col1:
        subject = st.text_input(
            "📚 What subject would you like to learn?",
            placeholder="e.g., Python Programming, Machine Learning, Data Science...",
            help="Enter any subject and our AI will find the best educational videos for you!"
        )
    
    with col2:
        level = st.selectbox(
            "🎯 Your Level",
            ["Beginner", "Intermediate", "Advanced"],
            help="Select your current knowledge level"
        )
    
    if subject:
        # Show AI agent working
        with st.spinner(f'🤖 AI Video Agent is searching for {subject} content...'):
            time.sleep(1.5)  # Simulate AI processing
        
        st.success(f"✨ Found amazing {subject} learning content for {level} level!")
        
        # Render video recommendations
        st.markdown("""
            <div style="margin: 2rem 0; padding: 1.5rem; background: linear-gradient(135deg, #1f2937, #374151); 
                        border-radius: 15px; border: 2px solid #06b6d4;">
                <h3 style="color: #06b6d4; margin-bottom: 1rem;">📚 AI-Curated Learning Videos</h3>
            </div>
        """, unsafe_allow_html=True)
        
        # Generate AI recommendations and display videos
        with st.spinner('🤖 AI Agent is finding the best videos for you...'):
            queries = generate_video_recommendations(subject, level)
            time.sleep(1)  # Simulate processing time
        
        # Display videos for each query
        for i, query in enumerate(queries, 1):
            st.markdown(f"""
                <div style="margin: 2rem 0; padding: 1.5rem; background: linear-gradient(135deg, #1f2937, #374151); 
                            border-radius: 15px; border: 2px solid #06b6d4;">
                    <h3 style="color: #06b6d4; margin-bottom: 1rem;">📚 Learning Module {i}</h3>
                    <p style="color: #d1d5db; margin-bottom: 1rem;">Topic: "{query}"</p>
                </div>
            """, unsafe_allow_html=True)
            
            # Search and display videos
            videos = search_youtube_videos(query, max_results=2)
            
            if videos:
                cols = st.columns(2)
                for j, video in enumerate(videos[:2]):
                    with cols[j]:
                        # Video info card
                        st.markdown(f"""
                            <div style="background: rgba(75, 85, 99, 0.4); padding: 1rem; border-radius: 10px; 
                                        border: 1px solid rgba(139, 92, 246, 0.3); margin-bottom: 1rem;">
                                <h5 style="color: #8b5cf6; margin-bottom: 0.5rem;">{video.get('title', 'Educational Video')}</h5>
                                <p style="color: #9ca3af; font-size: 0.9rem; margin-bottom: 0.5rem;">📺 {video.get('channel', 'Educational Channel')}</p>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        # Embed video using Streamlit's built-in video component
                        video_url = f"https://www.youtube.com/watch?v={video['id']}"
                        st.write(f"🎥 **{video.get('title', 'Educational Video')}**")
                        st.write(f"[Watch on YouTube]({video_url})")
                        
                        # YouTube embed using iframe
                        st.markdown(f"""
                            <div style="position: relative; width: 100%; height: 0; padding-bottom: 56.25%; border-radius: 8px; overflow: hidden; margin: 1rem 0;">
                                <iframe 
                                    src="https://www.youtube.com/embed/{video['id']}?rel=0&modestbranding=1&fs=1&cc_load_policy=1" 
                                    style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; border: none;"
                                    allowfullscreen>
                                </iframe>
                            </div>
                        """, unsafe_allow_html=True)
            
            st.markdown("---")
        
        # Additional learning suggestions using Streamlit layout
        st.markdown("""
            <div style="margin-top: 3rem; padding: 2rem; background: linear-gradient(135deg, #1f2937, #374151); 
                        border-radius: 15px; border: 2px solid #06b6d4; text-align: center;">
                <h3 style="color: #06b6d4;">💡 Pro Learning Tips</h3>
            </div>
        """, unsafe_allow_html=True)
        
        # Use Streamlit columns for better rendering
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
                <div style="padding: 1rem; background: rgba(139, 92, 246, 0.1); border-radius: 8px; text-align: center;">
                    <h4 style="color: #8b5cf6;">⏰ Take Notes</h4>
                    <p style="color: #d1d5db; font-size: 0.9rem;">Pause videos to write down key concepts</p>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
                <div style="padding: 1rem; background: rgba(6, 182, 212, 0.1); border-radius: 8px; text-align: center;">
                    <h4 style="color: #06b6d4;">🔄 Practice Along</h4>
                    <p style="color: #d1d5db; font-size: 0.9rem;">Code or practice while watching</p>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
                <div style="padding: 1rem; background: rgba(16, 185, 129, 0.1); border-radius: 8px; text-align: center;">
                    <h4 style="color: #10b981;">📝 Review Later</h4>
                    <p style="color: #d1d5db; font-size: 0.9rem;">Come back to reinforce learning</p>
                </div>
            """, unsafe_allow_html=True)
    
    else:
        # Show welcome screen with examples - using proper Streamlit components
        st.markdown("""
            <div style="text-align: center; padding: 3rem; background: linear-gradient(135deg, #374151, #4b5563); 
                        border-radius: 15px; margin: 2rem 0;">
                <h2 style="color: #8b5cf6; margin-bottom: 2rem;">🌟 Start Your Learning Journey</h2>
                <p style="color: #d1d5db; font-size: 1.1rem; margin-bottom: 2rem;">Enter a subject above and let our AI agent find the perfect educational videos for you!</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Use Streamlit columns for better layout
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
                <div style="padding: 1.5rem; background: rgba(139, 92, 246, 0.1); border-radius: 10px; border: 1px solid #8b5cf6; text-align: center;">
                    <h3 style="color: #8b5cf6;">🐍 Programming</h3>
                    <p style="color: #d1d5db;">Python, JavaScript, Java, C++</p>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
                <div style="padding: 1.5rem; background: rgba(6, 182, 212, 0.1); border-radius: 10px; border: 1px solid #06b6d4; text-align: center;">
                    <h3 style="color: #06b6d4;">🤖 AI & ML</h3>
                    <p style="color: #d1d5db;">Machine Learning, Deep Learning, Data Science</p>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
                <div style="padding: 1.5rem; background: rgba(16, 185, 129, 0.1); border-radius: 10px; border: 1px solid #10b981; text-align: center;">
                    <h3 style="color: #10b981;">🌐 Web Dev</h3>
                    <p style="color: #d1d5db;">HTML, CSS, React, Node.js</p>
                </div>
            """, unsafe_allow_html=True)

def render_mock_interview_page():
    """Render the comprehensive mock interview page with OpenCV monitoring"""
    
    st.markdown("""
        <div style="text-align: center; padding: 3rem 0; background: linear-gradient(135deg, #1f2937, #374151); 
                    border-radius: 20px; margin-bottom: 3rem; border: 3px solid #8b5cf6;">
            <h1 style="color: #8b5cf6; margin: 0; font-size: 3rem;">🎤 AI Mock Interview System</h1>
            <p style="color: #06b6d4; margin: 1rem 0 0 0; font-size: 1.2rem;">Practice with AI-Powered Interviews & Get Instant Feedback</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Check if interview module is available
    if not INTERVIEW_AVAILABLE:
        st.error("❌ Interview module is not available.")
        if 'import_error_message' in globals():
            st.error(f"Error details: {import_error_message}")
        st.info("💡 Solution: Restart the Streamlit server completely (Ctrl+C and run again)")
        st.code("streamlit run app.py", language="bash")
        return
    
    # If no active interview, show setup page
    if not st.session_state.get('interview_active', False):
        render_interview_setup()
    else:
        # Show active interview
        render_active_interview()


def render_interview_setup():
    """Render interview setup page"""
    
    st.markdown("""
        <div style="background: linear-gradient(135deg, #1f2937, #374151); padding: 2rem; 
                    border-radius: 15px; border: 2px solid #8b5cf6; margin-bottom: 2rem;">
            <h2 style="color: #8b5cf6; text-align: center;">🎯 Setup Your Mock Interview</h2>
            <p style="color: #d1d5db; text-align: center;">Choose interview type and role to begin</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Initialize setup state
    if 'interview_setup_type' not in st.session_state:
        st.session_state['interview_setup_type'] = None
    
    # Interview type selection
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div style="background: rgba(139, 92, 246, 0.1); padding: 1.5rem; border-radius: 12px; 
                        border: 2px solid #8b5cf6; margin-bottom: 1rem;">
                <h3 style="color: #8b5cf6; text-align: center;">💻 Technical Interview</h3>
                <p style="color: #d1d5db; text-align: center;">Test your technical knowledge and problem-solving skills</p>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button("Select Technical Interview", key="btn_tech", use_container_width=True, type="primary"):
            st.session_state['interview_setup_type'] = 'technical'
            st.rerun()
    
    with col2:
        st.markdown("""
            <div style="background: rgba(6, 182, 212, 0.1); padding: 1.5rem; border-radius: 12px; 
                        border: 2px solid #06b6d4; margin-bottom: 1rem;">
                <h3 style="color: #06b6d4; text-align: center;">🤝 HR Interview</h3>
                <p style="color: #d1d5db; text-align: center;">Practice behavioral questions and communication skills</p>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button("Select HR Interview", key="btn_hr", use_container_width=True, type="primary"):
            st.session_state['interview_setup_type'] = 'hr'
            st.rerun()
    
    # Show role selection based on type
    if st.session_state.get('interview_setup_type') == 'technical':
        st.markdown("---")
        st.markdown("""
            <h3 style="color: #8b5cf6; text-align: center; margin: 2rem 0;">🎯 Select Your Technical Role</h3>
        """, unsafe_allow_html=True)
        
        roles = {
            'python_developer': '🐍 Python Developer',
            'web_developer': '🌐 Web Developer',
            'data_scientist': '📊 Data Scientist',
            'machine_learning': '🤖 Machine Learning Engineer',
            'devops': '⚙️ DevOps Engineer',
            'fullstack': '💻 Full Stack Developer',
            'backend': '🔧 Backend Developer',
            'frontend': '🎨 Frontend Developer'
        }
        
        selected_role_display = st.selectbox(
            "Choose your role:", 
            list(roles.values()),
            key="role_selector"
        )
        role_key = [k for k, v in roles.items() if v == selected_role_display][0]
        
        num_questions = st.slider("Number of questions:", 3, 10, 5, key="tech_questions")
        
        col_a, col_b = st.columns([1, 1])
        with col_a:
            if st.button("🚀 Start Technical Interview", key="start_tech", use_container_width=True, type="primary"):
                # Initialize interview session
                session = InterviewSession('technical', role_key)
                session.initialize_questions(num_questions)
                st.session_state['interview_session'] = session
                st.session_state['interview_active'] = True
                st.session_state['interview_setup_type'] = None
                st.rerun()
        
        with col_b:
            if st.button("⬅️ Back", key="back_tech", use_container_width=True, type="secondary"):
                st.session_state['interview_setup_type'] = None
                st.rerun()
    
    elif st.session_state.get('interview_setup_type') == 'hr':
        st.markdown("---")
        st.markdown("""
            <h3 style="color: #06b6d4; text-align: center; margin: 2rem 0;">🤝 Configure HR Interview</h3>
        """, unsafe_allow_html=True)
        
        num_questions = st.slider("Number of questions:", 3, 10, 5, key="hr_questions")
        
        col_a, col_b = st.columns([1, 1])
        with col_a:
            if st.button("🚀 Start HR Interview", key="start_hr", use_container_width=True, type="primary"):
                # Initialize interview session
                session = InterviewSession('hr')
                session.initialize_questions(num_questions)
                st.session_state['interview_session'] = session
                st.session_state['interview_active'] = True
                st.session_state['interview_setup_type'] = None
                st.rerun()
        
        with col_b:
            if st.button("⬅️ Back", key="back_hr", use_container_width=True, type="secondary"):
                st.session_state['interview_setup_type'] = None
                st.rerun()
    
    # Features section
    st.markdown("---")
    st.markdown("""
        <h3 style="color: #8b5cf6; text-align: center; margin: 2rem 0;">✨ Interview Features</h3>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
            <div style="background: rgba(139, 92, 246, 0.1); padding: 1.5rem; border-radius: 10px; 
                        border: 1px solid #8b5cf6; text-align: center;">
                <h2 style="color: #8b5cf6; margin: 0;">📹</h2>
                <h4 style="color: #8b5cf6;">Video Monitoring</h4>
                <p style="color: #d1d5db; font-size: 0.9rem;">OpenCV-powered behavior analysis</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div style="background: rgba(6, 182, 212, 0.1); padding: 1.5rem; border-radius: 10px; 
                        border: 1px solid #06b6d4; text-align: center;">
                <h2 style="color: #06b6d4; margin: 0;">🤖</h2>
                <h4 style="color: #06b6d4;">AI Evaluation</h4>
                <p style="color: #d1d5db; font-size: 0.9rem;">GPT-4o mini powered analysis</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
            <div style="background: rgba(16, 185, 129, 0.1); padding: 1.5rem; border-radius: 10px; 
                        border: 1px solid #10b981; text-align: center;">
                <h2 style="color: #10b981; margin: 0;">📊</h2>
                <h4 style="color: #10b981;">Detailed Report</h4>
                <p style="color: #d1d5db; font-size: 0.9rem;">Comprehensive feedback & scoring</p>
            </div>
        """, unsafe_allow_html=True)


def render_active_interview():
    """Render active interview interface"""
    
    session = st.session_state.get('interview_session')
    if not session:
        st.error("Interview session not found")
        return
    
    # Check if interview is completed
    if session.is_completed():
        render_interview_report()
        return
    
    # Progress bar
    progress = session.get_progress()
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #1f2937, #374151); padding: 1.5rem; 
                    border-radius: 15px; border: 2px solid #8b5cf6; margin-bottom: 2rem;">
            <h3 style="color: #8b5cf6; text-align: center;">Interview Progress</h3>
            <p style="color: #d1d5db; text-align: center;">Question {progress['current'] + 1} of {progress['total']}</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.progress(progress['percentage'] / 100)
    
    # Camera section
    st.markdown("---")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Question display
        current_question = session.get_current_question()
        if current_question:
            difficulty_color = {
                'easy': '#10b981',
                'medium': '#f59e0b',
                'hard': '#ef4444'
            }.get(current_question.get('difficulty', 'medium'), '#f59e0b')
            
            st.markdown(f"""
                <div style="background: rgba(75, 85, 99, 0.4); padding: 2rem; border-radius: 15px; 
                            border: 2px solid #8b5cf6; margin-bottom: 1.5rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                        <h3 style="color: #8b5cf6; margin: 0;">❓ Question {progress['current'] + 1}</h3>
                        <span style="color: {difficulty_color}; font-weight: bold; padding: 0.5rem 1rem; 
                                     background: rgba(75, 85, 99, 0.3); border-radius: 20px;">
                            {current_question.get('difficulty', 'medium').upper()}
                        </span>
                    </div>
                    <p style="color: #e5e7eb; font-size: 1.1rem; line-height: 1.6; margin-bottom: 1rem;">
                        {current_question['question']}
                    </p>
                    <p style="color: #9ca3af; font-size: 0.9rem; margin: 0;">
                        <strong>Topic:</strong> {current_question.get('topic', 'General')}
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            # Answer input
            st.markdown("""
                <h4 style="color: #06b6d4; margin-bottom: 1rem;">💬 Your Answer:</h4>
            """, unsafe_allow_html=True)
            
            # Voice recording section
            st.markdown("""
                <div style="background: rgba(59, 130, 246, 0.1); padding: 1rem; border-radius: 10px; 
                            border: 1px solid #3b82f6; margin-bottom: 1rem;">
                    <p style="color: #60a5fa; margin: 0; font-size: 0.9rem;">
                        🎤 Click "Record Answer" to speak your answer. Transcription will appear below.
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            # Check recording status
            recording_was_active = st.session_state.get(f'recording_was_active_{progress["current"]}', False)
            
            if session.is_recording_active():
                st.markdown("""
                    <div style="background: rgba(239, 68, 68, 0.2); padding: 1rem; border-radius: 10px; 
                                border: 2px solid #ef4444; margin-bottom: 1rem; text-align: center;">
                        <h3 style="color: #ef4444; margin: 0;">🔴 RECORDING IN PROGRESS...</h3>
                        <p style="color: #fca5a5; margin: 0.5rem 0 0 0;">Please speak clearly into your microphone</p>
                    </div>
                """, unsafe_allow_html=True)
                
                st.info("💡 Recording is in progress. Page will refresh automatically when done.")
                st.session_state[f'recording_was_active_{progress["current"]}'] = True
                
                # Single refresh after 2 seconds to check status
                time.sleep(2)
                st.rerun()
            elif recording_was_active:
                # Recording just completed, refresh once to show transcription
                st.session_state[f'recording_was_active_{progress["current"]}'] = False
                st.rerun()
            
            # Show current transcription
            current_transcription = session.get_transcription()
            
            if current_transcription:
                st.markdown("""
                    <h5 style="color: #10b981; margin-top: 1rem; margin-bottom: 0.5rem;">✅ Live Transcription:</h5>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                    <div style="background: rgba(16, 185, 129, 0.1); padding: 1.5rem; border-radius: 10px; 
                                border: 2px solid #10b981; margin-bottom: 1rem;">
                        <p style="color: #d1d5db; font-size: 1rem; line-height: 1.6; margin: 0;">
                            {current_transcription}
                        </p>
                    </div>
                """, unsafe_allow_html=True)
            
            # Allow manual text editing of transcription
            answer = st.text_area(
                "Edit or type your answer here (optional):",
                value=current_transcription if current_transcription else "",
                height=150,
                key=f"answer_{progress['current']}",
                placeholder="Click 'Record Answer' to speak, or type your answer here manually...",
                label_visibility="visible"
            )
            
            # Button row for recording and submission
            col_btn1, col_btn2, col_btn3 = st.columns(3)
            
            with col_btn1:
                if not session.is_recording_active():
                    if st.button("🎤 Record Answer", use_container_width=True, type="primary", key=f"record_{progress['current']}"):
                        # Start recording in background (30 seconds max)
                        session.start_voice_recording(duration=30, method="google")
                        st.rerun()
                else:
                    st.button("⏺️ Recording...", use_container_width=True, disabled=True, key=f"recording_{progress['current']}")
            
            with col_btn2:
                if st.button("✅ Submit Answer", use_container_width=True, type="primary", key=f"submit_{progress['current']}"):
                    if answer.strip():
                        with st.spinner("🤖 AI is analyzing your answer..."):
                            session.submit_answer(answer.strip())
                            time.sleep(1.5)  # Simulate analysis
                        st.success("✅ Answer submitted successfully!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Please provide an answer before submitting! Use 'Record Answer' or type manually.")
            
            with col_btn3:
                if st.button("⏭️ Skip Question", use_container_width=True, type="secondary", key=f"skip_{progress['current']}"):
                    session.submit_answer("No answer provided")
                    st.warning("Question skipped")
                    time.sleep(0.5)
                    st.rerun()
    
    with col2:
        # Camera control section
        st.markdown("""
            <div style="background: rgba(75, 85, 99, 0.4); padding: 1rem; border-radius: 15px; 
                        border: 2px solid #06b6d4; margin-bottom: 1rem;">
                <h4 style="color: #06b6d4; text-align: center; margin-bottom: 1rem;">📹 Camera Monitor</h4>
                <p style="color: #d1d5db; text-align: center; font-size: 0.9rem;">
                    Camera will open in separate window
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        # Start/Stop camera buttons
        col_cam1, col_cam2 = st.columns(2)
        
        with col_cam1:
            if st.button("📸 Start Camera", key="start_cam", use_container_width=True, type="primary"):
                if session.start_camera():
                    st.success("✅ Camera window opened!")
                    st.info("📹 Camera monitoring in separate window. Press 'q' in camera window to close.")
                else:
                    st.error("❌ Failed to open camera. Please check connection.")
        
        with col_cam2:
            if st.button("⏹️ Stop Camera", key="stop_cam", use_container_width=True, type="secondary"):
                session.stop_camera()
                st.info("Camera stopped")
        
        # Update camera if active
        if session.camera_active:
            behavior = session.update_camera()
            
            if behavior:
                # Show real-time behavior stats
                st.markdown("""
                    <div style="background: rgba(16, 185, 129, 0.1); padding: 1rem; border-radius: 10px; 
                                border: 1px solid #10b981; margin-top: 1rem;">
                        <h5 style="color: #10b981; margin-bottom: 0.5rem;">👁️ Live Behavior Analysis</h5>
                """, unsafe_allow_html=True)
                
                face_status = "✅ Detected" if behavior.get('face_detected') else "❌ Not Detected"
                eye_status = "✅ Yes" if behavior.get('eye_contact') else "❌ No"
                
                st.markdown(f"""
                        <p style="color: #d1d5db; font-size: 0.85rem; margin: 0.25rem 0;">
                            👤 Face Detection: {face_status}
                        </p>
                        <p style="color: #d1d5db; font-size: 0.85rem; margin: 0.25rem 0;">
                            👀 Eye Contact: {eye_status}
                        </p>
                        <p style="color: #d1d5db; font-size: 0.85rem; margin: 0.25rem 0;">
                            📐 Posture: {behavior.get('posture', 'Unknown')}
                        </p>
                        <p style="color: #d1d5db; font-size: 0.85rem; margin: 0.25rem 0;">
                            🎯 Attention: {behavior.get('attention', 'Unknown')}
                        </p>
                    </div>
                """, unsafe_allow_html=True)
                
                # Auto-refresh for live camera updates (only when camera is active and NOT recording)
                if not session.is_recording_active():
                    time.sleep(0.1)
                    st.rerun()
            else:
                # Show inactive status
                st.markdown("""
                    <div style="background: rgba(107, 114, 128, 0.1); padding: 1rem; border-radius: 10px; 
                                border: 1px solid #6b7280; margin-top: 1rem;">
                        <h5 style="color: #9ca3af; margin-bottom: 0.5rem;">📹 Camera Status</h5>
                        <p style="color: #d1d5db; font-size: 0.85rem; margin: 0.25rem 0;">
                            Camera is active. Check separate window.
                        </p>
                    </div>
                """, unsafe_allow_html=True)
        else:
            # Show inactive status
            st.markdown("""
                <div style="background: rgba(107, 114, 128, 0.1); padding: 1rem; border-radius: 10px; 
                            border: 1px solid #6b7280; margin-top: 1rem;">
                    <h5 style="color: #9ca3af; margin-bottom: 0.5rem;">📹 Camera Inactive</h5>
                    <p style="color: #d1d5db; font-size: 0.85rem; margin: 0.25rem 0;">
                        Click "Start Camera" to begin monitoring
                    </p>
                </div>
            """, unsafe_allow_html=True)
    
    # End interview option
    st.markdown("---")
    
    col_end1, col_end2 = st.columns([3, 1])
    with col_end2:
        if st.button("🛑 End Interview Early", use_container_width=True, type="secondary", key="end_interview_btn"):
            st.session_state['confirm_end_interview'] = True
            st.rerun()
    
    # Confirmation dialog
    if st.session_state.get('confirm_end_interview', False):
        st.warning("⚠️ Are you sure you want to end the interview? You will receive a report based on answered questions only.")
        col_confirm1, col_confirm2 = st.columns(2)
        with col_confirm1:
            if st.button("✅ Yes, End Interview", use_container_width=True, type="primary", key="confirm_yes"):
                st.session_state['confirm_end_interview'] = False
                st.session_state['interview_session'].current_question_index = len(st.session_state['interview_session'].questions)
                st.rerun()
        with col_confirm2:
            if st.button("❌ Cancel", use_container_width=True, type="secondary", key="confirm_no"):
                st.session_state['confirm_end_interview'] = False
                st.rerun()


def render_interview_report():
    """Render comprehensive interview report"""
    
    session = st.session_state.get('interview_session')
    if not session:
        st.error("Interview session not found")
        return
    
    # Stop camera if still active
    if session.camera_active:
        session.stop_camera()
        st.info("📹 Camera automatically stopped after interview completion")
    
    # Generate report
    with st.spinner("📊 Generating comprehensive interview report..."):
        report = session.get_final_report()
        time.sleep(2)  # Simulate processing
    
    # Header
    st.markdown("""
        <div style="text-align: center; padding: 3rem 0; background: linear-gradient(135deg, #1f2937, #374151); 
                    border-radius: 20px; margin-bottom: 3rem; border: 3px solid #10b981;">
            <h1 style="color: #10b981; margin: 0; font-size: 3rem;">📊 Interview Report</h1>
            <p style="color: #06b6d4; margin: 1rem 0 0 0; font-size: 1.2rem;">Comprehensive Performance Analysis</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Overall score card
    score_color = '#10b981' if report['average_score'] >= 80 else '#f59e0b' if report['average_score'] >= 60 else '#ef4444'
    
    st.markdown(f"""
        <div style="background: linear-gradient(135deg, #1f2937, #374151); padding: 2rem; 
                    border-radius: 15px; border: 3px solid {score_color}; margin-bottom: 2rem; text-align: center;">
            <h2 style="color: {score_color}; margin: 0; font-size: 3rem;">{report['average_score']}%</h2>
            <h3 style="color: #d1d5db; margin: 0.5rem 0;">Overall Score</h3>
            <p style="color: #9ca3af; margin: 0.5rem 0; font-size: 1.1rem;">{report['performance']} Performance</p>
            <p style="color: #06b6d4; margin: 1rem 0 0 0; font-size: 1rem;">{report['recommendation']}</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Detailed scores
    st.markdown("""
        <h3 style="color: #8b5cf6; text-align: center; margin: 2rem 0;">📈 Detailed Scores</h3>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    scores = report['detailed_scores']
    score_items = [
        (col1, "Content", scores['content'], "📝"),
        (col2, "Technical", scores['technical'], "💻"),
        (col3, "Communication", scores['communication'], "💬"),
        (col4, "Problem Solving", scores['problem_solving'], "🧩"),
        (col5, "Presentation", scores['presentation'], "🎤")
    ]
    
    for col, name, score, icon in score_items:
        score_color = '#10b981' if score >= 8 else '#f59e0b' if score >= 6 else '#ef4444'
        with col:
            st.markdown(f"""
                <div style="background: rgba(75, 85, 99, 0.4); padding: 1.5rem; border-radius: 10px; 
                            border: 2px solid {score_color}; text-align: center;">
                    <h2 style="color: {score_color}; margin: 0;">{icon}</h2>
                    <h4 style="color: #d1d5db; margin: 0.5rem 0; font-size: 0.9rem;">{name}</h4>
                    <h3 style="color: {score_color}; margin: 0;">{score:.1f}/10</h3>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Strengths and Improvements
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <h3 style="color: #10b981; margin-bottom: 1rem;">💪 Strengths</h3>
        """, unsafe_allow_html=True)
        
        for strength in report['strengths']:
            st.markdown(f"""
                <div style="background: rgba(16, 185, 129, 0.1); padding: 1rem; border-radius: 8px; 
                            border-left: 4px solid #10b981; margin-bottom: 0.5rem;">
                    <p style="color: #d1d5db; margin: 0;">✅ {strength}</p>
                </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <h3 style="color: #f59e0b; margin-bottom: 1rem;">🎯 Areas for Improvement</h3>
        """, unsafe_allow_html=True)
        
        for improvement in report['improvements']:
            st.markdown(f"""
                <div style="background: rgba(245, 158, 11, 0.1); padding: 1rem; border-radius: 8px; 
                            border-left: 4px solid #f59e0b; margin-bottom: 0.5rem;">
                    <p style="color: #d1d5db; margin: 0;">💡 {improvement}</p>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Question-by-question breakdown
    st.markdown("""
        <h3 style="color: #8b5cf6; text-align: center; margin: 2rem 0;">📝 Question-by-Question Analysis</h3>
    """, unsafe_allow_html=True)
    
    for i, question in enumerate(session.questions, 1):
        analysis = question.get('analysis', {})
        score = analysis.get('total_score', 0)
        score_color = '#10b981' if score >= 80 else '#f59e0b' if score >= 60 else '#ef4444'
        
        with st.expander(f"Question {i}: {question['question'][:80]}... (Score: {score:.0f}%)"):
            st.markdown(f"""
                <div style="background: rgba(75, 85, 99, 0.2); padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;">
                    <h4 style="color: #8b5cf6;">Question:</h4>
                    <p style="color: #d1d5db;">{question['question']}</p>
                    
                    <h4 style="color: #06b6d4; margin-top: 1rem;">Your Answer:</h4>
                    <p style="color: #d1d5db;">{question.get('answer', 'No answer provided')}</p>
                    
                    <h4 style="color: {score_color}; margin-top: 1rem;">Score: {score:.0f}%</h4>
                    
                    <h4 style="color: #10b981; margin-top: 1rem;">Feedback:</h4>
                    <p style="color: #d1d5db;">{analysis.get('feedback', 'No feedback available')}</p>
                    
                    <h4 style="color: #f59e0b; margin-top: 1rem;">Ideal Answer:</h4>
                    <p style="color: #d1d5db;">{analysis.get('ideal_answer', 'Not available')}</p>
                </div>
            """, unsafe_allow_html=True)
    
    # Action buttons
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Start New Interview", use_container_width=True, type="primary"):
            st.session_state['interview_active'] = False
            st.session_state['interview_session'] = None
            st.rerun()
    
    with col2:
        if st.button("📥 Download Report", use_container_width=True, type="secondary"):
            # Generate downloadable report
            report_text = f"""
INTERVIEW REPORT
================
Date: {report['date']}
Type: {report['interview_type']}
Role: {report.get('role', 'N/A')}

OVERALL SCORE: {report['average_score']}%
PERFORMANCE: {report['performance']}

DETAILED SCORES:
- Content: {scores['content']}/10
- Technical: {scores['technical']}/10
- Communication: {scores['communication']}/10
- Problem Solving: {scores['problem_solving']}/10
- Presentation: {scores['presentation']}/10

RECOMMENDATION:
{report['recommendation']}

STRENGTHS:
{chr(10).join(['- ' + s for s in report['strengths']])}

AREAS FOR IMPROVEMENT:
{chr(10).join(['- ' + i for i in report['improvements']])}
            """
            
            st.download_button(
                label="Download Full Report",
                data=report_text,
                file_name=f"interview_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    with col3:
        if st.button("🏠 Back to Home", use_container_width=True, type="secondary"):
            st.session_state['current_page'] = 'learning'
            st.session_state['interview_active'] = False
            st.session_state['interview_session'] = None
            st.rerun()

def display_learning_platform():
    """Display the main learning platform interface with professional design"""
    
    # Show progress if in learning phase
    if st.session_state.get('current_step', 1) > 1:
        show_horizontal_progress(st.session_state['current_step'] - 1)
        st.markdown("---")
    
    # Phase 0: Beautiful Hero Section (current_step = 1)
    if st.session_state['current_step'] == 1:
        # Professional Hero Section
        st.markdown("""
            <div style="text-align: center; padding: 5rem 2rem; 
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
                        border-radius: 30px; margin-bottom: 3rem; position: relative; overflow: hidden;
                        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
                        animation: slideInUp 0.8s ease-out;">
                <div style="position: relative; z-index: 2;">
                    <h1 style="font-size: 4rem; font-weight: 900; color: white; margin: 0;
                               text-shadow: 0 4px 12px rgba(0,0,0,0.3); 
                               animation: fadeIn 1s ease-out; letter-spacing: -1px;">
                        🚀 AI Learning Platform
                    </h1>
                    <p style="font-size: 1.5rem; color: rgba(255,255,255,0.95); margin: 1.5rem auto; max-width: 700px;
                               font-weight: 400; line-height: 1.6; animation: fadeIn 1.2s ease-out;">
                        Transform Your Learning Journey with AI-Powered Personalization
                    </p>
                    <div style="margin-top: 2rem; display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap;">
                        <div style="background: rgba(255,255,255,0.2); backdrop-filter: blur(10px);
                                    padding: 1rem 2rem; border-radius: 15px; border: 2px solid rgba(255,255,255,0.3);
                                    animation: bounce 2s ease-in-out infinite;">
                            <span style="font-size: 2rem;">🎯</span><br>
                            <span style="color: white; font-weight: 600;">Personalized</span>
                        </div>
                        <div style="background: rgba(255,255,255,0.2); backdrop-filter: blur(10px);
                                    padding: 1rem 2rem; border-radius: 15px; border: 2px solid rgba(255,255,255,0.3);
                                    animation: bounce 2s ease-in-out infinite; animation-delay: 0.2s;">
                            <span style="font-size: 2rem;">⚡</span><br>
                            <span style="color: white; font-weight: 600;">AI-Powered</span>
                        </div>
                        <div style="background: rgba(255,255,255,0.2); backdrop-filter: blur(10px);
                                    padding: 1rem 2rem; border-radius: 15px; border: 2px solid rgba(255,255,255,0.3);
                                    animation: bounce 2s ease-in-out infinite; animation-delay: 0.4s;">
                            <span style="font-size: 2rem;">📊</span><br>
                            <span style="color: white; font-weight: 600;">Track Progress</span>
                        </div>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        # Feature Cards Section
        st.markdown("""
            <h2 style="text-align: center; color: #e5e7eb; font-size: 2.5rem; margin: 3rem 0 2rem 0; font-weight: 700;">
                ✨ Why Choose Our Platform?
            </h2>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
                <div style="background: linear-gradient(135deg, #667eea, #764ba2); padding: 2rem; 
                            border-radius: 20px; text-align: center; height: 220px;
                            box-shadow: 0 10px 25px rgba(0,0,0,0.2); transition: transform 0.3s ease;
                            animation: slideInUp 0.6s ease-out;">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">🎓</div>
                    <h3 style="color: white; margin: 0.5rem 0; font-size: 1.2rem; font-weight: 600;">Smart Roadmaps</h3>
                    <p style="color: rgba(255,255,255,0.9); font-size: 0.9rem; margin: 0;">
                        AI creates custom learning paths
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
                <div style="background: linear-gradient(135deg, #f093fb, #f5576c); padding: 2rem; 
                            border-radius: 20px; text-align: center; height: 220px;
                            box-shadow: 0 10px 25px rgba(0,0,0,0.2); transition: transform 0.3s ease;
                            animation: slideInUp 0.7s ease-out;">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">🎯</div>
                    <h3 style="color: white; margin: 0.5rem 0; font-size: 1.2rem; font-weight: 600;">Interactive Quizzes</h3>
                    <p style="color: rgba(255,255,255,0.9); font-size: 0.9rem; margin: 0;">
                        Test your knowledge instantly
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
                <div style="background: linear-gradient(135deg, #4facfe, #00f2fe); padding: 2rem; 
                            border-radius: 20px; text-align: center; height: 220px;
                            box-shadow: 0 10px 25px rgba(0,0,0,0.2); transition: transform 0.3s ease;
                            animation: slideInUp 0.8s ease-out;">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">🤖</div>
                    <h3 style="color: white; margin: 0.5rem 0; font-size: 1.2rem; font-weight: 600;">AI Teacher</h3>
                    <p style="color: rgba(255,255,255,0.9); font-size: 0.9rem; margin: 0;">
                        Get help anytime you need
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown("""
                <div style="background: linear-gradient(135deg, #43e97b, #38f9d7); padding: 2rem; 
                            border-radius: 20px; text-align: center; height: 220px;
                            box-shadow: 0 10px 25px rgba(0,0,0,0.2); transition: transform 0.3s ease;
                            animation: slideInUp 0.9s ease-out;">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">🎤</div>
                    <h3 style="color: white; margin: 0.5rem 0; font-size: 1.2rem; font-weight: 600;">Mock Interviews</h3>
                    <p style="color: rgba(255,255,255,0.9); font-size: 0.9rem; margin: 0;">
                        Practice with voice recording
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        # Professional Input Form
        st.markdown("""
            <h2 style="text-align: center; color: #e5e7eb; font-size: 2.5rem; margin: 3rem 0 2rem 0; font-weight: 700;">
                🎯 Start Your Learning Journey
            </h2>
        """, unsafe_allow_html=True)
        
        with st.form("learning_form"):
            st.markdown("""
                <div style="background: linear-gradient(135deg, rgba(31, 41, 55, 0.95), rgba(55, 65, 81, 0.95)); 
                            padding: 3rem; border-radius: 25px; border: 3px solid #8b5cf6;
                            box-shadow: 0 20px 40px rgba(0,0,0,0.3); backdrop-filter: blur(10px);">
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                subject = st.text_input(
                    "📚 What do you want to learn?", 
                    placeholder="e.g., Python, Machine Learning, Web Development",
                    help="Enter any subject or topic you want to master",
                    key="subject_input"
                )
                
                level = st.selectbox(
                    "🎯 Your Current Level", 
                    ["Beginner", "Intermediate", "Advanced"],
                    help="Select your current knowledge level"
                )
            
            with col2:
                language = st.selectbox(
                    "🌍 Preferred Language", 
                    ["English", "Hindi", "Spanish", "French", "German"],
                    help="Choose your learning language"
                )
                
                time_available = st.selectbox(
                    "⏰ Time You Can Dedicate", 
                    ["1-2 hours", "2-4 hours", "4-6 hours", "More than 6 hours"],
                    help="How much time can you invest?"
                )
            
            goals = st.text_area(
                "🎯 Your Learning Goals (Optional)", 
                placeholder="e.g., Build projects, Get certified, Career change, Personal growth...",
                help="What do you want to achieve? This helps us personalize better!",
                height=100
            )
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            submit_button = st.form_submit_button(
                "🚀 Generate My Learning Path", 
                use_container_width=True,
                type="primary"
            )
            
            if submit_button and subject:
                with st.spinner('✨ AI is crafting your personalized learning experience...'):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    status_text.text("🔍 Analyzing your requirements...")
                    for i in range(30):
                        progress_bar.progress(i + 1)
                        time.sleep(0.02)
                    
                    status_text.text("🎨 Designing your learning roadmap...")
                    for i in range(30, 70):
                        progress_bar.progress(i + 1)
                        time.sleep(0.02)
                    
                    status_text.text("⚡ Finalizing your personalized plan...")
                    for i in range(70, 100):
                        progress_bar.progress(i + 1)
                        time.sleep(0.02)
                    
                    st.session_state['user_input'] = {
                        'subject': subject,
                        'level': level,
                        'time_available': time_available,
                        'goals': goals,
                        'language': language
                    }
                    st.session_state['current_step'] = 2
                    
                    progress_bar.empty()
                    status_text.empty()
                    st.success("🎉 Your learning path is ready! Let's begin...")
                    time.sleep(1)
                st.rerun()
            elif submit_button and not subject:
                st.error("⚠️ Please enter a subject or topic to get started!")
    
    # # Phase 0: Initial Input (current_step = 1)
    # elif st.session_state['current_step'] == 1:
        
    #     with st.form("learning_form"):
    #         col1, col2 = st.columns(2)
            
    #         with col1:
    #             subject = st.text_input(
    #                 "📚 Subject/Topic", 
    #                 placeholder="e.g., Machine Learning, Python Programming, Data Science",
    #                 help="What subject or topic would you like to learn?"
    #             )
            
    #         with col2:
    #             level = st.selectbox(
    #                 "🎯 Your Level", 
    #                 ["Beginner", "Intermediate", "Advanced"],
    #                 help="What's your current knowledge level?"
    #             )
            
    #         col3, col4 = st.columns(2)
            
    #         with col3:
    #             time_available = st.selectbox(
    #                 "⏰ Time Available", 
    #                 ["1-2 hours", "2-4 hours", "4-6 hours", "More than 6 hours"],
    #                 help="How much time can you dedicate to learning?"
    #             )
            
    #         with col4:
    #             goals = st.text_area(
    #                 "🎯 Learning Goals", 
    #                 placeholder="e.g., Build a web application, Understand neural networks, Get job-ready skills",
    #                 help="What do you want to achieve?"
    #             )
            
    #         submit_button = st.form_submit_button("🚀 Start Learning Adventure!", use_container_width=True)
            
    #         if submit_button and subject:
    #             with st.spinner('🔄 Creating your personalized learning plan...'):
    #                 st.session_state['user_input'] = {
    #                     'subject': subject,
    #                     'level': level,
    #                     'time_available': time_available,
    #                     'goals': goals
    #                 }
    #                 st.session_state['current_step'] = 2
    #             st.rerun()
    #         elif submit_button and not subject:
    #             st.error("⚠️ Please enter a subject or topic to get started!")
    
    # Phase 1: Roadmap Generation (current_step = 2)
    elif st.session_state['current_step'] == 2:
        st.markdown("""
            <div style="text-align: center; padding: 3rem 2rem; 
                        background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
                        border-radius: 25px; margin-bottom: 2rem; box-shadow: 0 20px 40px rgba(0,0,0,0.2);
                        animation: slideInUp 0.6s ease-out;">
                <h1 style="color: white; font-size: 3rem; font-weight: 800; margin: 0; text-shadow: 0 2px 10px rgba(0,0,0,0.2);">
                    🗺️ Your Personalized Learning Roadmap
                </h1>
                <p style="color: rgba(255,255,255,0.95); font-size: 1.2rem; margin-top: 1rem; font-weight: 500;">
                    AI is creating a strategic path customized just for you!
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        if 'roadmap' not in st.session_state:
            try:
                with st.spinner('🧭 Generating your personalized roadmap...'):
                    progress_bar = st.progress(0)
                    for i in range(100):
                        progress_bar.progress(i + 1)
                        time.sleep(0.01)
                    
                    # Generate initial roadmap
                    roadmap_result = generate_roadmap(st.session_state['user_input'])
                    
                    # Refine the roadmap using the new agent
                    if roadmap_result and 'roadmap' in roadmap_result:
                        # Create state with initial roadmap
                        refine_state = {
                            'user_input': st.session_state['user_input'],
                            'roadmap_output': roadmap_result['roadmap']
                        }
                        
                        # Import and use the refine_roadmap function
                        from agents import refine_roadmap
                        refined_result = refine_roadmap(refine_state)
                        
                        # Use refined roadmap if available, otherwise fall back to original
                        if refined_result and 'refined_roadmap_output' in refined_result:
                            st.session_state['roadmap'] = refined_result['refined_roadmap_output']
                        else:
                            st.session_state['roadmap'] = roadmap_result['roadmap']
                    else:
                        st.session_state['roadmap'] = fallback_roadmap(st.session_state['user_input'])
                    
                    progress_bar.empty()
                    st.success("✅ Enhanced roadmap generated successfully!")
                    time.sleep(1)
                    st.rerun()
            
            except Exception as e:
                st.error(f"❌ Error generating roadmap: {str(e)}")
                with st.spinner('🔄 Creating fallback roadmap...'):
                    st.session_state['roadmap'] = fallback_roadmap(st.session_state['user_input'])
                st.success("✅ Fallback roadmap created!")
                time.sleep(1)
                st.rerun()
        
        if 'roadmap' in st.session_state:
            st.markdown("""
                <div style="background: linear-gradient(135deg, rgba(31, 41, 55, 0.98), rgba(55, 65, 81, 0.98));
                            padding: 3rem; border-radius: 25px; border: 3px solid #fbbf24;
                            box-shadow: 0 20px 40px rgba(0,0,0,0.3); animation: fadeIn 0.8s ease-out;">
            """, unsafe_allow_html=True)
            
            st.markdown(st.session_state['roadmap'])
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("📚 Continue to Learning Content →", use_container_width=True, type="primary"):
                    st.session_state['current_step'] = 3
                    st.rerun()
    
    # Phase 2: Content Generation (current_step = 3)
    elif st.session_state['current_step'] == 3:
        st.markdown("""
            <div style="text-align: center; padding: 3rem 2rem; 
                        background: linear-gradient(135deg, #30cfd0 0%, #330867 100%);
                        border-radius: 25px; margin-bottom: 2rem; box-shadow: 0 20px 40px rgba(0,0,0,0.2);
                        animation: slideInUp 0.6s ease-out;">
                <h1 style="color: white; font-size: 3rem; font-weight: 800; margin: 0; text-shadow: 0 2px 10px rgba(0,0,0,0.2);">
                    📚 Comprehensive Learning Content
                </h1>
                <p style="color: rgba(255,255,255,0.95); font-size: 1.2rem; margin-top: 1rem; font-weight: 500;">
                    Dive deep into expertly crafted educational material!
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        if 'content' not in st.session_state:
            try:
                with st.spinner('📝 AI Agent is generating your personalized learning content...'):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    # Show progress with status updates
                    status_text.text("🔍 Analyzing your learning requirements...")
                    for i in range(25):
                        progress_bar.progress((i + 1) * 4)
                        time.sleep(0.03)
                    
                    status_text.text("🧠 AI generating comprehensive course material...")
                    
                    # Try to use the content generation function
                    from agents import generate_content
                    
                    content_state = {
                        "subject": st.session_state['user_input']['subject'],
                        "language": st.session_state['user_input']['language'],
                        "level": st.session_state['user_input']['level'],
                        "roadmap_output": st.session_state.get('roadmap_output', ''), 
                        "content_output": "", "quiz_data": {}, 
                        "flashcard_output": "", "quiz_passed": False, "quiz_score": 0.0, "feedback_message": ""
                    }
                    
                    result = generate_content(content_state)
                    st.session_state['content'] = result['content_output']
                    
                    # Complete progress
                    status_text.text("✅ Finalizing your learning content...")
                    progress_bar.progress(100)
                    status_text.empty()
                    progress_bar.empty()
                    
                    st.success("🎉 Your personalized learning content is ready!")
                    time.sleep(0.5)
                    st.rerun()
                    
            except Exception as e:
                st.error(f"Content generation failed: {str(e)}")
                # Fallback content generation
                st.session_state['content'] = f"""
# 📖 Course Material: {st.session_state['user_input']['subject']}

## 🎯 Learning Overview
Welcome to your personalized course on **{st.session_state['user_input']['subject']}** at **{st.session_state['user_input']['level']}** level.

### Key Learning Areas:
- **Fundamental Concepts**: Core principles and foundations
- **Practical Applications**: Real-world usage and examples
- **Advanced Topics**: In-depth exploration of complex areas
- **Best Practices**: Industry standards and recommendations

### Study Approach:
1. **Understand**: Read and comprehend the concepts
2. **Practice**: Apply knowledge through exercises
3. **Review**: Reinforce learning through repetition
4. **Apply**: Use skills in practical scenarios

This comprehensive material will guide you through mastering {st.session_state['user_input']['subject']} effectively.
                """
                st.rerun()
            
            except Exception as e:
                st.error(f"❌ Error generating content: {str(e)}")
                with st.spinner('🔄 Creating fallback content...'):
                    st.session_state['content'] = fallback_content(st.session_state['user_input'])
                st.success("✅ Fallback content created!")
                time.sleep(1)
                st.rerun()
        
        if 'content' in st.session_state:
            st.markdown("""
                <div style="background: linear-gradient(135deg, rgba(31, 41, 55, 0.98), rgba(55, 65, 81, 0.98));
                            padding: 3rem; border-radius: 25px; border: 3px solid #06b6d4;
                            box-shadow: 0 20px 40px rgba(0,0,0,0.3); animation: fadeIn 0.8s ease-out;
                            margin-bottom: 2rem;">
            """, unsafe_allow_html=True)
            
            st.markdown(st.session_state['content'])
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("❓ Take Knowledge Assessment →", use_container_width=True, type="primary"):
                    st.session_state['current_step'] = 4
                    st.rerun()
    
    # Phase 3: Assessment (current_step = 4)
    elif st.session_state['current_step'] == 4:
        st.markdown("""
            <div style="text-align: center; padding: 3rem 2rem; 
                        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 50%, #c44569 100%);
                        border-radius: 25px; margin-bottom: 2rem; box-shadow: 0 20px 40px rgba(0,0,0,0.2);
                        animation: slideInUp 0.6s ease-out;">
                <h1 style="color: white; font-size: 3rem; font-weight: 800; margin: 0; text-shadow: 0 2px 10px rgba(0,0,0,0.2);">
                    ❓ Knowledge Assessment
                </h1>
                <p style="color: rgba(255,255,255,0.95); font-size: 1.2rem; margin-top: 1rem; font-weight: 500;">
                    Test your understanding with AI-generated questions!
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        if 'quiz' not in st.session_state:
            try:
                with st.spinner('🎯 Generating personalized assessment questions...'):
                    progress_bar = st.progress(0)
                    for i in range(100):
                        progress_bar.progress(i + 1)
                        time.sleep(0.015)
                    
                    result = generate_quiz(st.session_state['user_input'])
                    if result and 'quiz' in result:
                        st.session_state['quiz'] = result['quiz']
                    else:
                        st.session_state['quiz'] = generate_fallback_quiz(st.session_state['user_input'])
                    
                    progress_bar.empty()
                    st.success("✅ Assessment ready!")
                    time.sleep(1)
                    st.rerun()
            
            except Exception as e:
                st.error(f"❌ Error generating quiz: {str(e)}")
                with st.spinner('🔄 Creating fallback assessment...'):
                    st.session_state['quiz'] = generate_fallback_quiz(st.session_state['user_input'])
                st.success("✅ Fallback assessment created!")
                time.sleep(1)
                st.rerun()
        
        if 'quiz' in st.session_state:
            st.markdown("""
                <div style="background: linear-gradient(135deg, rgba(31, 41, 55, 0.98), rgba(55, 65, 81, 0.98));
                            padding: 3rem; border-radius: 25px; border: 3px solid #ef4444;
                            box-shadow: 0 20px 40px rgba(0,0,0,0.3); animation: fadeIn 0.8s ease-out;
                            margin-bottom: 2rem;">
            """, unsafe_allow_html=True)
            
            st.markdown(st.session_state['quiz'])
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("🔄 Get Personalized Feedback →", use_container_width=True, type="primary"):
                    st.session_state['current_step'] = 5
                    st.rerun()
    
    # Phase 4: Feedback and Review (current_step = 5)
    elif st.session_state['current_step'] >= 5:
        st.markdown("""
            <div style="text-align: center; padding: 3rem 2rem; 
                        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                        border-radius: 25px; margin-bottom: 2rem; box-shadow: 0 20px 40px rgba(0,0,0,0.2);
                        animation: slideInUp 0.6s ease-out;">
                <h1 style="color: white; font-size: 3rem; font-weight: 800; margin: 0; text-shadow: 0 2px 10px rgba(0,0,0,0.2);">
                    🔄 Personalized Feedback & Review
                </h1>
                <p style="color: rgba(255,255,255,0.95); font-size: 1.2rem; margin-top: 1rem; font-weight: 500;">
                    Get expert insights on your learning journey!
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        if 'feedback' not in st.session_state:
            try:
                with st.spinner('💭 Analyzing your learning journey and generating feedback...'):
                    progress_bar = st.progress(0)
                    for i in range(100):
                        progress_bar.progress(i + 1)
                        time.sleep(0.02)
                    
                    result = generate_feedback(st.session_state['user_input'])
                    if result and 'feedback' in result:
                        st.session_state['feedback'] = result['feedback']
                    else:
                        st.session_state['feedback'] = fallback_feedback(st.session_state['user_input'])
                    
                    progress_bar.empty()
                    st.success("✅ Feedback generated!")
                    time.sleep(1)
                    st.rerun()
            
            except Exception as e:
                st.error(f"❌ Error generating feedback: {str(e)}")
                with st.spinner('🔄 Creating fallback feedback...'):
                    st.session_state['feedback'] = fallback_feedback(st.session_state['user_input'])
                st.success("✅ Fallback feedback created!")
                time.sleep(1)
                st.rerun()
        
        if 'feedback' in st.session_state:
            st.markdown("""
                <div style="background: linear-gradient(135deg, rgba(31, 41, 55, 0.98), rgba(55, 65, 81, 0.98));
                            padding: 3rem; border-radius: 25px; border: 3px solid #10b981;
                            box-shadow: 0 20px 40px rgba(0,0,0,0.3); animation: fadeIn 0.8s ease-out;
                            margin-bottom: 2rem;">
            """, unsafe_allow_html=True)
            
            st.markdown(st.session_state['feedback'])
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Learning complete actions
            st.markdown("""
                <div style="text-align: center; padding: 3rem; 
                            background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
                            border-radius: 20px; margin: 2rem 0; animation: pulse 2s ease-in-out infinite;">
                    <h2 style="color: white; font-size: 2.5rem; font-weight: 800; margin: 0;">
                        🎉 Congratulations!
                    </h2>
                    <p style="color: rgba(255,255,255,0.95); font-size: 1.3rem; margin-top: 1rem; font-weight: 500;">
                        You've completed your learning journey!
                    </p>
                    <p style="color: rgba(255,255,255,0.9); font-size: 1.1rem; margin-top: 0.5rem;">
                        What would you like to do next?
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("🆕 Start New Learning Journey", use_container_width=True, type="primary"):
                    # Reset all session state
                    for key in list(st.session_state.keys()):
                        if key not in ['show_chatbot_page', 'chat_messages']:
                            del st.session_state[key]
                    initialize_session_state()
                    st.rerun()
            
            with col2:
                if st.button("📖 Review Learning Content", use_container_width=True, type="secondary"):
                    st.session_state['current_step'] = 3
                    st.rerun()
            
            with col3:
                if st.button("🔄 Retake Assessment", use_container_width=True, type="secondary"):
                    if 'quiz' in st.session_state:
                        del st.session_state['quiz']
                    st.session_state['current_step'] = 4
                    st.rerun()

# --- Utility Functions ---

def set_step(step_num):
    """Sets the current workflow step."""
    st.session_state['current_step'] = step_num

def retake_quiz_and_reset_content():
    """Resets all quiz-related states and optional content/flashcards for re-engagement."""
    st.session_state['quiz_data'] = None
    st.session_state['user_answers'] = {}
    st.session_state['quiz_score'] = 0
    st.session_state['quiz_passed'] = False
    st.session_state['flashcard_output'] = None
    st.session_state['graph_run_status'] = 'Ready'
    st.session_state['current_step'] = 3


# --- Main Application Layout ---

# Inject custom CSS
inject_custom_css()

# Hero Section with better design
st.markdown("""
    <div class="hero-section">
        <h1 class="hero-title">🚀 AI Learning Platform</h1>
        <p class="hero-subtitle">Personalized Learning Journey with Intelligent AI Agents</p>
    </div>
""", unsafe_allow_html=True)

# Progress Indicator
if st.session_state.get('current_step', 1) > 1:
    show_horizontal_progress(st.session_state['current_step'])

# Use st.container for better visual grouping and structure
main_container = st.container()

with main_container:
    
    # --------------------------------------------------
    # Step 1: Input Collection (Roadmap Agent Trigger)
    # --------------------------------------------------
    if st.session_state['current_step'] == 1:
        # Welcome Section
        st.markdown("""
            <div class="home-card">
                <h2 style="color: #495057; margin-bottom: 1rem; display: flex; align-items: center;">
                    🎯 <span style="margin-left: 0.5rem;">Define Your Learning Goals</span>
                </h2>
                <p style="color: #6c757d; font-size: 1.1rem; line-height: 1.6;">
                    Configure your personalized learning experience with AI-powered content generation. 
                    Our intelligent agents will create a custom learning path just for you.
                </p>
            </div>
        """, unsafe_allow_html=True)

        # Enhanced Form Section
        st.markdown("""
            <div class="input-section">
                <h3 style="color: #495057; margin-bottom: 1.5rem; text-align: center;">
                    📚 Learning Configuration
                </h3>
            </div>
        """, unsafe_allow_html=True)

        with st.form(key='input_form', border=False):
            
            # Subject Input with enhanced styling
            st.markdown("#### 🎓 What would you like to learn?")
            subject = st.text_input(
                "Subject/Topic", 
                value=st.session_state['user_input'].get('subject', ""),
                help="Enter any topic you want to master",
                placeholder="e.g., Machine Learning, Web Development, Data Science, Python Programming...",
                label_visibility="collapsed"
            )
            
            # Two column layout for language and level
            col_lang, col_level = st.columns(2)
            
            with col_lang:
                st.markdown("#### 🌐 Preferred Language")
                language = st.selectbox(
                    "Language of Instruction", 
                    ["English", "Hindi", "Spanish", "French", "German"],
                    index=["English", "Hindi", "Spanish", "French", "German"].index(st.session_state['user_input'].get('language', "English")),
                    help="Choose your preferred language for content delivery",
                    label_visibility="collapsed"
                )
            
            with col_level:
                st.markdown("#### 📊 Difficulty Level")
                level = st.select_slider(
                    "Difficulty Level", 
                    options=["Beginner", "Intermediate", "Advanced", "Expert"],
                    value=st.session_state['user_input'].get('level', "Intermediate"),
                    help="Select the complexity level that matches your current understanding",
                    label_visibility="collapsed"
                )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Enhanced button with better styling
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                start_button = st.form_submit_button(
                    "🚀 Launch AI Learning Workflow", 
                    type="primary", 
                    use_container_width=True
                )

        if start_button:
            if subject.strip():
                st.session_state['user_input'] = {
                    'subject': subject.strip(),
                    'language': language,
                    'level': level
                }
                
                # Log the start of learning session
                log_learning_session(subject.strip(), 5, 'content')  # 5 min for initial setup
                
                st.session_state['current_step'] = 2
                st.success("🎉 Configuration saved! Launching AI agents...")
                time.sleep(1)
                st.rerun()
            else:
                st.error("⚠️ Please enter a subject/topic to start your learning journey.")
                
        # Features showcase
        st.markdown("""
            <div class="home-card">
                <h3 style="color: #495057; margin-bottom: 1.5rem; text-align: center;">
                    ✨ What Makes Our Platform Special
                </h3>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.5rem; margin-top: 1.5rem;">
                    <div style="text-align: center; padding: 1rem;">
                        <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🤖</div>
                        <h4 style="color: #495057; margin-bottom: 0.5rem;">AI-Powered</h4>
                        <p style="color: #6c757d; font-size: 0.9rem;">Advanced AI agents create personalized content</p>
                    </div>
                    <div style="text-align: center; padding: 1rem;">
                        <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📊</div>
                        <h4 style="color: #495057; margin-bottom: 0.5rem;">Dynamic Assessments</h4>
                        <p style="color: #6c757d; font-size: 0.9rem;">Topic-specific quizzes with instant feedback</p>
                    </div>
                    <div style="text-align: center; padding: 1rem;">
                        <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🎯</div>
                        <h4 style="color: #495057; margin-bottom: 0.5rem;">Adaptive Learning</h4>
                        <p style="color: #6c757d; font-size: 0.9rem;">Content adapts to your skill level</p>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

    # --------------------------------------------------
    # Step 2: Agent 1 - Roadmap Generation (Sequential: First)
    # --------------------------------------------------
    elif st.session_state['current_step'] == 2:
        st.markdown("""
            <div class="home-card">
                <h2 style="color: #495057; margin-bottom: 1rem;">🗺️ Phase 2: AI-Powered Learning Roadmap</h2>
                <p style="color: #6c757d;">Our AI agent is analyzing your requirements and creating a personalized learning path.</p>
            </div>
        """, unsafe_allow_html=True)

        if not st.session_state['roadmap_output']:
            
            # Enhanced loading with better visual feedback
            with st.container():
                st.markdown("""
                    <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%); border-radius: 15px; margin: 1rem 0;">
                        <h3 style="color: #495057;">🤖 AI Agent Working...</h3>
                        <p style="color: #6c757d;">Creating your personalized <strong>{}</strong> roadmap</p>
                    </div>
                """.format(st.session_state['user_input']['subject']), unsafe_allow_html=True)
            
            with st.status("🔄 Roadmap Generation in Progress...", expanded=True) as status:
                st.write("🧠 Analyzing subject complexity...")
                time.sleep(1)
                st.write("📚 Structuring learning modules...")
                time.sleep(1)
                st.write("🎯 Optimizing difficulty progression...")
                
                # --- ENHANCED ROADMAP GENERATION ---
                input_data = st.session_state['user_input']
                
                # Direct approach - try to generate roadmap directly
                st.write("🔧 Initializing roadmap generation...")
                
                try:
                    # Import the roadmap generation function directly
                    from agents import generate_fallback_roadmap
                    
                    # Generate fallback roadmap first (this should always work)
                    fallback_roadmap = generate_fallback_roadmap(
                        input_data['subject'], 
                        input_data['level'], 
                        input_data['language']
                    )
                    
                    st.session_state['roadmap_output'] = fallback_roadmap
                    st.write("✅ Roadmap generated successfully!")
                    
                except Exception as e:
                    st.write(f"❌ Direct generation failed: {e}")
                    # Ultimate fallback - create roadmap directly in app
                    st.session_state['roadmap_output'] = f"""
# 🗺️ **Learning Roadmap: {input_data['subject']}**

## 📚 **Module 1: Getting Started**
- Introduction to {input_data['subject']}
- Basic concepts and terminology
- Setting up your learning environment
- First practical exercises

## 🔬 **Module 2: Core Fundamentals** 
- Key principles of {input_data['subject']}
- Essential skills and techniques
- Common tools and methods
- Practice problems and solutions

## 🛠️ **Module 3: Practical Applications**
- Real-world examples and case studies
- Hands-on projects and exercises
- Problem-solving strategies
- Building your first {input_data['subject']} project

## 📊 **Module 4: Intermediate Concepts**
- Advanced topics in {input_data['subject']}
- Integration with other technologies
- Best practices and patterns
- Performance and optimization

## 🚀 **Module 5: Mastery Path**
- Expert-level techniques
- Current trends and innovations
- Career development opportunities
- Continuous learning strategies

**Level:** {input_data['level']} | **Language:** {input_data['language']}
                    """
                
                st.rerun()

        if st.session_state['roadmap_output'] and not st.session_state['roadmap_output'].startswith("Error"):
            st.success("✅ Roadmap Generation Complete! Your personalized learning path is ready.")
            
            # Display roadmap in a clean container with debugging
            with st.container():
                st.markdown("### 📋 Your Learning Roadmap")
                
                # Debug: Show the actual content
                if st.session_state['roadmap_output']:
                    st.markdown(st.session_state['roadmap_output'])
                else:
                    st.error("Debug: Roadmap content is empty!")
                    
                # Additional debug info
                with st.expander("🔍 Debug Information", expanded=False):
                    st.write(f"Content length: {len(st.session_state['roadmap_output'])}")
                    st.write(f"Content type: {type(st.session_state['roadmap_output'])}")
                    st.write(f"First 100 chars: {str(st.session_state['roadmap_output'])[:100]}...")
            
            st.markdown("---")

            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("🚀 Proceed to Content & Assessment Generation", type="primary", use_container_width=True):
                    # Clear content/quiz flags to force parallel agents to run next
                    if 'content' in st.session_state:
                        del st.session_state['content']
                    if 'content_output' in st.session_state:
                        del st.session_state['content_output']
                    if 'quiz_data' in st.session_state:
                        del st.session_state['quiz_data']
                    if 'flashcard_output' in st.session_state:
                        del st.session_state['flashcard_output']
                    st.session_state['current_step'] = 3
                    st.rerun()
        else:
            st.error(f"❌ Error: {st.session_state['roadmap_output']}")
            
            # Add retry button
            if st.button("🔄 Retry Roadmap Generation"):
                st.session_state['roadmap_output'] = None
                st.rerun()

    # --------------------------------------------------
    # Step 3: Agents 2, 3, 4 - Content, Quiz, Flashcard Prep (Parallel)
    # --------------------------------------------------
    elif st.session_state['current_step'] == 3:
        st.markdown("""
            <div class="home-card">
                <h2 style="color: #495057; margin-bottom: 1rem;">📚 Phase 3: Intelligent Content Generation</h2>
                <p style="color: #6c757d;">Multiple AI agents are working in parallel to create comprehensive learning materials tailored to your needs.</p>
            </div>
        """, unsafe_allow_html=True)
        
        # --- ENHANCED PARALLEL AGENT EXECUTION ---
        if st.session_state['graph_run_status'] == 'Ready':
            # Enhanced version of parallel agent execution
            with st.status("🔄 AI Agents Working in Parallel...", expanded=True) as status:
                
                # 1. Content Agent Enhanced
                st.write("🤖 Agent 2: Generating comprehensive course material...")
                time.sleep(2)
                
                try:
                    # Try to use the content generation function
                    from agents import generate_content
                    
                    content_state = {
                        "subject": st.session_state['user_input']['subject'],
                        "language": st.session_state['user_input']['language'],
                        "level": st.session_state['user_input']['level'],
                        "roadmap_output": st.session_state.get('roadmap_output', ''), 
                        "content_output": "", "quiz_data": {}, 
                        "flashcard_output": "", "quiz_passed": False, "quiz_score": 0.0, "feedback_message": ""
                    }
                    
                    result = generate_content(content_state)
                    st.session_state['content_output'] = result['content_output']
                    
                except Exception as e:
                    # Fallback content generation
                    st.session_state['content_output'] = f"""
# 📖 Course Material: {st.session_state['user_input']['subject']}

## 🎯 Learning Objectives
Master the fundamentals of **{st.session_state['user_input']['subject']}** at the **{st.session_state['user_input']['level']}** level.

## 📚 Course Structure
This comprehensive course covers:
- Core concepts and principles
- Practical applications and examples
- Problem-solving techniques
- Best practices and methodologies

## � Key Topics
1. **Fundamentals**: Basic concepts and terminology
2. **Applications**: Real-world uses and implementations
3. **Advanced Topics**: Complex concepts and theories
4. **Practice**: Hands-on exercises and projects

## � Study Approach
- Read through each section carefully
- Practice with examples and exercises
- Apply concepts to real scenarios
- Review and reinforce regularly

**Level**: {st.session_state['user_input']['level']} | **Language**: {st.session_state['user_input']['language']}
                    """

                # 2. Quiz Agent Enhanced (using the new dynamic generation)
                st.write("🧠 Agent 3: Creating personalized assessment questions...")
                # Call the actual quiz generation from agents.py
                try:
                    from agents import generate_quiz
                    initial_state = {
                        "subject": st.session_state['user_input']['subject'],
                        "language": st.session_state['user_input']['language'],
                        "level": st.session_state['user_input']['level'],
                        "roadmap_output": "", "content_output": "", "quiz_data": {}, 
                        "flashcard_output": "", "quiz_passed": False, "quiz_score": 0.0, "feedback_message": ""
                    }
                    quiz_result = generate_quiz(initial_state)
                    st.session_state['quiz_data'] = quiz_result['quiz_data']
                except Exception as e:
                    # Fallback quiz generation if there's an error
                    st.session_state['quiz_data'] = {
                        "q1": {"text": f"What is the main focus of {st.session_state['user_input']['subject']}?", "options": ["A. Basic concepts only", "B. Comprehensive understanding", "C. Memorization only", "D. Theory without practice"], "correct": "B. Comprehensive understanding"},
                        "q2": {"text": f"What difficulty level is this {st.session_state['user_input']['subject']} course?", "options": ["A. Beginner only", f"B. {st.session_state['user_input']['level']} level", "C. Expert only", "D. Mixed levels"], "correct": f"B. {st.session_state['user_input']['level']} level"}
                    }
                
                time.sleep(1.5)

                # 3. Flashcard Agent Enhanced
                st.write("⚡ Agent 4: Extracting key terms and concepts...")
                time.sleep(1)
                st.session_state['flashcard_output'] = f"""
# 🃏 Smart Flashcards for {st.session_state['user_input']['subject']}

## 📝 Key Terms & Definitions

| Term | Definition | Example/Context |
|------|------------|-----------------|
| **Fundamentals** | Core principles and basic concepts of {st.session_state['user_input']['subject']} | Essential for {st.session_state['user_input']['level']} level understanding |
| **Methodology** | Systematic approach to studying and applying {st.session_state['user_input']['subject']} | Step-by-step processes and frameworks |
| **Best Practices** | Proven methods and approaches in the field | Industry-standard techniques and guidelines |
| **Problem Solving** | Analytical thinking and solution development | Critical for practical applications |
| **Key Concepts** | Central ideas and theories | Foundation for advanced learning |
| **Applications** | Real-world uses and implementations | Bridge between theory and practice |
| **Analysis** | Systematic examination and evaluation | Essential skill for {st.session_state['user_input']['level']} level work |
| **Integration** | Connecting different concepts and ideas | Advanced thinking skill |
| **Innovation** | Creative problem-solving and new approaches | Future-focused learning |
| **Mastery** | Deep understanding and practical competence | Ultimate learning goal |

## 🎯 Study Strategy

### **Daily Review (10-15 minutes)**
- Review 3-5 flashcards each day
- Focus on terms you find challenging
- Test yourself without looking at definitions
- Create mental connections and examples

### **Weekly Deep Dive (30 minutes)**
- Review all flashcards systematically
- Practice using terms in context
- Create your own examples and scenarios
- Connect terms to practical applications

### **Monthly Assessment**
- Test comprehensive understanding
- Apply terms to new situations
- Identify areas needing more focus
- Update and expand your knowledge

## 💡 Memory Enhancement Tips

### **Active Recall Techniques:**
1. **Self-Testing:** Quiz yourself regularly
2. **Spaced Repetition:** Review at increasing intervals
3. **Visual Associations:** Create mental images
4. **Practical Application:** Use terms in real contexts
5. **Teaching Others:** Explain concepts to friends

### **Connection Strategies:**
- Link new terms to existing knowledge
- Create concept maps and relationships
- Use analogies and metaphors
- Practice with real-world examples
- Group related terms together

## 🔄 Progress Tracking

**Beginner Level:** Focus on definitions and basic understanding
**Intermediate Level:** Emphasize applications and connections
**Advanced Level:** Master nuanced uses and complex relationships
**Expert Level:** Innovate and teach others

Remember: Consistent review is more effective than intensive cramming!

---

*Customized for your {st.session_state['user_input']['level']} level study of {st.session_state['user_input']['subject']}*
                """
                
                st.session_state['graph_run_status'] = 'Completed'
                status.update(label="✅ All Agents Completed Successfully!", state="complete", expanded=False)
             
            st.rerun() # Rerun once agents are done
        # --- END ENHANCED PARALLEL EXECUTION ---
        
        content_tab, quiz_tab, flashcard_tab = st.tabs(["📚 Course Content", "🎯 Assessment Quiz", "⚡ Smart Flashcards"])

        # --- Content Agent (Agent 2) ---
        with content_tab:
            st.success("✅ Content Generation Complete! Your personalized course material is ready.")
            
            with st.container():
                st.markdown("### 📖 Course Content")
                st.markdown(st.session_state['content_output'])

        # --- Flashcard Agent (Agent 4) ---
        with flashcard_tab:
            st.success("✅ Flashcard Generation Complete! Study aids are ready for review.")
            
            with st.container():
                st.markdown("### ⚡ Study Materials")
                st.markdown(st.session_state['flashcard_output'])

        # --- Quiz Agent (Agent 3) and Submission ---
        with quiz_tab:
            st.info("🎯 Dynamic Assessment Ready! Complete the quiz to proceed (75% minimum required).")
            
            # Check if quiz_data exists and is valid
            if 'quiz_data' not in st.session_state or not st.session_state['quiz_data']:
                st.error("❌ Quiz data not available. Please regenerate the quiz.")
                if st.button("🔄 Regenerate Quiz"):
                    if 'quiz_data' in st.session_state:
                        del st.session_state['quiz_data']
                    st.rerun()
                st.stop()  # Stop execution here
            
            quiz_questions = st.session_state['quiz_data']
            
            # Debug quiz data structure
            st.write("🔍 **Debug: Quiz Data Structure**")
            st.write(f"Quiz data type: {type(quiz_questions)}")
            st.write(f"Quiz data keys: {list(quiz_questions.keys()) if isinstance(quiz_questions, dict) else 'Not a dict'}")
            
            # Show first question structure for debugging
            if isinstance(quiz_questions, dict):
                first_key = next((k for k in quiz_questions.keys() if k.startswith('q')), None)
                if first_key:
                    st.write(f"Sample question structure: {quiz_questions[first_key]}")
            
            total_questions = len([k for k in quiz_questions.keys() if k.startswith('q')]) if isinstance(quiz_questions, dict) else 0
            
            st.markdown(f"""
                ### 📝 Knowledge Assessment ({total_questions} Questions)
                
                This quiz is dynamically generated based on your chosen topic: **{st.session_state['user_input']['subject']}**
            """)
            
            # Initialize user_answers in session state if not exists
            if 'user_answers' not in st.session_state:
                st.session_state['user_answers'] = {}
            
            with st.form(key='quiz_form', border=True):
                user_answers = {}
                
                # Display questions with clean styling
                for i, (key, q) in enumerate(quiz_questions.items(), 1):
                    if key.startswith('q') and isinstance(q, dict) and 'text' in q and 'options' in q:
                        # Question header with better styling
                        st.markdown(f"### 📝 Question {i}")
                        st.markdown(f"**{q['text']}**")
                        st.markdown("")
                        
                        # Ensure options are properly formatted
                        if isinstance(q['options'], list) and len(q['options']) > 0:
                            # Preserve last answer
                            last_answer = st.session_state['user_answers'].get(key)
                            # Find index of last answer for pre-selection, default to 0 (first option)
                            try:
                                default_index = q["options"].index(last_answer) if last_answer in q["options"] else 0
                            except (ValueError, TypeError):
                                default_index = 0 # Safety fallback
                                
                            user_answers[key] = st.radio(
                                "Choose your answer:", 
                                q["options"], 
                                key=f"radio_{key}_{i}", 
                                index=default_index,
                                label_visibility="collapsed"
                            )
                        else:
                            st.error(f"Question {i} has invalid options format")
                            user_answers[key] = "No valid options"
                        
                        st.markdown("---")
                    else:
                        st.warning(f"Question {i} has invalid format")

                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    submit_quiz = st.form_submit_button(
                        "📊 Submit Assessment", 
                        type="primary", 
                        use_container_width=True
                    )
            
            if submit_quiz:
                st.session_state['user_answers'] = user_answers 
                
                # --- Enhanced Quiz Grader Logic with Debug ---
                correct_answers = 0
                debug_info = []
                
                for key, q in quiz_questions.items():
                    if key.startswith('q'):
                        user_answer = user_answers.get(key, "").strip()
                        correct_answer = q.get("correct", "").strip()
                        
                        # Try different matching strategies
                        direct_match = user_answer == correct_answer
                        
                        # Extract just the letter from user answer (A, B, C, D)
                        user_letter = ""
                        if user_answer and len(user_answer) > 0:
                            if user_answer[0] in ['A', 'B', 'C', 'D'] and (len(user_answer) == 1 or user_answer[1] == '.'):
                                user_letter = user_answer[0]
                        
                        # Extract just the letter from correct answer
                        correct_letter = ""
                        if correct_answer and len(correct_answer) > 0:
                            if correct_answer[0] in ['A', 'B', 'C', 'D'] and (len(correct_answer) == 1 or correct_answer[1] == '.'):
                                correct_letter = correct_answer[0]
                            else:
                                correct_letter = correct_answer  # If it's just a single letter
                        
                        # Letter-only match (most reliable)
                        letter_match = user_letter and correct_letter and user_letter == correct_letter
                        
                        # Try matching without letter prefix (A., B., C., D.)
                        user_clean = user_answer
                        correct_clean = correct_answer
                        if user_answer and len(user_answer) > 2 and user_answer[1] == '.':
                            user_clean = user_answer[3:].strip()  # Remove "A. " prefix
                        if correct_answer and len(correct_answer) > 2 and correct_answer[1] == '.':
                            correct_clean = correct_answer[3:].strip()  # Remove "A. " prefix
                            
                        clean_match = user_clean == correct_clean
                        
                        # Try case insensitive match
                        case_match = user_answer.lower() == correct_answer.lower()
                        
                        # Consider it correct if any matching strategy works (prioritize letter match)
                        is_correct = direct_match or letter_match or clean_match or case_match
                        
                        # Debug information
                        debug_info.append({
                            'question': key,
                            'user_answer': user_answer,
                            'correct_answer': correct_answer,
                            'user_letter': user_letter,
                            'correct_letter': correct_letter,
                            'user_clean': user_clean,
                            'correct_clean': correct_clean,
                            'direct_match': direct_match,
                            'letter_match': letter_match,
                            'clean_match': clean_match,
                            'case_match': case_match,
                            'final_result': is_correct
                        })
                        
                        if is_correct:
                            correct_answers += 1
                
                score_percentage = (correct_answers / total_questions) * 100
                
                st.session_state['quiz_score'] = score_percentage
                st.session_state['quiz_passed'] = (score_percentage >= 75)
                
                # Show immediate score feedback
                st.markdown("---")
                
                # Debug section (can be removed later)
                with st.expander("🔍 Debug: Answer Comparison", expanded=True):
                    st.write(f"**Total Correct Answers Found: {correct_answers} out of {total_questions}**")
                    st.write("---")
                    
                    for debug in debug_info:
                        status = "✅ CORRECT" if debug['final_result'] else "❌ WRONG"
                        st.write(f"**{debug['question'].upper()}: {status}**")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write("**Your Answer:**")
                            st.code(f"'{debug['user_answer']}'")
                            st.write("**Your Letter:**")
                            st.code(f"'{debug['user_letter']}'")
                            st.write("**Cleaned Version:**")
                            st.code(f"'{debug['user_clean']}'")
                            
                        with col2:
                            st.write("**Correct Answer:**") 
                            st.code(f"'{debug['correct_answer']}'")
                            st.write("**Correct Letter:**")
                            st.code(f"'{debug['correct_letter']}'")
                            st.write("**Cleaned Version:**")
                            st.code(f"'{debug['correct_clean']}'")
                        
                        st.write(f"🔍 **Matching Results:**")
                        st.write(f"- Direct match: {debug['direct_match']}")
                        st.write(f"- **Letter match: {debug['letter_match']}** ⭐ (Most reliable)")
                        st.write(f"- Clean match: {debug['clean_match']}")
                        st.write(f"- Case match: {debug['case_match']}")
                        st.write(f"- **Final result: {debug['final_result']}**")
                        st.write("---")
                
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    if score_percentage >= 75:
                        st.success(f"🎉 Excellent! Your Score: {score_percentage:.1f}%")
                        st.balloons()
                        st.markdown(f"""
                        **Congratulations!** You scored **{score_percentage:.1f}%** and passed the assessment!
                        You got **{correct_answers} out of {total_questions}** questions correct.
                        """)
                    else:
                        st.error(f"📚 Your Score: {score_percentage:.1f}%")
                        st.markdown(f"""
                        You scored **{score_percentage:.1f}%** (needed 75% to pass).
                        You got **{correct_answers} out of {total_questions}** questions correct.
                        
                        **Don't worry!** Review the course content and try again.
                        """)
                
                # Log quiz attempt for analytics
                subject = st.session_state.get('user_input', {}).get('subject', 'Unknown')
                log_quiz_attempt(subject, correct_answers, total_questions, 5)  # Assuming 5 min average
                
                # Log learning session
                log_learning_session(subject, 15, 'quiz')  # Assuming 15 min for quiz activity
                
                # Add buttons for next actions
                st.markdown("---")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("📚 Review Content", use_container_width=True):
                        st.session_state.current_page = 'learning'
                        st.session_state['current_step'] = 3  # Go back to content phase
                        st.rerun()
                
                with col2:
                    if st.button("🔄 Retake Quiz", use_container_width=True):
                        # Clear answers to retake
                        if 'user_answers' in st.session_state:
                            del st.session_state['user_answers']
                        st.rerun()
                
                with col3:
                    if score_percentage >= 75:
                        if st.button("🎯 View Analytics", use_container_width=True):
                            st.session_state.current_page = 'analytics'
                            st.rerun()
                    else:
                        if st.button("💡 Get Help", use_container_width=True):
                            st.session_state.current_page = 'chatbot'
                            st.rerun()
                
                # Don't automatically advance steps, let user choose next action
                st.stop()  # Stop execution here to show results

    # --------------------------------------------------
    # Step 4: Quiz Result, Feedback Loop, and Continuation
    # --------------------------------------------------
    elif st.session_state['current_step'] == 4:
        st.markdown("""
            <div class="home-card">
                <h2 style="color: #495057; margin-bottom: 1rem;">🎯 Phase 4: Assessment Results & Learning Path</h2>
                <p style="color: #6c757d;">Your performance analysis and next steps in your learning journey.</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Enhanced score display
        score = st.session_state['quiz_score']
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if score >= 75:
                st.success(f"🎉 Excellent! Your Score: {score:.1f}%")
                st.balloons()
            else:
                st.error(f"📚 Score: {score:.1f}% - Additional study needed (Target: 75%)")

        if st.session_state['quiz_passed']:
            st.success("🎊 Congratulations! You've successfully mastered the learning objectives (≥75% achieved).")
            
            st.markdown("""
                ### 🚀 Next Steps in Your Learning Journey
                
                **✅ Recommended Actions:**
                - 📚 **Review Flashcards:** Reinforce key concepts and terminology
                - 🎯 **Practice Application:** Apply your knowledge to real-world scenarios  
                - 💡 **Explore Advanced Topics:** Consider progressing to more complex areas
                - 🤝 **Engage with Community:** Share knowledge and learn from others
            """)
            
            # Enhanced flashcard display
            st.markdown("### 📖 Review Your Learning Materials")
            with st.expander("📚 Course Content", expanded=False):
                st.markdown(st.session_state['content_output'])
                
            with st.expander("⚡ Smart Flashcards", expanded=True):
                st.markdown(st.session_state['flashcard_output'])
            
            st.markdown("---")
            
            col1, col2, col3 = st.columns([1, 1, 1])
            with col1:
                if st.button("🔄 Start New Topic", type="secondary", use_container_width=True):
                    # Reset everything for a new learning session
                    for key in list(st.session_state.keys()):
                        del st.session_state[key]
                    st.rerun()
            
            with col2:
                st.button("💬 Mentor Chat", help="Advanced feature - Coming soon!", disabled=True, use_container_width=True)
            
            with col3:
                if st.button("📊 View Progress", type="secondary", use_container_width=True):
                    st.balloons()
                    st.success("Progress saved! Great job on completing your learning journey.")

        else:
            # --- Enhanced Feedback Loop (Agent 5) ---
            st.error("📚 Additional Study Required - Score below 75%. Let's identify areas for improvement.")
            
            st.markdown("### 🎯 Personalized Feedback & Study Plan")
            
            # --- ENHANCED Feedback Agent ---
            with st.status("🧠 Analyzing your performance for targeted recommendations...", expanded=True) as status:
                time.sleep(2)
                
                # Analyze which questions were wrong
                wrong_questions = []
                for key, q in st.session_state['quiz_data'].items():
                    if key.startswith('q') and st.session_state['user_answers'].get(key) != q["correct"]:
                        wrong_questions.append(key)
                
                total_questions = len([k for k in st.session_state['quiz_data'].keys() if k.startswith('q')])
                wrong_count = len(wrong_questions)
                
                feedback_message = f"""
### 📊 Performance Analysis

**Score:** {st.session_state['quiz_score']:.1f}% ({total_questions - wrong_count}/{total_questions} correct)

**Areas Needing Attention:**
- You missed {wrong_count} out of {total_questions} questions
- Focus on the core concepts of **{st.session_state['user_input']['subject']}**
- Review the foundational material before retaking the assessment

### 🎯 Recommended Study Strategy:

1. **📖 Re-read Course Content:** Focus on the sections related to your incorrect answers
2. **🃏 Study Flashcards:** Memorize key terms and definitions  
3. **🔄 Practice Regularly:** Consistent review leads to better retention
4. **❓ Self-Assessment:** Test yourself on the material before the next attempt

### 💡 Success Tips:
- Don't rush through the material - understanding is key
- Take breaks during study sessions
- Connect new concepts to what you already know
- Practice active recall instead of passive reading
                """
                
                st.session_state['feedback_message'] = feedback_message
                status.update(label="✅ Analysis Complete!", state="complete", expanded=False)

            st.markdown(st.session_state['feedback_message'])

            st.markdown("---")
            
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                if st.button("🔄 Retake Assessment", type="primary", use_container_width=True):
                    retake_quiz_and_reset_content()
                    st.rerun()
            
            # Additional study resources
            st.markdown("### 📚 Study Resources")
            with st.expander("📖 Course Content - Review Before Retaking", expanded=True):
                st.markdown(st.session_state['content_output'])
            
            with st.expander("⚡ Flashcards - Key Terms to Memorize", expanded=False):
                st.markdown(st.session_state['flashcard_output'])

# --- Main Application Entry Point ---
if __name__ == "__main__":
    # Apply custom CSS
    inject_custom_css()
    
    # Initialize session state
    initialize_session_state()
    
    # Initialize analytics data
    initialize_analytics_data()
    
    # Initialize current_page if not exists
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 'learning'
    
   
    
    # Create sidebar navigation
    with st.sidebar:
        st.markdown("""
            <div style="padding: 1.5rem; text-align: center; 
                        background: linear-gradient(135deg, #667eea, #764ba2); 
                        border-radius: 20px; margin-bottom: 1.5rem; 
                        box-shadow: 0 10px 25px rgba(0,0,0,0.3);
                        animation: pulse 3s ease-in-out infinite;">
                <h2 style="color: white; margin: 0; font-size: 1.8rem; font-weight: 800; text-shadow: 0 2px 5px rgba(0,0,0,0.2);">
                    🎓 AI Learning Hub
                </h2>
                <p style="color: rgba(255,255,255,0.95); margin: 0.5rem 0 0 0; font-size: 1rem; font-weight: 500;">
                    Your Personal AI Assistant
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        # Navigation buttons
        st.markdown("""
            <h3 style="color: #8b5cf6; font-size: 1.2rem; font-weight: 700; margin: 1.5rem 0 1rem 0;">
                📍 Navigation Menu
            </h3>
        """, unsafe_allow_html=True)
        
        if st.button("🏠 Learning Platform", use_container_width=True, type="primary" if st.session_state.current_page == 'learning' else "secondary"):
            st.session_state.current_page = 'learning'
            st.rerun()
        
        if st.button("💬 AI Teacher Chat", use_container_width=True, type="primary" if st.session_state.current_page == 'chatbot' else "secondary"):
            st.session_state.current_page = 'chatbot'
            st.rerun()
        
        if st.button("🎥 Video Learning", use_container_width=True, type="primary" if st.session_state.current_page == 'videos' else "secondary"):
            st.session_state.current_page = 'videos'
            st.rerun()
        
        if st.button("🎤 Mock Interview", use_container_width=True, type="primary" if st.session_state.current_page == 'interview' else "secondary"):
            st.session_state.current_page = 'interview'
            st.rerun()
        
        if st.button("📊 Analytics Dashboard", use_container_width=True, type="primary" if st.session_state.current_page == 'analytics' else "secondary"):
            st.session_state.current_page = 'analytics'
            st.rerun()
        
        st.markdown("---")
        
        # Analytics Status Indicator
        st.markdown("### 📊 Analytics Status")
        st.markdown("""
            <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #00d2ff, #3a7bd5); border-radius: 10px; border: 1px solid #00d2ff;">
                <p style="color: white; margin: 0; font-size: 0.9rem;">
                    <strong>🟢 Analytics Active</strong><br>
                    ✅ Progress Tracking<br>
                    ✅ Performance Analytics<br>
                    ✅ Achievement System<br>
                    ✅ AI Insights
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Reset Session Button
        if st.button("🔄 Start New Session", use_container_width=True, type="secondary"):
            reset_learning_session()
            st.success("✅ Session reset! Starting fresh...")
            time.sleep(1)
            st.rerun()
        
        st.markdown("---")
        
        # Show current page info
        current_page = st.session_state.get('current_page', 'learning')
        
        if current_page == 'chatbot':
            st.markdown("""
                <div style="text-align: center; padding: 1rem; background: #2d2d2d; border-radius: 10px; border: 1px solid #ffeb3b;">
                    <p style="color: #ffeb3b; margin: 0; font-size: 0.9rem;">
                        🎓 <strong>AI Teacher Active</strong><br>
                        Ask me anything about your studies!
                    </p>
                </div>
            """, unsafe_allow_html=True)
        elif current_page == 'videos':
            st.markdown("""
                <div style="text-align: center; padding: 1rem; background: #2d2d2d; border-radius: 10px; border: 1px solid #8b5cf6;">
                    <p style="color: #8b5cf6; margin: 0; font-size: 0.9rem;">
                        🎥 <strong>Video Learning Active</strong><br>
                        AI-curated educational videos
                    </p>
                </div>
            """, unsafe_allow_html=True)
        elif current_page == 'analytics':
            st.markdown("""
                <div style="text-align: center; padding: 1rem; background: #2d2d2d; border-radius: 10px; border: 1px solid #10b981;">
                    <p style="color: #10b981; margin: 0; font-size: 0.9rem;">
                        📊 <strong>Analytics Active</strong><br>
                        Performance tracking dashboard
                    </p>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
                <div style="text-align: center; padding: 1rem; background: #2d2d2d; border-radius: 10px; border: 1px solid #ffeb3b;">
                    <p style="color: #ffeb3b; margin: 0; font-size: 0.9rem;">
                        📚 <strong>Learning Platform</strong><br>
                        Currently in learning mode
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        # Show sidebar info only for learning platform page
        if current_page == 'learning':
            # Progress Summary
            if st.session_state['current_step'] > 1:
                st.markdown("### 📊 Session Progress")
                progress_bar_width = (st.session_state['current_step'] / st.session_state['total_steps']) * 100
                st.markdown(f"""
                    <div style="background: #f8f9fa; border-radius: 10px; padding: 10px; margin-bottom: 1rem;">
                        <div style="background: linear-gradient(90deg, #667eea, #764ba2); height: 8px; border-radius: 10px; width: {progress_bar_width}%;"></div>
                        <p style="text-align: center; margin: 0.5rem 0; color: #495057;">
                            Step {st.session_state['current_step']} of {st.session_state['total_steps']}
                        </p>
                    </div>
                """, unsafe_allow_html=True)
            
            # Session Info
            if st.session_state.get('user_input'):
                st.markdown("### 📋 Current Session")
                st.info(f"""
                **Topic:** {st.session_state['user_input'].get('subject', 'Not set')}
                
                **Level:** {st.session_state['user_input'].get('level', 'Not set')}
                
                **Language:** {st.session_state['user_input'].get('language', 'Not set')}
                """)
            
            # Quiz Progress
            if st.session_state.get('quiz_score') is not None and st.session_state['quiz_score'] > 0:
                st.markdown("### 🎯 Assessment Results")
                score = st.session_state['quiz_score']
                if score >= 75:
                    st.success(f"Score: {score:.1f}% ✅")
                else:
                    st.error(f"Score: {score:.1f}% (Need ≥75%)")
        
        st.markdown("---")
        
        # System Controls
        st.markdown("### ⚙️ System Controls")
        
        if st.button("🔄 Reset Application", type="secondary", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
        
        if st.button("📱 About Platform", use_container_width=True):
            st.info("""
            **AI Agentic Learning Platform v2.0**
            
            ✨ **Features:**
            - Dynamic content generation
            - Personalized quiz creation
            - Interactive learning paths
            - Real-time progress tracking
            
            🤖 **Powered by:**
            - LangGraph workflows
            - OpenAI GPT models
            - Streamlit framework
            """)
        
        # Footer
        st.markdown("---")
        st.markdown("""
            <div style="text-align: center; color: #6c757d; font-size: 0.8rem;">
                Made with ❤️ using AI Agents<br>
                <small>Streamlit • LangGraph • OpenAI</small>
            </div>
        """, unsafe_allow_html=True)
    
    # Main content area - Route based on current_page
    current_page = st.session_state.get('current_page', 'learning')
    
    if current_page == 'chatbot':
        # Show chatbot page
        st.markdown("""
            <div class="phase-container">
                <h2>🎓 AI Teacher - Your Personal Learning Assistant</h2>
                <p class="phase-description">Get personalized help, study tips, and answers to all your learning questions!</p>
            </div>
        """, unsafe_allow_html=True)
        
        render_chatbot()
        
    elif current_page == 'videos':
        # Show video learning page
        render_video_learning_page()
        
    elif current_page == 'analytics':
        # Show analytics dashboard
        render_analytics_dashboard()
    
    elif current_page == 'interview':
        # Show mock interview page
        render_mock_interview_page()
        
    else:
        # Show learning platform (default) - only if not in main workflow
        if st.session_state.get('current_step', 1) == 1 and not st.session_state.get('user_input'):
            display_learning_platform()
        else:
            # If user has already started the main workflow, don't show duplicate form
            st.info("🎓 Your learning session is in progress. Use the navigation buttons above to switch between features.")

