import os
from groq import Groq
from utils.llm_json import parse_llm_json
from utils.groq_model import get_groq_model


def parse_resume(resume_text: str) -> dict:
    """
    Agent 1: Parse resume and extract structured information.
    Returns a dict with skills, experience, education, etc.
    """
    prompt = f"""
    You are a professional resume parser. Analyze the following resume and extract structured data.
    
    RESUME:
    {resume_text}
    
    Extract and return ONLY a JSON object with these keys:
    {{
        "candidate_name": "...",
        "contact_email": "...",
        "total_experience_years": <number>,
        "current_role": "...",
        "technical_skills": ["skill1", "skill2", ...],
        "soft_skills": ["skill1", "skill2", ...],
        "programming_languages": ["lang1", "lang2", ...],
        "tools_and_technologies": ["tool1", "tool2", ...],
        "education": [
            {{
                "degree": "...",
                "field": "...",
                "institution": "...",
                "year": "..."
            }}
        ],
        "work_experience": [
            {{
                "company": "...",
                "role": "...",
                "duration": "...",
                "key_achievements": ["..."]
            }}
        ],
        "certifications": ["cert1", "cert2"],
        "summary": "2-3 sentence professional summary"
    }}
    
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
        parsed_data = parse_llm_json(raw, agent_name="Agent 1 [Resume Parser]")
    except ValueError as e:
        print(f"❌ {e}")
        raise
    print("✅ Agent 1 [Resume Parser]: Done")
    return parsed_data