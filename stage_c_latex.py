import google.generativeai as genai
from google.generativeai.types import FinishReason
from concurrent.futures import ThreadPoolExecutor
import re

def create_prompt(section, content, topic):
    """
    Creates a prompt optimized for Gemini 3 Flash with Thought Signatures.
    """
    return f"""
    You are an advanced LaTeX Mathematician (Gemini 3 Standards).
    
    TOPIC: {topic}
    SECTION: {section}
    RAW CONTENT: 
    {content[:150000]} 

    YOUR GOAL: Create a massive, detailed, university-level LaTeX document.
    
    ### STEP 1: THOUGHT SIGNATURE (Internal Monologue)
    Before writing any code, enclose your reasoning in <thinking> tags.
    - Verify the trigonometric identities involved.
    - Check the calculus steps for errors in the source text.
    - Plan the structure of the document.
    
    ### STEP 2: LATEX GENERATION
    Write the standalone LaTeX code.
    - Use 'article' class.
    - Use \\usepackage{{amsmath,amssymb,tcolorbox,geometry,fancyhdr}}
    - COLORS: Use tcolorbox for all theorems and formulas.
    - MATH: Ensure strict rigor. No skipped steps in proofs.
    
    OUTPUT FORMAT:
    <thinking>
    (Your logic checking goes here...)
    </thinking>
    
    \\documentclass{{article}}
    ...
    \\end{{document}}
    """

def generate_with_safety_valve(model, prompt):
    """
    The Safety Valve: Handles 64k token generation via recursive continuation.
    """
    full_text = ""
    current_prompt = prompt
    continuation_count = 0
    
    while True:
        try:
            # Generate content
            response = model.generate_content(current_prompt)
            
            # Append text
            chunk = response.text
            full_text += chunk
            
            # Check why it stopped
            if response.candidates[0].finish_reason == FinishReason.MAX_TOKENS:
                print(f"    ⚠️  Hit Token Limit. Activating Safety Valve (Pass {continuation_count+1})...")
                
                # Create continuation prompt
                # We give it the last few sentences to help it find its place
                last_chars = chunk[-500:] 
                current_prompt = f"""
                SYSTEM ALERT: You were cut off due to token limits.
                
                PREVIOUS CONTEXT ENDED WITH:
                "...{last_chars}"
                
                INSTRUCTION:
                Continue the LaTeX code EXACTLY where you left off. 
                Do not repeat the last sentence. 
                Do not output any markdown or thinking tags, just the raw code continuation.
                """
                continuation_count += 1
                
                # Fail-safe to prevent infinite loops
                if continuation_count > 5:
                    print("    ❌ Emergency Stop: Too many continuations.")
                    break
            else:
                # Finished normally
                break
                
        except Exception as e:
            return f"% API Error: {str(e)}"
            
    return full_text

def clean_output(raw_text):
    """
    Removes <thinking> tags and markdown formatting to leave pure LaTeX.
    """
    # 1. Remove Thought Signatures (Dotall ensures it captures newlines)
    clean = re.sub(r'<thinking>.*?</thinking>', '', raw_text, flags=re.DOTALL)
    
    # 2. Remove Markdown fences
    clean = clean.replace("```latex", "").replace("```", "")
    
    return clean.strip()

def generate_one(section, content, topic, key, settings):
    if not content.strip(): return f"% No content for {section}"
    
    genai.configure(api_key=key)
    
    # Configure with Gemini 3 settings
    model = genai.GenerativeModel(
        settings['model'],
        generation_config={
            "max_output_tokens": settings['max_output_tokens'],
            "temperature": settings['temperature']
        }
    )
    
    prompt = create_prompt(section, content, topic)
    
    try:
        raw_output = generate_with_safety_valve(model, prompt)
        final_latex = clean_output(raw_output)
        return final_latex
    except Exception as e:
        return f"% Critical Error generating {section}: {str(e)}"

def generate_all_latex(merged_data, topic, rotator, settings):
    results = {}
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {}
        for i, (section, content) in enumerate(merged_data.items()):
            key = rotator.get_key(i)
            futures[section] = executor.submit(generate_one, section, content, topic, key, settings)
            
        for section, f in futures.items():
            results[section] = f.result()
    return results