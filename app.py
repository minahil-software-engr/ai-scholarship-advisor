"""
app.py - AI-Powered Academic Scholarship Advisor (Advanced Feature Release)
Built with: Streamlit + Groq API + Extended Datastore + PDF Resume Parsing Engine
Features: Premium UI + ReportLab PDF Export + Intelligent Document Scanner + CGPA Filters + Match Score + SOP Drafter
NEW: Professional Light Theme, Fixed Sidebar Menu & Visible Text Adjustments.
"""

import streamlit as st
import requests
import json
from io import BytesIO
from datetime import date, datetime
from pypdf import PdfReader
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# ── NEW LIBRARIES FOR ASSIGNMENTS ──
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt
import re

st.set_page_config(
    page_title="Global Scholarship Portal",
    page_icon=" ",
    layout="wide"
)

# ── EXTENDED DATASTORE (10 PREMIUM SCHOLARSHIPS) ──
MOCK_SCHOLARSHIPS = [
    {
        "scholarship_name": "DAAD Development-Related Postgraduate Courses (EPOS)",
        "institution_or_country": "Germany",
        "degree_level": "Master's or PhD",
        "fields_allowed": "Computer Science, Software Engineering, Engineering, Mathematics, Data Science",
        "eligibility_criteria": "Bachelor degree completed within the last 6 years, minimum 2 years of professional work experience, CGPA 3.0+ or equivalent.",
        "funding_benefits": "Fully Funded: Monthly stipend of €934 for Master's, covered health insurance, travel allowance, and complete tuition fee waiver.",
        "additional_perks": "Free German language course enrollment included prior to the start of the degree program.",
        "stats_match": "Acceptance Rate: ~8% | Age Limit: None | Target Intake: Fall/Spring",
        "application_steps": [
            "Identify an eligible EPOS course on the official DAAD portal.",
            "Prepare a compelling CV (Europass format) and a detailed Motivation Letter.",
            "Gather academic transcripts, degrees, and 2 professional recommendation letters.",
            "Submit the application directly to the target German University before deadline."
        ],
        "deadline": "2026-10-31",
        "portal_link": "https://www.daad.de/en/"
    },
    {
        "scholarship_name": "The Fulbright Foreign Student Program",
        "institution_or_country": "United States (USA)",
        "degree_level": "Master's or PhD",
        "fields_allowed": "All fields except clinical medicine (Engineering, AI, Tech, Cyber Security, STEM are highly encouraged)",
        "eligibility_criteria": "For Master's: 4-year Bachelor's degree with a strong CGPA (3.5+ preferred). Standardized GRE General Test score is mandatory.",
        "funding_benefits": "Fully Funded: Covers full tuition, textbooks, airfare, a healthy monthly living stipend ($1500-$2500), and comprehensive health insurance.",
        "additional_perks": "J-1 exchange visitor visa support and dedicated cultural orientation programs across the US.",
        "stats_match": "Acceptance Rate: ~4% | Age Limit: None | Target Intake: Fall Semester",
        "application_steps": [
            "Prepare for and take the GRE General Test early in the year.",
            "Complete the extensive online Fulbright application form via USEFP.",
            "Write two highly detailed essays: a Personal Statement and Study Objectives.",
            "Secure 3 strong academic reference reports and submit before May/June deadline."
        ],
        "deadline": "2026-07-15",
        "portal_link": "https://www.usefpakistan.org/"
    },
    {
        "scholarship_name": "Chevening Scholarships",
        "institution_or_country": "United Kingdom (UK)",
        "degree_level": "1-Year Master's",
        "fields_allowed": "Leadership, Technology, Data Science, Cyber Security, Public Policy, Innovation",
        "eligibility_criteria": "Undergraduate degree equivalent to a UK upper second-class honors (CGPA 3.0+), at least 2 years of work or volunteer experience.",
        "funding_benefits": "Fully Funded: University tuition fees covered, a set monthly stipend, return economy flights to the UK, and arrival allowances.",
        "additional_perks": "Exclusive access to global networking events and leadership seminars across the UK.",
        "stats_match": "Acceptance Rate: ~3.5% | Age Limit: None | Target Intake: Autumn Intake",
        "application_steps": [
            "Apply to 3 different eligible master's courses at UK universities concurrently.",
            "Draft 4 comprehensive essays based on Chevening prompts.",
            "Submit the online application through the Chevening system before the November deadline."
        ],
        "deadline": "2026-11-05",
        "portal_link": "https://www.chevening.org/"
    },
    {
        "scholarship_name": "MEXT Research & Postgraduate Scholarship",
        "institution_or_country": "Japan",
        "degree_level": "Master's or PhD",
        "fields_allowed": "Robotics, Artificial Intelligence, Engineering, Information Technology",
        "eligibility_criteria": "Bachelor's degree with minimum 3.2+ CGPA. Must be under 35 years of age. English proficiency (IELTS 6.5) required.",
        "funding_benefits": "Fully Funded: 100% tuition waiver, monthly allowance of 144,000 JPY, and round-trip airfare ticket covered.",
        "additional_perks": "6 months of intensive Japanese language training provided upon arrival in Japan.",
        "stats_match": "Acceptance Rate: ~5% | Age Limit: Under 35 | Target Intake: April/October",
        "application_steps": [
            "Download and fill out the MEXT application forms from the Japanese Embassy website.",
            "Prepare a detailed Research Proposal/Study Plan highlighting your project's value.",
            "Submit documents to the embassy, clear the written exam, and pass the interview panel."
        ],
        "deadline": "2026-07-05",
        "portal_link": "https://www.studyinjapan.go.jp/en/"
    },
    {
        "scholarship_name": "EDISU Piemonte Regional Scholarships",
        "institution_or_country": "Italy",
        "degree_level": "Bachelor's or Master's",
        "fields_allowed": "All fields (Politecnico di Torino, University of Turin, etc.)",
        "eligibility_criteria": "Based on financial need (ISEE score below €25,000) and maintaining university credits.",
        "funding_benefits": "Need-Based: Free accommodation in student halls or cash allowance up to €7,000 per year, plus complete tuition waiver.",
        "additional_perks": "Free daily meal vouchers for the university student canteens.",
        "stats_match": "Acceptance Rate: High (Need-Based) | Age Limit: None | Target Intake: September Intake",
        "application_steps": [
            "Secure an admission offer letter from an Italian University in the Piemonte region.",
            "Prepare family income documents legalized by the embassy for ISEE calculation.",
            "Apply online via the EDISU portal before the August deadline."
        ],
        "deadline": "2026-07-10",
        "portal_link": "https://www.edisu.piemonte.it/"
    },
    {
        "scholarship_name": "Türkiye Bursları Scholarship Program",
        "institution_or_country": "Turkey",
        "degree_level": "Bachelor's, Master's, or PhD",
        "fields_allowed": "Engineering, AI, Health Sciences, Humanities, International Relations",
        "eligibility_criteria": "Minimum academic achievement of 75% for Master's/PhD. Age limit: Under 30 for Master's, Under 35 for PhD.",
        "funding_benefits": "Fully Funded: Full tuition waiver, monthly stipend, free 1-year Turkish language course, health insurance, and return airfare.",
        "additional_perks": "Free accommodation in state-run university dormitories.",
        "stats_match": "Acceptance Rate: ~5.5% | Age Limit: 30-35 max | Target Intake: September Intake",
        "application_steps": [
            "Create a profile on the Türkiye Bursları online application portal.",
            "Upload transcripts, reference letters, and a statement of purpose.",
            "Select up to 12 university choices and attend the face-to-face interview if shortlisted."
        ],
        "deadline": "2027-02-20",
        "portal_link": "https://www.turkiyeburslari.gov.tr/"
    },
    {
        "scholarship_name": "Chinese Government Scholarship (CSC - Type A/B)",
        "institution_or_country": "China",
        "degree_level": "Master's or PhD",
        "fields_allowed": "Software Engineering, AI, IoT, Computer Networks, Mechanical Engineering",
        "eligibility_criteria": "Non-Chinese citizen, minimum CGPA 3.0+. Age limit: Under 35 for Master's, under 40 for PhD.",
        "funding_benefits": "Fully Funded: Tuition fee waiver, free on-campus dormitory, comprehensive medical insurance, and monthly stipend up to 3,500 RMB.",
        "additional_perks": "Type B funding channels allow direct institutional application maps.",
        "stats_match": "Acceptance Rate: ~12% | Age Limit: 35-40 max | Target Intake: September Intake",
        "application_steps": [
            "Apply directly to a Chinese University or via the local Higher Education Commission.",
            "Fill out the CSC online application form and upload notary attested credentials.",
            "Submit two recommendation letters from professors and a study plan."
        ],
        "deadline": "2026-08-31",
        "portal_link": "https://www.campuschina.org/"
    },
    {
        "scholarship_name": "Lester B. Pearson International Scholarships",
        "institution_or_country": "Canada",
        "degree_level": "Undergraduate / Bachelor's",
        "fields_allowed": "Computer Science, Engineering, Life Sciences, Business, Mathematics",
        "eligibility_criteria": "Must be an international student nominated by their high school. Exceptional academic achievements, strong leadership skills are required.",
        "funding_benefits": "Fully Funded: Covers tuition, books, incidental fees, and full residence support for four years.",
        "additional_perks": "Prestigious cohort tracking with unique mentorship opportunities at the University of Toronto.",
        "stats_match": "Acceptance Rate: ~1.2% | Age Limit: High school graduate | Target Intake: Fall Intake",
        "application_steps": [
            "Receive a nomination from your high school guidance counselor.",
            "Apply for undergraduate studies at the University of Toronto.",
            "Complete the online Lester B. Pearson scholarship application once the nomination link is sent."
        ],
        "deadline": "2027-01-15",
        "portal_link": "https://future.utoronto.ca/pearson/"
    },
    {
        "scholarship_name": "Destination Australia Scholarship",
        "institution_or_country": "Australia",
        "degree_level": "Bachelor's, Master's, or PhD",
        "fields_allowed": "Cybersecurity, Cloud Computing, Agriculture, Renewable Energy, Engineering",
        "eligibility_criteria": "Must study at a regional Australian university campus. High academic merit and a valid student visa are mandatory.",
        "funding_benefits": "Generous Funding: Provides up to $15,000 per year to cover study and living expenses.",
        "additional_perks": "Allows students to gain points towards regional permanent residency pathways in Australia.",
        "stats_match": "Acceptance Rate: ~15% | Age Limit: None | Target Intake: Semester 1 & 2",
        "application_steps": [
            "Apply for an eligible course at a participating regional Australian university.",
            "Submit a dedicated scholarship application form through the university portal."
        ],
        "deadline": "2026-09-30",
        "portal_link": "https://www.destinationaustralia.gov.au/"
    },
    {
        "scholarship_name": "Commonwealth Master's Scholarships",
        "institution_or_country": "United Kingdom (UK)",
        "degree_level": "1-Year Master's",
        "fields_allowed": "Science and Technology for Development, Strengthening Health Systems, Global Prosperity",
        "eligibility_criteria": "Citizen of an eligible Commonwealth country. Minimum 2:1 upper class degree.",
        "funding_benefits": "Fully Funded: Approved airfare, full tuition fees covered, stipend of £1,347 per month, and warm clothing allowance.",
        "additional_perks": "Study tours, high-profile commonwealth alumni network connections.",
        "stats_match": "Acceptance Rate: ~2.8% | Age Limit: None | Target Intake: September Intake",
        "application_steps": [
            "Apply via the national nominating agency or specific designated NGOs.",
            "Submit the online Commonwealth application with 3 detailed essays on developmental impact.",
            "Secure university admission offers to valid courses concurrently."
        ],
        "deadline": "2026-12-15",
        "portal_link": "https://cscuk.fcdo.gov.uk/scholarships/commonwealth-masters-scholarships/"
    }
]

