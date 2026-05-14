import os
import sys
from pathlib import Path

import groq
from groq import Groq
from dotenv import load_dotenv

# Load .env from the same directory as this script (reliable regardless of CWD)
_ENV_PATH = Path(__file__).resolve().parent / ".env"
_dotenv_loaded = load_dotenv(_ENV_PATH)

from utils.pdf_reader import load_document
from utils.groq_model import get_groq_model

_LLM_API_ERRORS: tuple[type[BaseException], ...] = (
    groq.AuthenticationError,
    groq.APIError,
)

from agents.resume_parser import parse_resume
from agents.job_analyzer import analyze_job_description
from agents.match_scorer import score_match
from agents.report_generator import generate_report


def _ensure_utf8_stdio() -> None:
    """Avoid UnicodeEncodeError on Windows consoles (cp1252) when printing emojis."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


_ensure_utf8_stdio()


def run_resume_screener(resume_path: str, job_description_path: str):
    """
    Orchestrator: Runs all 4 agents in sequence (multi-agent pipeline).
    """
    print("\n" + "="*60)
    print("🤖 AI RESUME SCREENER - MULTI-AGENT SYSTEM")
    print("="*60)

    # --- Environment ---
    print("\n🔐 Environment")
    print(f"  • .env path: {_ENV_PATH}")
    print(f"  • python-dotenv applied values: {'yes' if _dotenv_loaded else 'no (file missing or empty?)'}")
    has_groq_env = bool(os.getenv("GROQ_API_KEY", "").strip())
    has_tavily = bool(os.getenv("TAVILY_API_KEY", "").strip())
    print(f"  • GROQ_API_KEY set: {'yes' if has_groq_env else 'no'}")
    print(f"  • TAVILY_API_KEY set: {'yes' if has_tavily else 'no (Tavily will be skipped)'}")
    print(f"  • LLM provider: groq ({get_groq_model()})")
    if not has_groq_env:
        print("❌ Error: Set GROQ_API_KEY in .env.")
        sys.exit(1)

    # --- Load Input Documents ---
    print("\n📄 Loading documents...")
    resume_text = load_document(resume_path)
    job_text = load_document(job_description_path)
    
    if not resume_text:
        print("❌ Error: Could not read resume file!")
        sys.exit(1)
    if not job_text:
        print("❌ Error: Could not read job description file!")
        sys.exit(1)
    
    print(f"  ✓ Resume loaded ({len(resume_text)} chars)")
    print(f"  ✓ Job description loaded ({len(job_text)} chars)")

    # --- Run Multi-Agent Pipeline ---
    print("\n🔄 Starting multi-agent pipeline...\n")

    try:
        print("🤖 Agent 1: Parsing resume...")
        resume_data = parse_resume(resume_text)

        print("\n🤖 Agent 2: Analyzing job description + Tavily web search...")
        job_data = analyze_job_description(job_text)

        print("\n🤖 Agent 3: Calculating match scores...")
        match_data = score_match(resume_data, job_data)

        print("\n🤖 Agent 4: Generating final report...")
        final_report = generate_report(resume_data, job_data, match_data)
    except _LLM_API_ERRORS as e:
        print(f"\n❌ LLM API error: {e}")
        print("   Groq: set GROQ_API_KEY.")
        sys.exit(1)
    except ValueError as e:
        print(f"\n❌ Pipeline stopped: {e}")
        sys.exit(1)

    # --- Display Report ---
    print("\n" + "="*60)
    print(final_report)

    # --- Save Report (always next to main.py) ---
    output_file = Path(__file__).resolve().parent / "screening_report.txt"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(final_report)
    print(f"\n💾 Report saved to: {output_file}")

    # --- Quick Score Summary ---
    score = match_data.get("overall_match_score", 0)
    recommendation = match_data.get("hire_recommendation", "Unknown")
    print(f"\n{'='*60}")
    print("📊 FINAL MATCH SCORE & RECOMMENDATION")
    print("="*60)
    print(f"   Match Score:      {score}/100")
    print(f"   Recommendation:  {recommendation}")
    print("="*60)


if __name__ == "__main__":
    _root = Path(__file__).resolve().parent
    resume_file = str(_root / "sample_data" / "resume.txt")
    jd_file = str(_root / "sample_data" / "job_description.txt")

    # Or pass file paths as arguments:
    # python main.py path/to/resume.pdf path/to/job.txt
    if len(sys.argv) == 3:
        resume_file = sys.argv[1]
        jd_file = sys.argv[2]

    run_resume_screener(resume_file, jd_file)