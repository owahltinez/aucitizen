#!/bin/bash
# Orchestrates the generation of questions for all 4 parts.
# Usage: ./scripts/run_all.sh

# Ensure API key is set
if [ -z "$GEMINI_API_KEY" ] && [ -z "$GOOGLE_API_KEY" ]; then
    echo "Error: GEMINI_API_KEY or GOOGLE_API_KEY must be set."
    exit 1
fi

SECTIONS=(
    "Part 1: Australia and its people"
    "Part 2: Australia's democratic beliefs, rights and liberties"
    "Part 3: Government and the law in Australia"
    "Part 4: Australian values"
)

OUTPUT_FILE="questions.jsonl"
rm -f "$OUTPUT_FILE"

# Number of times to run generation per section
ITERATIONS=20

echo "Generating questions..."
for section in "${SECTIONS[@]}"; do
    echo "Processing section: $section"
    for i in $(seq 1 $ITERATIONS); do
        # We append commands to a list to run in parallel
        echo "uv run scripts/generate_questions.py \"$section\"" >> commands.txt
    done
done

# Run using xargs for parallelism
# -P 20: Run 20 processes at a time
# -d '\n': Read commands line by line
cat commands.txt | xargs -d '\n' -P 20 -I {} bash -c "{}" >> "$OUTPUT_FILE"

rm commands.txt

echo "Generation complete."
echo "Running post-processing (deduplication and answer fixing)..."
uv run scripts/postprocess_questions.py "$OUTPUT_FILE"
echo "Done! Data saved to $OUTPUT_FILE"
