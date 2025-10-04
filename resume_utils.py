import re
import spacy
from pdfminer3.layout import LAParams
from pdfminer3.pdfpage import PDFPage
from pdfminer3.pdfinterp import PDFResourceManager, PDFPageInterpreter
from pdfminer3.converter import TextConverter
import io

nlp = spacy.load("en_core_web_sm")

# Comprehensive skills database for all professions
SKILLS = {
    # Technology & Engineering
    "Programming Languages": {
        "Python": {"level": "popular", "category": "backend", "professions": ["Software Engineer", "Data Scientist", "DevOps Engineer"]},
        "JavaScript": {"level": "essential", "category": "frontend", "professions": ["Frontend Developer", "Full Stack Developer", "Web Developer"]},
        "TypeScript": {"level": "advanced", "category": "frontend", "professions": ["Frontend Developer", "Full Stack Developer"]},
        "Java": {"level": "popular", "category": "backend", "professions": ["Software Engineer", "Backend Developer", "Enterprise Developer"]},
        "C++": {"level": "advanced", "category": "systems", "professions": ["Software Engineer", "Game Developer", "Systems Engineer"]},
        "Go": {"level": "trending", "category": "backend", "professions": ["Backend Developer", "DevOps Engineer"]},
        "R": {"level": "specialized", "category": "statistics", "professions": ["Data Scientist", "Research Analyst", "Statistician"]},
        "Swift": {"level": "specialized", "category": "mobile", "professions": ["iOS Developer", "Mobile Developer"]},
        "Kotlin": {"level": "specialized", "category": "mobile", "professions": ["Android Developer", "Mobile Developer"]},
    },
    
    # Marketing & Communications
    "Digital Marketing": {
        "SEO": {"level": "essential", "category": "optimization", "professions": ["Digital Marketer", "Marketing Manager", "Content Creator"]},
        "SEM": {"level": "popular", "category": "advertising", "professions": ["Digital Marketer", "Marketing Manager"]},
        "Google Analytics": {"level": "essential", "category": "analytics", "professions": ["Digital Marketer", "Marketing Analyst", "Marketing Manager"]},
        "Social Media Marketing": {"level": "popular", "category": "social", "professions": ["Social Media Manager", "Marketing Manager", "Content Creator"]},
        "Content Marketing": {"level": "essential", "category": "content", "professions": ["Content Creator", "Marketing Manager", "Brand Manager"]},
        "Email Marketing": {"level": "popular", "category": "communication", "professions": ["Digital Marketer", "Marketing Manager"]},
        "PPC Advertising": {"level": "advanced", "category": "advertising", "professions": ["Digital Marketer", "Marketing Manager"]},
        "Marketing Automation": {"level": "trending", "category": "automation", "professions": ["Marketing Manager", "Digital Marketer"]},
        "Brand Management": {"level": "essential", "category": "branding", "professions": ["Brand Manager", "Marketing Manager"]},
        "Copywriting": {"level": "essential", "category": "writing", "professions": ["Content Creator", "Marketing Manager", "Copywriter"]},
    },
    
    # Design & Creative
    "Design & Creative": {
        "Adobe Photoshop": {"level": "essential", "category": "design", "professions": ["Graphic Designer", "UI/UX Designer", "Creative Director"]},
        "Adobe Illustrator": {"level": "essential", "category": "design", "professions": ["Graphic Designer", "Brand Designer", "Creative Director"]},
        "Figma": {"level": "trending", "category": "ui_design", "professions": ["UI/UX Designer", "Product Designer"]},
        "Sketch": {"level": "popular", "category": "ui_design", "professions": ["UI/UX Designer", "Product Designer"]},
        "Adobe XD": {"level": "popular", "category": "ui_design", "professions": ["UI/UX Designer", "Product Designer"]},
        "User Research": {"level": "essential", "category": "research", "professions": ["UX Researcher", "Product Designer", "UI/UX Designer"]},
        "Wireframing": {"level": "essential", "category": "design", "professions": ["UI/UX Designer", "Product Designer"]},
        "Prototyping": {"level": "essential", "category": "design", "professions": ["UI/UX Designer", "Product Designer"]},
        "Typography": {"level": "advanced", "category": "design", "professions": ["Graphic Designer", "UI/UX Designer"]},
        "Video Editing": {"level": "popular", "category": "multimedia", "professions": ["Video Editor", "Content Creator", "Creative Director"]},
    },
    
    # Business & Finance
    "Business & Finance": {
        "Financial Analysis": {"level": "essential", "category": "analysis", "professions": ["Financial Analyst", "Investment Banker", "Accountant"]},
        "Excel": {"level": "essential", "category": "spreadsheet", "professions": ["Business Analyst", "Financial Analyst", "Project Manager"]},
        "Power BI": {"level": "trending", "category": "visualization", "professions": ["Business Analyst", "Data Analyst"]},
        "Tableau": {"level": "popular", "category": "visualization", "professions": ["Business Analyst", "Data Analyst"]},
        "Financial Modeling": {"level": "advanced", "category": "modeling", "professions": ["Financial Analyst", "Investment Banker"]},
        "Budgeting": {"level": "essential", "category": "planning", "professions": ["Finance Manager", "Business Analyst", "Project Manager"]},
        "Risk Management": {"level": "advanced", "category": "risk", "professions": ["Risk Analyst", "Financial Analyst", "Insurance Specialist"]},
        "Accounting": {"level": "essential", "category": "finance", "professions": ["Accountant", "Finance Manager", "Auditor"]},
        "Investment Analysis": {"level": "specialized", "category": "investment", "professions": ["Investment Banker", "Portfolio Manager", "Financial Advisor"]},
        "Business Intelligence": {"level": "trending", "category": "intelligence", "professions": ["Business Analyst", "Data Analyst"]},
    },
    
    # Legal & Compliance
    "Legal & Compliance": {
        "Contract Law": {"level": "essential", "category": "law", "professions": ["Lawyer", "Legal Counsel", "Paralegal"]},
        "Corporate Law": {"level": "specialized", "category": "law", "professions": ["Corporate Lawyer", "Legal Counsel"]},
        "Intellectual Property": {"level": "specialized", "category": "law", "professions": ["IP Lawyer", "Patent Attorney"]},
        "Compliance": {"level": "essential", "category": "regulation", "professions": ["Compliance Officer", "Legal Counsel", "Risk Manager"]},
        "Legal Research": {"level": "essential", "category": "research", "professions": ["Lawyer", "Paralegal", "Legal Researcher"]},
        "Litigation": {"level": "advanced", "category": "law", "professions": ["Litigation Lawyer", "Trial Attorney"]},
        "Employment Law": {"level": "specialized", "category": "law", "professions": ["Employment Lawyer", "HR Manager"]},
        "Tax Law": {"level": "specialized", "category": "law", "professions": ["Tax Attorney", "Tax Advisor"]},
        "Regulatory Affairs": {"level": "advanced", "category": "regulation", "professions": ["Regulatory Affairs Specialist", "Compliance Officer"]},
    },
    
    # Healthcare & Life Sciences
    "Healthcare & Medical": {
        "Clinical Research": {"level": "essential", "category": "research", "professions": ["Clinical Researcher", "Medical Researcher", "Physician"]},
        "Medical Writing": {"level": "specialized", "category": "writing", "professions": ["Medical Writer", "Clinical Researcher"]},
        "Pharmacology": {"level": "specialized", "category": "medicine", "professions": ["Pharmacist", "Medical Researcher", "Physician"]},
        "Biostatistics": {"level": "advanced", "category": "statistics", "professions": ["Biostatistician", "Clinical Researcher"]},
        "Regulatory Affairs": {"level": "specialized", "category": "regulation", "professions": ["Regulatory Affairs Specialist", "Clinical Researcher"]},
        "Medical Device Development": {"level": "specialized", "category": "development", "professions": ["Biomedical Engineer", "Medical Device Engineer"]},
        "Patient Care": {"level": "essential", "category": "care", "professions": ["Nurse", "Physician", "Healthcare Worker"]},
        "Medical Imaging": {"level": "specialized", "category": "imaging", "professions": ["Radiologist", "Medical Technician"]},
    },
    
    # Sales & Customer Success
    "Sales & Customer Success": {
        "Sales": {"level": "essential", "category": "sales", "professions": ["Sales Representative", "Account Manager", "Business Developer"]},
        "CRM": {"level": "essential", "category": "management", "professions": ["Sales Manager", "Customer Success Manager", "Account Manager"]},
        "Salesforce": {"level": "popular", "category": "platform", "professions": ["Sales Manager", "Customer Success Manager", "Sales Operations"]},
        "Lead Generation": {"level": "essential", "category": "prospecting", "professions": ["Sales Representative", "Business Developer", "Marketing Manager"]},
        "Customer Success": {"level": "trending", "category": "retention", "professions": ["Customer Success Manager", "Account Manager"]},
        "Account Management": {"level": "essential", "category": "relationship", "professions": ["Account Manager", "Customer Success Manager"]},
        "Negotiation": {"level": "advanced", "category": "communication", "professions": ["Sales Manager", "Business Developer", "Account Manager"]},
        "Business Development": {"level": "essential", "category": "growth", "professions": ["Business Developer", "Sales Manager"]},
    },
    
    # HR & People Operations
    "Human Resources": {
        "Recruitment": {"level": "essential", "category": "hiring", "professions": ["HR Manager", "Recruiter", "Talent Acquisition"]},
        "Performance Management": {"level": "essential", "category": "management", "professions": ["HR Manager", "People Operations"]},
        "Employee Relations": {"level": "essential", "category": "relations", "professions": ["HR Manager", "People Operations"]},
        "Compensation & Benefits": {"level": "advanced", "category": "compensation", "professions": ["HR Manager", "Compensation Analyst"]},
        "HR Analytics": {"level": "trending", "category": "analytics", "professions": ["HR Analyst", "People Operations"]},
        "Talent Development": {"level": "essential", "category": "development", "professions": ["HR Manager", "Learning & Development"]},
        "HRIS": {"level": "popular", "category": "systems", "professions": ["HR Manager", "HR Information Systems"]},
        "Workplace Culture": {"level": "trending", "category": "culture", "professions": ["People Operations", "HR Manager"]},
    },
    
    # Operations & Supply Chain
    "Operations & Supply Chain": {
        "Supply Chain Management": {"level": "essential", "category": "logistics", "professions": ["Supply Chain Manager", "Operations Manager"]},
        "Logistics": {"level": "essential", "category": "logistics", "professions": ["Logistics Manager", "Supply Chain Manager"]},
        "Inventory Management": {"level": "popular", "category": "inventory", "professions": ["Operations Manager", "Supply Chain Manager"]},
        "Lean Manufacturing": {"level": "advanced", "category": "manufacturing", "professions": ["Operations Manager", "Manufacturing Engineer"]},
        "Six Sigma": {"level": "advanced", "category": "quality", "professions": ["Quality Manager", "Operations Manager"]},
        "Process Improvement": {"level": "essential", "category": "optimization", "professions": ["Operations Manager", "Business Analyst"]},
        "Vendor Management": {"level": "popular", "category": "procurement", "professions": ["Procurement Manager", "Supply Chain Manager"]},
        "Quality Control": {"level": "essential", "category": "quality", "professions": ["Quality Manager", "Operations Manager"]},
    }
}

