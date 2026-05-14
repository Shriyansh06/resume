# 🤖 AI Resume Screener — Multi-Agent System

A production-ready multi-agent AI pipeline that screens resumes 
against job descriptions and generates detailed match reports.

## ✨ Features
- 4 specialized AI agents working in sequence
- Groq LLM (llama-3.3-70b-versatile) for NLP tasks
- Tavily web search for real-time job market enrichment
- Match scoring across 4 dimensions
- Suggested interview questions
- Streamlit web UI

## 🤖 Agent Pipeline
Agent 1 → Resume Parser (extracts structured data from resume)
Agent 2 → Job Analyzer (analyzes JD + Tavily web search)
Agent 3 → Match Scorer (scores resume vs job requirements)
Agent 4 → Report Generator (generates final screening report)

## 🛠️ Tech Stack
- Python 3.14
- Groq API (llama-3.3-70b-versatile) — Free tier
- Tavily Search API — Free tier
- Streamlit — Web UI
- PyPDF2 + pdfplumber — PDF parsing

## 📁 Project Structure
resume_screener/
├── .env                    ← API keys (not committed)
├── main.py                 ← CLI entry point
├── app.py                  ← Streamlit web UI
├── agents/
│   ├── resume_parser.py    ← Agent 1
│   ├── job_analyzer.py     ← Agent 2
│   ├── match_scorer.py     ← Agent 3
│   └── report_generator.py ← Agent 4
├── utils/
│   ├── llm_client.py       ← Groq API abstraction
│   ├── groq_model.py       ← Model selector
│   ├── llm_json.py         ← JSON parser
│   └── pdf_reader.py       ← PDF/TXT reader
└── sample_data/
    ├── resume.txt
    └── job_description.txt

## ⚙️ Setup

1. Clone the repository:
git clone https://github.com/YOUR_USERNAME/ai-resume-screener.git
cd ai-resume-screener

2. Install dependencies:
py -3.14 -m pip install groq tavily-python anthropic python-dotenv PyPDF2 pdfplumber streamlit

3. Create .env file:
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile

4. Run CLI:
py -3.14 main.py

5. Run Web UI:
py -3.14 -m streamlit run app.py

## 🔑 Get Free API Keys
- Groq: https://console.groq.com (free, no credit card)
- Tavily: https://tavily.com (1000 searches/month free)

## 📊 Sample Output
Overall Match Score: 92/100
Recommendation: Strong Yes ✅
Skills Match: 94/100
Experience Match: 90/100
Education Match: 100/100
Keyword Match: 92/100

## 📄 License
MIT License — free to use and modify.
