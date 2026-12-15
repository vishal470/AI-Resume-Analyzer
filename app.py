
from dotenv import load_dotenv
import os
import time
import streamlit as st
import pymupdf
from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY is missing. Add it to the .env file.")
    st.stop()

# Configure Gemini
client = genai.Client(api_key=api_key)


# Extract text from PDF
def extract_text_from_resume(uploaded_file):

    doc = pymupdf.open(
        stream=uploaded_file.getvalue(),
        filetype="pdf"
    )

    text = ""

    for page in doc:
        text += page.get_text()

    doc.close()

    return text


# Generate Gemini response
def get_gemini_response(resume_text, job_description, prompt):

    full_prompt = f"""
    {prompt}

    JOB DESCRIPTION:
    {job_description}

    RESUME:
    {resume_text}
    """

    model_name = "gemini-3.5-flash-lite"

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3,
                    top_p=0.9,
                    top_k=40,
                    response_mime_type="text/plain"
                )
            )
            return response.text
        except ClientError as error:
            if getattr(error, "status_code", None) == 404:
                raise RuntimeError(
                    f"Gemini model '{model_name}' is not available for this API key. "
                    "Check model access in Google AI Studio."
                ) from error
            raise
        except ServerError as error:
            if getattr(error, "status_code", None) not in (429, 503):
                raise

            if attempt < 2:
                time.sleep(2 ** attempt)

    raise RuntimeError(
        "Gemini is temporarily unavailable due to high demand or quota limits. "
        "Please try again shortly."
    )


# Streamlit App
st.set_page_config(page_title="AI Resume Analyzer")

st.header("AI Resume Analyzer")

input_text = st.text_area(
    "Job Description:",
    key="input"
)

uploaded_file = st.file_uploader(
    "Upload your resume (PDF)...",
    type=["pdf"]
)

if uploaded_file is not None:
    st.write("PDF Uploaded Successfully")


# Buttons
submit1 = st.button("Tell Me About the Resume")

submit3 = st.button("Percentage Match")


# Prompts
input_prompt1 = """
You are an experienced Technical Human Resource Manager.

Your task is to review the provided resume against the job description.

Share your professional evaluation of whether the candidate's
profile aligns with the role.

Highlight the strengths and weaknesses of the applicant
in relation to the specified job requirements.
"""


input_prompt3 = """
You are an expert ATS (Applicant Tracking System) scanner.

Evaluate the resume against the given job description.

Provide the following output:

1. Match Percentage.
2. Missing Keywords.
3. Matching Skills.
4. Final Thoughts.

Estimate how closely the resume matches the job description.
"""


# Resume Analysis
if submit1 or submit3:

    if not input_text.strip():
        st.warning("Please enter the Job Description.")

    elif uploaded_file is None:
        st.warning("Please upload the resume.")

    else:
        resume_text = extract_text_from_resume(uploaded_file)

        if submit1:
            try:
                with st.spinner("Analyzing the resume..."):
                    response = get_gemini_response(
                        resume_text,
                        input_text,
                        input_prompt1
                    )

                st.subheader("Resume Evaluation")
                st.write(response)
            except (ClientError, ServerError, RuntimeError) as error:
                st.error(f"Unable to generate a response: {error}")

        elif submit3:
            try:
                with st.spinner("Calculating the resume match..."):
                    response = get_gemini_response(
                        resume_text,
                        input_text,
                        input_prompt3
                    )

                st.subheader("Resume Match Analysis")
                st.write(response)
            except (ClientError, ServerError, RuntimeError) as error:
                st.error(f"Unable to generate a response: {error}")
