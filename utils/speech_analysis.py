import re


FILLER_WORDS = [
    'um', 'uh', 'like', 'you know', 'basically', 'literally',
    'actually', 'sort of', 'kind of', 'i mean', 'right', 'okay so',
    'so basically', 'you see', 'hmm', 'err', 'ah'
]


def analyze_speech(text: str, duration_seconds: float = 60.0) -> dict:
    """
    Analyze spoken answer text for:
    - Filler word count and list
    - Speaking pace (words per minute)
    - Clarity score (0-10)
    - Sentence structure
    - Confidence indicators
    """
    if not text or not text.strip():
        return _empty_analysis()

    text_lower = text.lower()
    words = text.split()
    word_count = len(words)
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    sentence_count = max(len(sentences), 1)

    # Filler word detection
    found_fillers = []
    for filler in FILLER_WORDS:
        pattern = r'\b' + re.escape(filler) + r'\b'
        matches = re.findall(pattern, text_lower)
        if matches:
            found_fillers.append({'word': filler, 'count': len(matches)})
    total_fillers = sum(f['count'] for f in found_fillers)

    # Speaking pace (words per minute)
    wpm = round((word_count / max(duration_seconds, 1)) * 60)
    pace_label = _pace_label(wpm)

    # Avg sentence length
    avg_sentence_len = word_count / sentence_count

    # Clarity score (0-10)
    clarity = _clarity_score(word_count, total_fillers, avg_sentence_len, wpm)

    # Confidence indicators
    confidence_words = ['i believe', 'i know', 'definitely', 'certainly', 'i have', 'i built', 'i developed', 'i implemented']
    hesitation_words = ["i'm not sure", "i think maybe", "i don't know", "i'm not certain", "possibly", "i guess"]
    confidence_count = sum(1 for w in confidence_words if w in text_lower)
    hesitation_count = sum(1 for w in hesitation_words if w in text_lower)
    confidence_label = 'High' if confidence_count > hesitation_count else ('Low' if hesitation_count > confidence_count else 'Medium')

    return {
        'word_count': word_count,
        'sentence_count': sentence_count,
        'filler_words': found_fillers,
        'total_fillers': total_fillers,
        'filler_ratio': round((total_fillers / max(word_count, 1)) * 100, 1),
        'wpm': wpm,
        'pace_label': pace_label,
        'clarity_score': clarity,
        'avg_sentence_length': round(avg_sentence_len, 1),
        'confidence_label': confidence_label,
        'tips': _generate_tips(total_fillers, wpm, clarity, confidence_label, word_count),
    }


def _pace_label(wpm: int) -> str:
    if wpm < 100: return 'Too Slow'
    if wpm < 130: return 'Slow'
    if wpm < 160: return 'Good'
    if wpm < 190: return 'Fast'
    return 'Too Fast'


def _clarity_score(word_count: int, fillers: int, avg_len: float, wpm: int) -> int:
    score = 10
    # Penalize filler words
    filler_ratio = fillers / max(word_count, 1)
    if filler_ratio > 0.15: score -= 3
    elif filler_ratio > 0.08: score -= 2
    elif filler_ratio > 0.04: score -= 1
    # Penalize bad pace
    if wpm < 100 or wpm > 190: score -= 2
    elif wpm < 120 or wpm > 170: score -= 1
    # Penalize very long or very short answers
    if word_count < 20: score -= 2
    if word_count > 300: score -= 1
    # Penalize very long sentences
    if avg_len > 30: score -= 1
    return max(1, min(10, score))


def _generate_tips(fillers: int, wpm: int, clarity: int, confidence: str, words: int) -> list:
    tips = []
    if fillers > 3:
        tips.append(f'Reduce filler words — you used {fillers} filler words. Pause silently instead.')
    if wpm < 110:
        tips.append('Speak a bit faster — your pace was slow. Aim for 130-160 words per minute.')
    elif wpm > 180:
        tips.append('Slow down — you spoke too fast. Aim for 130-160 words per minute.')
    if words < 30:
        tips.append('Give more detailed answers — elaborate with examples or explanation.')
    if confidence == 'Low':
        tips.append('Sound more confident — use assertive phrases like "I believe", "I know", "I have done".')
    if clarity < 6:
        tips.append('Work on clarity — use shorter sentences and pause between key points.')
    if not tips:
        tips.append('Great delivery! Keep up the clear and confident communication.')
    return tips


def _empty_analysis() -> dict:
    return {
        'word_count': 0, 'sentence_count': 0, 'filler_words': [],
        'total_fillers': 0, 'filler_ratio': 0, 'wpm': 0,
        'pace_label': 'N/A', 'clarity_score': 0,
        'avg_sentence_length': 0, 'confidence_label': 'N/A',
        'tips': ['No speech detected.'],
    }