# ATS-friendly keywords
ATS_KEYWORDS = [
    "experience", "skilled", "developed", "implemented", "managed", "led",
    "created", "designed", "built", "optimized", "improved", "collaborated",
    "achieved", "delivered", "maintained", "analyzed", "researched"
]

# Industry trends (2024-2025) by profession
TRENDING_SKILLS = {
    "Technology": ["AI/ML", "Cloud Native", "Microservices", "DevSecOps", "Edge Computing", "Blockchain", "Cybersecurity"],
    "Marketing": ["Marketing Automation", "AI-Powered Analytics", "Voice Search Optimization", "Customer Data Platform", "Personalization"],
    "Design": ["AI-Assisted Design", "Voice UI", "AR/VR Design", "Sustainable Design", "Accessibility"],
    "Business": ["ESG Reporting", "Digital Transformation", "Remote Work Management", "Data-Driven Decision Making"],
    "Legal": ["Legal Tech", "AI in Legal Research", "Compliance Automation", "Digital Contracts", "Privacy Law"],
    "Healthcare": ["Telemedicine", "Digital Health", "AI Diagnostics", "Precision Medicine", "Health Informatics"],
    "Sales": ["Social Selling", "AI Sales Tools", "Customer Success Platform", "Revenue Operations"],
    "HR": ["People Analytics", "Remote Team Management", "Employee Experience", "Diversity & Inclusion"],
    "Operations": ["Supply Chain Resilience", "Sustainability", "Automation", "Digital Twins", "Predictive Analytics"]
}

