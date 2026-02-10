import os
import sys
import re
from pathlib import Path
from dotenv import load_dotenv
import yt_dlp

# Import functions from existing transcribe module
from transcribe import (
    client,
    OUTPUT_DIR,
    transcribe_audio,
    clean_and_identify_languages,
    translate_to_full_telugu,
    translate_to_full_english,
    preserve_mixed_language,
    save_output
)

# Load environment variables
load_dotenv()

# Temp directory for downloaded audio
TEMP_DIR = Path("temp")

def sanitize_filename(title: str) -> str:
    """Sanitize the video title for use as filename."""
    # Remove invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '', title)
    # Replace spaces with underscores
    sanitized = sanitized.replace(' ', '_')
    # Limit length
    return sanitized[:50]

def download_youtube_audio(url: str) -> Path:
    """Download audio from YouTube video and return the file path."""
    TEMP_DIR.mkdir(exist_ok=True)
    
    # yt-dlp options for downloading audio only
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': str(TEMP_DIR / '%(title)s.%(ext)s'),
        'quiet': False,
        'no_warnings': False,
    }
    
    print(f"\n📥 Downloading audio from YouTube...")
    print(f"   URL: {url}")
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        # Get video info first
        info = ydl.extract_info(url, download=False)
        video_title = info.get('title', 'video')
        duration = info.get('duration', 0)
        
        print(f"   Title: {video_title}")
        print(f"   Duration: {duration // 60}:{duration % 60:02d}")
        
        # Download the audio
        ydl.download([url])
        
        # Find the downloaded file
        sanitized_title = sanitize_filename(video_title)
        
        # Look for the downloaded mp3 file
        for file in TEMP_DIR.iterdir():
            if file.suffix.lower() == '.mp3':
                return file
    
    raise FileNotFoundError("Could not find downloaded audio file")

def process_youtube_url(url: str):
    """Download YouTube audio and process through transcription pipeline."""
    
    # Check if API key is set
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your_openai_api_key_here":
        print("❌ Error: Please set your OpenAI API key in the .env file")
        sys.exit(1)
    
    # Create output directory
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    try:
        # Step 1: Download audio from YouTube
        audio_path = download_youtube_audio(url)
        filename = audio_path.stem
        
        print(f"\n✅ Audio downloaded: {audio_path}")
        
        # Step 2: Transcribe with Whisper
        print(f"\n{'='*60}")
        print(f"Processing: {audio_path.name}")
        print(f"{'='*60}")
        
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
        
        # Step 5: Mixed language version
        print("\n[5/5] Preserving mixed language format...")
        mixed = preserve_mixed_language(cleaned_transcript)
        save_output(filename, mixed, "mixed")
        
        print(f"\n{'='*60}")
        print(f"✅ Completed! Check the 'output' folder for results.")
        print(f"{'='*60}")
        
        # Cleanup: remove temp audio file
        print(f"\n🧹 Cleaning up temporary files...")
        audio_path.unlink()
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)

def main():
    if len(sys.argv) < 2:
        # Interactive mode
        print("=" * 60)
        print("  YouTube Telugu-English Transcriber")
        print("=" * 60)
        url = input("\nEnter YouTube URL: ").strip()
    else:
        url = sys.argv[1]
    
    if not url:
        print("❌ Error: Please provide a YouTube URL")
        sys.exit(1)
    
    # Validate URL (basic check)
    if not ('youtube.com' in url or 'youtu.be' in url):
        print("⚠️  Warning: URL doesn't appear to be a YouTube link")
        proceed = input("Continue anyway? (y/n): ").strip().lower()
        if proceed != 'y':
            sys.exit(0)
    
    process_youtube_url(url)

if __name__ == "__main__":
    main()
