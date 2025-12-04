import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for secure API key management"""
    
    # Gemini API Configuration
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    GEMINI_MODEL = 'gemini-2.5-flash'
    
    # Application Settings
    MAX_FILE_SIZE_MB = 10
    SUPPORTED_FORMATS = ['.pdf', '.txt']
    
    # PDF Generation Settings
    PDF_MARGIN = 72
    PDF_FONT_SIZE = 11
    
    @classmethod
    def validate(cls):
        """Validate that required configuration is present"""
        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY not found. Please set it in your .env file.\n"
                "Get your API key from: https://makersuite.google.com/app/apikey"
            )
        return True