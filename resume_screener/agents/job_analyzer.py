import os

from tavily import TavilyClient

from groq import Groq
from utils.llm_json import parse_llm_json
from utils.groq_model import get_groq_model


def analyze_job_description(job_description: str) -> dict:
    """
    Agent 2: Analyze JD and enrich it with real-world market data using Tavily.
    Returns structured job requirements + market insights.
    """
    # --- Step 1: Tavily Web Search for market context (optional) ---
    market_context = "Market data unavailable."
    first_line = job_description.split("\n")[0][:100]
    tavily_key = os.getenv("TAVILY_API_KEY")

    if not tavily_key or not tavily_key.strip():
        print("  ⚠️ TAVILY_API_KEY not set; continuing without market web search.")
    else:
        print(f"  🔍 Tavily searching market data for: {first_line[:60]}...")
        try:
            tavily = TavilyClient(api_key=tavily_key.strip())
            search_results = tavily.search(
                query=f"required skills salary trends {first_line} 2024",
                search_depth="basic",
                max_results=3,
            )
            results = search_results.get("results") if isinstance(search_results, dict) else None
            if not results:
                print("  ⚠️ Tavily returned no results; continuing without market data.")
            else:
                market_context = "\n".join(
                    [str(r.get("content", ""))[:300] for r in results if isinstance(r, dict)]
                ) or market_context
        except Exception as e:
            print(f"  ⚠️ Tavily search failed: {e}. Continuing without market data.")

    # --- Step 2: LLM analyzes JD with enriched context ---
    prompt = f"""
    You are a job requirements analyst. Analyze this job description and extract structured requirements.
    
    JOB DESCRIPTION:
    {job_description}
    
    MARKET CONTEXT (from web research):
    {market_context}
    
    Return ONLY a JSON object:
    {{
        "job_title": "...",
        "company": "...",
        "required_experience_years": <number>,
        "required_skills": ["skill1", "skill2", ...],
        "preferred_skills": ["skill1", "skill2", ...],
        "required_education": "...",
        "key_responsibilities": ["resp1", "resp2", ...],
        "must_have_keywords": ["kw1", "kw2", ...],
        "nice_to_have_keywords": ["kw1", "kw2", ...],
        "job_level": "Junior/Mid/Senior/Lead/Manager",
        "employment_type": "Full-time/Part-time/Contract",
        "market_salary_range": "...",
        "industry_demand": "High/Medium/Low",
        "summary": "2-3 sentence job summary"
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
        job_data = parse_llm_json(raw, agent_name="Agent 2 [Job Analyzer]")
    except ValueError as e:
        print(f"❌ {e}")
        raise
    print("✅ Agent 2 [Job Analyzer]: Done")
    return job_data