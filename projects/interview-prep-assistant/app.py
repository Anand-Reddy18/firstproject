import os

import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()
st.set_page_config(page_title="AI Interview Prep Assistant", page_icon="🎯", layout="wide")
st.title("🎯 AI Interview Preparation Assistant")
st.write("Generate a targeted practice plan from your resume and the job you are applying for.")

with st.sidebar:
    api_key = st.text_input(
        "Gemini API key", value=os.getenv("GEMINI_API_KEY", ""), type="password"
    )
    model_name = st.text_input("Gemini model", value="gemini-2.5-flash")
    question_count = st.slider("Number of questions", 5, 20, 10)
    include_behavioral = st.checkbox("Include behavioral questions", value=True)

resume = st.text_area(
    "Resume text",
    height=260,
    placeholder="Paste your resume text here. Remove phone number, address, and other private details.",
)
job_description = st.text_area(
    "Job description",
    height=260,
    placeholder="Paste the target job description here...",
)
level = st.selectbox("Interview level", ["Internship", "Fresher / Entry-level", "1–3 years"])

def create_prompt(resume_text, jd_text, level_name, count, behavioral):
    behavioral_instruction = (
        "Include at least 3 behavioral questions and provide STAR-style answer outlines."
        if behavioral else "Focus on technical, role-specific, and project questions; omit behavioral questions."
    )
    return f"""You are an interview coach. Build a practical interview preparation pack.

CANDIDATE RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}

CANDIDATE LEVEL: {level_name}
NUMBER OF QUESTIONS: {count}

Instructions:
1. Tailor questions to the job description and the evidence in the resume.
2. Include questions about the candidate's listed projects and technologies.
3. Do not invent experience, achievements, metrics, or skills that are absent from the resume.
4. For every question, provide: category, question, what a strong answer should cover, and a concise sample answer outline.
5. {behavioral_instruction}
6. Finish with a prioritized revision checklist and 5 concepts the candidate should be ready to explain.
7. Clearly label sample answers as templates to personalize truthfully.
8. Use clear headings and concise Markdown.
"""

if st.button("Generate interview preparation pack", type="primary"):
    if not api_key:
        st.error("Enter your Gemini API key in the sidebar.")
    elif len(resume.strip()) < 80 or len(job_description.strip()) < 80:
        st.warning("Please provide a meaningful resume and job description (at least 80 characters each).")
    else:
        try:
            client = genai.Client(api_key=api_key)
            with st.spinner("Preparing role-specific questions..."):
                response = client.models.generate_content(
                    model=model_name,
                    contents=create_prompt(
                        resume, job_description, level, question_count, include_behavioral
                    ),
                )
            result = response.text or "The model returned an empty response."
            st.session_state["interview_pack"] = result
        except Exception as exc:
            st.error(f"Could not generate the preparation pack: {exc}")

if st.session_state.get("interview_pack"):
    st.subheader("Your preparation pack")
    st.markdown(st.session_state["interview_pack"])
    st.download_button(
        "Download preparation pack",
        data=st.session_state["interview_pack"],
        file_name="interview-preparation.md",
        mime="text/markdown",
    )