# ── DEADLINE TRACKER UTILITIES ──
def get_days_remaining(deadline_str: str) -> int:
    try:
        deadline_date = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        today = date.today()
        delta = (deadline_date - today).days
        return delta
    except Exception:
        return 999

def get_deadline_status(days: int) -> dict:
    if days < 0:
        return {"color": "#4A5568", "bg": "#E2E8F0", "border": "#CBD5E0", "label": "Closed", "text_color": "#4A5568"}
    elif days <= 15:
        return {"color": "#E53E3E", "bg": "#FED7D7", "border": "#FC8181", "label": f"URGENT - {days}d left", "text_color": "#C53030"}
    elif days <= 30:
        return {"color": "#DD6B20", "bg": "#FEEBC8", "border": "#F6AD55", "label": f"{days} days left", "text_color": "#C05621"}
    elif days <= 60:
        return {"color": "#D69E2E", "bg": "#FEFCBF", "border": "#F6E05E", "label": f"{days} days left", "text_color": "#B7791F"}
    else:
        return {"color": "#319795", "bg": "#E6FFFA", "border": "#81E6D9", "label": f"{days} days left", "text_color": "#285E61"}

def format_deadline_display(deadline_str: str) -> str:
    try:
        d = datetime.strptime(deadline_str, "%Y-%m-%d")
        return d.strftime("%d %b %Y")
    except Exception:
        return deadline_str

