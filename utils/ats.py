def compute_ats_score(resume_data: dict, jd_data: dict) -> dict:
    """
    Compare resume skills vs JD required skills.
    Returns score (0-100), matched skills, missing skills.
    """
    resume_skills = set(s.lower() for s in resume_data.get('skills', []))
    jd_skills = set(s.lower() for s in jd_data.get('skills', []))

    if not jd_skills:
        return {
            'score': 0,
            'matched': [],
            'missing': [],
            'note': 'No recognizable skills found in JD.'
        }

    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)

    score = round((len(matched) / len(jd_skills)) * 100)

    return {
        'score': score,
        'matched': matched,
        'missing': missing,
    }
