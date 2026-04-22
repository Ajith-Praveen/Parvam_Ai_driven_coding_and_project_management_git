from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
import os
from werkzeug.utils import secure_filename
import PyPDF2
import uuid
import re

app = Flask(__name__)

# MongoDB connection
MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
try:
    client = MongoClient(MONGO_URI)
    db = client['resume_builder_db']
    resumes_collection = db['resumes']
except Exception as e:
    print(f"MongoDB connection error: {e}")

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

def parse_resume_sections(text):
    """Parse raw text into structured resume sections."""
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    
    # Extract contact info
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    phone_match = re.search(r'[\+]?[\d\s\-\(\)]{10,}', text)
    
    extracted_email = email_match.group(0) if email_match else ""
    extracted_phone = phone_match.group(0).strip() if phone_match else ""
    
    # Name heuristic: first non-empty line that's short
    extracted_name = ""
    for line in lines:
        if len(line.split()) <= 5 and not re.search(r'@|http|phone|email|resume|objective|summary', line.lower()):
            extracted_name = line.title()
            break
    
    # Try to extract sections by headings
    section_keywords = {
        'summary': ['summary', 'objective', 'profile', 'about'],
        'experience': ['experience', 'work history', 'employment', 'work experience', 'professional experience'],
        'education': ['education', 'academic', 'qualification'],
        'skills': ['skills', 'technical skills', 'competencies', 'technologies', 'tools'],
        'projects': ['projects', 'portfolio', 'personal projects'],
        'certifications': ['certifications', 'certificates', 'licenses'],
        'languages': ['languages']
    }
    
    sections = {}
    current_section = 'header'
    current_content = []
    
    for line in lines:
        lower = line.lower().strip()
        matched = False
        for sec_key, sec_words in section_keywords.items():
            if any(lower == w or lower.startswith(w + ':') or lower.startswith(w + ' ') for w in sec_words):
                if current_section and current_content:
                    sections[current_section] = '\n'.join(current_content)
                current_section = sec_key
                current_content = []
                matched = True
                break
        if not matched:
            current_content.append(line)
    
    if current_section and current_content:
        sections[current_section] = '\n'.join(current_content)
    
    return {
        'name': extracted_name,
        'email': extracted_email,
        'phone': extracted_phone,
        'sections': sections,
        'raw_text': text
    }

def upgrade_resume(parsed, job_role):
    """Take parsed resume data and produce an upgraded version."""
    sections = parsed['sections']
    raw = parsed['raw_text'].lower()
    
    # Upgrade summary
    original_summary = sections.get('summary', '')
    if original_summary:
        upgraded_summary = f"{original_summary.strip()}\n\nAdditionally, brings a strong aptitude for {job_role}-specific challenges including strategic planning, cross-functional collaboration, and data-driven decision making."
    else:
        upgraded_summary = f"Results-driven {job_role} professional with a proven track record of delivering high-impact solutions. Skilled in optimizing workflows, leading cross-functional teams, and leveraging modern technologies to exceed performance metrics."
    
    # Upgrade experience
    original_exp = sections.get('experience', '')
    if original_exp:
        upgraded_exp = original_exp
        # Add quantifiable improvements if missing
        if '%' not in original_exp and '$' not in original_exp:
            upgraded_exp += "\n• Achieved measurable improvements resulting in 25% increase in team productivity."
    else:
        upgraded_exp = f"• Led key {job_role} initiatives from inception to deployment.\n• Collaborated with stakeholders to deliver projects on time and under budget."
    
    # Upgrade skills
    original_skills = sections.get('skills', '')
    role_keywords = {
        'developer': 'Git, CI/CD, Agile, REST APIs, Unit Testing',
        'engineer': 'Docker, AWS, Kubernetes, System Design, Microservices',
        'designer': 'Figma, Adobe XD, User Research, Wireframing, Prototyping',
        'manager': 'Stakeholder Management, Budgeting, Risk Assessment, PMP',
        'analyst': 'Excel, Tableau, Power BI, Statistical Analysis, SQL',
    }
    extra_skills = ''
    for key, val in role_keywords.items():
        if key in job_role.lower():
            extra_skills = val
            break
    if not extra_skills:
        extra_skills = 'Project Management, Agile, Communication, Problem Solving'
    
    if original_skills:
        upgraded_skills = f"{original_skills.strip()}, {extra_skills}"
    else:
        upgraded_skills = extra_skills
    
    # Education, projects, certs - keep original or provide placeholder
    original_edu = sections.get('education', '')
    original_projects = sections.get('projects', '')
    original_certs = sections.get('certifications', '')
    original_langs = sections.get('languages', '')
    
    return {
        'name': parsed['name'],
        'email': parsed['email'],
        'phone': parsed['phone'],
        'summary': upgraded_summary,
        'experience': upgraded_exp,
        'skills': upgraded_skills,
        'education': original_edu if original_edu else 'Not provided',
        'projects': original_projects if original_projects else '',
        'certifications': original_certs if original_certs else '',
        'languages': original_langs if original_langs else '',
    }

