import streamlit as st
import pandas as pd
import base64, random
import time, datetime
from pdfminer3.layout import LAParams
from pdfminer3.pdfpage import PDFPage
from pdfminer3.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer3.converter import TextConverter
import io
from streamlit_tags import st_tags
from PIL import Image
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# ✅ Import our enhanced parser
from resume_utils import extract_resume_details

# Modern Glassmorphism CSS Styling
GLASSMORPHISM_CSS = """
<style>
    /* Import modern font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container background with gradient */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        background-attachment: fixed;
    }
    
    /* Glassmorphism card style */
    .glass-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 2rem;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        margin-bottom: 2rem;
        transition: all 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.5);
    }
    
    /* Header glassmorphism - No blur for crisp text */
    .glass-header {
        background: rgba(255, 255, 255, 0.12);
        border-radius: 25px;
        border: 2px solid rgba(255, 255, 255, 0.4);
        padding: 3rem 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.3);
        text-align: center;
        filter: none;
        backdrop-filter: none;
        -webkit-backdrop-filter: none;
    }
    
    .glass-header h1 {
        color: white;
        font-size: 3.5rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        letter-spacing: -1px;
    }
    
    .glass-header p {
        color: rgba(255, 255, 255, 0.9);
        font-size: 1.3rem;
        margin: 1rem 0 0 0;
        font-weight: 400;
    }
    
    /* Metric cards */
    .metric-card {
        background: rgba(255, 255, 255, 0.12);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.25);
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 16px 0 rgba(31, 38, 135, 0.3);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: scale(1.05);
        background: rgba(255, 255, 255, 0.18);
    }
    
    /* Enhanced Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, 
            rgba(102, 126, 234, 0.15) 0%, 
            rgba(118, 75, 162, 0.12) 50%, 
            rgba(240, 147, 251, 0.08) 100%) !important;
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border-right: 2px solid rgba(255, 255, 255, 0.3);
        box-shadow: 4px 0 20px 0 rgba(31, 38, 135, 0.2);
    }
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: white;
    }
    
    /* Sidebar selectbox styling */
    [data-testid="stSidebar"] [data-baseweb="select"] {
        background: rgba(255, 255, 255, 0.15) !important;
        backdrop-filter: blur(8px);
        border-radius: 12px !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
    }
    
    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background: transparent !important;
        color: white !important;
        font-weight: 600 !important;
    }
    
    /* Sidebar feature badges */
    [data-testid="stSidebar"] .feature-badge {
        background: rgba(255, 255, 255, 0.12);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.25);
        margin: 0.3rem 0;
        transition: all 0.3s ease;
    }
    
    [data-testid="stSidebar"] .feature-badge:hover {
        background: rgba(240, 147, 251, 0.2);
        transform: translateX(5px);
        border-color: rgba(240, 147, 251, 0.4);
    }
    
    /* Button styling */
    .stButton > button {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.3);
        border-radius: 12px;
        color: white;
        font-weight: 600;
        padding: 0.75rem 2rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 16px 0 rgba(31, 38, 135, 0.3);
    }
    
    .stButton > button:hover {
        background: rgba(255, 255, 255, 0.25);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px 0 rgba(31, 38, 135, 0.4);
    }
    
    /* Enhanced File uploader */
    [data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.12);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border-radius: 20px;
        border: 2px dashed rgba(255, 255, 255, 0.4);
        padding: 3rem 2rem;
        transition: all 0.3s ease;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.2);
        text-align: center;
    }
    
    [data-testid="stFileUploader"]:hover {
        background: rgba(255, 255, 255, 0.18);
        border: 2px dashed rgba(240, 147, 251, 0.6);
        transform: translateY(-2px);
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.4);
    }
    
    /* File uploader drag area */
    [data-testid="stFileUploader"] > div {
        border: none !important;
        background: transparent !important;
    }
    
    /* File uploader button */
    [data-testid="stFileUploader"] button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 1rem 2rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 16px 0 rgba(102, 126, 234, 0.4) !important;
    }
    
    [data-testid="stFileUploader"] button:hover {
        background: linear-gradient(135deg, #764ba2 0%, #f093fb 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px 0 rgba(240, 147, 251, 0.5) !important;
    }
    
    /* Text and headers */
    h1, h2, h3, h4, h5, h6 {
        color: white !important;
        font-weight: 600;
    }
    
    p, span, div {
        color: rgba(255, 255, 255, 0.95);
    }
    
    /* Metric container */
    [data-testid="stMetricValue"] {
        color: white;
        font-size: 2rem;
        font-weight: 700;
    }
    
    [data-testid="stMetricLabel"] {
        color: rgba(255, 255, 255, 0.8);
        font-weight: 500;
    }
    
    /* Info boxes */
    .stAlert {
        background: rgba(255, 255, 255, 0.12);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: white;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }
    
    /* Tags */
    .stTags {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border-radius: 10px;
        padding: 1rem;
    }
    
    /* Selectbox */
    [data-baseweb="select"] {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border-radius: 10px;
    }
    
    /* Input fields */
    input, textarea {
        background: rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 10px !important;
        color: white !important;
    }
    
    /* Slider */
    [data-testid="stSlider"] {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border-radius: 10px;
        padding: 1rem;
    }
    
    /* Success/Warning/Error boxes */
    .stSuccess, .stWarning, .stError {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.25);
    }
    
    /* Section dividers */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, 
            rgba(255,255,255,0) 0%, 
            rgba(255,255,255,0.3) 50%, 
            rgba(255,255,255,0) 100%);
        margin: 2rem 0;
    }
    
    /* Animated gradient text with fallback */
    .gradient-text {
        background: linear-gradient(90deg, #fff, #f093fb, #fff);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        color: white; /* Fallback for browsers that don't support background-clip */
        animation: shine 3s linear infinite;
    }
    
    /* Fallback for older browsers */
    .gradient-text-fallback {
        color: white !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    @keyframes shine {
        to {
            background-position: 200% center;
        }
    }
    
    /* Feature badges */
    .feature-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.25);
        border-radius: 20px;
        padding: 0.5rem 1rem;
        margin: 0.25rem;
        color: white;
        font-size: 0.9rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .feature-badge:hover {
        background: rgba(255, 255, 255, 0.25);
        transform: scale(1.05);
    }
    
    /* Floating animation for cards */
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .floating {
        animation: float 3s ease-in-out infinite;
    }
    
    /* Upload area pulse animation */
    @keyframes pulse {
        0% { box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.2); }
        50% { box-shadow: 0 12px 40px 0 rgba(240, 147, 251, 0.3); }
        100% { box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.2); }
    }
    
    .upload-pulse {
        animation: pulse 2s ease-in-out infinite;
    }
    
    /* Success animation */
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
    
    .slide-in-up {
        animation: slideInUp 0.6s ease-out;
    }
    
    /* Glow effect for important elements */
    .glow-effect {
        position: relative;
        overflow: hidden;
    }
    
    .glow-effect::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(
            90deg,
            transparent,
            rgba(255, 255, 255, 0.1),
            transparent
        );
        transition: left 0.5s;
    }
    
    .glow-effect:hover::before {
        left: 100%;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 12px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
    }
    
    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.2);
        border-radius: 6px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.3);
    }
    
    /* PDF container fixes - Remove blur for crisp display */
    .pdf-container {
        width: 100% !important;
        max-width: 100% !important;
        overflow: hidden !important;
        margin: 0 !important;
        padding: 0 !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
    }
    
    /* Prevent iframe overflow and enhance clarity */
    iframe {
        max-width: 100% !important;
        box-sizing: border-box !important;
        filter: none !important;
        image-rendering: crisp-edges !important;
        image-rendering: -webkit-optimize-contrast !important;
        image-rendering: -moz-crisp-edges !important;
        image-rendering: pixelated !important;
    }
    
    /* Enhanced PDF viewing */
    .pdf-container iframe {
        background: white !important;
        border: none !important;
        outline: none !important;
    }
    
    /* Column spacing fixes */
    [data-testid="column"] {
        padding: 0 0.5rem !important;
    }
    
    [data-testid="column"]:first-child {
        padding-left: 0 !important;
    }
    
    [data-testid="column"]:last-child {
        padding-right: 0 !important;
    }
</style>
"""

