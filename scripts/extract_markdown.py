# /// script
# dependencies = ["google-genai", "click"]
# ///

import os
import sys
import time
import click
from google import genai

@click.command()
@click.option('--model', default='gemini-2.0-flash', help='Model to use for extraction.')
@click.option('--pdf', default='our_common_bond.pdf', help='Path to the PDF file.')
@click.option('--output', default='our_common_bond.md', help='Output markdown file.')
def main(model, pdf, output):
    """
    Extracts markdown content from a PDF using Gemini.
    """
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        click.echo("Error: API key not set.", err=True)
        sys.exit(1)

    client = genai.Client(api_key=api_key)

    if not os.path.exists(pdf):
        click.echo(f"Error: File {pdf} not found.", err=True)
        sys.exit(1)

    click.echo(f"Uploading {pdf}...")
    try:
        # Upload the file
        file_ref = client.files.upload(file=pdf)
        click.echo(f"Uploaded as {file_ref.name}. Waiting for processing...")

        # Wait for file to be active
        while True:
            file_info = client.files.get(name=file_ref.name)
            if file_info.state == "ACTIVE":
                break
            elif file_info.state == "FAILED":
                click.echo("Error: File processing failed.", err=True)
                sys.exit(1)
            time.sleep(2)
            click.echo(".", nl=False)
        click.echo(" Ready.")

        # Prompt
        prompt = """
        You are an expert document converter. 
        Task: Convert the provided PDF document into clean, well-structured Markdown.
        
        Guidelines:
        1. Start the extraction DIRECTLY at "Part 1: Australia and its people". Exclude all introductory text, messages, and table of contents before that.
        2. Stop the extraction BEFORE the "Glossary" section. Do not include the Glossary.
        3. Maintain the hierarchy of headers (#, ##, ###).
        4. Preserve all lists and bullet points accurately.
        5. Do NOT include the 'Index' or 'ISBN' details or page numbers.
        6. Focus on the main content text: "Part 1: Australia and its people", "Part 2", "Part 3", "Part 4".
        7. Ensure the output matches the original text content exactly but in Markdown format.
        8. Remove any "Testable section" watermarks or headers/footers if they appear in the text.
        
        Output ONLY the markdown content.
        """

        click.echo(f"Generating content with {model}...")
        response = client.models.generate_content(
            model=model,
            contents=[file_ref, prompt]
        )

        with open(output, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        click.echo(f"Extraction complete. Saved to {output}")

    except Exception as e:
        click.echo(f"An error occurred: {e}", err=True)
        sys.exit(1)

if __name__ == '__main__':
    main()
