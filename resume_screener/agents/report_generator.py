import json
from datetime import datetime

import os
from groq import Groq
from utils.groq_model import get_groq_model


def generate_report(resume_data: dict, job_data: dict, match_data: dict) -> str:
    """
    Agent 4: Generate a beautiful, human-readable screening report.
    """
    prompt = f"""
    You are an HR report writer. Generate a professional, detailed resume screening report.
    
    DATA:
    Resume: {json.dumps(resume_data, indent=2)}
    Job: {json.dumps(job_data, indent=2)}
    Match Analysis: {json.dumps(match_data, indent=2)}
    
    Write a comprehensive report in this EXACT format:
    
    ════════════════════════════════════════════════════════
    AI RESUME SCREENING REPORT
    Generated: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}
    ════════════════════════════════════════════════════════
    
    CANDIDATE: [Name]
    POSITION: [Job Title]
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    
    OVERALL MATCH SCORE: [XX/100] ★★★★☆
    RECOMMENDATION: [Hire Recommendation]
    
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    📊 DIMENSIONAL SCORES
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Skills Match:      [score]/100  [████████░░]
    Experience Match:  [score]/100  [████████░░]
    Education Match:   [score]/100  [██████████]
    Keyword Match:     [score]/100  [███████░░░]
    
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    ✅ MATCHED SKILLS
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    [List all matched skills]
    
    ❌ MISSING SKILLS (Gaps)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    [List all missing skills]
    
    ⭐ BONUS SKILLS (Beyond Requirements)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    [List bonus skills]
    
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    💪 STRENGTHS
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    [List strengths]
    
    ⚠️  CONCERNS
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    [List concerns/weaknesses]
    
    🚩 RED FLAGS
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    [Red flags or "None identified"]
    
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🎤 SUGGESTED INTERVIEW QUESTIONS
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    [List interview questions]
    
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    📝 EXECUTIVE SUMMARY
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    [Match summary paragraph]
    
    ════════════════════════════════════════════════════════
    END OF REPORT
    ════════════════════════════════════════════════════════
    
    Fill in all sections with real data. For the score bars use █ and ░ characters.
    """
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    message = client.chat.completions.create(
        model=get_groq_model(),
        max_tokens=3000,
        messages=[{"role": "user", "content": prompt}]
    )
    report = message.choices[0].message.content
    print("✅ Agent 4 [Report Generator]: Done")
    return report