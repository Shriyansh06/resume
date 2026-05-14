import json

import os
from groq import Groq
from utils.llm_json import parse_llm_json
from utils.groq_model import get_groq_model


def score_match(resume_data: dict, job_data: dict) -> dict:
    """
    Agent 3: Compare resume vs job requirements and generate match scores.
    Uses multi-dimensional scoring.
    """
    prompt = f"""
    You are an expert talent acquisition specialist. Compare this candidate's profile against the job requirements.
    
    CANDIDATE PROFILE:
    {json.dumps(resume_data, indent=2)}
    
    JOB REQUIREMENTS:
    {json.dumps(job_data, indent=2)}
    
    Perform a detailed match analysis. Return ONLY a JSON object:
    {{
        "overall_match_score": <0-100>,
        "hire_recommendation": "Strong Yes / Yes / Maybe / No",
        "dimension_scores": {{
            "skills_match": <0-100>,
            "experience_match": <0-100>,
            "education_match": <0-100>,
            "keyword_match": <0-100>
        }},
        "matched_skills": ["skill1", "skill2", ...],
        "missing_skills": ["skill1", "skill2", ...],
        "bonus_skills": ["skills candidate has beyond requirements"],
        "experience_gap": "<positive/negative X years>",
        "strengths": ["strength1", "strength2", "strength3"],
        "weaknesses": ["weakness1", "weakness2"],
        "red_flags": ["flag1"] or [],
        "interview_questions": [
            "Question 1 based on gaps?",
            "Question 2 to verify a claim?",
            "Question 3 technical probe?"
        ],
        "match_summary": "3-4 sentence executive summary of fit"
    }}
    
    Scoring guide:
    - 85-100: Exceptional match
    - 70-84: Strong match  
    - 55-69: Moderate match
    - 40-54: Weak match
    - Below 40: Poor match
    
    Return ONLY the JSON, no extra text.
    """
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    message = client.chat.completions.create(
        model=get_groq_model(),
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    raw = message.choices[0].message.content

    try:
        match_data = parse_llm_json(raw, agent_name="Agent 3 [Match Scorer]")
    except ValueError as e:
        print(f"❌ {e}")
        raise
    print("✅ Agent 3 [Match Scorer]: Done")
    return match_data