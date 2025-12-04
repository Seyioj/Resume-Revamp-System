import google.generativeai as genai
# Import Google's Generative AI library for accessing Gemini
from config import Config
# Import our configuration class to get API settings
import re

class GeminiClient:
    """Client for interacting with Google Gemini API
    
    This class handles all communication with Google's Gemini AI.
    It sends requests and processes responses for resume analysis."""
    
    def __init__(self):
        # Validate that API key exists (raises error if missing)
        Config.validate()

        genai.configure(api_key=Config.GEMINI_API_KEY)

        #Create a model instance we can use to generate content
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def analyze_resume(self, resume_text, job_description):
        """
    Analyze resume against job description and return match score with analysis
        
        This method compares a resume to a job posting and provides:
        - A numerical match score (0-100)
        - List of strengths
        - Missing keywords
        - Recommendations for improvement
        
        Args:
            resume_text (str): The full text of the resume
            job_description (str): The full text of the job posting
            
        Returns:
            dict: Analysis results containing score, strengths, keywords, recommendations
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
        
        # Send the prompt to Gemini and get a response
        # This makes an API call to Google's servers
        response = self.model.generate_content(prompt)

        # Parse the response text into a structured format
        # This converts the AI's text response into a Python dictionary
        return self._parse_analysis(response.text)
    
    def revamp_resume(self, resume_text, job_description, focus_areas=None):
        """
        Revamp resume to better match job description
        
        This method takes an existing resume and rewrites it to be more
        aligned with a specific job posting while keeping all facts true.
        
        Args:
            resume_text (str): Original resume text
            job_description (str): Target job posting
            focus_areas (list, optional): Specific areas to emphasize
            
        Returns:
            str: Revamped resume text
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

        # Return just the text (no parsing needed here)
        return response.text
    
    def suggest_improvements(self, resume_text):
        """
        General resume improvement suggestions
        
        Provides actionable feedback on a resume without comparing
        it to a specific job posting. Good for general improvements.
        
        Args:
            resume_text (str): The resume to analyze
            
        Returns:
            str: List of improvement suggestions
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

        # Return the suggestions
        return response.text
    
    def extract_keywords(self, job_description):
        """
        Extract key skills and keywords from job description
        
        Pulls out the most important terms, skills, and qualifications
        from a job posting. Useful for understanding what to emphasize.
        
        Args:
            job_description (str): The job posting text
            
        Returns:
            str: Categorized list of keywords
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
        """
        Parse the structured analysis response
        
        This private method converts the AI's formatted text response
        into a Python dictionary for easy use in our app.
        
        Args:
            analysis_text (str): Raw text response from Gemini
            
        Returns:
            dict: Parsed analysis with keys: match_score, strengths, 
            missing_keywords, recommendations, full_analysis
        """
        # Create a dictionary to store the parsed results
        result = {
            'match_score': 0,
            'strengths': [],
            'missing_keywords': [],
            'recommendations': [],
            'full_analysis': analysis_text # Keep the original text too
        }
        
        # Extract match score
        # Use regex to find "MATCH_SCORE: 85" pattern
        # \d+ means "one or more digits"
        score_match = re.search(r'MATCH_SCORE:\s*(\d+)', analysis_text)
        if score_match:
            result['match_score'] = int(score_match.group(1))
        
        # Extract sections
        # Define patterns for each section
        # (?=...) is a "lookahead" - it marks where the section ends
        sections = {
            'strengths': r'STRENGTHS:(.*?)(?=MISSING_KEYWORDS:|RECOMMENDATIONS:|$)',
            'missing_keywords': r'MISSING_KEYWORDS:(.*?)(?=RECOMMENDATIONS:|$)',
            'recommendations': r'RECOMMENDATIONS:(.*?)$'
        }
        
        for key, pattern in sections.items():
            # Search for the pattern in the text
            # re.DOTALL makes . match newlines too
            # re.IGNORECASE makes the search case-insensitive
            match = re.search(pattern, analysis_text, re.DOTALL | re.IGNORECASE)
            if match:

                # Find all lines starting with - or •
                # .+ means "one or more of any character"
                items = re.findall(r'[-•]\s*(.+)', match.group(1))

                # Clean up each item (remove extra whitespace)
                result[key] = [item.strip() for item in items if item.strip()]
        
        return result