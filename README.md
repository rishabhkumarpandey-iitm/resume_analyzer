# AI Resume & Job Description Analyzer

Compare a PDF resume with a job description using Google's Gemini API. The
dashboard extracts text from the PDF in memory and returns a structured
assessment of the candidate's fit, skills, and resume bullet points.

## Setup

1. Install Python 3.10 or later.
2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

   On Windows PowerShell, activate it with:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file from the template and add your Gemini API key:

   ```bash
   cp .env.example .env
   ```

   Replace `your_api_key_here` with your key from Google AI Studio. Keep `.env`
   private; it is excluded from Git. If `.env` is not configured, you can enter
   the key in the app's sidebar.

## Run

```bash
streamlit run app.py
```

Upload a text-based PDF resume, paste the job description, and select **Analyze
resume**. Scanned or image-only PDFs need OCR before they can be analyzed.
