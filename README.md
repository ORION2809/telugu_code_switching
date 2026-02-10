# Telugu-English Audio Transcription Tool

This tool transcribes Telugu audio files (with English words mixed in) and produces three types of output:

1. **Full Telugu** - Complete transcription in Telugu, with English words translated to Telugu
2. **Full English** - Complete translation to English
3. **Mixed Language** - Preserves the original language mix (Telugu stays Telugu, English stays English)

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install FFmpeg** (required for YouTube audio extraction):
   - Windows: Download from https://ffmpeg.org/download.html and add to PATH
   - Or use: `winget install ffmpeg`

3. **Configure API Key:**
   - Open the `.env` file
   - Replace `your_openai_api_key_here` with your actual OpenAI API key

---

## Option 1: Transcribe Local Audio Files

1. Place your audio file(s) in the `input` folder
   - Supported formats: `.mp3`, `.mp4`, `.mpeg`, `.mpga`, `.m4a`, `.wav`, `.webm`

2. Run the script:
   ```bash
   python transcribe.py
   ```

3. Check the `output` folder for results.

---

## Option 2: Transcribe from YouTube URL

1. Run the YouTube transcriber:
   ```bash
   python youtube_transcribe.py
   ```

2. Enter the YouTube URL when prompted (or pass it as an argument):
   ```bash
   python youtube_transcribe.py "https://www.youtube.com/watch?v=VIDEO_ID"
   ```

3. The script will:
   - Download the audio from YouTube
   - Transcribe it using Whisper
   - Generate all three output types
   - Save results in the `output` folder

---

## Output Files

For each audio file processed, you'll get:
- `{filename}_raw.txt` - Raw Whisper transcription
- `{filename}_cleaned.txt` - Cleaned transcription with proper Telugu/English script identification
- `{filename}_telugu_full.txt` - Complete Telugu version (all English translated to Telugu)
- `{filename}_english_full.txt` - Complete English translation
- `{filename}_mixed.txt` - Mixed language (Telugu in Telugu script, English in English)

## Requirements

- Python 3.7+
- OpenAI API key with access to Whisper and GPT-4o models
- FFmpeg (for YouTube audio extraction)
