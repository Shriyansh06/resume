import streamlit as st
import os
import tempfile
from pathlib import Path
from dotenv import load_dotenv

# --- IMPORTS ---
from agents.resume_parser import parse_resume
from agents.job_analyzer import analyze_job_description
from agents.match_scorer import score_match
from agents.report_generator import generate_report
from utils.pdf_reader import load_document

# Load env variables
load_dotenv(Path(__file__).resolve().parent / ".env")

# --- APP CONFIG ---
st.set_page_config(page_title="AI Resume Screener", page_icon="📄")
st.title("📄 AI Resume Screener")
st.write("Upload a candidate's resume and paste the job description to get a comprehensive match analysis.")

if not os.getenv("GROQ_API_KEY"):
    st.error("⚠️ Missing GROQ_API_KEY in your .env file.")
    st.stop()

st.divider()

# --- INPUT SECTION ---
st.subheader("1. Resume Input")
uploaded_file = st.file_uploader("Upload Resume (PDF or TXT)", type=['pdf', 'txt'])

st.subheader("2. Job Description")
job_desc = st.text_area("Paste Job Description Here", height=200)

# --- EXECUTION ---
st.write("")
if st.button("🔍 Analyze Match", type="primary"):
    if not uploaded_file:
        st.warning("Please upload a resume file.")
    elif not job_desc.strip():
        st.warning("Please paste a job description.")
    else:
        with st.spinner("AI Agents are processing the data... This may take a minute."):
            # Handle file
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp:
                tmp.write(uploaded_file.getvalue())
                tmp_path = tmp.name
                
            try:
                resume_text = load_document(tmp_path)
            finally:
                os.unlink(tmp_path)
                
            try:
                # Run Pipeline
                resume_data = parse_resume(resume_text)
                job_data = analyze_job_description(job_desc)
                match_data = score_match(resume_data, job_data)
                report = generate_report(resume_data, job_data, match_data)
                
                st.success("Analysis Complete!")
                st.divider()
                
                # --- RESULTS DISPLAY (Vertical / Down to Down) ---
                st.header("📊 Screening Results")
                
                # Top Metrics
                st.subheader("Overall Match Score")
                st.write(f"**{match_data.get('overall_match_score', 0)} / 100**")
                
                st.subheader("Hire Recommendation")
                st.write(f"**{match_data.get('hire_recommendation', 'N/A')}**")
                
                st.subheader("Experience Gap")
                st.write(f"**{match_data.get('experience_gap', 'N/A')}**")
                
                # Dimensional Scores
                st.subheader("Detailed Scores")
                dim = match_data.get('dimension_scores', {})
                st.write(f"- **Skills Match:** {dim.get('skills_match', 0)} / 100")
                st.write(f"- **Experience Match:** {dim.get('experience_match', 0)} / 100")
                st.write(f"- **Education Match:** {dim.get('education_match', 0)} / 100")
                st.write(f"- **Keyword Match:** {dim.get('keyword_match', 0)} / 100")
                
                # Skills Analysis
                st.subheader("✅ Matched Skills")
                for s in match_data.get('matched_skills', []):
                    st.write(f"- {s}")
                    
                st.subheader("❌ Missing Skills")
                for s in match_data.get('missing_skills', []):
                    st.write(f"- {s}")
                    
                st.subheader("⭐ Bonus Skills")
                for s in match_data.get('bonus_skills', []):
                    st.write(f"- {s}")
                
                # Strengths & Concerns
                st.subheader("💪 Strengths")
                for s in match_data.get('strengths', []):
                    st.write(f"- {s}")
                    
                st.subheader("⚠️ Concerns")
                for w in match_data.get('weaknesses', []):
                    st.write(f"- {w}")
                
                # Red Flags
                st.subheader("🚩 Red Flags")
                flags = match_data.get('red_flags', [])
                if flags and flags != ["None identified"]:
                    for f in flags:
                        st.write(f"- **{f}**")
                else:
                    st.write("- No red flags identified.")
                
                # Interview Questions
                st.subheader("🎤 Suggested Interview Questions")
                for i, q in enumerate(match_data.get('interview_questions', []), 1):
                    st.write(f"**{i}.** {q}")
                
                # Full Report
                st.subheader("📄 Full Executive Report")
                st.text_area("Raw Text Report:", value=report, height=400)
                
            except Exception as e:
                st.error(f"Pipeline failed: {str(e)}")
