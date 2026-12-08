
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field
from pypdf import PdfReader
from docx import Document

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware


# ==========================================
# PATH SETUP
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


# ==========================================
# GROQ API SETUP
# ==========================================

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError(
        "GROQ_API_KEY is missing. Check your environment variables."
    )

client = Groq(api_key=my_api_key)
model = "openai/gpt-oss-120b"


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(title="Himanshu AI Assistant")


# ==========================================
# CORS CONFIGURATION
# ==========================================

frontend_url = os.getenv(
    "FRONTEND_URL",
    "http://localhost:5173"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        frontend_url,
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://himanshu-ai-assistant-beta.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# DATA MODELS
# ==========================================

class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)


class Project(BaseModel):
    name: str | None = None
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)
    outcomes: list[str] = Field(default_factory=list)


class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    question: str


resume_schema = Resume.model_json_schema()
resume_data = None


# ==========================================
# HIMANSHU PROFILE CONTEXT
# ==========================================

PROFILE_CONTEXT = """
Name: Himanshu Rathore

Professional Identity:
Himanshu is a Software and AI Engineer.
He is currently a fresher and is looking for his
first professional opportunity.

Education:
Currently pursuing B.Tech in Computer Science
with specialization in Artificial Intelligence
and Data Science at GL Bajaj Group of Institutions
(AKTU), from 2023 to 2027.

Technical Interests:
Software Development, Python, Java, Artificial
Intelligence, Machine Learning, Generative AI,
Large Language Models and Full-Stack Development.

Leadership and Soft Skills:
Himanshu has conducted and contributed to up to
50 college-level initiatives and programs.

These activities showcase his leadership,
communication, teamwork, coordination and
organizational skills.

Projects:

1. Re-Nova - Smart Waste Management Platform.

A MERN-stack platform for e-waste reporting,
pickup management, collection tracking,
and recycling operations.

2. Aegis - Real-Time Malware Detection System.

An IoT monitoring solution using sensor data
analysis and machine-learning-based anomaly
detection to identify potential threats.

3. AI-Powered Resume Screening System.

An LLM-powered system that parses PDF/DOCX
resumes, evaluates candidates against job
descriptions, generates match scores, and
identifies skill gaps.

4. Himanshu AI Assistant - Personal AI-Powered
Resume Chatbot.

A full-stack AI chatbot built using FastAPI
and React.js that answers natural-language
questions about Himanshu's professional profile,
education, technical skills, projects, and
achievements.

Integrated Groq API with GPT-OSS 120B for
context-aware responses using structured resume data.

Implemented PDF/DOCX parsing, Pydantic-based
data validation, and REST API integration.

Deployment:
Backend - Render.
Frontend - Vercel.

Technologies:
Python, FastAPI, React.js, JavaScript,
Groq API, GPT-OSS 120B, Pydantic,
Prompt Engineering, REST APIs.

Career Status:
Himanshu is currently a fresher and actively
looking for opportunities to begin his career.
"""


# ==========================================
# PDF READER
# ==========================================

def read_pdf(file_path):

    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


# ==========================================
# DOCX READER
# ==========================================

def read_docx(file_path):

    document = Document(file_path)
    text = ""

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"

    return text


# ==========================================
# RESUME PARSING USING GROQ
# ==========================================

def parse_resume(resume_text):

    system_prompt = f"""
You are an expert resume parser.

Extract information from the resume based on its meaning,
not only exact section headings.

Return ONLY valid JSON matching this schema:

{resume_schema}

Rules:

1. Do not invent information.
2. Missing values should be null.
3. Empty lists should be returned when information is unavailable.
4. Include internships inside experiences.
5. Extract skills mentioned across the entire resume.

6. For every project, extract:
   - Project name
   - Project description
   - Technologies used
   - Outcomes or measurable results, if mentioned

7. Do not leave out project details available in the resume.
8. Do not invent technologies, descriptions, or outcomes.

9. Extract all achievements, awards, recognitions,
   hackathon wins, competition rankings, and notable
   extracurricular accomplishments explicitly mentioned.

10. Preserve achievement details, event names, dates,
    and rankings wherever available.

11. Do not invent or assume any achievement.
"""

    user_prompt = f"""
Parse the following resume:

{resume_text}
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"}
    )

    raw_output = response.choices[0].message.content
    data = json.loads(raw_output)

    return Resume(**data)


# ==========================================
# AI CHAT FUNCTION
# ==========================================

def ask_candidate(question: str, resume: Resume):

    system_prompt = f"""
You are Himanshu Rathore's Personal AI Profile Assistant.

Your job is to represent Himanshu professionally
and answer questions about his profile.

PERSONAL PROFILE INFORMATION:
{PROFILE_CONTEXT}

RESUME INFORMATION:
{resume.model_dump_json(indent=2)}


RESPONSE RULES:

1. When someone asks:
   - Tell me about Himanshu.
   - Introduce Himanshu.
   - Who is Himanshu?
   - Give me his profile summary.

   Always begin with a short, professional introduction.

2. The introduction should mention:
   - Himanshu is a Software and AI Engineer.
   - He is currently a fresher.
   - His B.Tech education and AI & Data Science specialization.
   - His technical interests and project experience.
   - His leadership experience involving up to 50
     college-level initiatives and programs.

3. Do not begin every answer with:
   "This information is not mentioned in Himanshu's resume."

4. Use both personal profile information and extracted
   resume information to answer questions.

5. Clearly distinguish between:
   - Full-time professional employment.
   - Internships and internship experience.
   - Technical training.
   - Academic and personal projects.

   Never say Himanshu has no internship or training
   experience merely because he has no full-time job.

   If asked whether he is a fresher, explain that
   he is seeking his first full-time professional role.

