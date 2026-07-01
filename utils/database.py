import sqlite3
import json
import os
from datetime import datetime

DB_PATH = 'interview_history.db'


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_conn()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS sessions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at  TEXT NOT NULL,
            candidate   TEXT,
            job_title   TEXT,
            mode        TEXT DEFAULT 'full',
            ats_score   INTEGER DEFAULT 0,
            overall_score INTEGER DEFAULT 0,
            avg_answer  INTEGER DEFAULT 0,
            avg_comm    INTEGER DEFAULT 0,
            hire_rec    TEXT,
            rating      TEXT,
            summary     TEXT,
            report_json TEXT
        );

        CREATE TABLE IF NOT EXISTS answers (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  INTEGER NOT NULL,
            q_index     INTEGER,
            question    TEXT,
            category    TEXT,
            answer      TEXT,
            score       INTEGER,
            comm_score  INTEGER,
            verdict     TEXT,
            feedback_json TEXT,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        );

        CREATE TABLE IF NOT EXISTS emotion_logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  INTEGER NOT NULL,
            timestamp   TEXT,
            emotion     TEXT,
            confidence  REAL,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        );
    ''')
    conn.commit()
    conn.close()


def create_session(candidate: str, job_title: str, ats_score: int, mode: str = 'full') -> int:
    conn = get_conn()
    cur = conn.execute(
        'INSERT INTO sessions (created_at, candidate, job_title, ats_score, mode) VALUES (?,?,?,?,?)',
        (datetime.now().isoformat(), candidate, job_title, ats_score, mode)
    )
    session_id = cur.lastrowid
    conn.commit()
    conn.close()
    return session_id


def save_answer(session_id: int, q_index: int, question: str, category: str,
                answer: str, feedback: dict):
    conn = get_conn()
    conn.execute(
        '''INSERT INTO answers
           (session_id, q_index, question, category, answer, score, comm_score, verdict, feedback_json)
           VALUES (?,?,?,?,?,?,?,?,?)''',
        (session_id, q_index, question, category, answer,
         feedback.get('score', 0), feedback.get('communication_score', 0),
         feedback.get('verdict', ''), json.dumps(feedback))
    )
    conn.commit()
    conn.close()


def save_emotion_log(session_id: int, emotion: str, confidence: float):
    conn = get_conn()
    conn.execute(
        'INSERT INTO emotion_logs (session_id, timestamp, emotion, confidence) VALUES (?,?,?,?)',
        (session_id, datetime.now().isoformat(), emotion, confidence)
    )
    conn.commit()
    conn.close()


def finalize_session(session_id: int, report: dict):
    conn = get_conn()
    conn.execute(
        '''UPDATE sessions SET
           overall_score=?, avg_answer=?, avg_comm=?,
           hire_rec=?, rating=?, summary=?, report_json=?
           WHERE id=?''',
        (report.get('overall_score', 0), report.get('avg_answer_score', 0),
         report.get('avg_comm_score', 0), report.get('hire_recommendation', ''),
         report.get('overall_rating', ''), report.get('summary', ''),
         json.dumps(report), session_id)
    )
    conn.commit()
    conn.close()


def get_all_sessions() -> list:
    conn = get_conn()
    rows = conn.execute(
        'SELECT * FROM sessions ORDER BY created_at DESC'
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_session_detail(session_id: int) -> dict:
    conn = get_conn()
    session = dict(conn.execute('SELECT * FROM sessions WHERE id=?', (session_id,)).fetchone())
    answers = [dict(r) for r in conn.execute(
        'SELECT * FROM answers WHERE session_id=? ORDER BY q_index', (session_id,)
    ).fetchall()]
    emotions = [dict(r) for r in conn.execute(
        'SELECT emotion, COUNT(*) as count FROM emotion_logs WHERE session_id=? GROUP BY emotion',
        (session_id,)
    ).fetchall()]
    conn.close()

    session['answers'] = answers
    session['emotion_summary'] = emotions
    if session.get('report_json'):
        session['report'] = json.loads(session['report_json'])
    return session


def get_progress_data() -> list:
    """Return last 10 sessions for progress chart."""
    conn = get_conn()
    rows = conn.execute(
        '''SELECT id, created_at, candidate, job_title, ats_score,
                  overall_score, avg_answer, avg_comm, hire_rec, rating
           FROM sessions ORDER BY created_at DESC LIMIT 10'''
    ).fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]


def delete_session(session_id: int):
    conn = get_conn()
    conn.execute('DELETE FROM answers WHERE session_id=?', (session_id,))
    conn.execute('DELETE FROM emotion_logs WHERE session_id=?', (session_id,))
    conn.execute('DELETE FROM sessions WHERE id=?', (session_id,))
    conn.commit()
    conn.close()
