import pdfplumber
import PyPDF2

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from PDF using pdfplumber (better than PyPDF2 for formatting)."""
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"pdfplumber failed: {e}, trying PyPDF2...")
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e2:
            print(f"PyPDF2 also failed: {e2}")
    return text.strip()


def read_text_file(file_path: str) -> str:
    """Read plain text file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read().strip()


def load_document(file_path: str) -> str:
    """Auto-detect and load PDF or TXT file."""
    if file_path.endswith('.pdf'):
        return extract_text_from_pdf(file_path)
    else:
        return read_text_file(file_path)