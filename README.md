# Himanshu AI Assistant 🤖

An AI-powered personal chatbot that represents Himanshu Rathore, answers questions about his professional profile, and provides information about his education, technical skills, projects, achievements, and experience.

🌐 **Live Demo:** [Himanshu AI Assistant](https://himanshu-ai-assistant-beta.vercel.app)

📂 **GitHub Repository:** [Himanshu-AI-Assistant](https://github.com/Himanshur0001/Himanshu-AI-Assistant)

## 🚀 Project Overview

Himanshu AI Assistant is a full-stack AI application built using React.js and FastAPI. It integrates a Large Language Model (LLM) through the Groq API to generate conversational responses based on structured resume information and profile context.

The application allows recruiters, interviewers, and visitors to interact with an AI assistant and learn about Himanshu's technical background and projects.

## ✨ Key Features

- **AI-Powered Conversations:** Answers natural-language questions about Himanshu.
- **Resume Parsing:** Extracts information from PDF and DOCX resumes.
- **Structured Data Extraction:** Uses Pydantic models to organize profile, education, skills, and project information.
- **Context-Aware Responses:** Uses profile context and resume data to generate relevant answers.
- **Project Information:** Explains technical projects and technologies used.
- **Professional Profile Assistance:** Provides information about achievements, leadership initiatives, and career status.
- **Live Deployment:** Accessible through a publicly hosted web application.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Frontend | React.js, JavaScript, CSS |
| Backend | Python, FastAPI |
| AI / LLM | Groq API, GPT-OSS 120B |
| Data Validation | Pydantic |
| Resume Processing | pypdf, python-docx |
| Environment Management | python-dotenv |
| Deployment | Vercel, Render |
| Version Control | Git, GitHub |

## 🏗️ System Architecture

1. The user enters a question through the React frontend.
2. The frontend sends the request to the FastAPI backend.
3. The backend combines the question with structured resume data and profile context.
4. The Groq API processes the prompt using the configured LLM.
5. The generated response is returned to the frontend and displayed to the user.

## 📁 Project Structure

```text
Himanshu-AI-Assistant/
│
├── backend/
│   └── main.py
│
├── frontend/
│   └── React application
│
├── src/
│   └── day10/
│
├── README.md
├── pyproject.toml
├── uv.lock
├── package.json
└── package-lock.json
```

## ⚙️ Local Installation & Setup

### Prerequisites

- Python 3.13
- Node.js and npm
- Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/Himanshur0001/Himanshu-AI-Assistant.git

cd Himanshu-AI-Assistant
```

### 2. Backend Setup

Install dependencies using uv:

```bash
uv sync
```

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Start the backend:

```bash
uv run uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
```

Create or configure the frontend environment variable:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Open the local application at the URL displayed by Vite, usually:

```text
http://localhost:5173
```

## 🔐 Environment Variables

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Authenticates requests to the Groq API |
| `VITE_API_URL` | Specifies the backend API base URL for the frontend |

**Security:** Never commit API keys or `.env` files to GitHub.

## 🌍 Deployment

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| Source Code | GitHub |

**Live Application:** https://himanshu-ai-assistant-beta.vercel.app

## 🎯 Project Objective

The objective of this project is to build a personalized AI assistant that makes professional profile information accessible through natural-language conversations.

It also demonstrates practical implementation of LLM integration, prompt engineering, resume parsing, structured data handling, and full-stack application deployment.

## 👨‍💻 Developer

**Himanshu Rathore**

Software and AI Engineer | B.Tech – Artificial Intelligence & Data Science

- GitHub: [Himanshur0001](https://github.com/Himanshur0001)
- Project: [Himanshu AI Assistant](https://himanshu-ai-assistant-beta.vercel.app)

---

⭐ If you find this project interesting, consider giving the repository a star!
