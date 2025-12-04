import gradio as gr

# Import Gradio for creating the web interface
from utils.gemini_client import GeminiClient
from utils.pdf_handler import PDFHandler
import os

# Initialize Gemini client
try:
    gemini_client = GeminiClient()
    api_initialized = True
    error_message = ""
except ValueError as e:
    api_initialized = False
    error_message = str(e)



def analyze_resume_fn(resume_file, job_description):
    """Analyze resume against job description
    
    This function is called when the user clicks "Analyze Resume".
    It extracts text from the resume, sends it to Gemini AI,
    and returns formatted results.
    
    Args:
        resume_file: Uploaded file object (PDF or TXT)
        job_description (str): Text of the job posting
        
    Returns:
        tuple: (score_html, strengths_text, missing_text, recommendations_text)
               Four strings containing formatted analysis results
    """
    if not api_initialized:
        return f"❌ Error: {error_message}", None, None, None
    
     # Check if user uploaded a file
    if resume_file is None:
        return "⚠️ Please upload a resume file.", None, None, None
    
    if not job_description or len(job_description.strip()) < 50:
        return "⚠️ Please provide a detailed job description (at least 50 characters).", None, None, None
    
    try:
        
        # Check file extension to determine pdf
        if resume_file.name.endswith('.pdf'):
             # It's a PDF - use PDF extraction
            with open(resume_file.name, 'rb') as f:
                resume_text = PDFHandler.extract_text_from_pdf(f)
        else:
             # It's a text file - just read it directly
            with open(resume_file.name, 'r', encoding='utf-8') as f:
                resume_text = f.read()
        
        # Analyze with Gemini
        results = gemini_client.analyze_resume(resume_text, job_description)
        
        # Format results
        match_score = results['match_score']
        
        # Create score display
        if match_score >= 80:
         # Excellent match - green
            score_html = f"<h2 style='color: #28a745;'>🎯 Match Score: {match_score}%</h2><p style='color: #28a745;'>Excellent Match!</p>"
        elif match_score >= 60:
            # Good match - yellow/orange
            score_html = f"<h2 style='color: #ffc107;'>🎯 Match Score: {match_score}%</h2><p style='color: #ffc107;'>Good Match</p>"
        else:
             # Needs improvement - red
            score_html = f"<h2 style='color: #dc3545;'>🎯 Match Score: {match_score}%</h2><p style='color: #dc3545;'>Needs Improvement</p>"
        
        # Format strengths
        strengths_text = "### ✅ Strengths\n\n"
        if results['strengths']:
            for strength in results['strengths']:
                strengths_text += f"- {strength}\n"
        else:
            strengths_text += "No specific strengths identified.\n"
        
        # Format missing keywords
        missing_text = "### ⚠️ Missing Keywords\n\n"
        if results['missing_keywords']:
            for keyword in results['missing_keywords']:
                missing_text += f"- {keyword}\n"
        else:
            missing_text += "All important keywords are present!\n"
        
        # Format recommendations
        recommendations_text = "### 🎯 Recommendations\n\n"
        if results['recommendations']:
            for rec in results['recommendations']:
                recommendations_text += f"- {rec}\n"
        else:
            recommendations_text += "No recommendations at this time.\n"
        
        return score_html, strengths_text, missing_text, recommendations_text
    
    except Exception as e:
        return f"❌ Error during analysis: {str(e)}", None, None, None

def revamp_resume_fn(resume_file, job_description, focus_areas):
    """Revamp resume to match job description
    
    Called when user clicks "Revamp My Resume".
    Sends resume to AI for rewriting to match the job better.
    
    Args:
        resume_file: Uploaded resume file
        job_description (str): Target job posting
        focus_areas (list): Selected focus areas (or empty list)
        
    Returns:
        str: Markdown-formatted revamped resume
        """
    if not api_initialized:
        return f"❌ Error: {error_message}"
    
    if resume_file is None:
        return "⚠️ Please upload a resume file."
    
    if not job_description or len(job_description.strip()) < 50:
        return "⚠️ Please provide a detailed job description."
    
    try:
        # Extract text from resume
        if resume_file.name.endswith('.pdf'):
            with open(resume_file.name, 'rb') as f:
                resume_text = PDFHandler.extract_text_from_pdf(f)
        else:
            with open(resume_file.name, 'r', encoding='utf-8') as f:
                resume_text = f.read()
        
        # Handle focus areas
        # If user selected any, pass them; otherwise pass None
        focus_list = focus_areas if focus_areas else None
        revamped = gemini_client.revamp_resume(resume_text, job_description, focus_list)
        
        return f"✅ Resume Revamped Successfully!\n\n{revamped}"
    
    except Exception as e:
        return f"❌ Error during revamp: {str(e)}"

def get_suggestions_fn(resume_file):
    """Get general improvement suggestions
    
    Called when user clicks "Get Suggestions".
    Provides general feedback without comparing to a specific job.
    
    Args:
        resume_file: Uploaded resume file
        
    Returns:
        str: Markdown-formatted suggestions
    """
    if not api_initialized:
        return f"❌ Error: {error_message}"
    
    if resume_file is None:
        return "⚠️ Please upload a resume file."
    
    try:
        # Extract text from resume
        if resume_file.name.endswith('.pdf'):
            with open(resume_file.name, 'rb') as f:
                resume_text = PDFHandler.extract_text_from_pdf(f)
        else:
            with open(resume_file.name, 'r', encoding='utf-8') as f:
                resume_text = f.read()
        
        # Get suggestions from Gemini
        suggestions = gemini_client.suggest_improvements(resume_text)
        
        return f"✅ Suggestions Generated!\n\n{suggestions}"
    
    except Exception as e:
        return f"❌ Error: {str(e)}"