# Profession detection keywords
PROFESSION_KEYWORDS = {
    "Software Engineer": ["software", "developer", "programming", "coding", "backend", "frontend", "fullstack"],
    "Data Scientist": ["data science", "machine learning", "analytics", "python", "statistics", "modeling"],
    "Digital Marketer": ["marketing", "seo", "sem", "social media", "campaigns", "advertising", "content"],
    "Graphic Designer": ["design", "creative", "photoshop", "illustrator", "branding", "visual", "typography"],
    "Financial Analyst": ["finance", "financial", "investment", "accounting", "budgeting", "excel", "modeling"],
    "Lawyer": ["legal", "law", "attorney", "counsel", "litigation", "contracts", "compliance"],
    "Marketing Manager": ["marketing", "brand", "campaigns", "strategy", "digital marketing", "content marketing"],
    "Business Analyst": ["business analysis", "requirements", "process improvement", "stakeholder", "documentation"],
    "Product Manager": ["product management", "roadmap", "user stories", "agile", "product strategy"],
    "Sales Representative": ["sales", "business development", "lead generation", "crm", "negotiation", "account"],
    "HR Manager": ["human resources", "recruitment", "employee", "hr", "talent", "performance"],
    "Operations Manager": ["operations", "supply chain", "logistics", "process", "efficiency", "management"],
    "UI/UX Designer": ["ui", "ux", "user experience", "user interface", "figma", "wireframe", "prototype"],
    "Content Creator": ["content", "copywriting", "social media", "blogging", "creative writing"],
    "Project Manager": ["project management", "agile", "scrum", "pmp", "stakeholder", "timeline"],
    "Account Manager": ["account management", "client", "relationship", "customer success", "retention"],
    "Quality Assurance": ["testing", "qa", "quality", "automation", "selenium", "bug"],
    "DevOps Engineer": ["devops", "ci/cd", "docker", "kubernetes", "automation", "infrastructure"],
    "Research Analyst": ["research", "analysis", "data", "statistics", "reporting", "insights"],
    "Physician": ["medical", "clinical", "patient", "healthcare", "diagnosis", "treatment"],
}

