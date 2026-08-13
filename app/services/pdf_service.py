from pypdf import PdfReader
def extract_text(path):
    text='\n'.join((p.extract_text() or '') for p in PdfReader(path).pages).strip()
    if not text: raise ValueError('No readable text found. Try a text-based PDF.')
    return text