# Dynamic course data by profession
COURSE_RECOMMENDATIONS = {
    "Software Engineer": [
        ("Advanced Python Programming", "https://coursera.org/python-advanced"),
        ("System Design Fundamentals", "https://educative.io/system-design"),
        ("Clean Code Practices", "https://udemy.com/clean-code"),
        ("Data Structures & Algorithms", "https://leetcode.com/explore"),
    ],
    "Data Scientist": [
        ("Machine Learning Specialization", "https://coursera.org/ml-specialization"),
        ("Deep Learning with PyTorch", "https://udacity.com/pytorch"),
        ("SQL for Data Analysis", "https://kaggle.com/learn/sql"),
        ("Statistics for Data Science", "https://edx.org/statistics"),
    ],
    "Digital Marketer": [
        ("Google Analytics Certification", "https://analytics.google.com/academy"),
        ("Facebook Ads Mastery", "https://facebook.com/business/learn"),
        ("SEO Fundamentals", "https://moz.com/academy"),
        ("Content Marketing Strategy", "https://hubspot.com/academy"),
    ],
    "Graphic Designer": [
        ("Adobe Creative Suite Mastery", "https://adobe.com/training"),
        ("UI/UX Design Principles", "https://interaction-design.org"),
        ("Brand Identity Design", "https://skillshare.com/branding"),
        ("Typography Fundamentals", "https://typographyforlawyers.com"),
    ],
    "Financial Analyst": [
        ("Financial Modeling in Excel", "https://wharton.upenn.edu/excel"),
        ("CFA Level 1 Preparation", "https://cfainstitute.org"),
        ("Python for Finance", "https://quantecon.org"),
        ("Business Valuation", "https://coursera.org/valuation"),
    ],
    "Lawyer": [
        ("Legal Research Techniques", "https://westlaw.com/training"),
        ("Contract Drafting", "https://lawshelf.com/contracts"),
        ("Intellectual Property Law", "https://wipo.int/academy"),
        ("Legal Technology", "https://technoLawyer.com/training"),
    ],
    "Marketing Manager": [
        ("Digital Marketing Strategy", "https://google.com/skillshop"),
        ("Brand Management", "https://kellogg.northwestern.edu/brand"),
        ("Marketing Analytics", "https://analytics.google.com/academy"),
        ("Growth Hacking", "https://growthhackers.com/academy"),
    ],
    "Sales Representative": [
        ("Salesforce Administration", "https://trailhead.salesforce.com"),
        ("Consultative Selling", "https://richardson.com/training"),
        ("Social Selling", "https://linkedin.com/learning/social-selling"),
        ("Negotiation Skills", "https://harvard.edu/negotiation"),
    ],
}

def get_profession_courses(detected_profession):
    """Get course recommendations based on detected profession"""
    if detected_profession in COURSE_RECOMMENDATIONS:
        return COURSE_RECOMMENDATIONS[detected_profession]
    
    for profession_key in COURSE_RECOMMENDATIONS:
        if any(word in detected_profession.lower() for word in profession_key.lower().split()):
            return COURSE_RECOMMENDATIONS[profession_key]
    
    if any(tech_word in detected_profession.lower() for tech_word in ['engineer', 'developer', 'programmer']):
        return COURSE_RECOMMENDATIONS["Software Engineer"]
    else:
        return COURSE_RECOMMENDATIONS["Marketing Manager"]