def extract_text_from_pdf(file_path):
    """Extract text from PDF using pdfminer3"""
    resource_manager = PDFResourceManager()
    fake_file_handle = io.StringIO()
    converter = TextConverter(resource_manager, fake_file_handle, laparams=LAParams())
    page_interpreter = PDFPageInterpreter(resource_manager, converter)
    
    with open(file_path, 'rb') as fh:
        for page in PDFPage.get_pages(fh, caching=True, check_extractable=True):
            page_interpreter.process_page(page)
        text = fake_file_handle.getvalue()
    
    converter.close()
    fake_file_handle.close()
    return text

def detect_profession(text):
    """Detect the most likely profession based on resume content"""
    text_lower = text.lower()
    profession_scores = {}
    
    # Score each profession based on keyword matches
    for profession, keywords in PROFESSION_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            # Count occurrences of each keyword
            keyword_count = len(re.findall(rf"\b{re.escape(keyword)}\b", text_lower))
            score += keyword_count
        
        if score > 0:
            profession_scores[profession] = score
    
    # Return the profession with the highest score
    if profession_scores:
        detected_profession = max(profession_scores, key=profession_scores.get)
        confidence = profession_scores[detected_profession]
        
        # Map to broader categories for trending skills
        profession_category = map_profession_to_category(detected_profession)
        
        return {
            "profession": detected_profession,
            "confidence": confidence,
            "category": profession_category,
            "all_scores": profession_scores
        }
    else:
        return {
            "profession": "General Professional",
            "confidence": 0,
            "category": "Business",
            "all_scores": {}
        }

def map_profession_to_category(profession):
    """Map specific profession to broader category for trending skills"""
    mapping = {
        "Software Engineer": "Technology",
        "Data Scientist": "Technology", 
        "DevOps Engineer": "Technology",
        "Digital Marketer": "Marketing",
        "Marketing Manager": "Marketing",
        "Content Creator": "Marketing",
        "Graphic Designer": "Design",
        "UI/UX Designer": "Design",
        "Financial Analyst": "Business",
        "Business Analyst": "Business",
        "Product Manager": "Business",
        "Lawyer": "Legal",
        "Sales Representative": "Sales",
        "Account Manager": "Sales",
        "HR Manager": "HR",
        "Operations Manager": "Operations",
        "Physician": "Healthcare"
    }
    return mapping.get(profession, "Business")

