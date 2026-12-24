# Resume Parser

A simple Python script that reads PDF and DOCX resumes from a local folder, extracts structured details using Groq and Pydantic, compares them against a job description, and prints the top 2 matching candidates.

## What it does
- Reads `.pdf` and `.docx` files from a `resumes/` folder
- Parses each resume and the job description into structured JSON
- Scores each candidate from 1 to 10 against the job description
- Lists matching skills, missing skills, strengths, gaps, and a short summary
- Outputs the top 2 candidates

## Setup

1. Clone the repo:
   ```bash
   git clone [https://github.com/BhushanMalviya02/resume_parser.git](https://github.com/BhushanMalviya02/resume_parser.git)
   cd resume_parser
   ```

2. Install dependencies using `uv`:
   ```bash
   uv sync
   ```

3. Create a `.env` file in the root folder and add your Groq API key:
   ```env
   GROQ_API_KEY=your_api_key_here
   ```

4. Create a `resumes/` folder and place your `.pdf` or `.docx` resumes inside it.

## Run

```bash
uv run python main_rp.py
```

## Notes
- The `.env` file and `resumes/` folder are ignored by Git to keep API keys and personal documents private.
