#!/usr/bin/env python3
import argparse
import json
import sys
import os
from pathlib import Path
from datetime import datetime

# Import core modules
# If these imports fail, it means the 'core' folder is missing or empty
from core.transcript_downloader import download_transcript
from core.srt_cleaner import clean_srt
from core.key_rotator import KeyRotator
from core.section_aggregator import SectionAggregator

# Import stage modules
from stages.stage_a_correction import process_all_videos
from stages.stage_c_latex import generate_all_latex

def load_config():
    """Load configuration from config.json"""
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        
        # Check if user forgot to add keys
        if config['api_keys'][0].startswith("YOUR_KEY"):
            print("❌ STOP: You need to paste your API keys into config.json first!")
            sys.exit(1)
            
        return config
    except FileNotFoundError:
        print("❌ ERROR: config.json missing. Run setup.sh or create it.")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--links', required=True, help='Path to text file with YouTube URLs')
    parser.add_argument('--topic', required=True, help='Name of the topic (e.g., Calculus_Ch1)')
    parser.add_argument('--merge-all', action='store_true', help='Combine all notes into one big PDF source')
    args = parser.parse_args()

    # 1. Setup
    config = load_config()
    rotator = KeyRotator(config['api_keys'])
    settings = config['api_settings']
    
    # Create Timestamped Output Folder
    # Example: output/Calculus_Ch1_1430/
    folder_name = f"{args.topic.replace(' ', '_')}_{datetime.now().strftime('%H%M')}"
    out_path = Path('output') / folder_name
    out_path.mkdir(parents=True, exist_ok=True)
    
    # Load Links
    try:
        with open(args.links, 'r') as f:
            links = [l.strip() for l in f if l.strip()]
    except FileNotFoundError:
        print(f"❌ ERROR: Link file '{args.links}' not found.")
        sys.exit(1)

    print(f"🚀 STARTING FACTORY (Engine: {settings['model']})")
    print(f"📂 Saving to: {out_path}")

    # 2. Stage A: Download & Clean
    print("\n[Stage 1/4] Downloading Transcripts...")
    transcripts = []
    # Limit to 10 videos as per design
    for i, link in enumerate(links[:10]): 
        print(f"  > Video {i+1}...", end=" ", flush=True)
        path = download_transcript(link, str(out_path), i+1)
        if path:
            text = clean_srt(path)
            transcripts.append(text)
            print("✅")
        else:
            transcripts.append(None)
            print("❌ (Skipping)")

    # 3. Stage A (Part 2): AI Processing
    print("\n[Stage 2/4] AI Analysis & Structuring...")
    video_notes = process_all_videos(transcripts, rotator, settings)

    # 4. Stage B: Aggregation
    print("\n[Stage 3/4] Merging Knowledge...")
    aggregator = SectionAggregator()
    for i, note in enumerate(video_notes):
        if note and "error" not in note:
            aggregator.add_video(note, i+1)
    
    merged_data = aggregator.get_merged()

    # 5. Stage C: Gemini 3 LaTeX Generation
    print("\n[Stage 4/4] Generating Massive LaTeX (Thinking Mode)...")
    latex_files = generate_all_latex(merged_data, args.topic, rotator, settings)

    # 6. Save Files
    print("\n💾 SAVING FILES:")
    
    if args.merge_all:
        # Create one master file
        full_doc = "\\documentclass{article}\n\\usepackage{amsmath,amssymb,tcolorbox,geometry,fancyhdr}\n"
        full_doc += "\\geometry{margin=1in}\n\\begin{document}\n"
        full_doc += f"\\title{{{args.topic}}}\n\\maketitle\n\n"
        
        for section, content in latex_files.items():
            # Robustly extract body content (remove preamble if present)
            if "\\begin{document}" in content:
                body = content.split('\\begin{document}')[-1].split('\\end{document}')[0]
            else:
                body = content # Fallback if AI didn't output full structure
            full_doc += f"\\section{{{section}}}\n{body}\n\n"
            
        full_doc += "\\end{document}"
        
        final_path = out_path / f"FULL_NOTES_{args.topic}.tex"
        with open(final_path, "w") as f:
            f.write(full_doc)
        print(f"  📄 {final_path} (Ready for VerbTeX)")
        
    else:
        # Save separate files per section
        for section, content in latex_files.items():
            fname = out_path / f"{section}.tex"
            with open(fname, "w") as f:
                f.write(content)
            print(f"  📄 {fname}")

    print("\n✅ DONE! Compile the .tex files to see the results.")

if __name__ == "__main__":
    main()