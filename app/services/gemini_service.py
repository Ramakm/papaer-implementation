from google import genai
from google.genai import types

from app.config import GEMINI_MODEL, GEMINI_TEMPERATURE

PROMPT = """You are an expert ML/AI researcher and Python programmer. I have uploaded a research paper as a PDF.
Your task is to create a comprehensive, runnable Jupyter notebook that implements the key ideas from this paper.

Structure your response using these exact delimiters to separate cells:

### MARKDOWN_CELL ###
# Paper Title: [Extract the paper title]
**Authors:** [Extract authors]
**Summary:** [Brief 2-3 sentence summary]

### MARKDOWN_CELL ###
## Setup and Imports

### CODE_CELL ###
# Install required packages (if needed)
# pip install numpy torch matplotlib scikit-learn

### CODE_CELL ###
import numpy as np
import matplotlib.pyplot as plt
# Add all necessary imports here

### MARKDOWN_CELL ###
## Paper Overview
[Explain the key contributions, methodology, and approach of the paper in detail]

### MARKDOWN_CELL ###
## Data Preparation

### CODE_CELL ###
# Data loading or synthetic data generation for demonstration
# If the paper uses specific datasets, either load them or create synthetic equivalents

### MARKDOWN_CELL ###
## Core Algorithm Implementation

### CODE_CELL ###
# Implement the main algorithm/model/method from the paper
# Include detailed comments explaining each step

### MARKDOWN_CELL ###
## Training / Execution

### CODE_CELL ###
# Train the model or run the algorithm
# Include visualization of training progress if applicable

### MARKDOWN_CELL ###
## Results and Visualization

### CODE_CELL ###
# Generate plots, tables, or other visualizations of results
# Compare with baselines if mentioned in the paper

### MARKDOWN_CELL ###
## Conclusion
[Summarize what was implemented and key takeaways]

Important rules:
1. Every cell must start with exactly `### MARKDOWN_CELL ###` or `### CODE_CELL ###` on its own line.
2. Code cells must contain valid, runnable Python code.
3. Do NOT wrap code cells in markdown code fences (no ```python blocks).
4. Use synthetic/dummy data if the paper's dataset is not freely available.
5. Make the implementation as faithful to the paper as possible.
6. Add detailed comments in code cells explaining the logic.
7. Include visualizations using matplotlib where appropriate.
"""


def upload_pdf_to_gemini(client: genai.Client, pdf_path: str):
    """Upload a PDF file to the Gemini API."""
    uploaded_file = client.files.upload(file=pdf_path)
    return uploaded_file


def generate_implementation(client: genai.Client, uploaded_file) -> str:
    """Send the uploaded PDF with the prompt to Gemini and get the response."""
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[
            types.Content(
                role="user",
                parts=[
                    types.Part.from_uri(
                        file_uri=uploaded_file.uri,
                        mime_type="application/pdf",
                    ),
                    types.Part.from_text(text=PROMPT),
                ],
            )
        ],
        config=types.GenerateContentConfig(
            temperature=GEMINI_TEMPERATURE,
            max_output_tokens=65536,
        ),
    )
    return response.text