def analyze_ats_compatibility(text):
    """Analyze ATS compatibility score"""
    ats_score = 0
    feedback = []
    
    # Check for ATS-friendly keywords
    keyword_count = sum(1 for keyword in ATS_KEYWORDS if keyword.lower() in text.lower())
    ats_score += min(keyword_count * 2, 30)
    
    # Check formatting issues
    if len(re.findall(r'[^\w\s]', text)) / len(text) < 0.05:
        ats_score += 20
        feedback.append("✅ Clean formatting detected")
    else:
        feedback.append("⚠️ Too many special characters - may confuse ATS")
    
    # Check for contact information
    if re.search(r'[\w\.-]+@[\w\.-]+', text):
        ats_score += 15
        feedback.append("✅ Email found")
    else:
        feedback.append("❌ Email not detected")
    
    # Check for experience section
    if re.search(r'\b(experience|work|employment)\b', text, re.IGNORECASE):
        ats_score += 15
        feedback.append("✅ Experience section detected")
    
    # Check for education section
    if re.search(r'\b(education|degree|university|college)\b', text, re.IGNORECASE):
        ats_score += 10
        feedback.append("✅ Education section detected")
    
    # Check for skills section
    if re.search(r'\b(skills|technologies|technical)\b', text, re.IGNORECASE):
        ats_score += 10
        feedback.append("✅ Skills section detected")
    
    return min(ats_score, 100), feedback

def get_skill_recommendations(found_skills, detected_profession):
    """Get personalized skill recommendations based on detected profession"""
    missing_skills = []
    trending_missing = []
    profession_category = map_profession_to_category(detected_profession)
    
    # Find skills relevant to the detected profession
    relevant_skills = []
    for category, skills_dict in SKILLS.items():
        for skill, info in skills_dict.items():
            professions = info.get("professions", [])
            if detected_profession in professions or any(prof in professions for prof in [detected_profession]):
                relevant_skills.append(skill)
    
    # Find missing essential skills for this profession
    for skill in relevant_skills:
        if skill not in found_skills:
            # Get skill info to prioritize essential/popular skills
            for category, skills_dict in SKILLS.items():
                if skill in skills_dict:
                    skill_info = skills_dict[skill]
                    if skill_info.get("level") in ["essential", "popular"]:
                        missing_skills.append(skill)
                    break
    
    # Get trending skills for this profession category
    profession_trending = TRENDING_SKILLS.get(profession_category, [])
    for skill in profession_trending:
        # Check if trending skill is already found (case-insensitive)
        if not any(skill.lower() in found_skill.lower() or found_skill.lower() in skill.lower() 
                  for found_skill in found_skills):
            trending_missing.append(skill)
    
    return {
        "missing_essential": missing_skills[:6],  # Show more recommendations
        "trending_skills": trending_missing[:4],
        "skill_level_analysis": analyze_skill_levels(found_skills),
        "relevant_skills": relevant_skills
    }

def analyze_skill_levels(found_skills):
    """Analyze the level distribution of skills"""
    levels = {"essential": 0, "popular": 0, "advanced": 0, "trending": 0, "emerging": 0}
    
    for category in SKILLS.values():
        for skill, info in category.items():
            if skill in found_skills:
                level = info.get("level", "popular")
                levels[level] = levels.get(level, 0) + 1
    
    return levels

