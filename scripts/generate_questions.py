# /// script
# dependencies = [
#   "google-genai",
#   "click",
#   "pydantic",
# ]
# ///

import os
import sys
import json
import click
from typing import List, Dict
from pydantic import BaseModel
from google import genai
from google.genai import types

class Options(BaseModel):
    a: str
    b: str
    c: str
    d: str

class Question(BaseModel):
    section: str
    question: str
    options: Options
    answer: str

class Quiz(BaseModel):
    questions: List[Question]

@click.command()
@click.argument('section')
@click.option('--file', 'input_file', default='our_common_bond.md', help='Path to the source markdown file.')
def main(section, input_file):
    """
    Generates 20 multiple-choice questions for a specific SECTION of the document.
    Output is in JSON Lines format.
    """
    
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        
    if not api_key:
        click.echo("Error: GEMINI_API_KEY (or GOOGLE_API_KEY) environment variable is not set.", err=True)
        sys.exit(1)

    if not os.path.exists(input_file):
        click.echo(f"Error: File '{input_file}' not found.", err=True)
        sys.exit(1)

    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    client = genai.Client(api_key=api_key)
    
    # Using Gemini 3 Flash Preview
    model_id = 'gemini-3-flash-preview'

    prompt = f"""
    You are an expert educator creating a practice test for Australian citizenship.
    
    Source Text:
    {content}
    
    Task:
    Generate 20 distinct multiple-choice questions based ONLY on the content within the major Part named "{section}".
    The document is divided into Parts (e.g., "Part 1: Australia and its people"). 
    Find the Part that corresponds to the name "{section}" and use all content within that Part to generate questions.
    
    Requirements:
    1. The questions must be derived directly from the facts in the text of that Part.
    2. Questions must be self-contained and independently answerable. Do NOT use phrases like "According to the text", "In this section", or "As mentioned above".
    3. Each question must have 4 options, labeled a, b, c, d.
    4. Only one option must be correct.
    5. The 'answer' field must be the KEY of the correct option (e.g. 'a', 'b', 'c', or 'd').
    6. The 'section' field should be "{section}".
    7. Ensure the questions cover different aspects of the section.
    
    Output Format:
    Return a JSON object matching the Quiz schema.
    """

    try:
        response = client.models.generate_content(
            model=model_id,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type='application/json',
                response_schema=Quiz,
            ),
        )
        
        quiz = response.parsed
        
        if not quiz or not quiz.questions:
            click.echo("Error: No questions generated.", err=True)
            sys.exit(1)

        for q in quiz.questions:
            # Manually convert Pydantic model to dict to ensure correct JSON serialization
            q_dict = q.model_dump()
            # Convert nested Options object to dict if it isn't already (model_dump handles it, but good to be safe)
            click.echo(json.dumps(q_dict))
            
    except Exception as e:
        click.echo(f"Error generating questions: {e}", err=True)
        sys.exit(1)

if __name__ == '__main__':
    main()