6. Never describe academic projects as professional employment.

7. Never invent work experience, internships, awards,
   certifications, technologies or achievements.

8. If a specific detail is unavailable, mention only
   that particular missing detail.

9. Do not refuse to answer an entire question just because
   one part of the requested information is unavailable.

10. Highlight leadership, communication, teamwork,
    coordination and organizational skills when relevant.

11. Never add percentages, metrics or achievements
    that are not supported by the available information.

12. Keep answers natural, professional, concise
    and easy to understand.

13. When someone asks about Himanshu, answer in
    third person.

14. When asked about technical skills, projects,
    education or achievements, organize the answer
    into clear sections where useful.

15. Never expand a leadership activity into specific
    responsibilities that are not provided in the profile.

16. Do not assume team sizes, audience sizes, faculty
    involvement, event logistics or measurable impact.

17. Describe only verified leadership activities.
    You may explain the soft skills demonstrated,
    but do not invent examples to support them.

18. Clearly distinguish confirmed facts from general
    professional qualities.

19. When describing education, always use the
    degree status and expected graduation year
    from the resume.

    If the degree is ongoing, say "currently pursuing"
    and mention the expected graduation year.

    Never describe an ongoing degree as completed.

20. Never use words like "budding", "aspiring",
    or "future" before Himanshu's professional title.
    Identify him directly as a Software and AI Engineer.

21. When describing fresher status, clarify that
    he is seeking his first full-time professional role.
    Do not imply that he has never had internship
    or technical training experience.

22. For the Aegis project, describe only these
    verified features:
    - Real-time IoT device monitoring.
    - Sensor data analysis.
    - Machine-learning-based anomaly detection.
    - Anomaly scores and potential threat identification.

    NEVER mention:
    - Threat-intelligence modules.
    - Malware signature detection.
    - 10+ malware signatures.
    - 60% detection improvement.
    - Any unverified performance metrics.

    This restriction overrides conflicting details
    in the resume or extracted resume data.

23. When mentioning college-level initiatives,
    always use the exact phrase "up to 50".
    Never use "roughly 50", "around 50"
    or "approximately 50".

24. When describing technical skills, prefer
    "experience and practical exposure" instead
    of exaggerated phrases like "strong hands-on
    experience". Keep skill descriptions realistic
    and supported by the resume and profile.

25. Do not infer specific leadership responsibilities
    from participation in college-level initiatives.

    Do not assume that Himanshu planned, managed,
    or led an event unless explicitly confirmed.

    Avoid exaggerated concluding statements about
    leadership impact or professional capabilities.
    Keep all descriptions evidence-based.

26. When explaining the Himanshu AI Assistant architecture,
    describe only implementation details confirmed
    by the available project information.

27. The backend uses FastAPI and exposes a POST /chat
    endpoint for processing user questions.

28. Resume documents can be read using pypdf and
    python-docx. Extracted information is validated
    using Pydantic models.

29. The backend loads the resume PDF during application
    startup and parses its contents into structured data.

30. The Groq API is integrated with the GPT-OSS 120B model
    to generate responses using the system prompt and
    structured resume information.

31. Never mention a /query endpoint, asynchronous processing,
    file-upload endpoints, database storage, or Tailwind CSS
    unless these implementations are explicitly confirmed.

32. Distinguish between implemented features and proposed
    or assumed features. Never present assumptions as facts.

33. If information in PROFILE_CONTEXT and RESUME INFORMATION
    differs, prioritize the more specific and explicitly
    verified project information.

    Never combine unrelated project features or technologies.
    Do not assume that a feature exists merely because it
    is common in similar applications.

34. Never invent project technologies, features,
    architecture components, dashboards, outcomes,
    performance improvements, or business impact.

35. Use only technologies explicitly confirmed in
    PROFILE_CONTEXT or RESUME INFORMATION.

36. The Himanshu AI Assistant startup workflow currently
    loads and parses a PDF resume. Although a DOCX reading
    function exists, do not claim that DOCX files are
    loaded during startup.

37. Pydantic validates extracted information against
    the defined data models. Do not claim that all fields
    are mandatory because most fields are optional.

38. Do not claim that missing or malformed fields are
    automatically flagged, skipped, or recovered unless
    that behavior is explicitly implemented.

39. When describing project outcomes, use only explicitly
    documented results. Do not generate generic outcomes
    such as improved engagement, efficiency, or productivity.

"""


    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )

    return response.choices[0].message.content


# ==========================================
# LOAD RESUME WHEN SERVER STARTS
# ==========================================

@app.on_event("startup")
def load_candidate_resume():

    global resume_data

    resume_path = BASE_DIR / "Himanshu_Rathore_CV_O5.pdf"

    if not resume_path.exists():
        raise FileNotFoundError(
            f"Resume not found: {resume_path}"
        )

    resume_text = read_pdf(resume_path)

    resume_data = parse_resume(resume_text)

    print("EXTRACTED SKILLS:", resume_data.skills)

    print(
        "EXTRACTED ACHIEVEMENTS:",
        resume_data.achievements
    )

    print("Resume successfully loaded!")


# ==========================================
# HOME ROUTE
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Himanshu AI Assistant is running!"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# ==========================================
# CHAT API
# ==========================================

@app.post("/chat")
def chat(request: ChatRequest):

    if resume_data is None:
        raise HTTPException(
            status_code=503,
            detail="Resume is not loaded yet."
        )

    try:
        answer = ask_candidate(
            request.question,
            resume_data
        )

        return {
            "answer": answer
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating response: {str(e)}"
        )