def pdf_reader(file):
    resource_manager = PDFResourceManager()
    fake_file_handle = io.StringIO()
    converter = TextConverter(resource_manager, fake_file_handle, laparams=LAParams())
    page_interpreter = PDFPageInterpreter(resource_manager, converter)
    with open(file, 'rb') as fh:
        for page in PDFPage.get_pages(fh, caching=True, check_extractable=True):
            page_interpreter.process_page(page)
        text = fake_file_handle.getvalue()
    converter.close()
    fake_file_handle.close()
    return text


def show_pdf(file_path):
    with open(file_path, "rb") as f:
        base64_pdf = base64.b64encode(f.read()).decode('utf-8')
    pdf_display = f'''
    <div class="pdf-container" style="width: 100%; max-width: 100%; overflow: hidden; border-radius: 15px; border: 1px solid rgba(255,255,255,0.3); background: rgba(255,255,255,0.05); box-shadow: 0 4px 16px 0 rgba(31, 38, 135, 0.15);">
        <iframe 
            src="data:application/pdf;base64,{base64_pdf}" 
            width="100%" 
            height="600" 
            type="application/pdf" 
            style="border: none; border-radius: 15px; display: block; max-width: 100%; box-sizing: border-box; filter: none; image-rendering: crisp-edges; image-rendering: -webkit-optimize-contrast;">
        </iframe>
    </div>
    '''
    st.markdown(pdf_display, unsafe_allow_html=True)


def create_skill_radar_chart(skill_categories):
    """Create an interactive radar chart for skill categories"""
    if not skill_categories:
        return None
    
    categories = list(skill_categories.keys())
    values = [len(skills) for skills in skill_categories.values()]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Your Skills',
        line=dict(color='#f093fb', width=3),
        fillcolor='rgba(240, 147, 251, 0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, max(values) + 1] if values else [0, 1],
                gridcolor='rgba(255,255,255,0.2)',
                tickfont=dict(color='white')
            ),
            angularaxis=dict(
                gridcolor='rgba(255,255,255,0.2)',
                tickfont=dict(color='white')
            ),
            bgcolor='rgba(255,255,255,0.05)'
        ),
        showlegend=True,
        title=dict(text="Skills Distribution by Category", font=dict(color='white', size=18)),
        height=400,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    
    return fig

