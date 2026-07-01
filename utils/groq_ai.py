import os
import json
import re
from groq import Groq

GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')
client = Groq(api_key=GROQ_API_KEY)
MODEL = 'llama-3.3-70b-versatile'

# ── Interview mode configs ─────────────────────────────────────────────────
MODES = {
    'full':       {'label': 'Full Interview',     'categories': ['technical', 'behavioral', 'hr'],        'n': 8},
    'technical':  {'label': 'Technical Round',    'categories': ['technical'],                             'n': 8},
    'hr':         {'label': 'HR Round',           'categories': ['hr', 'behavioral'],                     'n': 6},
    'behavioral': {'label': 'Behavioral Round',   'categories': ['behavioral'],                            'n': 6},
    'dsa':        {'label': 'DSA Round',          'categories': ['dsa'],                                  'n': 6},
}

DIFFICULTY_PROMPTS = {
    'fresher':    'FRESHER / entry-level (0-1 years). Focus on concepts, college projects, internships. Beginner to intermediate only.',
    'mid':        'MID-LEVEL (2-4 years). Mix of concepts and real-world experience.',
    'senior':     'SENIOR (5+ years). Deep technical knowledge, system design, leadership.',
}


def _call(prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=2048,
    )
    return response.choices[0].message.content.strip()


def _extract_json(text: str):
    clean = re.sub(r'```(?:json)?', '', text).replace('```', '').strip()
    # Find first [ or { and last ] or }
    start = min((text.find('[') if '[' in text else 9999),
                (text.find('{') if '{' in text else 9999))
    if '[' in text and text.find('[') < text.find('{'):
        end = text.rfind(']') + 1
        return json.loads(text[text.find('['):end])
    elif '{' in text:
        end = text.rfind('}') + 1
        return json.loads(text[text.find('{'):end])
    return json.loads(clean)


def generate_questions(resume_text: str, jd_text: str,
                       num_questions: int = 8,
                       categories: list = None,
                       mode: str = 'full',
                       difficulty: str = 'fresher') -> list:

    categories = categories or MODES.get(mode, MODES['full'])['categories']
    cat_str = ', '.join(categories)
    diff_str = DIFFICULTY_PROMPTS.get(difficulty, DIFFICULTY_PROMPTS['fresher'])

    dsa_extra = ''
    if 'dsa' in categories:
        dsa_extra = '''
For DSA questions, ask about:
- Arrays, Strings, HashMaps, Two Pointer
- Basic sorting/searching algorithms
- Simple dynamic programming (for fresher)
- Time and space complexity
- Ask to explain approach, NOT write code
'''

    prompt = f"""
You are an expert technical interviewer at a top tech company.

Generate {num_questions} interview questions for a {diff_str}

Categories to cover: {cat_str}
{dsa_extra}

RESUME:
{resume_text[:2500]}

JOB DESCRIPTION:
{jd_text[:1500]}

Rules:
- Make questions specific to the candidate's resume and JD
- Do NOT ask about things not in their resume
- Keep difficulty appropriate for the level specified
- Each question should be clearly answerable in 2-3 minutes

Return ONLY a valid JSON array, no explanation:
[
  {{
    "id": 1,
    "question": "Explain how you used Python in your Customer Churn project.",
    "category": "technical",
    "hint": "Interviewer looks for: specific libraries used, challenges faced, results achieved."
  }}
]
"""
    raw = _call(prompt)
    try:
        questions = _extract_json(raw)
        for i, q in enumerate(questions):
            q['id'] = i + 1
        return questions[:num_questions]
    except Exception:
        return _fallback_questions(num_questions, categories)


def _fallback_questions(n: int, categories: list = None) -> list:
    all_q = [
        {"id": 1, "question": "Tell me about yourself and your technical background.", "category": "hr", "hint": "Look for: clarity, relevance, confidence."},
        {"id": 2, "question": "Explain one of your projects in detail — what problem it solved and how.", "category": "technical", "hint": "Look for: problem understanding, tech choices, results."},
        {"id": 3, "question": "What is the difference between supervised and unsupervised learning?", "category": "technical", "hint": "Look for: definitions, examples like classification vs clustering."},
        {"id": 4, "question": "Describe a situation where you had to learn something quickly.", "category": "behavioral", "hint": "Look for: STAR format, adaptability, initiative."},
        {"id": 5, "question": "What are your strengths and how do they help in this role?", "category": "hr", "hint": "Look for: self-awareness, relevance to role."},
        {"id": 6, "question": "How do you approach debugging a problem in your code?", "category": "technical", "hint": "Look for: systematic approach, tools used, patience."},
        {"id": 7, "question": "Explain the difference between a list and a dictionary in Python.", "category": "dsa", "hint": "Look for: data structure knowledge, use cases."},
        {"id": 8, "question": "Where do you see yourself in 2 years?", "category": "hr", "hint": "Look for: ambition, alignment with company, clarity."},
    ]
    if categories:
        filtered = [q for q in all_q if q['category'] in categories]
        if filtered:
            return (filtered * 3)[:n]
    return all_q[:n]


