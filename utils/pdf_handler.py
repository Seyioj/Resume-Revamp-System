import PyPDF2
from pdfminer.high_level import extract_text
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from io import BytesIO

class PDFHandler:
    """Handle PDF reading and writing operations"""
    
    @staticmethod
    def extract_text_from_pdf(pdf_file):
        """
        Extract text from PDF file using multiple methods for better accuracy
        """
        try:
            # Method 1: Try pdfminer (better for complex PDFs)
            pdf_file.seek(0)
            text = extract_text(pdf_file)
            
            if text and len(text.strip()) > 50:
                return text.strip()
            
            # Method 2: Fallback to PyPDF2
            pdf_file.seek(0)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            return text.strip()
        
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    @staticmethod
    def create_pdf(content, filename="revamped_resume.pdf"):
        """
        Create a professional PDF from text content
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Define styles
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor='#2C3E50',
            spaceAfter=12,
            alignment=TA_CENTER,
            bold=True
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor='#34495E',
            spaceAfter=8,
            spaceBefore=12,
            bold=True
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=11,
            leading=14,
            alignment=TA_LEFT,
            spaceAfter=6
        )
        
        # Build document
        story = []
        
        # Parse content and add to story
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            if not line:
                story.append(Spacer(1, 0.1*inch))
                continue
            
            # Detect headings (all caps or followed by ====)
            if line.isupper() and len(line) < 50:
                para = Paragraph(line, heading_style)
                story.append(para)
            elif line.startswith('#'):
                # Markdown-style heading
                para = Paragraph(line.replace('#', '').strip(), heading_style)
                story.append(para)
            else:
                # Clean up special characters for reportlab
                line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                para = Paragraph(line, body_style)
                story.append(para)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        return buffer
    
    @staticmethod
    def validate_pdf(pdf_file, max_size_mb=10):
        """
        Validate PDF file size and format
        """
        # Check file size
        pdf_file.seek(0, 2)  # Seek to end
        size_mb = pdf_file.tell() / (1024 * 1024)
        pdf_file.seek(0)  # Reset to beginning
        
        if size_mb > max_size_mb:
            raise ValueError(f"PDF file too large. Maximum size is {max_size_mb}MB")
        
        # Try to read PDF
        try:
            PyPDF2.PdfReader(pdf_file)
            pdf_file.seek(0)
            return True
        except Exception as e:
            raise ValueError(f"Invalid PDF file: {str(e)}")