def create_ats_gauge(ats_score):
    """Create ATS compatibility gauge"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = ats_score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "ATS Compatibility Score", 'font': {'color': 'white', 'size': 18}},
        delta = {'reference': 80, 'increasing': {'color': "#4ade80"}, 'decreasing': {'color': "#f87171"}},
        gauge = {
            'axis': {'range': [None, 100], 'tickcolor': 'white', 'tickfont': {'color': 'white'}},
            'bar': {'color': "#f093fb"},
            'steps': [
                {'range': [0, 50], 'color': "rgba(255, 255, 255, 0.1)"},
                {'range': [50, 80], 'color': "rgba(255, 255, 255, 0.15)"},
                {'range': [80, 100], 'color': "rgba(74, 222, 128, 0.2)"}
            ],
            'threshold': {
                'line': {'color': "#4ade80", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        },
        number={'font': {'color': 'white'}}
    ))
    
    fig.update_layout(
        height=300, 
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    return fig

def create_skill_level_chart(skill_level_analysis):
    """Create skill level distribution chart"""
    levels = list(skill_level_analysis.keys())
    counts = list(skill_level_analysis.values())
    
    colors = ['#f093fb', '#667eea', '#764ba2', '#4ade80', '#fbbf24']
    
    fig = go.Figure(data=[
        go.Bar(x=levels, y=counts, marker_color=colors[:len(levels)])
    ])
    
    fig.update_layout(
        title=dict(text="Skill Level Distribution", font=dict(color='white', size=18)),
        xaxis_title=dict(text="Skill Level", font=dict(color='white')),
        yaxis_title=dict(text="Number of Skills", font=dict(color='white')),
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(255,255,255,0.05)',
        font=dict(color='white'),
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)', tickfont=dict(color='white')),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)', tickfont=dict(color='white'))
    )
    
    return fig

def create_trending_skills_chart(trending_count, total_trending=11):
    """Create trending skills progress chart"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = trending_count,
        title = {'text': f"Trending Skills ({trending_count}/{total_trending})", 'font': {'color': 'white', 'size': 16}},
        domain = {'x': [0, 1], 'y': [0, 1]},
        gauge = {
            'axis': {'range': [None, total_trending], 'tickcolor': 'white', 'tickfont': {'color': 'white'}},
            'bar': {'color': "#fbbf24"},
            'steps': [
                {'range': [0, total_trending//3], 'color': "rgba(255, 255, 255, 0.1)"},
                {'range': [total_trending//3, 2*total_trending//3], 'color': "rgba(255, 255, 255, 0.15)"},
                {'range': [2*total_trending//3, total_trending], 'color': "rgba(74, 222, 128, 0.2)"}
            ]
        },
        number={'font': {'color': 'white'}}
    ))
    
    fig.update_layout(
        height=250,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    return fig

def course_recommender_dynamic(course_list, profession):
    """Dynamic course recommender based on profession"""
    st.markdown(f"<h3 style='color: white;'>📚 Recommended courses for {profession}</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        no_of_reco = st.slider('Choose Number of Course Recommendations:', 1, len(course_list), min(4, len(course_list)))
    
    with col2:
        st.markdown("""
        <div style='background: rgba(255,255,255,0.1); backdrop-filter: blur(8px); 
        border-radius: 10px; padding: 1rem; border: 1px solid rgba(255,255,255,0.2);'>
        <p style='margin: 0; color: white;'><strong>💡 Tips:</strong></p>
        <p style='margin: 0; color: rgba(255,255,255,0.9);'>• Start with fundamentals if you're new</p>
        <p style='margin: 0; color: rgba(255,255,255,0.9);'>• Focus on certifications for credibility</p>
        </div>
        """, unsafe_allow_html=True)
    
    rec_course = []
    for i, (c_name, c_link) in enumerate(course_list[:no_of_reco]):
        priority = "🔥 High Priority" if i < 2 else "📚 Recommended"
        st.markdown(f"""
        <div style='background: rgba(255,255,255,0.12); backdrop-filter: blur(8px); 
        border-radius: 12px; padding: 1rem; margin: 0.5rem 0; 
        border: 1px solid rgba(255,255,255,0.2); transition: all 0.3s ease;'>
        <strong style='color: white;'>{i+1}.</strong> 
        <a href='{c_link}' style='color: #f093fb; text-decoration: none; font-weight: 600;'>{c_name}</a> 
        - <span style='color: rgba(255,255,255,0.8);'>{priority}</span>
        </div>
        """, unsafe_allow_html=True)
        rec_course.append(c_name)
    
    return rec_course

def insert_data(name, email, res_score, timestamp, no_of_pages, reco_field, cand_level, skills, recommended_skills, courses):
    st.write("✅ Data recorded successfully (demo mode)")
    return True


st.set_page_config(
    page_title="AI-Powered Resume Analyzer Pro",
    page_icon='./Logo/AI_Resume_Logo_small.png',
    layout="wide",
    initial_sidebar_state="expanded"
)


def run():
    # Inject glassmorphism CSS
    st.markdown(GLASSMORPHISM_CSS, unsafe_allow_html=True)
    
    # Enhanced header with glassmorphism
    st.markdown("""
    <div class="glass-header floating">
        <h1 style="color: #ffffff; font-size: 3.5rem; font-weight: 900; margin: 0; letter-spacing: -1px; text-shadow: 3px 3px 6px rgba(0,0,0,0.5), 0 0 20px rgba(240,147,251,0.6); filter: none; backdrop-filter: none;">
            🤖 AI-Powered Resume Analyzer Pro
        </h1>
        <p style="color: rgba(255, 255, 255, 0.95); font-size: 1.3rem; margin: 1rem 0 0 0; font-weight: 600; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); filter: none;">
            Next-Generation Resume Analysis with AI Insights & ATS Optimization
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar with enhanced glassmorphism
    st.sidebar.markdown("<h2 style='color: white;'>🎯 Navigation</h2>", unsafe_allow_html=True)
    activities = ["🔍 Resume Analysis", "📊 Admin Dashboard", "ℹ️ About"]
    choice = st.sidebar.selectbox("Choose your action:", activities)
    
    # Feature highlights in sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown("<h3 style='color: white;'>✨ Pro Features</h3>", unsafe_allow_html=True)
    features = [
        "🤖 AI-Powered Analysis",
        "📈 ATS Compatibility Score",
        "🎨 Interactive Visualizations",
        "🔍 Skill Gap Analysis",
        "📊 Industry Trend Insights",
        "💡 Personalized Recommendations"
    ]
    for feature in features:
        st.sidebar.markdown(f"<div class='feature-badge'>{feature}</div>", unsafe_allow_html=True)
    
    # Logo in sidebar
    st.sidebar.markdown("---")
    try:
        img = Image.open('./Logo/AI_Resume_Logo.png')
        img = img.resize((200, 200))
        st.sidebar.image(img, caption="AI Resume Analyzer Pro", use_container_width=True)
    except:
        st.sidebar.markdown("<h3 style='color: white; text-align: center;'>🤖 AI Resume Analyzer Pro</h3>", unsafe_allow_html=True)


    if choice == '🔍 Resume Analysis':
        # Enhanced Upload Section with Better Glassmorphism
        st.markdown("""
        <div style='background: rgba(255,255,255,0.15); backdrop-filter: blur(15px); 
        -webkit-backdrop-filter: blur(15px); border-radius: 25px; 
        border: 2px solid rgba(255,255,255,0.3); padding: 3rem 2rem; margin-bottom: 2rem; 
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.4); text-align: center;'>
        
        <h2 style='color: white; font-size: 2.5rem; font-weight: 700; margin: 0 0 1rem 0; 
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);'>📁 Upload Your Resume</h2>
        
        <p style='color: rgba(255,255,255,0.9); font-size: 1.2rem; margin: 0 0 2rem 0; 
        font-weight: 400;'>Get instant AI-powered insights and personalized career recommendations</p>
        
        </div>
        """, unsafe_allow_html=True)
        
        # Enhanced upload area with drag-drop styling and animations
        st.markdown("""
        <div class='upload-pulse glow-effect' style='background: rgba(255,255,255,0.12); backdrop-filter: blur(12px); 
        -webkit-backdrop-filter: blur(12px); border-radius: 20px; 
        border: 2px dashed rgba(255,255,255,0.4); padding: 3rem 2rem; margin-bottom: 2rem; 
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.3); transition: all 0.3s ease;'>
        
        <div style='text-align: center; margin-bottom: 1.5rem;'>
        <div style='font-size: 3rem; margin-bottom: 1rem;'>📄</div>
        <h3 style='color: white; margin: 0 0 1rem 0; font-size: 1.5rem;'>🚀 Ready to Analyze Your Resume?</h3>
        <p style='color: rgba(255,255,255,0.8); margin: 0 0 1rem 0; font-size: 1.1rem;'>
        Drag and drop your PDF file or click to browse</p>
        <p style='color: rgba(240,147,251,0.9); margin: 0; font-size: 0.9rem; font-style: italic;'>
        ✨ AI-powered analysis in seconds</p>
        </div>
        
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            pdf_file = st.file_uploader(
                "Choose your Resume (PDF)", 
                type=["pdf"],
                help="Upload a PDF file of your resume for AI analysis",
                label_visibility="collapsed"
            )
            
            # Enhanced info cards
            col_a, col_b = st.columns(2)
            
            with col_a:
                st.markdown("""
                <div class='glow-effect' style='background: rgba(255,255,255,0.12); backdrop-filter: blur(10px); 
                border-radius: 15px; padding: 1.5rem; border: 1px solid rgba(255,255,255,0.25); 
                box-shadow: 0 4px 16px 0 rgba(31, 38, 135, 0.3); margin: 1rem 0; 
                transition: all 0.3s ease; cursor: pointer;'>
                <div style='text-align: center; margin-bottom: 0.8rem; font-size: 2rem;'>🤖</div>
                <h4 style='color: #f093fb; margin: 0 0 0.8rem 0; font-size: 1.1rem; text-align: center;'>AI Features</h4>
                <ul style='color: rgba(255,255,255,0.9); margin: 0; padding-left: 1.2rem; font-size: 0.9rem; line-height: 1.6;'>
                <li>✨ Profession Detection</li>
                <li>🔍 Skill Analysis</li>
                <li>📋 ATS Compatibility</li>
                <li>💡 Career Recommendations</li>
                </ul>
                </div>
                """, unsafe_allow_html=True)
            
            with col_b:
                st.markdown("""
                <div class='glow-effect' style='background: rgba(255,255,255,0.12); backdrop-filter: blur(10px); 
                border-radius: 15px; padding: 1.5rem; border: 1px solid rgba(255,255,255,0.25); 
                box-shadow: 0 4px 16px 0 rgba(31, 38, 135, 0.3); margin: 1rem 0; 
                transition: all 0.3s ease; cursor: pointer;'>
                <div style='text-align: center; margin-bottom: 0.8rem; font-size: 2rem;'>📊</div>
                <h4 style='color: #667eea; margin: 0 0 0.8rem 0; font-size: 1.1rem; text-align: center;'>Analytics</h4>
                <ul style='color: rgba(255,255,255,0.9); margin: 0; padding-left: 1.2rem; font-size: 0.9rem; line-height: 1.6;'>
                <li>📈 Interactive Charts</li>
                <li>🎯 Skill Radar</li>
                <li>⚡ Score Gauges</li>
                <li>🔥 Trend Analysis</li>
                </ul>
                </div>
                """, unsafe_allow_html=True)
        
        if pdf_file is not None:
            # Success upload notification with animation
            st.markdown("""
            <div class='slide-in-up' style='background: rgba(74, 222, 128, 0.2); backdrop-filter: blur(10px); 
            border-radius: 20px; padding: 2rem; border: 1px solid rgba(74, 222, 128, 0.4); 
            box-shadow: 0 8px 32px 0 rgba(74, 222, 128, 0.3); margin: 2rem 0; text-align: center;'>
            <div style='font-size: 2.5rem; margin-bottom: 1rem;'>✅</div>
            <h4 style='color: #4ade80; margin: 0 0 0.8rem 0; font-size: 1.3rem;'>Resume Uploaded Successfully!</h4>
            <p style='color: rgba(255,255,255,0.95); margin: 0 0 0.5rem 0; font-size: 1rem;'>
            📄 <strong>{}</strong></p>
            <p style='color: rgba(255,255,255,0.8); margin: 0; font-size: 0.9rem; font-style: italic;'>
            🤖 AI analysis in progress...</p>
            </div>
            """.format(pdf_file.name), unsafe_allow_html=True)
            save_image_path = './Uploaded_Resumes/' + pdf_file.name
            with open(save_image_path, "wb") as f:
                f.write(pdf_file.getbuffer())
            
            # Enhanced Resume Preview Section
            st.markdown("""
            <div style='background: rgba(255,255,255,0.12); backdrop-filter: blur(12px); 
            -webkit-backdrop-filter: blur(12px); border-radius: 20px; 
            border: 1px solid rgba(255,255,255,0.25); padding: 2rem; margin: 2rem 0; 
            box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.3);'>
            
            <h3 style='color: white; text-align: center; margin: 0 0 1.5rem 0; font-size: 1.8rem;'>
            📄 Resume Preview & Analysis</h3>
            
            </div>
            """, unsafe_allow_html=True)
            
            # Use better column layout with more space for preview
            col_preview, col_analysis = st.columns([1.2, 0.8])
            
            with col_preview:
                st.markdown("""
                <div style='background: rgba(255,255,255,0.08); 
                border-radius: 15px; padding: 1rem; border: 1px solid rgba(255,255,255,0.3); margin-bottom: 1rem; box-shadow: 0 2px 8px 0 rgba(31, 38, 135, 0.1);'>
                <h4 style='color: white; text-align: center; margin: 0 0 0.5rem 0; font-weight: 600;'>📄 Document View</h4>
                </div>
                """, unsafe_allow_html=True)
                
                # Container for PDF with better spacing
                st.markdown("""
                <div style='margin: 0 0 2rem 0; padding: 0;'>
                """, unsafe_allow_html=True)
                show_pdf(save_image_path)
                st.markdown("</div>", unsafe_allow_html=True)
            
            with col_analysis:
                st.markdown("""
                <div style='background: rgba(255,255,255,0.1); backdrop-filter: blur(8px); 
                border-radius: 15px; padding: 1.5rem; border: 1px solid rgba(255,255,255,0.2); 
                margin-bottom: 1rem;'>
                <h4 style='color: #f093fb; margin: 0 0 1rem 0;'>🚀 Quick Analysis Preview</h4>
                <div style='color: rgba(255,255,255,0.9); line-height: 1.6;'>
                <p><strong>📊 What we analyze:</strong></p>
                <ul style='margin: 0.5rem 0; padding-left: 1.2rem;'>
                <li>Professional skills & expertise</li>
                <li>Experience level & career progression</li>
                <li>Industry relevance & trends</li>
                <li>ATS optimization score</li>
                <li>Missing skills & recommendations</li>
                </ul>
                </div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("""
                <div style='background: rgba(255,255,255,0.1); backdrop-filter: blur(8px); 
                border-radius: 15px; padding: 1.5rem; border: 1px solid rgba(255,255,255,0.2);'>
                <h4 style='color: #667eea; margin: 0 0 1rem 0;'>⏱️ Processing Status</h4>
                <div style='color: rgba(255,255,255,0.9);'>
                <p>🔄 <strong>Extracting text & content...</strong></p>
                <p>🤖 <strong>Running AI analysis...</strong></p>
                <p>📊 <strong>Generating insights...</strong></p>
                <p style='color: #4ade80;'>✅ <strong>Ready for detailed results!</strong></p>
                </div>
                </div>
                """, unsafe_allow_html=True)

            # Enhanced resume analysis
            with st.spinner("🤖 Analyzing your resume with AI..."):
                resume_data = extract_resume_details(save_image_path)

            if resume_data:
                st.markdown("---")
                
                # Personal Information Section
                st.markdown("<h2 style='color: white;'>👤 Personal Information</h2>", unsafe_allow_html=True)
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Name", resume_data.get('name', 'Not detected'))
                with col2:
                    st.metric("Email", resume_data.get('email', 'Not detected'))
                with col3:
                    st.metric("Phone", resume_data.get('mobile_number', 'Not detected'))
                with col4:
                    st.metric("Pages", resume_data.get('no_of_pages', 0))

                # Profession Detection & Experience Analysis
                st.markdown("<h2 style='color: white;'>🎯 AI-Detected Profile Analysis</h2>", unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    detected_profession = resume_data.get('detected_profession', 'General Professional')
                    profession_confidence = resume_data.get('profession_confidence', 0)
                    st.metric("Detected Profession", detected_profession, f"Confidence: {profession_confidence}")
                
                with col2:
                    exp_level = resume_data.get('experience_level', 'Junior')
                    exp_years = resume_data.get('max_experience_years', 0)
                    if exp_level == "Senior":
                        st.success(f"🏆 **{exp_level}** ({exp_years}+ years)")
                    elif exp_level == "Mid-Level":
                        st.info(f"📈 **{exp_level}** ({exp_years} years)")
                    else:
                        st.warning(f"🌱 **{exp_level}** (Entry Level)")
                
                with col3:
                    profession_category = resume_data.get('profession_category', 'Business')
                    st.metric("Industry Category", profession_category)

                # ATS Compatibility Section
                st.markdown("<h2 style='color: white;'>🤖 ATS Compatibility Analysis</h2>", unsafe_allow_html=True)
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    ats_gauge = create_ats_gauge(resume_data.get('ats_score', 0))
                    st.plotly_chart(ats_gauge, use_container_width=True)
                
                with col2:
                    st.markdown("<h3 style='color: white;'>ATS Feedback:</h3>", unsafe_allow_html=True)
                    for feedback in resume_data.get('ats_feedback', []):
                        st.markdown(f"""
                        <div style='background: rgba(255,255,255,0.12); backdrop-filter: blur(8px); 
                        border-radius: 10px; padding: 0.8rem; margin: 0.5rem 0; 
                        border-left: 3px solid #f093fb;'>
                        <span style='color: white;'>• {feedback}</span>
                        </div>
                        """, unsafe_allow_html=True)

                # Skills Analysis with Interactive Visualizations
                st.markdown("<h2 style='color: white;'>🛠️ Skills Analysis & Visualizations</h2>", unsafe_allow_html=True)
                
                # Skills overview
                col1, col2 = st.columns(2)
                
                with col1:
                    # Skills radar chart
                    radar_chart = create_skill_radar_chart(resume_data.get('skill_categories', {}))
                    if radar_chart:
                        st.plotly_chart(radar_chart, use_container_width=True)
                
                with col2:
                    # Skill level distribution
                    skill_levels = resume_data.get('skill_recommendations', {}).get('skill_level_analysis', {})
                    if skill_levels:
                        level_chart = create_skill_level_chart(skill_levels)
                        st.plotly_chart(level_chart, use_container_width=True)

                # Skills by Category
                st.markdown("<h3 style='color: white;'>📊 Skills by Category</h3>", unsafe_allow_html=True)
                skills_found = st_tags(
                    label='Your Detected Skills:',
                    text='Skills extracted from your resume',
                    value=resume_data.get('skills', []), 
                    key='detected_skills'
                )

                # Trending Skills Analysis
                col1, col2 = st.columns(2)
                with col1:
                    trending_chart = create_trending_skills_chart(resume_data.get('trending_skills_count', 0))
                    st.plotly_chart(trending_chart, use_container_width=True)
                
                with col2:
                    st.markdown("<h3 style='color: white;'>🔥 Missing Trending Skills</h3>", unsafe_allow_html=True)
                    trending_missing = resume_data.get('skill_recommendations', {}).get('trending_skills', [])
                    for skill in trending_missing:
                        st.markdown(f"""
                        <div style='background: rgba(255,255,255,0.12); backdrop-filter: blur(8px); 
                        border-radius: 10px; padding: 0.8rem; margin: 0.5rem 0; 
                        border-left: 3px solid #fbbf24;'>
                        <span style='color: white;'>• <strong>{skill}</strong> - High demand in 2024-2025</span>
                        </div>
                        """, unsafe_allow_html=True)

                # AI-Powered Recommendations
                st.markdown("<h2 style='color: white;'>🧠 AI-Powered Recommendations</h2>", unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("<h3 style='color: white;'>💡 AI Feedback</h3>", unsafe_allow_html=True)
                    for feedback in resume_data.get('ai_feedback', []):
                        st.info(feedback)
                
                with col2:
                    detected_profession = resume_data.get('detected_profession', 'General Professional')
                    st.markdown(f"<h3 style='color: white;'>🎯 Skills to Learn for {detected_profession}</h3>", unsafe_allow_html=True)
                    missing_skills = resume_data.get('skill_recommendations', {}).get('missing_essential', [])
                    for skill in missing_skills:
                        st.markdown(f"""
                        <div style='background: rgba(255,255,255,0.12); backdrop-filter: blur(8px); 
                        border-radius: 10px; padding: 0.8rem; margin: 0.5rem 0; 
                        border-left: 3px solid #667eea;'>
                        <span style='color: white;'>• <strong>{skill}</strong> - Essential for {detected_profession}</span>
                        </div>
                        """, unsafe_allow_html=True)

                # Enhanced Resume Scoring
                st.markdown("<h2 style='color: white;'>📊 Enhanced Resume Scoring</h2>", unsafe_allow_html=True)
                
                # Calculate enhanced score
                base_score = 40 if resume_data.get('ats_score', 0) > 70 else 20
                skill_score = min(len(resume_data.get('skills', [])) * 3, 30)
                trending_score = resume_data.get('trending_skills_count', 0) * 5
                experience_score = min(resume_data.get('max_experience_years', 0) * 2, 20)
                
                total_score = min(base_score + skill_score + trending_score + experience_score, 100)
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("ATS Score", f"{resume_data.get('ats_score', 0)}/100")
                with col2:
                    st.metric("Skills Count", len(resume_data.get('skills', [])))
                with col3:
                    st.metric("Trending Skills", resume_data.get('trending_skills_count', 0))
                with col4:
                    st.metric("Overall Score", f"{total_score}/100")

                # Progress bar with animation
                progress_bar = st.progress(0)
                for i in range(total_score + 1):
                    time.sleep(0.01)
                    progress_bar.progress(i)
                
                # Score interpretation
                if total_score >= 80:
                    st.success("🏆 Excellent! Your resume is highly competitive.")
                elif total_score >= 60:
                    st.info("👍 Good resume! Some improvements could make it even better.")
                else:
                    st.warning("⚠️ Your resume needs significant improvements.")

                # Course Recommendations (Enhanced)
                st.markdown(f"<h2 style='color: white;'>🎓 Personalized Course Recommendations for {detected_profession}</h2>", unsafe_allow_html=True)
                profession_courses = get_profession_courses(detected_profession)
                course_recommender_dynamic(profession_courses, detected_profession)

                # Save analysis data
                ts = time.time()
                timestamp = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d_%H:%M:%S')
                
                insert_data(
                    resume_data.get('name', ''),
                    resume_data.get('email', ''),
                    str(total_score),
                    timestamp,
                    str(resume_data.get('no_of_pages', 0)),
                    detected_profession,
                    exp_level,
                    str(resume_data.get('skills', [])),
                    str(missing_skills),
                    str([course[0] for course in profession_courses[:3]])
                )

                # Success animation
                st.balloons()
                st.success("✅ Resume analysis completed! Check the insights above.")

    elif choice == '📊 Admin Dashboard':
        st.markdown("<h2 style='color: white;'>🔐 Admin Dashboard</h2>", unsafe_allow_html=True)
        st.info("🚧 Database features are disabled in demo mode")
        
        # Demo analytics
        st.markdown("<h3 style='color: white;'>📈 Analytics Overview (Demo Data)</h3>", unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Resumes Analyzed", "1,247", "↗️ 23")
        with col2:
            st.metric("Average ATS Score", "73.2", "↗️ 5.1")
        with col3:
            st.metric("Top Skill Category", "Frontend", "React.js")
        with col4:
            st.metric("Success Rate", "89%", "↗️ 2%")
        
        # Demo charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Sample skill distribution
            skills_data = {'Skill': ['Python', 'JavaScript', 'React', 'SQL', 'AWS'], 
                          'Count': [89, 76, 65, 54, 43]}
            fig = px.bar(skills_data, x='Skill', y='Count', title="Most Common Skills")
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(255,255,255,0.05)',
                font=dict(color='white'),
                title=dict(font=dict(color='white')),
                xaxis=dict(gridcolor='rgba(255,255,255,0.1)', tickfont=dict(color='white')),
                yaxis=dict(gridcolor='rgba(255,255,255,0.1)', tickfont=dict(color='white'))
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Sample experience levels
            exp_data = {'Level': ['Junior', 'Mid-Level', 'Senior'], 
                       'Count': [45, 35, 20]}
            fig = px.pie(values=exp_data['Count'], names=exp_data['Level'], 
                        title="Experience Level Distribution")
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                title=dict(font=dict(color='white'))
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("<h3 style='color: white;'>🎯 Available Features in Full Version:</h3>", unsafe_allow_html=True)
        features = [
            "📊 Real-time analytics dashboard",
            "📈 Trend analysis and insights",
            "📋 User data management",
            "📄 Detailed report generation",
            "🔍 Advanced filtering and search"
        ]
        for feature in features:
            st.markdown(f"""
            <div style='background: rgba(255,255,255,0.12); backdrop-filter: blur(8px); 
            border-radius: 10px; padding: 1rem; margin: 0.5rem 0; 
            border-left: 3px solid #f093fb;'>
            <span style='color: white;'>{feature}</span>
            </div>
            """, unsafe_allow_html=True)
        
    else:  # About section
        st.markdown("<h2 style='color: white;'>ℹ️ About AI-Powered Resume Analyzer Pro</h2>", unsafe_allow_html=True)
        
        st.markdown("""
        <div style='background: rgba(255,255,255,0.12); backdrop-filter: blur(10px); 
        border-radius: 15px; padding: 2rem; border: 1px solid rgba(255,255,255,0.2);'>
        
        <h3 style='color: white;'>🚀 What Makes This Project Unique?</h3>
        
        <p style='color: rgba(255,255,255,0.95);'>
        This isn't just another resume parser - it's a <strong>next-generation AI-powered career optimization platform</strong> that combines:
        </p>
        
        <h4 style='color: #f093fb;'>🤖 Advanced AI Analysis:</h4>
        <ul style='color: rgba(255,255,255,0.9);'>
        <li>Natural Language Processing with spaCy</li>
        <li>Intelligent skill categorization and gap analysis</li>
        <li>AI-powered feedback and recommendations</li>
        <li>Industry trend analysis (2024-2025)</li>
        </ul>
        
        <h4 style='color: #f093fb;'>📊 Interactive Visualizations:</h4>
        <ul style='color: rgba(255,255,255,0.9);'>
        <li>Skills radar charts and distribution analysis</li>
        <li>ATS compatibility gauge with real-time feedback</li>
        <li>Trending skills progress tracking</li>
        <li>Experience level assessment</li>
        </ul>
        
        <h4 style='color: #f093fb;'>🎯 Personalized Insights:</h4>
        <ul style='color: rgba(255,255,255,0.9);'>
        <li>Role-specific skill recommendations</li>
        <li>Missing skills identification</li>
        <li>Career progression guidance</li>
        <li>Industry-standard benchmarking</li>
        </ul>
        
        <h4 style='color: #f093fb;'>🔍 ATS Optimization:</h4>
        <ul style='color: rgba(255,255,255,0.9);'>
        <li>Automated Tracking System compatibility scoring</li>
        <li>Format and keyword optimization suggestions</li>
        <li>Industry best practices integration</li>
        </ul>
        
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("""
        <div style='background: rgba(255,255,255,0.12); backdrop-filter: blur(10px); 
        border-radius: 15px; padding: 2rem; border: 1px solid rgba(255,255,255,0.2);'>
        
        <h3 style='color: white;'>💡 Innovation Highlights:</h3>
        
        <div style='display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 1rem 0;'>
        <span class='feature-badge'>Smart Skill Database (95+)</span>
        <span class='feature-badge'>Trend Analysis</span>
        <span class='feature-badge'>Multi-dimensional Scoring</span>
        <span class='feature-badge'>Visual Analytics</span>
        <span class='feature-badge'>Career Guidance</span>
        <span class='feature-badge'>Glassmorphism UI</span>
        </div>
        
        <h3 style='color: white;'>🛠️ Technology Stack:</h3>
        <ul style='color: rgba(255,255,255,0.9);'>
        <li><strong>Frontend:</strong> Streamlit with Glassmorphism CSS</li>
        <li><strong>AI/ML:</strong> spaCy NLP, Custom algorithms</li>
        <li><strong>Visualizations:</strong> Plotly interactive charts</li>
        <li><strong>PDF Processing:</strong> Advanced text extraction</li>
        <li><strong>Data Analysis:</strong> Pandas, NumPy</li>
        </ul>
        
        <h3 style='color: white;'>🎨 Key Differentiators:</h3>
        <ol style='color: rgba(255,255,255,0.9);'>
        <li><strong>AI-First Approach:</strong> Goes beyond simple keyword matching</li>
        <li><strong>Interactive Visualizations:</strong> Beautiful, informative charts</li>
        <li><strong>Industry Intelligence:</strong> Real-time trend analysis</li>
        <li><strong>ATS Optimization:</strong> Specific compatibility scoring</li>
        <li><strong>Personalized Recommendations:</strong> Tailored career guidance</li>
        <li><strong>Modern UI:</strong> Stunning glassmorphism design</li>
        </ol>
        
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Contact/Social section
        st.markdown("<h3 style='color: white; text-align: center;'>🤝 Connect & Collaborate</h3>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com)")
        with col2:
            st.markdown("[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)](https://github.com)")
        with col3:
            st.markdown("[![Portfolio](https://img.shields.io/badge/Portfolio-FF5722?style=for-the-badge&logo=todoist&logoColor=white)](https://portfolio.com)")
        
        # Tech stack badges
        st.markdown("<h3 style='color: white; text-align: center;'>🔧 Built With</h3>", unsafe_allow_html=True)
        st.markdown("""
        <div style='text-align: center;'>
        
        ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
        ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
        ![Plotly](https://img.shields.io/badge/Plotly-239120?style=for-the-badge&logo=plotly&logoColor=white)
        ![spaCy](https://img.shields.io/badge/spaCy-09A3D5?style=for-the-badge&logo=spacy&logoColor=white)
        ![Pandas](https://img.shields.io/badge/Pandas-2C2D72?style=for-the-badge&logo=pandas&logoColor=white)
        
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style='text-align: center; margin-top: 2rem; color: rgba(255,255,255,0.8);'>
        <p><em>Built with ❤️ for the developer community</em></p>
        <p style='font-size: 0.9rem;'>Perfect for showcasing on LinkedIn - Innovative • Professional • Modern</p>
        </div>
        """, unsafe_allow_html=True)


run()