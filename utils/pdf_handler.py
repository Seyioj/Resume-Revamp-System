# Import PyPDF2 for basic PDF reading
import PyPDF2

# Import pdfminer for more advanced PDF text extraction
from pdfminer.high_level import extract_text

# Import reportlab components for creating PDFs
from reportlab.lib.pagesizes import letter  # Standard US letter size
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle  # Text styling
from reportlab.lib.units import inch  # Unit conversion
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer  # PDF building blocks
from reportlab.lib.enums import TA_LEFT, TA_CENTER  # Text alignment options

# Import BytesIO to work with PDF data in memory (not on disk)
"""
while a PDF file might look like a simple text document on your screen,
its internal file structure is actually a complex, 
binary format that uses a system of objects and streams to define the exact appearance of the page.
"""
from io import BytesIO

class PDFHandler:
    """
    Handle PDF reading and writing operations
    
    This class provides methods to:
    - Extract text from uploaded PDF resumes
    - Create new PDF files from text
    - Validate PDF files
    """
    
    @staticmethod
    def extract_text_from_pdf(pdf_file):
        """
        Extract text from PDF file using multiple methods for better accuracy
        
        We try two different libraries because some PDFs work better
        with one method than another. This ensures maximum compatibility.
        
        Args:
            pdf_file: File object of the PDF to read
            
        Returns:
            str: Extracted text from the PDF
            
        Raises:
            Exception: If text extraction fails
        """
        try:
            #  METHOD 1: Try pdfminer (better for complex PDFs) ===
            
            # Reset file pointer to the beginning
            # This is like rewinding a cassette tape to the start
            pdf_file.seek(0)
            
            # Use pdfminer to extract all text from the PDF
            text = extract_text(pdf_file)
            
            # Check if we got good results (more than 50 characters)
            if text and len(text.strip()) > 50:
                # Success! Return the text without extra whitespace
                return text.strip()
            
            # METHOD 2: Fallback to PyPDF2 ===
            
            # Reset file pointer again for the second attempt
            pdf_file.seek(0)
            
            # Create a PDF reader object
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Initialize empty string to store text
            text = ""
            
            # Loop through each page in the PDF
            for page in pdf_reader.pages:
                # Extract text from this page and add it to our string
                # Add a newline after each page
                text += page.extract_text() + "\n"
            
            # Return the combined text from all pages
            return text.strip()
        
        except Exception as e:
            # If both methods fail, raise an error with details
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    @staticmethod
    def create_pdf(content, filename="revamped_resume.pdf"):
        """
        Create a professional PDF from text content
        
        This takes plain text and converts it into a nicely formatted
        PDF document with proper styling and layout.
        
        Args:
            content (str): Text content to put in the PDF
            filename (str): Name for the PDF (not actually used, kept for compatibility)
            
        Returns:
            BytesIO: PDF file data in memory (ready to download)
        """
        # Create a BytesIO object to store the PDF in memory
        # This is like a virtual file that doesn't touch the hard drive
        buffer = BytesIO()
        
        # Create a PDF document with specific settings
        doc = SimpleDocTemplate(
            buffer,  # Where to save the PDF
            pagesize=letter,  # US Letter size (8.5" x 11")
            rightMargin=72,   # 1 inch right margin (72 points = 1 inch)
            leftMargin=72,    # 1 inch left margin
            topMargin=72,     # 1 inch top margin
            bottomMargin=72   # 1 inch bottom margin
        )
        
        #  DEFINE TEXT STYLES 
        
        # Get default styles from reportlab
        styles = getSampleStyleSheet()
        
        # Create a custom style for titles
        title_style = ParagraphStyle(
            'CustomTitle',  # Name of this style
            parent=styles['Heading1'],  # Base it on Heading1
            fontSize=18,  # Large text
            textColor='#2C3E50',  # Dark blue-gray color
            spaceAfter=12,  # Space after the title
            alignment=TA_CENTER,  # Center the text
            bold=True  # Make it bold
        )
        
        # Create a custom style for section headings
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],  # Base on Heading2
            fontSize=14,  # Medium-large text
            textColor='#34495E',  # Slightly lighter blue-gray
            spaceAfter=8, 
            spaceBefore=12,  
            bold=True  
        )
        
        # Create a custom style for normal body text
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],  # Base on normal body text
            fontSize=11,  # Standard reading size
            leading=14,  #  (space between lines)
            alignment=TA_LEFT,  
            spaceAfter=6  
        )
        
        #  BUILD THE DOCUMENT 
        
        # Create a list to hold all the PDF elements (paragraphs, spaces, etc.)
        story = []
        
        
        lines = content.split('\n')
        
        # Process each line and convert it to PDF elements
        for line in lines:
            # Remove leading/trailing whitespace
            line = line.strip()
            
            # line spacing
            if not line:
                story.append(Spacer(1, 0.1*inch))  # Add 0.1 inch vertical space
                continue
            
            # Detect if this line is a heading
            # Headings are either ALL CAPS and short, or start with #
            if line.isupper() and len(line) < 50:
                #  Heading
                para = Paragraph(line, heading_style)
                story.append(para)
            elif line.startswith('#'):
                # Markdown-style heading (e.g., "# Summary")
                # Remove the # symbols and use heading style
                para = Paragraph(line.replace('#', '').strip(), heading_style)
                story.append(para)
            else:
                
                # Clean up special characters that might break XML/HTML
                line = line.replace('&', '&amp;')  
                line = line.replace('<', '&lt;')   
                line = line.replace('>', '&gt;')   
                
                # Create a paragraph with body style
                para = Paragraph(line, body_style)
                story.append(para)
        
        # Build the PDF by processing all elements in the story list
        doc.build(story)
        
        # Reset the buffer position to the beginning
        # So when someone downloads it, they get the whole file
        buffer.seek(0)
        
    
        return buffer
    
    @staticmethod
    def validate_pdf(pdf_file, max_size_mb=10):
        """
        Validate PDF file size and format
        
        Before processing a PDF, we check that it's:
        1. Not too large (would take too long to process)
        2. Actually a valid PDF file
        
        Args:
            pdf_file: The PDF file to validate
            max_size_mb (int): Maximum allowed size in megabytes
            
        Returns:
            bool: True if validation passes
            
        Raises:
            ValueError: If file is too large or invalid
        """
        # CHECK FILE SIZE 
        
        pdf_file.seek(0, 2)
        
        # Get the file size in bytes)
        file_size_bytes = pdf_file.tell()
        
        # Convert bytes to megabytes
        # 1 MB = 1024 KB = 1024 * 1024 bytes
        size_mb = file_size_bytes / (1024 * 1024)
        
        
        pdf_file.seek(0)
        
        # Check if file is too large
        if size_mb > max_size_mb:
            raise ValueError(f"PDF file too large. Maximum size is {max_size_mb}MB")
        
        # === CHECK FILE FORMAT ===
        
        
        try:
            # Attempt to open with PyPDF2
            PyPDF2.PdfReader(pdf_file)
            
            
            pdf_file.seek(0)
            
            # If we got here, the file is valid
            return True
            
        except Exception as e:
        
            raise ValueError(f"Invalid PDF file: {str(e)}")