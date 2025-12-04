import os
# Import the 'os' module to interact with the operating system
# This allows us to read environment variables and file paths

from dotenv import load_dotenv
# Import load_dotenv to read variables from the .env file
# This keeps our API keys secure and separate from the code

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
        """Validate that required configuration is present
        
        This method checks if the API key exists before the app runs.
        If the key is missing, it raises an error with helpful instructions.
        
        Returns:
            bool: True if validation passes
            
        Raises:
            ValueError: If API key is not found
        """
        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY not found. Please set it in your .env file.\n"
                "Get your API key from: https://makersuite.google.com/app/apikey"
            )
        return True