def ats_check(parsed, job_role):
    """Run a detailed ATS check section by section."""
    sections = parsed['sections']
    raw = parsed['raw_text']
    total_score = 100
    deductions = []
    
    # 1. Contact Information Check
    has_email = bool(parsed['email'])
    has_phone = bool(parsed['phone'])
    has_name = bool(parsed['name'])
    contact_score = 10
    contact_lost = 0
    contact_issues = []
    if not has_email:
        contact_lost += 4
        contact_issues.append("No email address detected.")
    if not has_phone:
        contact_lost += 3
        contact_issues.append("No phone number detected.")
    if not has_name:
        contact_lost += 3
        contact_issues.append("Could not identify your name clearly at the top.")
    
    # 2. Summary / Objective
    summary_score = 15
    summary_lost = 0
    summary_issues = []
    summary_text = sections.get('summary', '')
    if not summary_text:
        summary_lost += 10
        summary_issues.append("No Summary/Objective section found. ATS systems heavily weigh this section.")
    elif len(summary_text.split()) < 20:
        summary_lost += 5
        summary_issues.append("Summary is too short (under 20 words). Expand with role-specific achievements.")
    
    job_words = [w.lower() for w in job_role.split()]
    if summary_text and not any(w in summary_text.lower() for w in job_words):
        summary_lost += 5
        summary_issues.append(f"Summary does not mention '{job_role}'. Include the target role explicitly.")
    
    # 3. Work Experience
    exp_score = 25
    exp_lost = 0
    exp_issues = []
    exp_text = sections.get('experience', '')
    if not exp_text:
        exp_lost += 20
        exp_issues.append("No Work Experience section found. This is a critical ATS section.")
    else:
        bullet_count = exp_text.count('•') + exp_text.count('-')
        if bullet_count < 3:
            exp_lost += 5
            exp_issues.append(f"Only {bullet_count} bullet points found. Use at least 3-5 bullet points per role.")
        
        has_metrics = bool(re.search(r'\d+%|\$\d+|\d+ (users|clients|projects|team)', exp_text))
        if not has_metrics:
            exp_lost += 8
            exp_issues.append("No quantifiable metrics found (e.g. 'increased revenue by 30%'). ATS parsers rank metric-rich resumes higher.")
        
        action_verbs = ['led', 'managed', 'developed', 'designed', 'implemented', 'built', 'created', 'optimized', 'delivered', 'spearheaded']
        found_verbs = [v for v in action_verbs if v in exp_text.lower()]
        if len(found_verbs) < 2:
            exp_lost += 5
            exp_issues.append("Use stronger action verbs (Led, Managed, Developed, Optimized) to start bullet points.")
    
    # 4. Skills
    skills_score = 20
    skills_lost = 0
    skills_issues = []
    skills_text = sections.get('skills', '')
    if not skills_text:
        skills_lost += 15
        skills_issues.append("No Skills section found. ATS systems scan for exact keyword matches here.")
    else:
        skill_count = len([s.strip() for s in re.split(r'[,\n•|]', skills_text) if s.strip()])
        if skill_count < 5:
            skills_lost += 5
            skills_issues.append(f"Only {skill_count} skills listed. Aim for 8-15 relevant skills.")
        
        # Check for job-role keywords
        role_specific = [w for w in job_words if w in skills_text.lower()]
        if not role_specific:
            skills_lost += 8
            skills_issues.append(f"None of the target role keywords ('{job_role}') appear in your Skills section.")
    
    # 5. Education
    edu_score = 15
    edu_lost = 0
    edu_issues = []
    edu_text = sections.get('education', '')
    if not edu_text:
        edu_lost += 10
        edu_issues.append("No Education section found.")
    elif not re.search(r'\d{4}', edu_text):
        edu_lost += 3
        edu_issues.append("Education section missing graduation year. ATS parsers expect dates.")
    
    # 6. Formatting & ATS Compatibility
    format_score = 15
    format_lost = 0
    format_issues = []
    if len(raw) < 200:
        format_lost += 8
        format_issues.append("Resume content is very short. Most competitive resumes have 400-800 words.")
    
    word_count = len(raw.split())
    if word_count > 1000:
        format_lost += 3
        format_issues.append(f"Resume is {word_count} words. Consider trimming to 600-800 for a single-page format.")
    
    total_lost = contact_lost + summary_lost + exp_lost + skills_lost + edu_lost + format_lost
    final_score = max(0, 100 - total_lost)
    
    breakdown = [
        {
            "section": "Contact Information",
            "maxScore": contact_score,
            "scoreLost": contact_lost,
            "earned": contact_score - contact_lost,
            "issues": contact_issues,
            "status": "pass" if contact_lost == 0 else ("warning" if contact_lost <= 3 else "fail")
        },
        {
            "section": "Summary / Objective",
            "maxScore": summary_score,
            "scoreLost": summary_lost,
            "earned": summary_score - summary_lost,
            "issues": summary_issues,
            "status": "pass" if summary_lost == 0 else ("warning" if summary_lost <= 5 else "fail")
        },
        {
            "section": "Work Experience",
            "maxScore": exp_score,
            "scoreLost": exp_lost,
            "earned": exp_score - exp_lost,
            "issues": exp_issues,
            "status": "pass" if exp_lost == 0 else ("warning" if exp_lost <= 5 else "fail")
        },
        {
            "section": "Skills",
            "maxScore": skills_score,
            "scoreLost": skills_lost,
            "earned": skills_score - skills_lost,
            "issues": skills_issues,
            "status": "pass" if skills_lost == 0 else ("warning" if skills_lost <= 5 else "fail")
        },
        {
            "section": "Education",
            "maxScore": edu_score,
            "scoreLost": edu_lost,
            "earned": edu_score - edu_lost,
            "issues": edu_issues,
            "status": "pass" if edu_lost == 0 else ("warning" if edu_lost <= 3 else "fail")
        },
        {
            "section": "Formatting & ATS Compatibility",
            "maxScore": format_score,
            "scoreLost": format_lost,
            "earned": format_score - format_lost,
            "issues": format_issues,
            "status": "pass" if format_lost == 0 else ("warning" if format_lost <= 3 else "fail")
        },
    ]
    
    return {
        "finalScore": final_score,
        "breakdown": breakdown,
    }


