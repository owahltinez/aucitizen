# /// script
# dependencies = ["click"]
# ///

import json
import sys
import difflib
import re
import click

def clean_question_text(text):
    # Remove common "According to the text" prefixes
    patterns = [
        r'^According to the text,?\s*',
        r'^Based on the text,?\s*',
        r'^As mentioned in the text,?\s*',
        r'^In the text,?\s*',
        r'^The text mentions that\s*',
        r'^According to the section,?\s*',
        r'^As stated in the text,?\s*'
    ]
    
    cleaned = text
    for p in patterns:
        cleaned = re.sub(p, '', cleaned, flags=re.IGNORECASE)
    
    # Capitalize first letter if needed
    if cleaned and cleaned[0].islower():
        cleaned = cleaned[0].upper() + cleaned[1:]
        
    return cleaned

@click.command()
@click.argument('input_file', type=click.Path(exists=True))
def main(input_file):
    """
    Post-processes a JSONL file of questions:
    1. Cleans question text (removes 'According to the text').
    2. Deduplicates based on question text.
    3. Fixes answers that don't exactly match options keys.
    4. Overwrites the file with the cleaned JSONL data.
    """
    questions = []
    seen_questions = set()
    duplicates_count = 0
    fixed_answers_count = 0
    cleaned_text_count = 0
    
    # Read, Clean, and Deduplicate
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    q = json.loads(line)
                    raw_text = q.get('question', '').strip()
                    cleaned_text = clean_question_text(raw_text)
                    
                    if raw_text != cleaned_text:
                        cleaned_text_count += 1
                        q['question'] = cleaned_text
                    
                    if cleaned_text and cleaned_text not in seen_questions:
                        seen_questions.add(cleaned_text)
                        questions.append(q)
                    else:
                        duplicates_count += 1
                except json.JSONDecodeError:
                    print(f"Skipping invalid JSON line: {line[:50]}...", file=sys.stderr)
    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)

    # Fix Answers
    for i, q in enumerate(questions):
        answer = q.get('answer', '')
        options = q.get('options', {})
        
        # New format check: options should be a dict
        if isinstance(options, list):
            print(f"Warning: Legacy format detected for Q: '{q.get('question')}'", file=sys.stderr)
            continue

        if answer not in options:
            # Maybe the answer is the text value instead of the key?
            found_key = None
            
            # Exact match check
            for key, val in options.items():
                if val == answer:
                    found_key = key
                    break
            
            if not found_key:
                # Fuzzy match against values
                values = list(options.values())
                matches = difflib.get_close_matches(answer, values, n=1, cutoff=0.6)
                if matches:
                    # Find the key for this value
                    for key, val in options.items():
                        if val == matches[0]:
                            found_key = key
                            break
            
            if found_key:
                q['answer'] = found_key
                fixed_answers_count += 1
            else:
                print(f"Warning: Could not fix Q: '{q['question']}'", file=sys.stderr)
                print(f"  Answer: {answer}", file=sys.stderr)
                print(f"  Options: {options}", file=sys.stderr)

    # Overwrite file with JSONL
    try:
        with open(input_file, 'w', encoding='utf-8') as f:
            for q in questions:
                f.write(json.dumps(q) + '\n')
    except Exception as e:
        print(f"Error writing file: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Processing complete for {input_file}:")
    print(f"- Questions cleaned of reference text: {cleaned_text_count}")
    print(f"- Unique questions retained: {len(questions)}")
    print(f"- Duplicates removed: {duplicates_count}")
    print(f"- Answers fixed: {fixed_answers_count}")

if __name__ == '__main__':
    main()
