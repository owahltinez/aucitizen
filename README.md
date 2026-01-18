# Australian Citizenship Practice Test Generator

This project provides a self-contained web application for practicing the Australian Citizenship test, with a high-quality dataset generated directly from the official "Our Common Bond" resource using Google's Gemini 3.0 Flash Preview model.

## Methodology

The following methodology was employed to ensure a comprehensive, accurate, and high-quality set of practice questions.

### 1. Data Source and Pre-processing
The source of truth for all questions is [Our Common Bond (Testable PDF)](https://immi.homeaffairs.gov.au/citizenship-subsite/files/our-common-bond-testable.pdf), which is converted to `our_common_bond.md`. 
*   The document was cleaned to remove non-testable sections (e.g., the Glossary) to prevent redundant or out-of-context question generation.
*   The document was partitioned into its four official parts:
    *   **Part 1:** Australia and its people
    *   **Part 2:** Australia's democratic beliefs, rights and liberties
    *   **Part 3:** Government and the law in Australia
    *   **Part 4:** Australian values

### 2. High-Fidelity Question Generation
A custom Python automation script was developed using the `google-genai` library.
*   **Model:** `gemini-3-flash-preview` was selected for its high reasoning capabilities and speed.
*   **Prompt Engineering:** The model was instructed as an "expert educator" to generate 20 distinct multiple-choice questions per part. The prompt enforced strict adherence to the source text and required a specific JSON schema output.
*   **Parallel Execution:** To build a robust dataset quickly, a shell orchestration script utilized `xargs` to run generation jobs in parallel (20 concurrent threads).
*   **Iteration:** The process was run in multiple batches to ensure a deep pool of questions (1,022 unique questions in the final dataset).

### 3. Data Refinement and Deduplication
*   **Question Deduplication:** A Python post-processing script identified and removed duplicate questions based on normalized question text.
*   **Answer Verification:** We identified a discrepancy in LLM output where the "correct answer" field sometimes contained slight formatting variations from the "multiple choice options" list. A fuzzy-matching script (using `difflib`) was used to align the correct answers perfectly with the provided options to ensure scoring accuracy.

### 4. Web Application Architecture
The final product is a single-page application (SPA) built with:
*   **Frontend:** React (via CDN) for state management and UI logic.
*   **Styling:** Bootstrap 5 for a responsive, mobile-friendly layout.
*   **Logic:**
    *   **Randomization:** Every test run selects 5 random questions from each of the 4 parts.
    *   **Dynamic Shuffling:** The order of multiple-choice options is randomized for every question.
    *   **Strict Scoring:** The app enforces the official pass criteria:
        1.  **Overall Score:** At least 75% (15/20).
        2.  **Values Score:** 100% on the "Australian Values" section (5/5).

## Try it Live

The application is published at:
**[https://owahltinez.github.io/aucitizen/](https://owahltinez.github.io/aucitizen/)**

## Local Hosting

If you wish to run the application locally, it is best viewed via a local web server to avoid browser CORS restrictions on the `file://` protocol.

**Option 1: Python (Recommended)**
```bash
python3 -m http.server 8000
```
Then navigate to `http://localhost:8000` in your browser.

**Option 2: Direct File Access**
Some modern browsers (like Firefox) may allow you to open `index.html` directly, though a local server is the most reliable method.

## Project Structure
- `index.html`: The web application.
- `questions.jsonl`: The curated dataset of 1,022 questions.
- `our_common_bond.md`: The source text.
- `scripts/`: Utility scripts for data generation and processing.

## Reproduction Steps

If you wish to regenerate the dataset from scratch, you can use the provided scripts in the `scripts/` directory.

**Prerequisites:**
- `uv` (Universal Python Package Manager)
- A valid Google/Gemini API key set as `GEMINI_API_KEY` or `GOOGLE_API_KEY`.
- The official [Our Common Bond PDF](https://immi.homeaffairs.gov.au/citizenship-subsite/files/our-common-bond-testable.pdf) (renamed to `our_common_bond.pdf`).

**Steps:**

1.  **Extract Content from PDF:**
    Convert the official PDF to a clean Markdown format (excluding the glossary).
    ```bash
    uv run scripts/extract_markdown.py --model gemini-3-pro-preview
    ```
    This updates `our_common_bond.md`.

2.  **Generate Raw Questions:**
    Run the orchestration script to generate questions in parallel and automatically post-process them.
    ```bash
    ./scripts/run_all.sh
    ```
    This will produce `questions.jsonl`.

    *Alternatively, you can run the steps manually:*

    1.  Generate raw data:
        ```bash
        # (Example loop)
        uv run scripts/generate_questions.py "Part 1: Australia and its people" >> questions.jsonl
        ```

    2.  Post-process (deduplicate and fix answers):
        ```bash
        uv run scripts/postprocess_questions.py questions.jsonl
        ```
