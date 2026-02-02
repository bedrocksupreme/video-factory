import re

def clean_srt(path):
    """Turns .srt file into a single paragraph of text"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
            
        lines = text.split('\n')
        clean_lines = []
        
        for line in lines:
            line = line.strip()
            # Remove line numbers (digits only) and Timestamps (00:00:00 --> ...)
            if line.isdigit() or '-->' in line or not line:
                continue
            clean_lines.append(line)
            
        # Join and remove duplicate spaces
        full_text = " ".join(clean_lines)
        return re.sub(r'\s+', ' ', full_text)
        
    except Exception:
        return ""