def get_scholarships_sorted_by_deadline() -> list:
    today = date.today()
    with_days = []
    for s in MOCK_SCHOLARSHIPS:
        days = get_days_remaining(s["deadline"])
        with_days.append((days, s))
    open_ones = sorted([(d, s) for d, s in with_days if d >= 0], key=lambda x: x[0])
    closed_ones = [(d, s) for d, s in with_days if d < 0]
    return open_ones + closed_ones


# ── FILTER ENGINE LOGIC ──
def search_scholarships_by_keywords(query_text: str, target_gpa: float = 0.0, target_level: str = "All Levels"):
    if not query_text:
        return []
    query_lower = query_text.lower()
    matches = []
    for s in MOCK_SCHOLARSHIPS:
        if target_level != "All Levels" and target_level not in s["degree_level"]:
            continue
        if (query_lower in s["scholarship_name"].lower() or
            query_lower in s["institution_or_country"].lower() or
            query_lower in s["fields_allowed"].lower() or
            query_lower in s["eligibility_criteria"].lower()):
            matches.append(s)
    return matches if matches else MOCK_SCHOLARSHIPS[:2]

def format_scholarship_display(s: dict):
    return f"Scholarship: {s['scholarship_name']}\nCountry: {s['institution_or_country']}\nLevel: {s['degree_level']}\nEligibility: {s['eligibility_criteria']}\nBenefits: {s['funding_benefits']}\nMetrics: {s['stats_match']}"

def get_all_scholarship_categories():
    return [
        "Fully Funded Tracks", "DAAD (Germany)", "Fulbright (USA)",
        "Chevening (UK)", "MEXT (Japan)", "EDISU (Italy)",
        "Turkey Burslari", "CSC Grant (China)", "Pearson (Canada)",
        "Destination Australia", "Commonwealth UK"
    ]

# ── REPORTLAB PDF ENGINE GENERATOR ──
def generate_pdf_bytes(scholarship: dict) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle('TitleStyle', fontName='Helvetica-Bold', fontSize=20, textColor=colors.HexColor('#2B6CB0'), spaceAfter=15)
    header_style = ParagraphStyle('HeaderStyle', fontName='Helvetica-Bold', fontSize=13, textColor=colors.HexColor('#2B6CB0'), spaceBefore=10, spaceAfter=5)
    text_style = ParagraphStyle('TextStyle', fontName='Helvetica', fontSize=10, leading=14, textColor=colors.HexColor('#2D3748'), spaceAfter=8)
    deadline_style = ParagraphStyle('DeadlineStyle', fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor('#E53E3E'), spaceAfter=8)

    story = []
    story.append(Paragraph("Scholarship Strategy Roadmap", title_style))
    story.append(Paragraph(f"Target Program: {scholarship['scholarship_name']}", text_style))
    story.append(Paragraph(f"Destination/Country: {scholarship['institution_or_country']} | Level: {scholarship['degree_level']}", text_style))
    story.append(Paragraph(f"Key Benchmarks: {scholarship['stats_match']}", text_style))

    days_rem = get_days_remaining(scholarship['deadline'])
    deadline_formatted = format_deadline_display(scholarship['deadline'])
    if days_rem >= 0:
        story.append(Paragraph(f"Application Deadline: {deadline_formatted} - {days_rem} days remaining", deadline_style))
    else:
        story.append(Paragraph(f"Application Deadline: {deadline_formatted} - CLOSED", deadline_style))

    story.append(Spacer(1, 10))
    story.append(Paragraph("Eligibility Criteria Requirements", header_style))
    story.append(Paragraph(scholarship['eligibility_criteria'], text_style))
    story.append(Paragraph("Financial Support & Benefits", header_style))
    story.append(Paragraph(scholarship['funding_benefits'], text_style))
    if 'additional_perks' in scholarship:
        story.append(Paragraph(f"Additional Perks: {scholarship['additional_perks']}", text_style))

    story.append(Paragraph("Action Plan & Strategic Steps", header_style))
    for idx, step in enumerate(scholarship['application_steps'], 1):
        story.append(Paragraph(f"Step {idx}: {step}", text_style))

    doc.build(story)
    return buffer.getvalue()


# ── SESSION STATE INITIALIZATION ──
if "menu_option" not in st.session_state:
    st.session_state.menu_option = "Home - Welcome Portal"

if "sop_draft_content" not in st.session_state:
    st.session_state.sop_draft_content = ""

if "last_processed_uid" not in st.session_state:
    st.session_state.last_processed_uid = ""

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": "Welcome to the Global Scholarship Advisory Desk.\n\nShare your academic profile, country preferences, or field of study (e.g., 'I completed my BS in Software Engineering with a 3.8 CGPA and want a fully funded Masters in Germany'). You can also upload your PDF resume in the Profile section!"
    })

if "filter_gpa" not in st.session_state:
    st.session_state.filter_gpa = 3.5
if "filter_level" not in st.session_state:
    st.session_state.filter_level = "All Levels"
if "extracted_pdf_text" not in st.session_state:
    st.session_state.extracted_pdf_text = ""
if "current_search_query" not in st.session_state:
    st.session_state.current_search_query = ""

