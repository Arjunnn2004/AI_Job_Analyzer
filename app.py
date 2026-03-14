import streamlit as st
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List
from utils import extract_text_from_pdf
import time


load_dotenv()


# Define Pydantic model for structured output
class ResumeAnalysis(BaseModel):
    match_percentage: int = Field(description="Percentage match between resume and job description (0-100)")
    resume_skills: List[str] = Field(description="List of key skills found in the resume")
    job_required_skills: List[str] = Field(description="List of skills required in the job description")
    missing_skills: List[str] = Field(description="List of skills missing from the resume")
    matched_skills: List[str] = Field(description="List of skills that match between resume and job")
    improvement_suggestions: List[str] = Field(description="List of actionable improvement suggestions")
    overall_assessment: str = Field(description="Brief overall assessment of the candidate's fit")

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.3,
    convert_system_message_to_human=True
)

# Create output parser
output_parser = PydanticOutputParser(pydantic_object=ResumeAnalysis)

prompt_template = PromptTemplate(
    input_variables=["resume_text", "job_description"],
    partial_variables={"format_instructions": output_parser.get_format_instructions()},
    template="""
You are an expert ATS (Applicant Tracking System) and career advisor.

Analyze the resume against the job description and provide a comprehensive evaluation.

Resume:
{resume_text}

Job Description:
{job_description}

Provide detailed analysis including:
1. Match percentage (0-100) based on skills, experience, and qualifications
2. All key skills found in the resume
3. All required skills from the job description
4. Skills missing from the resume
5. Skills that match between resume and job
6. Specific, actionable improvement suggestions
7. Overall assessment of candidate fit

{format_instructions}
"""
)

# Create LangChain using LCEL (LangChain Expression Language)
analysis_chain = prompt_template | llm | output_parser

