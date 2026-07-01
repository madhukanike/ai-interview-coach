<div align="center">

<img src="https://img.shields.io/badge/AI%20Interview%20Coach-v2.0-7c5cfc?style=for-the-badge" alt="AI Interview Coach"/>

# 🎯 AI Interview Coach

### A full-stack AI-powered interview preparation platform that reads your resume, understands the job you want, and gives you a real mock interview experience — with instant feedback on every answer.

<br/>

[![Python](https://img.shields.io/badge/Python_3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask_3.0-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Groq](https://img.shields.io/badge/Groq_API-F55036?style=for-the-badge&logo=groq&logoColor=white)](https://groq.com)
[![LLaMA](https://img.shields.io/badge/LLaMA_3.3_70B-0467DF?style=for-the-badge)](https://groq.com)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)

<br/>

**[🌐 Live Demo](https://ai-interview-coach.onrender.com)** &nbsp;|&nbsp; **[📹 Demo Video](#)** &nbsp;|&nbsp; **[🐛 Report Bug](https://github.com/madhukanike/ai-interview-coach/issues)** &nbsp;|&nbsp; **[💼 LinkedIn](https://linkedin.com/in/madhukanike)**

<br/>

</div>

---

## 🚀 The Problem This Solves

Most interview prep tools give you the **same 50 generic questions** every candidate gets. They don't know your projects. They don't know what role you're targeting. They give zero real feedback on your answers.

**AI Interview Coach fixes this.** It reads your actual resume and the exact job description you're applying for, creates a fully personalized mock interview, evaluates every answer with AI, and tells you exactly what to improve.

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 📊 ATS Resume Analyzer
- Parses PDF, DOCX, and TXT resumes
- Extracts 100+ technical skills intelligently
- Computes ATS match score (0–100%)
- Shows matched vs missing skills
- Tells you exactly what to add before applying

</td>
<td width="50%">

### 🤖 AI Question Generator
- Powered by **Groq API + LLaMA 3.3 70B**
- Questions based on YOUR projects & experience
- 5 modes: Full, Technical, HR, Behavioral, DSA
- 3 difficulty levels: Fresher, Mid-Level, Senior
- Zero generic questions — 100% personalized

</td>
</tr>
<tr>
<td width="50%">

### 🎤 Real-Time Answer Evaluation
- Answer by **voice** or **typing**
- Score out of 10 per answer
- Specific strengths in your answer
- Actionable improvement points
- Ideal reference answer shown

</td>
<td width="50%">

### 🗣️ Speech Analysis Engine
- Words per minute (WPM) tracking
- Filler word detection (um, uh, like...)
- Clarity score (0–10)
- Confidence level analysis
- Personalized delivery tips

</td>
</tr>
<tr>
<td width="50%">

### 😊 Facial Emotion Detection
- Optional live camera monitoring
- Detects: confident, focused, nervous, happy
- Emotion logged throughout interview
- Included in final performance report
- Gives insight into interview body language

</td>
<td width="50%">

### 📈 History & Progress Tracking
- Every session saved to SQLite database
- Progress charts across multiple sessions
- Full Q&A review for each session
- Score trend visualization
- Track improvement over time

</td>
</tr>
</table>

---

## 🛠️ Tech Stack

```
┌─────────────────────────────────────────────────────────┐
│                    AI INTERVIEW COACH                    │
├─────────────────┬───────────────────────────────────────┤
│ AI / LLM        │ Groq API · LLaMA 3.3 70B Versatile   │
│ Backend         │ Python 3.10+ · Flask 3.0              │
│ Resume Parsing  │ pypdf · pdfplumber · python-docx      │
│ Speech Analysis │ Web Speech API · Custom NLP Pipeline  │
│ Emotion         │ Canvas API · Brightness Heuristics    │
│ Database        │ SQLite · Custom ORM                   │
│ Frontend        │ HTML5 · CSS3 · Vanilla JavaScript     │
│ Deployment      │ Render.com · Gunicorn                 │
└─────────────────┴───────────────────────────────────────┘
```

---

## 📁 Project Structure

```
ai-interview-coach/
│
├── 📄 app.py                      # Flask app + all REST API routes
│
├── 📁 utils/
│   ├── 🔍 parser.py               # Resume & JD parsing (PDF/DOCX/TXT)
│   ├── 📊 ats.py                  # ATS scoring algorithm
│   ├── 🤖 groq_ai.py              # Groq LLaMA — question gen + evaluation
│   ├── 🗃️ database.py             # SQLite session history management
│   └── 🎙️ speech_analysis.py     # WPM, fillers, clarity, confidence
│
├── 📁 templates/
│   ├── 🏠 index.html              # Main interview app (single page)
│   └── 📈 history.html            # Progress tracking dashboard
│
├── 📁 static/
│   ├── 🎨 css/style.css           # Dark theme design system
│   └── ⚡ js/app.js               # Camera, speech, API calls
│
├── 📋 requirements.txt
├── 🚀 Procfile                    # Render/Heroku deployment
├── ⚙️ render.yaml                 # Render configuration
└── 📖 README.md
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/analyze` | Parse resume + JD → ATS score + skill gap |
| `POST` | `/generate-questions` | Generate personalized AI questions |
| `POST` | `/evaluate-answer` | Evaluate answer → detailed AI feedback |
| `POST` | `/log-emotion` | Log facial emotion during interview |
| `POST` | `/final-report` | Generate comprehensive performance report |
| `GET` | `/api/history` | Fetch all past interview sessions |
| `GET` | `/api/history/<id>` | Get session with full Q&A review |
| `GET` | `/api/progress` | Score progression data for chart |
| `DELETE` | `/api/history/<id>` | Delete a session |

---

## ⚡ Quick Start

### Prerequisites
- Python 3.10+
- Free Groq API key → [console.groq.com](https://console.groq.com)
- Chrome or Edge browser (for voice features)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/madhukanike/ai-interview-coach.git
cd ai-interview-coach

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your Groq API key
echo "GROQ_API_KEY=your_key_here" > .env

# 5. Run
python app.py
```

Open **http://localhost:5000** in Chrome or Edge.

---

## 📖 How to Use

```
Step 1 → Upload Resume       (PDF, DOCX, or TXT)
Step 2 → Paste Job Description
Step 3 → Select Mode         (Full / Technical / HR / Behavioral / DSA)
Step 4 → Select Difficulty   (Fresher / Mid-Level / Senior)
Step 5 → Click Analyze Now   → Get ATS score + skill gap
Step 6 → Click Start Interview
Step 7 → Answer 8 questions  (voice or typing)
Step 8 → Get detailed report → strengths, gaps, roadmap, tips
Step 9 → Visit /history      → track progress over time
```

---

## 🆚 How It Compares

| Feature | Generic Tools | AI Interview Coach |
|---------|:---:|:---:|
| Personalized questions | ❌ | ✅ |
| ATS resume analysis | ❌ | ✅ |
| Real AI feedback per answer | ❌ | ✅ |
| Speech analysis | ❌ | ✅ |
| Emotion detection | ❌ | ✅ |
| Interview history | ❌ | ✅ |
| Multiple interview modes | ❌ | ✅ |
| Progress tracking | ❌ | ✅ |
| Free to use | ✅ | ✅ |

---

## 💡 Skills Demonstrated

| Category | Skills |
|----------|--------|
| **LLM Integration** | Groq API, prompt engineering, structured JSON outputs, LLaMA 3.3 70B |
| **NLP** | Resume parsing, skill extraction, ATS scoring, filler word detection |
| **Full Stack** | Flask REST API, SQLite, Vanilla JS, responsive dark-theme UI |
| **Speech/Vision** | Web Speech API, Canvas-based real-time video analysis |
| **Database** | SQLite schema design, session management, progress tracking |
| **Deployment** | Render.com, Gunicorn, environment management |

---

## 🗺️ Roadmap

- [x] ATS resume analyzer
- [x] AI question generation with Groq
- [x] Voice + text answer input
- [x] Per-answer AI feedback
- [x] Speech analysis (WPM, fillers, clarity)
- [x] Facial emotion detection
- [x] Interview history + progress tracking
- [x] Multiple modes and difficulty levels
- [ ] User authentication (login/signup)
- [ ] Resume builder with AI suggestions
- [ ] Company-specific question packs (TCS, Infosys, Amazon)
- [ ] Mobile app (React Native)

---

## 👨‍💻 About the Developer

<table>
<tr>
<td>

**Kanike Madhu**
B.Tech CSE (AI & ML) — 2025 Graduate
Nalla Narasimha Reddy Engineering College, Hyderabad

I built this to solve a real problem I faced during my own job search — generic tools that know nothing about you or the role you want.

**Open to:** AI/ML Engineer · Data Scientist · Full Stack Developer roles

</td>
</tr>
</table>

📧 mkanike90@gmail.com
💼 [linkedin.com/in/madhukanike](https://linkedin.com/in/madhukanike)
🐙 [github.com/madhukanike](https://github.com/madhukanike)

---

## ⭐ Support

If this project helped you or impressed you — **give it a star!** It helps other developers find it.

---

<div align="center">

**Built with Python · Groq AI · LLaMA 3.3 70B · Flask · SQLite**

*Making interview preparation smarter, one resume at a time.*

</div>