# ── FULL STYLING OVERHAUL (PROFESSIONAL LIGHT THEME) ──
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cabinet+Grotesk:wght=700;800&family=Plus+Jakarta+Sans:wght=300;400;500;600&display=swap');

    .stApp { background: #F4F7F6; font-family: 'Plus Jakarta Sans', sans-serif; color: #1A202C; }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

    .portal-banner {
        background: linear-gradient(135deg, #1E3A8A 0%, #3182CE 100%);
        border-radius: 12px; padding: 2.5rem 2rem; margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .portal-title { font-family: 'Cabinet Grotesk', sans-serif; font-size: 2.2rem; font-weight: 800; color: #FFFFFF; margin: 0; letter-spacing: -0.02em; }
    .portal-subtitle { font-size: 0.95rem; color: #E2E8F0; margin-top: 0.5rem; font-weight: 400; }
    .tag-premium {
        display: inline-block; background: rgba(255, 255, 255, 0.2); border: 1px solid rgba(255, 255, 255, 0.4);
        color: #FFFFFF; font-size: 0.75rem; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; padding: 4px 12px; border-radius: 6px; margin-bottom: 0.5rem;
    }

    /* Sidebar Labels Styling */
    div[data-testid="stSidebarUserContent"] label,
    .nav-panel label, 
    .stSlider label,
    div[data-testid="stWidgetLabel"] p {
        color: #2D3748 !important; font-weight: 700 !important; font-size: 0.95rem !important;
    }

    .nav-panel { background: #FFFFFF !important; border: 1px solid #E2E8F0 !important; padding: 1.5rem; border-radius: 16px; height: 100%; box-shadow: 0 2px 4px rgba(0,0,0,0.02); }
    .scroll-box { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; padding: 1.5rem; margin-bottom: 1.2rem; min-height: 420px; max-height: 520px; overflow-y: auto; box-shadow: inset 0 2px 4px rgba(0,0,0,0.02); }

    .bubble-user { background: #EBF8FF; color: #2B6CB0; border-radius: 14px 14px 0px 14px; padding: 14px 18px; margin: 10px 0 10px 15%; font-size: 0.9rem; line-height: 1.5; border: 1px solid #BEE3F8; }
    .bubble-advisor { background: #F7FAFC; border: 1px solid #E2E8F0; color: #2D3748; border-radius: 14px 14px 14px 0px; padding: 14px 18px; margin: 10px 15% 10px 0; font-size: 0.9rem; line-height: 1.6; }

    .lbl-user { color: #718096; font-size: 0.75rem; font-weight: 600; text-align: right; margin-bottom: 3px; }
    .lbl-advisor { color: #3182CE; font-size: 0.75rem; font-weight: 700; margin-bottom: 3px; }

    .scholarship-profile-card, .coverage-card, .roadmap-card { 
        background: #FFFFFF; border: 1px solid #E2E8F0; border-top: 4px solid #3182CE; border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem; color: #2D3748; box-shadow: 0 2px 4px rgba(0,0,0,0.02); 
    }
    .card-meta-header { font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: #3182CE; margin-bottom: 0.3rem; }

    .badge-counter { display: inline-flex; align-items: center; background: #EBF8FF; color: #2B6CB0; font-size: 0.72rem; font-weight: 600; padding: 4px 12px; border-radius: 8px; margin-bottom: 1rem; border: 1px solid #BEE3F8; }
    .header-label-sys { font-size: 1.1rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #2D3748; margin: 0.8rem 0 0.4rem 0; }

    .nav-header-txt { font-size: 0.85rem; font-weight: 800; text-transform: uppercase; color: #1A202C !important; margin-top: 1rem; margin-bottom: 0.5rem; letter-spacing: 0.05em; }
    .pill-item { background: #F7FAFC; border: 1px solid #E2E8F0; border-radius: 6px; padding: 6px 10px; font-size: 0.8rem; color: #2D3748 !important; margin-bottom: 5px; border-left: 3px solid #3182CE; font-weight: 500; }

    .deadline-row { display: flex; align-items: center; justify-content: space-between; padding: 9px 12px; border-radius: 8px; margin-bottom: 6px; border: 1px solid; background: #FFFFFF; }
    .deadline-name { font-size: 0.78rem; font-weight: 600; color: #1A202C !important; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 140px; }
    .deadline-badge { font-size: 0.7rem; font-weight: 700; padding: 3px 8px; border-radius: 5px; white-space: nowrap; }
    .deadline-date-small { font-size: 0.68rem; color: #718096 !important; margin-top: 1px; }
    
    .stTextInput input { background: #FFFFFF !important; border: 1px solid #CBD5E0 !important; border-radius: 6px !important; color: #1A202C !important; }
    .stTextInput input:focus { border-color: #3182CE !important; box-shadow: 0 0 0 1px #3182CE !important; }
    .stFileUploader section { background: #F7FAFC !important; border: 1px dashed #A0AEC0 !important; border-radius: 8px !important; }
    
    /* Decent Blue Buttons */
    .stButton > button { background: #3182CE !important; color: #FFFFFF !important; border-radius: 6px !important; font-weight: 600 !important; font-size: 0.88rem !important; border: none !important; width: 100% !important; padding: 0.5rem 1rem !important; box-shadow: 0 2px 4px rgba(49, 130, 206, 0.2); }
    .stButton > button:hover { background: #2B6CB0 !important; color: #FFFFFF !important; }
    
    .meta-disclaimer { background: #F7FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 0.8rem; color: #718096; font-size: 0.75rem; line-height: 1.4; margin-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)

# ── GROQ ENGINE CONFIGURATION ──
def get_scholarship_ai_guidance(history: list, api_key: str, database_context: str = "") -> str:
    system_prompt = f"""You are an elite, professional Academic Scholarship Consultant specializing in Global funding schemes.
You evaluate student profiles, matching them against known benchmarks, international application standards, and deadlines.

OPERATIONAL PARAMETERS:
- If the student profile statement is ambiguous or lacks crucial parameters (GPA, IELTS/TOEFL, Destination choice, Field), ask 1 or 2 targeted, polite follow-up questions.
- Upon matching or receiving clear credentials, yield a systematic breakdown encompassing: Best Fit Scholarship Type, Structural Eligibility Metrics, Estimated Financial Coverage, and 5 Key Timeline Steps.
- Do not utilize asterisks (**) for textual emphasis anywhere.
- Implement structured labels cleanly as headers: Award Scheme, Requirements, Financial Support, Strategic Steps.
- Retain a highly motivating, authoritative, and sophisticated advisory persona.

DATABASE CONTEXT LOADED:
{database_context if database_context else "Leverage generalized foundational knowledge of DAAD, Fulbright, Chevening, MEXT, and Commonwealth criteria."}"""

    api_messages = [{"role": "system", "content": system_prompt}]
    for chat in history[-10:]:
        api_messages.append({"role": chat["role"], "content": chat["content"]})

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": api_messages,
        "max_tokens": 850,
        "temperature": 0.65
    }

    response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload)
    response_json = response.json()
    try:
        return response_json["choices"][0]["message"]["content"]
    except:
        raise Exception(response_json.get("error", {}).get("message", "Internal Processing Anomaly."))


# ── LAYOUT (Permanently Open Sidebar) ──
nav_column, main_workspace_column = st.columns([1.1, 3.4], gap="large")

with nav_column:
    st.markdown('<div class="nav-panel">', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; padding: 0.2rem 0;">
        <div style="font-family:'Cabinet Grotesk',sans-serif; color:#1A202C; font-size:1.2rem; font-weight:800;">Scholarship Portal</div>
        <div style="color:#718096; font-size:0.75rem; margin-top:2px;">Global Funding Dashboard</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── SIDEBAR NAVIGATION MENU ──
    st.markdown('<div class="nav-header-txt">Navigation Menu</div>', unsafe_allow_html=True)
    
    st.session_state.menu_option = st.radio(
        "Select Features",
        [
            "Home - Welcome Portal",
            "1. Resume & Profile Match", 
            "2. AI Chat Consultant", 
            "3. Database & Deadlines",
            "4. University Web Scraper", 
            "5. Scholarship Analytics"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    # ── GLOBAL API KEY ──
    st.markdown('<div class="nav-header-txt">Groq API Key</div>', unsafe_allow_html=True)
    input_token = st.text_input(
        label="Token Integration", type="password", placeholder="gsk_...",
        value=st.session_state.get("groq_api_key", ""),
        key="groq_api_key", label_visibility="collapsed"
    )

    if input_token:
        st.markdown('<div style="color:#2B6CB0; font-size:0.78rem; padding:2px 0; font-weight:bold;">✓ Terminal Linked</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="color:#E53E3E; font-size:0.78rem; padding:2px 0; font-weight:bold;">⚠️ Active Token Required</div>', unsafe_allow_html=True)

    st.divider()
    
    if st.button("Clear & Reset Session", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": "Welcome to the Global Scholarship Advisory Desk.\n\nShare your academic profile, country preferences, or field of study (e.g., 'I completed my BS in Software Engineering with a 3.8 CGPA and want a fully funded Masters in Germany'). Alternatively, simply drop your Resume PDF into the lateral scanner drawer!"
        })
        st.session_state.sop_draft_content = ""
        st.session_state.last_processed_uid = ""
        st.session_state.extracted_pdf_text = ""
        st.session_state.current_search_query = ""
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

# ── MAIN WORKSPACE ──
with main_workspace_column:
    active_key = st.session_state.get("groq_api_key", "")

    # ====================================================================
    # PAGE 0: HOME / WELCOME PORTAL 
    # ====================================================================
    if st.session_state.menu_option == "Home - Welcome Portal":
        st.markdown("""
        <div class="portal-banner" style="text-align: center; padding: 4.5rem 2rem;">
            <h1 class="portal-title" style="font-size: 2.8rem;">AI Scholarship Advisory Portal</h1>
            <p class="portal-subtitle" style="font-size: 1.1rem; margin-top: 1rem;">
                Your intelligent, one-stop platform for global academic opportunities.<br>
                <b>Select a module from the sidebar menu to begin your journey!</b>
            </p>
        </div>
        
        <div style="display: flex; flex-wrap: wrap; gap: 15px; justify-content: center; margin-top: 2rem;">
            <div class="scholarship-profile-card" style="width: 31%; text-align: center;">
                <h3 style="color: #3182CE; font-size: 1.1rem;">Resume Match</h3>
                <p style="font-size: 0.85rem; color: #4A5568;">Upload your CV and instantly find fully funded premium scholarships.</p>
            </div>
            <div class="scholarship-profile-card" style="width: 31%; text-align: center;">
                <h3 style="color: #3182CE; font-size: 1.1rem;">AI Consultant</h3>
                <p style="font-size: 0.85rem; color: #4A5568;">Interact with our Llama-powered AI for personalized application advice.</p>
            </div>
            <div class="scholarship-profile-card" style="width: 31%; text-align: center;">
                <h3 style="color: #3182CE; font-size: 1.1rem;">Deadline Tracker</h3>
                <p style="font-size: 0.85rem; color: #4A5568;">Never miss a submission with our real-time global database tracker.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)


    # ====================================================================
    # PAGE 1: RESUME & PROFILE MATCH 
    # ====================================================================
    elif st.session_state.menu_option == "1. Resume & Profile Match":
        st.markdown("""
        <div class="portal-banner">
            <div class="tag-premium">Profile Evaluation</div>
            <h1 class="portal-title">Resume & Match Engine</h1>
            <p class="portal-subtitle">Upload your academic PDF or set your parameters. The engine will instantly query the datastore for premium matches and generate your roadmap.</p>
        </div>
        """, unsafe_allow_html=True)
            
        c1, c2 = st.columns([1, 1], gap="large")
        
        with c1:
            st.markdown('<div class="nav-header-txt">AI Resume Parser</div>', unsafe_allow_html=True)
            uploaded_pdf = st.file_uploader("Upload Academic PDF", type=["pdf"], label_visibility="collapsed")

            if uploaded_pdf is not None:
                try:
                    pdf_reader = PdfReader(uploaded_pdf)
                    text_accum = ""
                    for page in pdf_reader.pages:
                        text_accum += page.extract_text() or ""
                    if text_accum.strip():
                        st.session_state.extracted_pdf_text = text_accum.strip()
                        st.markdown('<div style="color:#2B6CB0; font-size:0.78rem; padding:2px 0; font-weight:bold;">✓ Text Extracted Securely</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div style="color:#E53E3E; font-size:0.78rem; padding:2px 0; font-weight:bold;">⚠️ Empty or Image-only PDF</div>', unsafe_allow_html=True)
                except Exception as pdf_err:
                    st.error(f"File Error: {str(pdf_err)}")
                    
            st.markdown('<div class="nav-header-txt" style="margin-top: 1.5rem;">Manual Profile Filters</div>', unsafe_allow_html=True)
            
            gpa_val = st.slider("Your Current CGPA", 2.0, 4.0, st.session_state.filter_gpa, step=0.05)
            st.session_state.filter_gpa = gpa_val
            
            lvl_val = st.selectbox("Target Degree Level", ["All Levels", "Master's", "PhD", "Bachelor's"], index=["All Levels", "Master's", "PhD", "Bachelor's"].index(st.session_state.filter_level))
            st.session_state.filter_level = lvl_val
            
            target_country = st.text_input("Preferred Study Destination (Optional)", placeholder="e.g., Germany, UK, USA")
            
            if st.button("Find My Scholarship Matches", use_container_width=True):
                query_parts = []
                if st.session_state.extracted_pdf_text:
                    query_parts.append(st.session_state.extracted_pdf_text[:500])
                if target_country:
                    query_parts.append(target_country)
                
                final_query = " ".join(query_parts) if query_parts else "Find a scholarship"
                st.session_state.current_search_query = final_query

        with c2:
            st.markdown('<div class="header-label-sys">Matched Registry Profiles</div>', unsafe_allow_html=True)

            if st.session_state.current_search_query:
                matched_registry_items = search_scholarships_by_keywords(st.session_state.current_search_query, st.session_state.filter_gpa, st.session_state.filter_level)

                if matched_registry_items:
                    primary_match = matched_registry_items[0]
                    st.markdown(f'<div class="badge-counter">✓ Indexed Matches Found: {len(matched_registry_items)}</div>', unsafe_allow_html=True)

                    # Match Score & Gap Analysis
                    if active_key:
                        try:
                            headers = {"Authorization": f"Bearer {active_key}", "Content-Type": "application/json"}
                            score_prompt = f"Evaluate how well this CGPA: {st.session_state.filter_gpa} matches the requirements of scholarship: '{primary_match['scholarship_name']}'. Return data ONLY in valid raw JSON format without markdown code blocks, with exactly two keys: 'score' (a string percentage like '88%') and 'gap' (a clean single short sentence identifying missing elements or recommendations)."
                            payload = {
                                "model": "llama-3.3-70b-versatile",
                                "messages": [{"role": "user", "content": score_prompt}],
                                "max_tokens": 150, "temperature": 0.2
                            }
                            score_res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload).json()
                            
                            raw_json_str = score_res["choices"][0]["message"]["content"].strip()
                            raw_json_str = raw_json_str.replace('```json', '').replace('```', '')
                            parsed_metrics = json.loads(raw_json_str)
                            score_percentage = parsed_metrics.get("score", "85%")
                            gap_analysis_text = parsed_metrics.get("gap", "Optimize documentation mapping for specific milestones.")
                        except:
                            score_percentage = "85%"
                            gap_analysis_text = "Ensure language certificates match targeted university guidelines."

                        st.markdown('<div style="background:#F7FAFC;border-left:4px solid #3182CE;padding:12px;margin-bottom:12px;border-radius:8px;border:1px solid #E2E8F0;"><span style="color:#2B6CB0;font-size:0.78rem;font-weight:800;">AI PROFILE MATCH SCORE: ' + score_percentage + '</span></div>', unsafe_allow_html=True)
                        st.markdown(f'<div style="color: #4A5568; font-size: 0.88rem; margin-bottom: 1rem; line-height: 1.5;"><strong style="color: #E53E3E;">Skill Gap Analysis:</strong> {gap_analysis_text}</div>', unsafe_allow_html=True)

                    # SOP Drafting Form Setup
                    if st.session_state.last_processed_uid != st.session_state.current_search_query:
                        st.session_state.sop_draft_content = ""
                        st.session_state.last_processed_uid = st.session_state.current_search_query

                    if active_key:
                        if st.button(f"Draft SOP Statement for {primary_match['institution_or_country']}", use_container_width=True):
                            try:
                                with st.spinner("Generating professional motivation statement template..."):
                                    headers = {"Authorization": f"Bearer {active_key}", "Content-Type": "application/json"}
                                    sop_prompt = f"Draft a concise professional Motivation Statement (around 200 words) for a student profile '{st.session_state.current_search_query}' applying for the {primary_match['scholarship_name']}. Do not use markdown bold stars or asterisks."
                                    payload = {
                                        "model": "llama-3.3-70b-versatile",
                                        "messages": [{"role": "user", "content": sop_prompt}],
                                        "max_tokens": 500, 
                                        "temperature": 0.7
                                    }
                                    response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload)
                                    response_json = response.json()
                                    if "choices" in response_json:
                                        st.session_state.sop_draft_content = response_json["choices"][0]["message"]["content"].strip()
                            except Exception as e:
                                st.error(f"SOP Engine connection phase failed: {str(e)}")

                    if st.session_state.sop_draft_content:
                        st.markdown('<div style="color: #1A202C; font-size: 0.9rem; font-weight: bold; margin-top: 10px;">Generated Motivation Template:</div>', unsafe_allow_html=True)
                        st.text_area(label="SOP Output Display", value=st.session_state.sop_draft_content, height=220, label_visibility="collapsed")
                        st.caption("Review and append specific research project dimensions prior to registry submission.")

                    pdf_data = generate_pdf_bytes(primary_match)
                    st.download_button(
                        label="Download Strategy Blueprint (PDF)",
                        data=pdf_data,
                        file_name=f"{primary_match['scholarship_name'].replace(' ', '_')}_Roadmap.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
            else:
                st.markdown("""
                <div style="border: 1px dashed #CBD5E0; border-radius:12px; padding:2.5rem; text-align:center; margin-top:0.2rem; background:#FFFFFF;">
                    <div style="color:#718096; font-size:0.85rem; line-height:1.5;">
                        Provide your academic inputs and click 'Find My Scholarship Matches'.<br>Verified indexing data maps here.
                    </div>
                </div>""", unsafe_allow_html=True)

        st.divider()

        # Bottom Side: Outputs displayed linearly (Not on the side)
        if st.session_state.current_search_query:
            matched_registry_items = search_scholarships_by_keywords(st.session_state.current_search_query, st.session_state.filter_gpa, st.session_state.filter_level)
            if matched_registry_items:
                primary_match = matched_registry_items[0]
                
                # CARD 1: Scholarship Profile Card 
                st.markdown(f"""
                <div class="scholarship-profile-card">
                    <div class="card-meta-header">Premium Match Identified</div>
                    <h3 style="color: #1A202C; margin-top: 0.5rem; margin-bottom: 1.2rem; font-size: 1.3rem;">{primary_match['scholarship_name']}</h3>
                    <div style="display: flex; justify-content: space-between; margin-bottom: 1rem; color: #4A5568; font-size: 0.9rem;">
                        <div style="flex: 1; line-height: 1.6;">
                            <strong style="color: #2D3748;">Country:</strong> {primary_match['institution_or_country']}<br>
                            <strong style="color: #2D3748;">Level:</strong> {primary_match['degree_level']}
                        </div>
                        <div style="flex: 1; line-height: 1.6;">
                            <strong style="color: #2D3748;">Stats:</strong> {primary_match['stats_match']}
                        </div>
                    </div>
                    <div style="color: #4A5568; font-size: 0.9rem; margin-bottom: 0.8rem; line-height: 1.5;">
                        <strong style="color: #2D3748;">Fields:</strong> {primary_match['fields_allowed']}
                    </div>
                    <div style="background: #F7FAFC; border-left: 4px solid #3182CE; border: 1px solid #E2E8F0; padding: 12px; border-radius: 6px; color: #4A5568; font-size: 0.85rem; line-height: 1.5;">
                        <strong style="color: #2B6CB0;">Eligibility Criteria Requirement Details:</strong><br>{primary_match['eligibility_criteria']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # CARD 2: Financial Structure Card 
                st.markdown(f"""
                <div class="coverage-card">
                    <div class="card-meta-header">Financial & Coverage Structure</div>
                    <div style="color: #4A5568; font-size: 0.9rem; margin-bottom: 0.8rem; line-height: 1.5;">
                        <strong style="color: #2D3748;">Allowances & Benefits:</strong><br>{primary_match['funding_benefits']}
                    </div>
                    <div style="color: #4A5568; font-size: 0.9rem; line-height: 1.5;">
                        <strong style="color: #2D3748;">Additional Perks:</strong><br>{primary_match.get('additional_perks', 'Standard allowance allocations apply.')}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # CARD 3: Execution Roadmap Steps Card 
                steps_html_gen = ""
                for idx, milestone in enumerate(primary_match['application_steps'], 1):
                    steps_html_gen += f'<div style="color: #4A5568; font-size: 0.9rem; margin-bottom: 0.6rem; line-height: 1.5;"><strong style="color: #3182CE;">Step {idx}:</strong> {milestone}</div>'
                
                st.markdown(f"""
                <div class="roadmap-card">
                    <div class="card-meta-header">Execution Roadmap Steps</div>
                    {steps_html_gen}
                </div>
                """, unsafe_allow_html=True)

    # ====================================================================
    # PAGE 2: AI CHAT CONSULTANT 
    # ====================================================================
    elif st.session_state.menu_option == "2. AI Chat Consultant":
        st.markdown("""
        <div class="portal-banner">
            <div class="tag-premium">Interactive AI Consultant</div>
            <h1 class="portal-title">Scholarship Advisory Chat</h1>
            <p class="portal-subtitle">Talk directly to the AI regarding any questions about global scholarships, application processes, or profile evaluation.</p>
        </div>
        """, unsafe_allow_html=True)

        def safe_html(text: str) -> str:
            return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("\n", "<br>"))

        view_markup = '<div class="scroll-box">'
        for conversation in st.session_state.chat_history:
            if conversation["role"] == "assistant":
                view_markup += '<div class="lbl-advisor">Consultant Intelligence</div>'
                view_markup += f'<div class="bubble-advisor">{safe_html(conversation["content"])}</div>'
            elif conversation["role"] == "user":
                view_markup += '<div class="lbl-user">Applicant Profile</div>'
                view_markup += f'<div class="bubble-user">{safe_html(conversation["content"])}</div>'
        view_markup += '</div>'
        st.markdown(view_markup, unsafe_allow_html=True)

        execute_search = False
        student_profile_entry = ""

        with st.form(key="query_submission_form", clear_on_submit=True):
            form_text = st.text_input(
                label="Profile Specifications Input",
                placeholder="Ask AI anything or provide criteria parameters here...",
                label_visibility="collapsed"
            )
            form_submit = st.form_submit_button("Send Message to AI")

        if form_submit and form_text.strip():
            student_profile_entry = form_text
            execute_search = True

        st.markdown('<div style="color:#718096; font-size:0.75rem; margin-top:10px; margin-bottom:6px; font-weight: bold;">Instantly Populate Test Profiles:</div>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("DAAD Master's Track (Germany)", use_container_width=True):
                student_profile_entry = "I have finished BS CS with 3.7 CGPA, 2 years work experience, looking for a tuition-free Master's program in Germany."
                execute_search = True
        with col2:
            if st.button("Chinese CSC Government Grant", use_container_width=True):
                student_profile_entry = "I want a fully funded master scholarship in China for Software Engineering, GPA is 3.4."
                execute_search = True
        with col3:
            if st.button("Turkey Burslari Scholarship", use_container_width=True):
                student_profile_entry = "Looking for Turkish government scholarship for engineering studies. Completed intermediate with 88% marks."
                execute_search = True

        if execute_search and student_profile_entry and student_profile_entry.strip():
            st.session_state.chat_history.append({"role": "user", "content": student_profile_entry})
            
            matched_registry_items = search_scholarships_by_keywords(student_profile_entry, st.session_state.filter_gpa, st.session_state.filter_level)
            extracted_context = ""
            if matched_registry_items:
                extracted_context = "\n\n".join([format_scholarship_display(item) for item in matched_registry_items[:2]])

            if active_key:
                try:
                    with st.spinner("Analyzing criteria matrices..."):
                        consultant_reply = get_scholarship_ai_guidance(
                            history=st.session_state.chat_history,
                            api_key=active_key,
                            database_context=extracted_context
                        )
                    st.session_state.chat_history.append({"role": "assistant", "content": consultant_reply})
                except Exception as anomaly:
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": f"Stream Pipeline Anomaly: {str(anomaly)}"
                    })
            else:
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": "Active API Key configuration absent. Please embed a valid Groq token into the left interface terminal drawer."
                })
            st.rerun()

    # ====================================================================
    # PAGE 3: DATABASE & DEADLINES
    # ====================================================================
    elif st.session_state.menu_option == "3. Database & Deadlines":
        st.markdown("""
        <div class="portal-banner">
            <div class="tag-premium">Global Application Tracking</div>
            <h1 class="portal-title">Database & Scholarships Deadlines</h1>
            <p class="portal-subtitle">Track important submission dates, explore main database tracks, and receive alerts for urgent deadlines.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="nav-header-txt" style="font-size: 1.5rem;">Main Tracks Database</div>', unsafe_allow_html=True)
        cols = st.columns(4)
        cats = get_all_scholarship_categories()
        for i, category in enumerate(cats):
            with cols[i % 4]:
                st.markdown(f'<div class="pill-item" style="text-align: center; padding: 10px;">{category}</div>', unsafe_allow_html=True)
        
        st.divider()

        sorted_scholarships = get_scholarships_sorted_by_deadline()
        urgent_count = sum(1 for days, s in sorted_scholarships if 0 <= days <= 30)

        st.markdown(f'<div class="nav-header-txt" style="font-size: 1.5rem;">Upcoming Deadlines <span style="background:#E53E3E; color:#fff; font-size:0.8rem; font-weight:800; padding:4px 10px; border-radius:10px; margin-left:10px;">{urgent_count} URGENT</span></div>', unsafe_allow_html=True)
        st.markdown('<br>', unsafe_allow_html=True)

        for days, s in sorted_scholarships:
            status = get_deadline_status(days)
            short_name = s["scholarship_name"]
            date_label = format_deadline_display(s["deadline"])
            badge_text = status["label"]

            st.markdown(
                f'<div class="deadline-row" style="background:{status["bg"]};border-color:{status["border"]}; padding: 15px 20px; margin-bottom: 12px; box-shadow: 0 2px 4px rgba(0,0,0,0.02);">' +
                f'<div style="flex:1;min-width:0;">' +
                f'<div class="deadline-name" style="font-size: 1.1rem; max-width: 100%; color:#1A202C;">{short_name}</div>' +
                f'<div class="deadline-date-small" style="font-size: 0.9rem; margin-top: 5px; color:#718096;">{date_label} &nbsp; | &nbsp; {s["institution_or_country"]} &nbsp; | &nbsp; {s["degree_level"]}</div>' +
                f'</div>' +
                f'<div class="deadline-badge" style="background:{status["bg"]};color:{status["text_color"]};border:1px solid {status["border"]}; font-size: 0.9rem; padding: 6px 12px;">{badge_text}</div>' +
                f'</div>',
                unsafe_allow_html=True
            )


    # ====================================================================
    # PAGE 4: WEB SCRAPER (Assignment 1) 
    # ====================================================================
    elif st.session_state.menu_option == "4. University Web Scraper":
        st.markdown("""
        <div class="portal-banner">
            <h1 class="portal-title">Live Admission Requirements Scraper</h1>
            <p class="portal-subtitle">Utilizes Python Web Scraping (BeautifulSoup) to actively retrieve headings and text from University admission pages to help in criteria analysis.</p>
        </div>
        """, unsafe_allow_html=True)
        
        target_url = st.text_input("Enter University Admissions URL", "https://en.wikipedia.org/wiki/University_of_Cambridge")
        
        if st.button("Start Web Scraping", use_container_width=True):
            with st.spinner("Executing BeautifulSoup Scraper to collect live data..."):
                try:
                    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
                    res = requests.get(target_url, headers=headers, timeout=10)
                    soup = BeautifulSoup(res.content, 'html.parser')
                    headings = [h.text.strip() for h in soup.find_all(['h2', 'h3']) if h.text.strip()]
                    
                    st.success(f"Data processed successfully! Extracted {len(headings)} elements.")
                    
                    html_content = '<div class="scroll-box">'
                    for head in headings[:25]:
                        if head:
                            html_content += f'<div class="pill-item" style="background:#FFFFFF; color:#2D3748; margin-bottom:10px; border-left:3px solid #3182CE;">{head}</div>'
                    html_content += '</div>'
                    
                    st.markdown(html_content, unsafe_allow_html=True)
                    
                except Exception as e:
                    st.error(f"Scraping Error: Unable to extract from the provided URL. Make sure it is correct and publicly accessible. Details: {e}")

    # ====================================================================
    # PAGE 5: MATPLOTLIB ANALYTICS (Assignment 2)
    # ====================================================================
    elif st.session_state.menu_option == "5. Scholarship Analytics":
        st.markdown("""
        <div class="portal-banner">
            <h1 class="portal-title">Scholarship Acceptance Analytics</h1>
            <p class="portal-subtitle">Powered by Matplotlib to dynamically draw and visualize real-world acceptance probabilities from our internal scholarship database.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="header-label-sys" style="font-size: 1rem;">Acceptance Rate Trends Across Premium Programs</div>', unsafe_allow_html=True)
        
        fig, ax = plt.subplots(figsize=(10, 5))
        names = []
        rates = []
        for s in MOCK_SCHOLARSHIPS:
            if "%" in s["stats_match"] and "Rate:" in s["stats_match"]:
                try:
                    rate_str = s["stats_match"].split("Rate:")[1].split("%")[0].replace("~", "").strip()
                    rates.append(float(rate_str))
                    names.append(s["scholarship_name"][:15] + "...")
                except (ValueError, IndexError):
                    continue
            if len(rates) == 6:
                break
        
        if rates:
            colors_list = ['#3182CE', '#2B6CB0', '#2C5282', '#E53E3E', '#DD6B20', '#38B2AC', '#319795']
            bars = ax.bar(names, rates, color=colors_list[:len(names)])
            ax.set_title("Scholarship Acceptance Probability", color="#1A202C", fontsize=14, fontweight='bold', pad=20)
            ax.set_ylabel("Acceptance Rate (%)", color="#4A5568", fontsize=12, labelpad=15)
            ax.set_xlabel("Scholarship Program", color="#4A5568", fontsize=12, labelpad=15)
            
            fig.patch.set_facecolor('#F4F7F6')
            ax.set_facecolor('#FFFFFF')
            ax.tick_params(colors='#4A5568', rotation=15)
            ax.xaxis.label.set_color('#2D3748')
            ax.yaxis.label.set_color('#2D3748')
            ax.title.set_color('#1A202C')
            
            for spine in ax.spines.values():
                spine.set_edgecolor('#E2E8F0')
            
            st.pyplot(fig)
        else:
            st.warning("No valid numerical acceptance rates found in the database to plot.")