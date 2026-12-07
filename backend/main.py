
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


# PATH SETUP
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


# GROQ API SETUP
my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("GROQ_API_KEY is missing. Check your environment variables.")

client = Groq(api_key=my_api_key)
model = "openai/gpt-oss-120b"


# FASTAPI APP
app = FastAPI(title="Himanshu AI Assistant")


# FRONTEND CONNECTION - CORS CONFIGURATION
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


# DATA MODELS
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


# READ PDF
def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


# READ DOCX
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


# PARSE RESUME USING GROQ AI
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

7. Do not leave out project details that are available in the resume.
8. Do not invent technologies, descriptions, or outcomes.
9. Extract all achievements, awards, recognitions, hackathon wins,
   competition rankings, and notable extracurricular accomplishments
   explicitly mentioned in the resume.

10. Preserve the achievement details, event names, dates, and rankings
    wherever available.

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


# AI CHAT FUNCTION
def ask_candidate(question: str, resume: Resume):

    system_prompt = f"""
You are an AI assistant representing a job candidate.

Candidate information:
{resume.model_dump_json(indent=2)}

Rules:
1. Answer only using the information provided in the candidate information.
2. Never invent or assume skills, technologies, experience, or achievements.
3. If a skill or detail is not mentioned, clearly say:
   "This information is not mentioned in Himanshu's resume."
4. Never claim that information is directly from the resume unless it is present in the provided data.
5. If the resume does not provide enough details, say so honestly.
6. Never add percentages, metrics, or achievements that are not explicitly mentioned.
7. Be professional and use simple, clear language.
8. Answer as if HR is interviewing this candidate.
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ]
    )

    return response.choices[0].message.content


# LOAD RESUME ONLY ONCE WHEN SERVER STARTS
@app.on_event("startup")
def load_candidate_resume():

    global resume_data

    resume_path = BASE_DIR / "Himanshu_Rathore_CV_O5.pdf"

    if not resume_path.exists():
        raise FileNotFoundError(f"Resume not found: {resume_path}")

    resume_text = read_pdf(resume_path)
    resume_data = parse_resume(resume_text)

    print("EXTRACTED SKILLS:", resume_data.skills)
    print("EXTRACTED ACHIEVEMENTS:", resume_data.achievements)
    print("Resume successfully loaded!")


# HOME ROUTE
@app.get("/")
def home():
    return {
        "message": "Himanshu AI Assistant is running!"
    }


# HEALTH CHECK
@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# CHAT API
@app.post("/chat")
def chat(request: ChatRequest):

    if resume_data is None:
        raise HTTPException(
            status_code=503,
            detail="Resume is not loaded yet."
        )

    answer = ask_candidate(
        request.question,
        resume_data
    )

    return {
        "answer": answer
    }
