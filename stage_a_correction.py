import google.generativeai as genai
import json
from concurrent.futures import ThreadPoolExecutor

def process_one(index, text, api_key, settings):
    if not text: return {"error": "No text"}
    
    genai.configure(api_key=api_key)
    
    # Use config settings
    model = genai.GenerativeModel(
        settings['model'],
        generation_config={
            "response_mime_type": "application/json",
            "temperature": settings['temperature']
        }
    )
    
    prompt = f"""
    You are a Class 12 Math Expert.
    INPUT: Raw transcript.
    TASK: Extract structured notes.
    
    RULES:
    1. Translate Hindi to Academic English.
    2. Fix all math notation (use LaTeX format for formulas inside JSON strings).
    3. Ignore filler.
    
    JSON STRUCTURE:
    {{
        "Concepts": "Definitions",
        "Formulas": "Equations",
        "Tricks": "Shortcuts",
        "Notes": "Key points",
        "Practice": "Questions"
    }}
    
    TRANSCRIPT: {text[:50000]} 
    """
    
    try:
        resp = model.generate_content(prompt)
        return json.loads(resp.text)
    except Exception as e:
        return {"error": str(e)}

def process_all_videos(texts, rotator, settings):
    results = [None] * len(texts)
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = []
        for i, text in enumerate(texts):
            key = rotator.get_key(i)
            futures.append(executor.submit(process_one, i, text, key, settings))
        
        for i, f in enumerate(futures):
            results[i] = f.result()
            
    return results