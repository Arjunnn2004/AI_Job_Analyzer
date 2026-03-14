# 📄 AI Resume Analyzer & Job Matcher

An intelligent resume analysis tool powered by Google's Gemini AI and LangChain that helps job seekers optimize their resumes by comparing them against job descriptions.

## ✨ Features

- **AI-Powered Analysis**: Leverages Google Gemini 2.5 Flash model via LangChain for comprehensive resume evaluation
- **Match Percentage**: Get an instant compatibility score (0-100%) between your resume and job description
- **Skills Gap Analysis**: 
  - Identifies matched skills
  - Highlights missing skills
  - Lists all resume skills
  - Extracts job requirements
- **Actionable Insights**: Receive personalized improvement suggestions
- **Beautiful UI**: Modern, responsive interface built with Streamlit
- **PDF Support**: Upload resumes in PDF format
- **Export Results**: Download detailed analysis reports
- **Structured Output**: Uses Pydantic models for reliable, consistent results

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd ProjectCllg
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   
   Create a `.env` file in the project root:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser**
   
   The app will automatically open at `http://localhost:8501`

## 📖 How to Use

1. **Upload Your Resume**: Click the upload button and select your PDF resume
2. **Paste Job Description**: Copy the complete job description you're targeting
3. **Click Analyze**: Let the AI process and analyze your resume
4. **Review Results**:
   - Overall match score
   - Skills breakdown (matched, missing, all)
   - Detailed improvement suggestions
   - Overall assessment
5. **Download Report**: Export the analysis as a text file for future reference

## 🛠️ Technology Stack

- **[Streamlit](https://streamlit.io/)**: Web application framework
- **[LangChain](https://python.langchain.com/)**: LLM orchestration and chaining
- **[Google Gemini AI](https://deepmind.google/technologies/gemini/)**: Generative AI model
- **[Pydantic](https://docs.pydantic.dev/)**: Data validation and structured outputs
- **[PyPDF2](https://pypdf2.readthedocs.io/)**: PDF text extraction
- **[python-dotenv](https://pypi.org/project/python-dotenv/)**: Environment variable management

## 📁 Project Structure

```
ProjectCllg/
├── app.py              # Main Streamlit application
├── utils.py            # PDF text extraction utility
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (create this)
└── README.md          # Project documentation
```

## 🔧 Configuration

### Rate Limiting

The application includes automatic retry logic to handle API rate limits:
- 3 retry attempts with exponential backoff
- Automatic wait time between retries
- User-friendly error messages

### Model Settings

Default configuration in `app.py`:
```python
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.3,
    convert_system_message_to_human=True
)
```

You can adjust the `temperature` parameter (0.0-1.0) to control output creativity.

## 📊 Output Structure

The analysis provides:

```python
class ResumeAnalysis:
    match_percentage: int              # 0-100 score
    resume_skills: List[str]          # Skills found in resume
    job_required_skills: List[str]    # Skills from job description
    missing_skills: List[str]         # Skills to acquire
    matched_skills: List[str]         # Overlapping skills
    improvement_suggestions: List[str] # Actionable recommendations
    overall_assessment: str           # Summary evaluation
```

## 💡 Tips for Best Results

- **Use Complete Job Descriptions**: Include full requirements and qualifications
- **Update Your Resume**: Ensure your PDF is current and well-formatted
- **Clear Text**: Avoid heavily stylized resumes that may affect text extraction
- **Be Specific**: The more detailed the job description, the more accurate the analysis

## ⚠️ Known Limitations

- Free tier Gemini API has rate limits (requests per minute)
- PDF extraction quality depends on resume formatting
- Analysis quality depends on the detail in job descriptions
- Requires internet connection for API calls

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Google for the Gemini AI API
- LangChain team for the excellent framework
- Streamlit for the intuitive web framework

## 📧 Support

If you encounter any issues or have questions:
1. Check the error message for rate limit notices
2. Ensure your API key is valid and has quota available
3. Verify all dependencies are properly installed

---

**Made with ❤️ for job seekers everywhere**