def evaluate_answer(question: str, answer: str, category: str,
                    jd_text: str, speech_data: dict = None) -> dict:

    speech_context = ''
    if speech_data and speech_data.get('word_count', 0) > 0:
        speech_context = f"""
Speech Analysis (already computed — do NOT re-score this):
- Words spoken: {speech_data['word_count']}
- Pace: {speech_data['pace_label']} ({speech_data['wpm']} WPM)
- Filler words: {speech_data['total_fillers']}
- Clarity score: {speech_data['clarity_score']}/10
"""

    prompt = f"""
You are a strict but fair interview evaluator. Evaluate this candidate's answer.

Question ({category}): {question}
Candidate's Answer: {answer}
{speech_context}
Job Context: {jd_text[:400]}

Return ONLY valid JSON, no markdown:
{{
  "score": <integer 1-10>,
  "communication_score": <integer 1-10>,
  "strengths": ["specific point 1", "specific point 2"],
  "improvements": ["specific actionable point 1", "specific actionable point 2"],
  "ideal_answer": "A concise 2-3 sentence model answer.",
  "verdict": "Strong"
}}

verdict must be exactly one of: Strong, Good, Average, Needs Work
Be specific — reference the actual answer content in feedback.
"""
    raw = _call(prompt)
    try:
        result = _extract_json(raw)
        # Attach speech tips if available
        if speech_data and speech_data.get('tips'):
            result['speech_tips'] = speech_data['tips']
        return result
    except Exception:
        return {
            "score": 5, "communication_score": 5,
            "strengths": ["Answer recorded."],
            "improvements": ["Try to be more specific with examples."],
            "ideal_answer": "N/A", "verdict": "Average",
            "speech_tips": speech_data.get('tips', []) if speech_data else []
        }


def generate_full_report(answers: list, ats_score: int, missing_skills: list,
                         jd_text: str, resume_text: str,
                         emotion_summary: list = None) -> dict:

    qa_summary = ''
    total_score = 0
    total_comm = 0
    for item in answers:
        fb = item.get('feedback', {})
        score = fb.get('score', 5)
        comm = fb.get('communication_score', 5)
        total_score += score
        total_comm += comm
        qa_summary += f"\nQ ({item['category']}): {item['question']}\nA: {item['answer'][:200]}\nScore: {score}/10 | Verdict: {fb.get('verdict','N/A')}\n"

    avg_score = round(total_score / len(answers)) if answers else 0
    avg_comm = round(total_comm / len(answers)) if answers else 0

    emotion_context = ''
    if emotion_summary:
        top = sorted(emotion_summary, key=lambda x: x['count'], reverse=True)[:3]
        emotion_context = 'Facial emotions detected: ' + ', '.join([e['emotion'] + ' (' + str(e['count']) + ' times)' for e in top])

    prompt = f"""
You are a senior hiring manager. Generate a comprehensive interview performance report.

ATS Score: {ats_score}/100
Average Answer Score: {avg_score}/10
Average Communication: {avg_comm}/10
Missing Skills: {', '.join(missing_skills[:8]) if missing_skills else 'None'}
{emotion_context}

Interview Summary:
{qa_summary[:2500]}

Return ONLY valid JSON:
{{
  "overall_rating": "Good",
  "hire_recommendation": "Yes",
  "overall_score": 72,
  "summary": "2-3 sentence honest assessment of the candidate.",
  "top_strengths": ["strength 1", "strength 2", "strength 3"],
  "critical_gaps": ["gap 1", "gap 2", "gap 3"],
  "learning_roadmap": [
    {{"skill": "NumPy", "why": "Required for ML role", "resource": "NumPy official docs + Kaggle micro-course"}}
  ],
  "interview_tips": ["tip 1", "tip 2", "tip 3"],
  "emotion_insight": "One sentence about confidence based on facial data (or empty string if no data)"
}}

overall_rating: Excellent / Good / Average / Below Average
hire_recommendation: Strong Yes / Yes / Maybe / No
"""
    raw = _call(prompt)
    try:
        report = _extract_json(raw)
        report['ats_score'] = ats_score
        report['avg_answer_score'] = avg_score
        report['avg_comm_score'] = avg_comm
        report['total_questions'] = len(answers)
        return report
    except Exception:
        return {
            "overall_rating": "Average", "hire_recommendation": "Maybe",
            "overall_score": avg_score * 10, "summary": "Interview completed.",
            "top_strengths": [], "critical_gaps": missing_skills[:3],
            "learning_roadmap": [], "interview_tips": [], "emotion_insight": "",
            "ats_score": ats_score, "avg_answer_score": avg_score,
            "avg_comm_score": avg_comm, "total_questions": len(answers)
        }