def generate_ai_feedback(text, skills, ats_score, profession_info):
    """Generate AI-powered feedback for resume improvement"""
    feedback = []
    detected_profession = profession_info.get("profession", "General Professional")
    profession_category = profession_info.get("category", "Business")
    
    # Length analysis
    word_count = len(text.split())
    if word_count < 200:
        feedback.append("📄 Your resume seems too brief. Consider adding more details about your experience and achievements.")
    elif word_count > 800:
        feedback.append("📄 Your resume might be too long. Consider condensing to 1-2 pages for better readability.")
    else:
        feedback.append("📄 Good resume length - well-balanced content.")
    
    # Skills analysis
    if len(skills) < 5:
        feedback.append(f"🛠️ Consider adding more skills relevant to {detected_profession} to showcase your expertise.")
    elif len(skills) > 15:
        feedback.append("🛠️ You have many skills! Consider grouping them by category for better presentation.")
    else:
        feedback.append(f"🛠️ Good balance of skills listed for a {detected_profession}.")
    
    # ATS optimization
    if ats_score < 60:
        feedback.append("🤖 Your resume needs ATS optimization. Add more action verbs and standard section headings.")
    else:
        feedback.append("🤖 Good ATS compatibility - your resume should pass automated screening.")
    
    # Industry trends for specific profession
    profession_trending = TRENDING_SKILLS.get(profession_category, [])
    trending_found = sum(1 for trend in profession_trending 
                        if re.search(rf"\b{re.escape(trend)}\b", text, re.IGNORECASE))
    
    if trending_found == 0:
        example_trends = ", ".join(profession_trending[:3])
        feedback.append(f"📈 Consider learning trending {profession_category.lower()} skills like {example_trends} to stay competitive.")
    else:
        feedback.append(f"📈 Great! You have {trending_found} trending {profession_category.lower()} skill(s) that are in high demand.")
    
    # Profession-specific advice
    if detected_profession != "General Professional":
        confidence = profession_info.get("confidence", 0)
        if confidence > 5:
            feedback.append(f"🎯 Strong {detected_profession} profile detected. Focus on highlighting achievements and quantifiable results.")
        else:
            feedback.append(f"💡 Consider adding more {detected_profession}-specific keywords and experiences to strengthen your profile.")
    
    return feedback

def extract_resume_details(file_path):
    """Enhanced resume analysis with AI-powered insights"""
    text = extract_text_from_pdf(file_path)

    # Extract email
    email = re.search(r'[\w\.-]+@[\w\.-]+', text)
    email = email.group(0) if email else None

    # Extract phone number
    phone = re.search(r'\+?\d[\d -]{8,}\d', text)
    phone = phone.group(0) if phone else None

    # Use spaCy for name detection
    doc = nlp(text)
    name = None
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            name = ent.text
            break

    # Enhanced skill extraction with categories
    found_skills = []
    skill_categories = {}
    
    for category, skills_dict in SKILLS.items():
        category_skills = []
        for skill in skills_dict.keys():
            # Escape special regex characters in skill names
            escaped_skill = re.escape(skill)
            if re.search(rf"\b{escaped_skill}\b", text, re.IGNORECASE):
                found_skills.append(skill)
                category_skills.append(skill)
        if category_skills:
            skill_categories[category] = category_skills

    # Profession detection
    profession_info = detect_profession(text)
    detected_profession = profession_info["profession"]
    profession_category = profession_info["category"]
    
    # Advanced analysis
    ats_score, ats_feedback = analyze_ats_compatibility(text)
    skill_recommendations = get_skill_recommendations(found_skills, detected_profession)
    ai_feedback = generate_ai_feedback(text, found_skills, ats_score, profession_info)
    
    # Detect experience level from content
    experience_indicators = re.findall(r'(\d+)\+?\s*(?:years?|yrs?)', text, re.IGNORECASE)
    max_experience = max([int(exp) for exp in experience_indicators], default=0)
    
    if max_experience >= 5:
        experience_level = "Senior"
    elif max_experience >= 2:
        experience_level = "Mid-Level"
    else:
        experience_level = "Junior/Entry-Level"

    return {
        "name": name,
        "email": email,
        "mobile_number": phone,
        "skills": found_skills,
        "skill_categories": skill_categories,
        "no_of_pages": text.count("\f") + 1,
        "raw_text": text,
        "ats_score": ats_score,
        "ats_feedback": ats_feedback,
        "skill_recommendations": skill_recommendations,
        "ai_feedback": ai_feedback,
        "experience_level": experience_level,
        "max_experience_years": max_experience,
        "trending_skills_count": sum(1 for trend in TRENDING_SKILLS.get(profession_category, []) 
                                   if re.search(rf"\b{re.escape(trend)}\b", text, re.IGNORECASE)),
        "detected_profession": detected_profession,
        "profession_category": profession_category,
        "profession_confidence": profession_info["confidence"],
        "profession_scores": profession_info["all_scores"]
    }