st.set_page_config(page_title="AI Resume Analyzer", layout="wide", page_icon="📄")

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding: 1rem 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #667eea;
        margin: 1rem 0;
    }
    .skill-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        margin: 0.2rem;
        border-radius: 15px;
        font-size: 0.9rem;
    }
    .matched-skill {
        background-color: #d4edda;
        color: #155724;
    }
    .missing-skill {
        background-color: #f8d7da;
        color: #721c24;
    }
    .resume-skill {
        background-color: #d1ecf1;
        color: #0c5460;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">📄 AI Resume Analyzer & Job Matcher</h1>', unsafe_allow_html=True)

st.markdown("""
<div style='text-align: center; padding: 1rem; background-color: #f8f9fa; border-radius: 10px; margin-bottom: 2rem;'>
    <p style='font-size: 1.1rem; color: #495057;'>
        🚀 Upload your <strong>resume</strong> and paste a <strong>job description</strong> to get instant AI-powered insights!
    </p>
</div>
""", unsafe_allow_html=True)

# Create two columns for better layout
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 📤 Upload Resume")
    resume_file = st.file_uploader("Choose your resume (PDF format)", type=["pdf"])

with col2:
    st.markdown("### 📋 Job Description")
    job_description = st.text_area("Paste the job description here", height=250, placeholder="Copy and paste the complete job description...")

if st.button("Analyze Resume"):
    if not resume_file or not job_description:
        st.error("Please upload resume and paste job description.")
    else:
        with st.spinner("Analyzing with LangChain + Gemini AI..."):
            try:
                resume_text = extract_text_from_pdf(resume_file)

                # Run LangChain analysis with retry logic
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        result = analysis_chain.invoke({
                            "resume_text": resume_text,
                            "job_description": job_description
                        })
                        break
                    except Exception as e:
                        if "RESOURCE_EXHAUSTED" in str(e) and attempt < max_retries - 1:
                            wait_time = (attempt + 1) * 10
                            st.warning(f"Rate limit hit. Retrying in {wait_time} seconds...")
                            time.sleep(wait_time)
                        else:
                            raise e

                st.success("✅ Analysis Complete!")
                
                # Display Match Percentage with progress bar
                st.markdown("---")
                st.markdown("## 🎯 Match Score")
                
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    # Color based on match percentage
                    if result.match_percentage >= 75:
                        color = "green"
                        emoji = "🌟"
                        assessment = "Excellent Match!"
                    elif result.match_percentage >= 50:
                        color = "orange"
                        emoji = "👍"
                        assessment = "Good Match"
                    else:
                        color = "red"
                        emoji = "📈"
                        assessment = "Needs Improvement"
                    
                    st.markdown(f"### {emoji} {result.match_percentage}% - {assessment}")
                    st.progress(result.match_percentage / 100)
                
                with col2:
                    st.metric("Resume Skills", len(result.resume_skills))
                
                with col3:
                    st.metric("Required Skills", len(result.job_required_skills))
                
                # Overall Assessment
                st.markdown("### 📝 Overall Assessment")
                st.info(result.overall_assessment)
                
                # Skills Breakdown
                st.markdown("---")
                st.markdown("## 🔍 Skills Analysis")
                
                tab1, tab2, tab3, tab4 = st.tabs(["✅ Matched Skills", "❌ Missing Skills", "📚 Resume Skills", "📋 Required Skills"])
                
                with tab1:
                    st.markdown(f"### ✅ Matched Skills ({len(result.matched_skills)})")
                    if result.matched_skills:
                        skills_html = "".join([f'<span class="skill-badge matched-skill">{skill}</span>' for skill in result.matched_skills])
                        st.markdown(f'<div>{skills_html}</div>', unsafe_allow_html=True)
                    else:
                        st.warning("No matching skills found.")
                
                with tab2:
                    st.markdown(f"### ❌ Missing Skills ({len(result.missing_skills)})")
                    if result.missing_skills:
                        skills_html = "".join([f'<span class="skill-badge missing-skill">{skill}</span>' for skill in result.missing_skills])
                        st.markdown(f'<div>{skills_html}</div>', unsafe_allow_html=True)
                        st.warning("💡 Focus on acquiring these skills to improve your match!")
                    else:
                        st.success("Great! You have all the required skills.")
                
                with tab3:
                    st.markdown(f"### 📚 Your Resume Skills ({len(result.resume_skills)})")
                    if result.resume_skills:
                        skills_html = "".join([f'<span class="skill-badge resume-skill">{skill}</span>' for skill in result.resume_skills])
                        st.markdown(f'<div>{skills_html}</div>', unsafe_allow_html=True)
                    else:
                        st.warning("No skills extracted from resume.")
                
                with tab4:
                    st.markdown(f"### 📋 Job Required Skills ({len(result.job_required_skills)})")
                    if result.job_required_skills:
                        for i, skill in enumerate(result.job_required_skills, 1):
                            status = "✅" if skill in result.matched_skills else "❌"
                            st.markdown(f"{i}. {status} {skill}")
                    else:
                        st.warning("No required skills extracted.")
                
                # Improvement Suggestions
                st.markdown("---")
                st.markdown("## 💡 Improvement Suggestions")
                
                if result.improvement_suggestions:
                    for i, suggestion in enumerate(result.improvement_suggestions, 1):
                        st.markdown(f"**{i}.** {suggestion}")
                else:
                    st.info("No specific suggestions at this time.")
                
                # Download Results
                st.markdown("---")
                st.markdown("## 📥 Export Results")
                
                # Create downloadable report
                report = f"""
═══════════════════════════════════════════════════
           AI RESUME ANALYSIS REPORT
═══════════════════════════════════════════════════

📊 MATCH SCORE: {result.match_percentage}%

📝 OVERALL ASSESSMENT:
{result.overall_assessment}

✅ MATCHED SKILLS ({len(result.matched_skills)}):
{chr(10).join(f'  • {skill}' for skill in result.matched_skills)}

❌ MISSING SKILLS ({len(result.missing_skills)}):
{chr(10).join(f'  • {skill}' for skill in result.missing_skills)}

📚 RESUME SKILLS ({len(result.resume_skills)}):
{chr(10).join(f'  • {skill}' for skill in result.resume_skills)}

📋 JOB REQUIRED SKILLS ({len(result.job_required_skills)}):
{chr(10).join(f'  • {skill}' for skill in result.job_required_skills)}

💡 IMPROVEMENT SUGGESTIONS:
{chr(10).join(f'  {i}. {suggestion}' for i, suggestion in enumerate(result.improvement_suggestions, 1))}

═══════════════════════════════════════════════════
Generated by AI Resume Analyzer
═══════════════════════════════════════════════════
                """
                
                st.download_button(
                    label="📄 Download Detailed Report",
                    data=report,
                    file_name="resume_analysis_report.txt",
                    mime="text/plain"
                )
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Tip: If you hit rate limits, wait a minute and try again. Free tier has limited requests per minute.")