@app.route('/', methods=['GET'])
def index():
    return render_template('builder.html')

@app.route('/upgrade', methods=['GET'])
def upgrade():
    return render_template('upgrade.html')

@app.route('/checker', methods=['GET'])
def checker():
    return render_template('checker.html')


@app.route('/api/upgrade-resume', methods=['POST'])
def upgrade_resume_api():
    """Upload resume + job role → parse → upgrade → return full upgraded resume."""
    job_role = request.form.get('job_role', 'Professional')
    
    if 'resume' not in request.files or request.files['resume'].filename == '':
        return jsonify({"error": "Please upload a resume file."}), 400
    
    file = request.files['resume']
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_{filename}")
    file.save(filepath)
    text = extract_text_from_pdf(filepath)
    
    if not text.strip():
        return jsonify({"error": "Could not extract text from the PDF. Make sure it's not an image-only PDF."}), 400
    
    parsed = parse_resume_sections(text)
    upgraded = upgrade_resume(parsed, job_role)
    
    return jsonify({"upgraded": upgraded})


@app.route('/api/check-ats', methods=['POST'])
def check_ats_api():
    """Upload resume + career field → detailed ATS section-by-section analysis."""
    career_field = request.form.get('career_field', 'Professional')
    
    if 'resume' not in request.files or request.files['resume'].filename == '':
        return jsonify({"error": "Please upload a resume file."}), 400
    
    file = request.files['resume']
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_{filename}")
    file.save(filepath)
    text = extract_text_from_pdf(filepath)
    
    if not text.strip():
        return jsonify({"error": "Could not extract text from the PDF."}), 400
    
    parsed = parse_resume_sections(text)
    result = ats_check(parsed, career_field)
    
    return jsonify(result)


@app.route('/api/save-resume', methods=['POST'])
def save_resume():
    try:
        data = request.json
        resume_id = str(uuid.uuid4())
        data['_id'] = resume_id
        resumes_collection.insert_one(data)
        return jsonify({"message": "Resume saved successfully", "id": resume_id})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
