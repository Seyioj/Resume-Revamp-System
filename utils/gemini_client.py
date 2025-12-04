import google.generativeai as genai
from config import Config
import re

class GeminiClient:
    """Client for interacting with Google Gemini API"""
    
    def __init__(self):
        Config.validate()
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def analyze_resume(self, resume_text, job_description):
        """
        Analyze resume against job description and return match score with analysis
        """
        prompt = f"""
        You are an expert ATS (Applicant Tracking System) and resume optimization specialist.
        
        Analyze the following resume against the job description and provide:
        1. A match score (0-100) based on keyword alignment, skills match, and relevance
        2. Key strengths that align with the job
        3. Missing keywords and skills from the job description
        4. Specific recommendations for improvement
        
        Job Description:
        {job_description}
        
        Resume:
        {resume_text}
        
        Provide your analysis in the following format:
        MATCH_SCORE: [number]
        
        STRENGTHS:
        - [strength 1]
        - [strength 2]
        ...
        
        MISSING_KEYWORDS:
        - [keyword 1]
        - [keyword 2]
        ...
        
        RECOMMENDATIONS:
        - [recommendation 1]
        - [recommendation 2]
        ...
        """
        
        response = self.model.generate_content(prompt)
        return self._parse_analysis(response.text)
    
    def revamp_resume(self, resume_text, job_description, focus_areas=None):
        """
        Revamp resume to better match job description
        """
        focus_prompt = ""
        if focus_areas:
            focus_prompt = f"\nFocus especially on: {', '.join(focus_areas)}"
        
        prompt = f"""
        You are an expert resume writer and career coach.
        
        Revamp the following resume to better match the job description while maintaining truthfulness.
        
        Guidelines:
        - Optimize for ATS (Applicant Tracking System)
        - Incorporate relevant keywords naturally
        - Improve formatting and structure
        - Enhance bullet points with action verbs and quantifiable achievements
        - Maintain all factual information (do not fabricate experience)
        - Keep professional tone{focus_prompt}
        
        Job Description:
        {job_description}
        
        Original Resume:
        {resume_text}
        
        Provide the revamped resume in a clean, professional format.
        """
        
        response = self.model.generate_content(prompt)
        return response.text
    
    def suggest_improvements(self, resume_text):
        """
        General resume improvement suggestions
        """
        prompt = f"""
        Review this resume and provide specific, actionable improvements for:
        1. Formatting and structure
        2. Content and impact
        3. Grammar and clarity
        4. Professional presentation
        
        Resume:
        {resume_text}
        
        Provide 5-10 specific suggestions.
        """
        
        response = self.model.generate_content(prompt)
        return response.text
    
    def extract_keywords(self, job_description):
        """
        Extract key skills and keywords from job description
        """
        prompt = f"""
        Extract the most important keywords, skills, and qualifications from this job description.
        Focus on:
        - Technical skills
        - Soft skills
        - Required qualifications
        - Preferred qualifications
        - Industry-specific terms
        
        Job Description:
        {job_description}
        
        List them as a bulleted list, grouped by category.
        """
        
        response = self.model.generate_content(prompt)
        return response.text
    
    def _parse_analysis(self, analysis_text):
        """Parse the structured analysis response"""
        result = {
            'match_score': 0,
            'strengths': [],
            'missing_keywords': [],
            'recommendations': [],
            'full_analysis': analysis_text
        }
        
        # Extract match score
        score_match = re.search(r'MATCH_SCORE:\s*(\d+)', analysis_text)
        if score_match:
            result['match_score'] = int(score_match.group(1))
        
        # Extract sections
        sections = {
            'strengths': r'STRENGTHS:(.*?)(?=MISSING_KEYWORDS:|RECOMMENDATIONS:|$)',
            'missing_keywords': r'MISSING_KEYWORDS:(.*?)(?=RECOMMENDATIONS:|$)',
            'recommendations': r'RECOMMENDATIONS:(.*?)$'
        }
        
        for key, pattern in sections.items():
            match = re.search(pattern, analysis_text, re.DOTALL | re.IGNORECASE)
            if match:
                items = re.findall(r'[-•]\s*(.+)', match.group(1))
                result[key] = [item.strip() for item in items if item.strip()]
        
        return result