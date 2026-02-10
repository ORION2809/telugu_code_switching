import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Directories
INPUT_DIR = Path("input")
OUTPUT_DIR = Path("output")

def transcribe_audio(audio_path: Path) -> str:
    """Transcribe audio file using Whisper API."""
    with open(audio_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="text",
            prompt="నేను తెలుగులో మాట్లాడుతున్నాను, కొన్ని English words కూడా use చేస్తాను."
        )
    return transcript

def clean_and_identify_languages(text: str) -> str:
    """First pass: Clean up transcription and properly identify Telugu vs English words."""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": """You are an expert in Telugu-English code-switching speech recognition.
                
Your task is to analyze this transcription and produce a CLEAN version where:
1. Telugu words are written correctly in Telugu script (తెలుగు)
2. English words are written in English alphabet
3. Fix any script misidentification (e.g., Hindi/Devanagari mistakenly used for Telugu)
4. Correct any obvious transcription errors while preserving the original meaning

The speaker is mixing Telugu and English naturally (code-switching). 
Common English words used in Telugu speech: okay, actually, basically, problem, school, college, phone, computer, meeting, office, etc.

Output ONLY the cleaned transcription with proper script for each language."""
            },
            {
                "role": "user",
                "content": f"Clean up this transcription, ensuring Telugu words are in Telugu script and English words are in English:\n\n{text}"
            }
        ],
        temperature=0.3
    )
    return response.choices[0].message.content

def translate_to_full_telugu(text: str) -> str:
    """Convert entire transcription to Telugu (including English words)."""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": """You are a Telugu language expert specializing in translation.

Your task is to convert the ENTIRE text to Telugu script (తెలుగు లిపి).
- Translate ALL English words to their Telugu equivalents
- Use natural Telugu vocabulary and phrasing
- The output must be 100% in Telugu script with ZERO English words
- Maintain the original meaning and context
- Use commonly understood Telugu words for English technical terms

Example:
Input: "నేను office కి వెళ్తున్నాను, meeting ఉంది"
Output: "నేను కార్యాలయానికి వెళ్తున్నాను, సమావేశం ఉంది"

Output ONLY the Telugu translation, nothing else."""
            },
            {
                "role": "user",
                "content": f"Translate this completely to Telugu (no English words should remain):\n\n{text}"
            }
        ],
        temperature=0.3
    )
    return response.choices[0].message.content

def translate_to_full_english(text: str) -> str:
    """Translate entire transcription to English."""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": """You are a professional Telugu to English translator.

Your task is to translate the ENTIRE text to English.
- Translate all Telugu words/phrases to natural English
- Keep any English words that were already in the original
- Maintain the original meaning, tone, and context
- Use natural English phrasing and grammar
- The output must be 100% in English

Output ONLY the English translation, nothing else."""
            },
            {
                "role": "user",
                "content": f"Translate this completely to English:\n\n{text}"
            }
        ],
        temperature=0.3
    )
    return response.choices[0].message.content

def preserve_mixed_language(text: str) -> str:
    """Keep Telugu as Telugu and English as English in the transcription."""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": """You are an expert in Telugu-English bilingual transcription.

Your task is to format this code-switched speech transcript where:
- Telugu words MUST remain in Telugu script (తెలుగు లిపి)
- English words MUST remain in English alphabet
- Preserve the EXACT language each word was spoken in
- Do NOT translate anything - just ensure correct script usage
- Fix any script errors (e.g., Telugu written in Devanagari should be converted to Telugu script)

This represents natural code-switching where speakers mix both languages.

Example output format:
"నేను tomorrow office కి వెళ్తాను, important meeting ఉంది"

Output ONLY the properly formatted mixed-language transcription."""
            },
            {
                "role": "user",
                "content": f"Format this keeping Telugu in Telugu script and English in English:\n\n{text}"
            }
        ],
        temperature=0.3
    )
    return response.choices[0].message.content

def save_output(filename: str, content: str, suffix: str):
    """Save transcription output to file."""
    output_path = OUTPUT_DIR / f"{filename}_{suffix}.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  ✓ Saved: {output_path}")

def process_audio_file(audio_path: Path):
    """Process a single audio file and generate all three transcription types."""
    filename = audio_path.stem
    print(f"\n{'='*60}")
    print(f"Processing: {audio_path.name}")
    print(f"{'='*60}")
    
    # Step 1: Transcribe audio using Whisper
    print("\n[1/5] Transcribing audio with Whisper...")
    raw_transcript = transcribe_audio(audio_path)
    print(f"  Raw transcription: {raw_transcript[:100]}..." if len(raw_transcript) > 100 else f"  Raw transcription: {raw_transcript}")
    
    # Save raw transcription
    save_output(filename, raw_transcript, "raw")
    
    # Step 2: Clean and identify languages properly
    print("\n[2/5] Cleaning transcription and identifying languages...")
    cleaned_transcript = clean_and_identify_languages(raw_transcript)
    print(f"  Cleaned: {cleaned_transcript[:100]}..." if len(cleaned_transcript) > 100 else f"  Cleaned: {cleaned_transcript}")
    save_output(filename, cleaned_transcript, "cleaned")
    
    # Step 3: Full Telugu version
    print("\n[3/5] Converting to complete Telugu...")
    telugu_full = translate_to_full_telugu(cleaned_transcript)
    save_output(filename, telugu_full, "telugu_full")
    
    # Step 4: Full English version
    print("\n[4/5] Translating to complete English...")
    english_full = translate_to_full_english(cleaned_transcript)
    save_output(filename, english_full, "english_full")
    
    # Step 5: Mixed language version (Telugu + English as spoken)
    print("\n[5/5] Preserving mixed language format...")
    mixed = preserve_mixed_language(cleaned_transcript)
    save_output(filename, mixed, "mixed")
    
    print(f"\n✅ Completed processing: {audio_path.name}")

def main():
    # Check if API key is set
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
        print("❌ Error: Please set your OpenAI API key in the .env file")
        sys.exit(1)
    
    # Create output directory if it doesn't exist
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    # Supported audio formats
    audio_extensions = {".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".wav", ".webm"}
    
    # Find all audio files in input directory
    audio_files = [f for f in INPUT_DIR.iterdir() if f.suffix.lower() in audio_extensions]
    
    if not audio_files:
        print(f"❌ No audio files found in '{INPUT_DIR}' folder.")
        print(f"   Supported formats: {', '.join(audio_extensions)}")
        sys.exit(1)
    
    print(f"Found {len(audio_files)} audio file(s) to process.")
    
    # Process each audio file
    for audio_path in audio_files:
        try:
            process_audio_file(audio_path)
        except Exception as e:
            print(f"\n❌ Error processing {audio_path.name}: {str(e)}")
    
    print(f"\n{'='*60}")
    print("All files processed! Check the 'output' folder for results.")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
