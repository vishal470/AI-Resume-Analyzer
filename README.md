# AI Resume Analyzer

AI Resume Analyzer is a Streamlit app that compares a PDF resume with a job description using Google's Gemini API. It extracts text from the uploaded PDF and offers two analyses:

- **Tell Me About the Resume** — evaluates the candidate's strengths, weaknesses, and fit for the role.
- **Percentage Match** — estimates the resume's match and reports missing keywords, matching skills, and final thoughts.

## App screenshot

![AI Resume Analyzer interface](assets/ai-resume-analyzer.png)

## Requirements

- Python 3.10 or later
- A Google Gemini API key with access to the `gemini-3.5-flash-lite` model

## Run locally

1. Clone this repository and open its folder in a terminal.
2. Create and activate a virtual environment:

   **Windows (PowerShell):**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS/Linux:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   python -m pip install -r requriment.txt
   ```

4. Create a `.env` file in the project root and add your Gemini API key:

   ```env
   GEMINI_API_KEY=your_gemini_api_key
   ```

   The app also accepts `GOOGLE_API_KEY`. Keep your real key private; `.env` is excluded by `.gitignore`.

5. Start the app:

   ```bash
   streamlit run app.py
   ```

6. Open the local URL shown in the terminal. Enter a job description, upload a PDF resume, then choose an analysis button.

## How it works

1. The app extracts text from the uploaded PDF using PyMuPDF.
2. It combines the resume text, job description, and analysis instructions into a prompt.
3. It sends that prompt to Gemini (`gemini-3.5-flash-lite`) and displays the generated analysis in Streamlit.
4. Temporary HTTP 429/503 responses are retried up to three times. If Gemini remains unavailable, the app displays an error message.

> **Privacy:** Resume text and the job description are sent to the Gemini API for analysis. Do not upload documents unless you are comfortable processing them through that service.