def extract_keywords_fn(job_description):
    """Extract keywords from job description
    
    Called when user clicks "Extract Keywords".
    Pulls out important terms from a job posting.
    
    Args:
        job_description (str): Text of job posting
        
    Returns:
        str: Markdown-formatted keywords grouped by category"""
    if not api_initialized:
        return f"❌ Error: {error_message}"
    
    if not job_description or len(job_description.strip()) < 50:
        return "⚠️ Please provide a detailed job description."
    
    try:
        keywords = gemini_client.extract_keywords(job_description)
        return f"✅ **Keywords Extracted!**\n\n{keywords}"
    
    except Exception as e:
        return f"❌ Error: {str(e)}"

# Create the web interface using Gradio's Blocks API
# Blocks allows  to create a custom layout with tabs, rows, columns, etc.
with gr.Blocks() as demo:
    
    # Header
    gr.HTML("<h1 class='title'>📄 Resume Revamp System</h1>")
    gr.HTML("<p class='subtitle'>Optimize your resume with AI-powered analysis and revamping</p>")
    
    # Check API initialization
    if not api_initialized:
        gr.Markdown(f"""
         ⚠️ API Configuration Required
        
        {error_message}
        
        Steps to fix: bcus we uploaded to git and made public 
        1. Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
        2. Create a `.env` file in your project directory
        3. Add: `GEMINI_API_KEY=your_key_here`
        4. Restart the application
        """)
    else:
        gr.Markdown("### ✅ API Connected Successfully!")
    
    # Tabs for different features
    with gr.Tabs():
        
        # Tab 1: Analyze Resume
        with gr.Tab("🔍 Analyze Resume"):
            gr.Markdown(" Compare your resume against a job description")
            
            with gr.Row():
                with gr.Column():
                    analyze_resume_input = gr.File(
                        label="📎 Upload Resume (PDF or TXT)",
                        file_types=['.pdf', '.txt']
                    )
                with gr.Column():
                    analyze_jd_input = gr.Textbox(
                        label="📝 Job Description",
                        placeholder="Paste the full job description here...",
                        lines=10
                    )
            
            analyze_btn = gr.Button("🚀 Analyze Resume", variant="primary", size="lg")
            
            with gr.Row():
                analyze_score_output = gr.HTML(label="Match Score")
            
            with gr.Row():
                with gr.Column():
                    analyze_strengths_output = gr.Markdown(label="Strengths")
                    analyze_recommendations_output = gr.Markdown(label="Recommendations")
                with gr.Column():
                    analyze_missing_output = gr.Markdown(label="Missing Keywords")
            
            analyze_btn.click(
                fn=analyze_resume_fn,
                inputs=[analyze_resume_input, analyze_jd_input],
                outputs=[analyze_score_output, analyze_strengths_output, 
                        analyze_missing_output, analyze_recommendations_output]
            )
        
        # Tab 2: Revamp Resume
        with gr.Tab("✨ Revamp Resume"):
            gr.Markdown("### Get an AI-optimized version of your resume")
            
            with gr.Row():
                with gr.Column():
                    revamp_resume_input = gr.File(
                        label="📎 Upload Resume",
                        file_types=['.pdf', '.txt']
                    )
                    revamp_focus_input = gr.CheckboxGroup(
                        choices=["Technical Skills", "Leadership", "Achievements", 
                                "Education", "Certifications", "Soft Skills"],
                        label="🎯 Focus Areas (Optional)",
                        info="Select areas to emphasize"
                    )
                with gr.Column():
                    revamp_jd_input = gr.Textbox(
                        label="📝 Job Description",
                        placeholder="Paste the job description here...",
                        lines=10
                    )
            
            revamp_btn = gr.Button("✨ Revamp My Resume", variant="primary", size="lg")
            revamp_output = gr.Markdown(label="Revamped Resume")
            
            revamp_btn.click(
                fn=revamp_resume_fn,
                inputs=[revamp_resume_input, revamp_jd_input, revamp_focus_input],
                outputs=revamp_output
            )
        
        # Tab 3: Get Suggestions
        with gr.Tab("💡 Get Suggestions"):
            gr.Markdown("### Receive general improvement tips for your resume")
            
            suggestions_resume_input = gr.File(
                label="📎 Upload Resume",
                file_types=['.pdf', '.txt']
            )
            suggestions_btn = gr.Button("💡 Get Suggestions", variant="primary", size="lg")
            suggestions_output = gr.Markdown(label="Suggestions")
            
            suggestions_btn.click(
                fn=get_suggestions_fn,
                inputs=suggestions_resume_input,
                outputs=suggestions_output
            )
        
        # Tab 4: Extract Keywords
        with gr.Tab("🎯 Extract Keywords"):
            gr.Markdown("### Extract important keywords and skills from any job description")
            
            keywords_jd_input = gr.Textbox(
                label="📝 Job Description",
                placeholder="Paste the full job description here...",
                lines=15
            )
            keywords_btn = gr.Button("🎯 Extract Keywords", variant="primary", size="lg")
            keywords_output = gr.Markdown(label="Extracted Keywords")
            
            keywords_btn.click(
                fn=extract_keywords_fn,
                inputs=keywords_jd_input,
                outputs=keywords_output
            )
    
    # Footer
    gr.Markdown("""
    !!!
    🔒 Privacy Note
    Your data is processed securely through Google's Gemini API. No data is stored permanently.
    
    📚 Tips for Best Results
    - Use complete, detailed job descriptions for accurate analysis
    - Upload clean, well-formatted resumes
    - Be specific about focus areas when revamping
    """)

# Launch the app
if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        show_error=True
    )
