# AI Interview Preparation Assistant

A small LLM-powered app that turns a resume and a job description into a focused interview preparation pack. Gemini identifies role-relevant topics and drafts practice questions with suggested answer outlines.

## Features
- Accepts resume text and a target job description.
- Generates technical, project-based, and behavioral questions.
- Produces answer frameworks grounded in the supplied resume.
- Highlights topics the candidate should revise.
- Uses a structured prompt and displays the model response.

## Setup
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file from `.env.example` and add your Gemini API key.

```bash
streamlit run app.py
```

## How it works
Resume + job description → prompt construction → Gemini API → interview questions, answer outlines, and revision checklist.

## Limitations
- Suggested answers are drafts; candidates must replace them with truthful personal examples.
- The model can make mistakes. Verify technical explanations.
- Do not paste confidential personal information or another person's resume.
- Requires a Gemini API key and internet access.
