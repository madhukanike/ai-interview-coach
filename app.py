from flask import Flask, render_template, request, jsonify
import os
import json

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from utils.parser import parse_resume, parse_jd
from utils.ats import compute_ats_score
from utils.groq_ai import generate_questions, evaluate_answer, generate_full_report, MODES
from utils.database import (init_db, create_session, save_answer, save_emotion_log,
                             finalize_session, get_all_sessions, get_session_detail,
                             get_progress_data, delete_session)
from utils.speech_analysis import analyze_speech

app = Flask(__name__)
app.secret_key = 'interviewcoach-secret-2024'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
init_db()

# ── File-based current session storage ────────────────────────────────────
DATA_FILE = 'uploads/session_data.json'

def save_data(data: dict):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)

def load_data() -> dict:
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def clear_data():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)


# ══ ROUTES ════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    clear_data()
    return render_template('index.html')


@app.route('/history')
def history():
    return render_template('history.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        resume_file = request.files.get('resume')
        jd_text = request.form.get('jd_text', '').strip()
        mode = request.form.get('mode', 'full')
        difficulty = request.form.get('difficulty', 'fresher')

        if not resume_file or not jd_text:
            return jsonify({'error': 'Resume file and JD text are required.'}), 400

        resume_path = os.path.join(app.config['UPLOAD_FOLDER'], resume_file.filename)
        resume_file.save(resume_path)

        resume_data = parse_resume(resume_path)
        jd_data = parse_jd(jd_text)
        ats_result = compute_ats_score(resume_data, jd_data)

        # Create DB session
        db_session_id = create_session(
            candidate=resume_data.get('name', 'Candidate'),
            job_title=jd_data.get('title', 'Position'),
            ats_score=ats_result['score'],
            mode=mode
        )

        save_data({
            'resume_text': resume_data['raw_text'],
            'jd_text': jd_text,
            'resume_skills': resume_data['skills'],
            'jd_skills': jd_data['skills'],
            'ats_score': ats_result['score'],
            'missing_skills': ats_result['missing'],
            'answers': [],
            'mode': mode,
            'difficulty': difficulty,
            'db_session_id': db_session_id,
            'candidate': resume_data.get('name', 'Candidate'),
            'job_title': jd_data.get('title', 'Position'),
            'emotion_log': [],
        })

        return jsonify({
            'ats_score': ats_result['score'],
            'matched_skills': ats_result['matched'],
            'missing_skills': ats_result['missing'],
            'candidate_name': resume_data.get('name', 'Candidate'),
            'job_title': jd_data.get('title', 'Position'),
            'mode': mode,
            'difficulty': difficulty,
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/generate-questions', methods=['POST'])
def generate_interview_questions():
    try:
        data_store = load_data()
        resume_text = data_store.get('resume_text', '')
        jd_text = data_store.get('jd_text', '')
        mode = data_store.get('mode', 'full')
        difficulty = data_store.get('difficulty', 'fresher')

        if not resume_text or not jd_text:
            return jsonify({'error': 'Please complete the ATS analysis first.'}), 400

        body = request.get_json() or {}
        mode = body.get('mode', mode)
        difficulty = body.get('difficulty', difficulty)

        mode_cfg = MODES.get(mode, MODES['full'])
        questions = generate_questions(
            resume_text, jd_text,
            num_questions=mode_cfg['n'],
            categories=mode_cfg['categories'],
            mode=mode,
            difficulty=difficulty
        )

        data_store['questions'] = questions
        data_store['answers'] = []
        data_store['mode'] = mode
        data_store['difficulty'] = difficulty
        save_data(data_store)

        return jsonify({'questions': questions, 'mode_label': mode_cfg['label']})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/evaluate-answer', methods=['POST'])
def evaluate_single_answer():
    try:
        body = request.get_json()
        question = body.get('question', '')
        answer = body.get('answer', '')
        category = body.get('category', 'general')
        q_index = body.get('q_index', 0)
        duration = body.get('duration_seconds', 60.0)
        input_mode = body.get('input_mode', 'text')  # 'voice' or 'text'

        if not answer.strip():
            return jsonify({'error': 'Answer cannot be empty.'}), 400

        data_store = load_data()
        jd_text = data_store.get('jd_text', '')
        db_session_id = data_store.get('db_session_id')

        # Speech analysis (only for voice answers)
        speech_data = None
        if input_mode == 'voice':
            speech_data = analyze_speech(answer, duration_seconds=duration)

        feedback = evaluate_answer(question, answer, category, jd_text, speech_data)

        # Save to DB
        if db_session_id:
            save_answer(db_session_id, q_index, question, category, answer, feedback)

        answers = data_store.get('answers', [])
        answers.append({
            'q_index': q_index, 'question': question,
            'answer': answer, 'category': category,
            'feedback': feedback, 'speech': speech_data,
        })
        data_store['answers'] = answers
        save_data(data_store)

        return jsonify({'feedback': feedback, 'speech': speech_data})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/log-emotion', methods=['POST'])
def log_emotion():
    """Receive emotion data from frontend facial detection."""
    try:
        body = request.get_json()
        emotion = body.get('emotion', 'neutral')
        confidence = body.get('confidence', 0.0)

        data_store = load_data()
        db_session_id = data_store.get('db_session_id')

        if db_session_id:
            save_emotion_log(db_session_id, emotion, confidence)

        # Keep running log in file too
        elog = data_store.get('emotion_log', [])
        elog.append({'emotion': emotion, 'confidence': confidence})
        data_store['emotion_log'] = elog[-50:]  # keep last 50
        save_data(data_store)

        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/final-report', methods=['POST'])
def final_report():
    try:
        data_store = load_data()
        answers = data_store.get('answers', [])
        ats_score = data_store.get('ats_score', 0)
        missing_skills = data_store.get('missing_skills', [])
        jd_text = data_store.get('jd_text', '')
        resume_text = data_store.get('resume_text', '')
        db_session_id = data_store.get('db_session_id')

        if not answers:
            return jsonify({'error': 'No answers recorded.'}), 400

        # Build emotion summary from log
        elog = data_store.get('emotion_log', [])
        emotion_summary = []
        if elog:
            counts = {}
            for e in elog:
                counts[e['emotion']] = counts.get(e['emotion'], 0) + 1
            emotion_summary = [{'emotion': k, 'count': v} for k, v in counts.items()]

        report = generate_full_report(
            answers, ats_score, missing_skills,
            jd_text, resume_text, emotion_summary
        )

        # Save to DB
        if db_session_id:
            finalize_session(db_session_id, report)

        return jsonify({'report': report, 'emotion_summary': emotion_summary})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ── History API routes ─────────────────────────────────────────────────────

@app.route('/api/history')
def api_history():
    try:
        sessions = get_all_sessions()
        return jsonify({'sessions': sessions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history/<int:session_id>')
def api_session_detail(session_id):
    try:
        detail = get_session_detail(session_id)
        return jsonify(detail)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history/<int:session_id>', methods=['DELETE'])
def api_delete_session(session_id):
    try:
        delete_session(session_id)
        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/progress')
def api_progress():
    try:
        data = get_progress_data()
        return jsonify({'progress': data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
