# PDF to JSON Parser Utility

This utility uses AWS Bedrock (Claude 3) to parse Science Bowl PDF files and convert them to structured JSON format.

## Prerequisites

1. **AWS Account** with Bedrock access
2. **AWS Credentials** configured (via `~/.aws/credentials` or environment variables)
3. **Bedrock Model Access** - You need to enable access to Claude 3 models in AWS Bedrock console

### Setting up AWS Bedrock Access

1. Go to AWS Bedrock Console: https://console.aws.amazon.com/bedrock/
2. Navigate to "Model access" in the left sidebar
3. Request access to "Claude 3 Sonnet" or your preferred model
4. Wait for approval (usually instant for most accounts)

### Setting up AWS Credentials

```bash
# Option 1: AWS CLI
aws configure

# Option 2: Environment variables
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

## Installation

Install dependencies:

```bash
cd backend
poetry install
```

## Usage

### Basic Usage

```bash
python utils/pdf_to_json.py data/mit/round1.pdf
```

This will create `data/mit/round1.json` with the parsed questions.

### Specify Output File

```bash
python utils/pdf_to_json.py data/mit/round1.pdf -o data/mit/round1_parsed.json
```

### Specify Round Number

```bash
python utils/pdf_to_json.py data/mit/round2.pdf -r 2
```

### Use Different AWS Region

```bash
python utils/pdf_to_json.py data/mit/round1.pdf --region us-west-2
```

### Use Different Model

```bash
python utils/pdf_to_json.py data/mit/round1.pdf --model-id anthropic.claude-3-haiku-20240307-v1:0
```

## Available Models

- `anthropic.claude-3-sonnet-20240229-v1:0` (default) - Best balance of speed and quality
- `anthropic.claude-3-haiku-20240307-v1:0` - Faster, lower cost
- `anthropic.claude-3-opus-20240229-v1:0` - Highest quality, slower

## Output Format

The script generates JSON files matching the structure of `round1.json`:

```json
{
    "tournament": "2025 MIT Science Bowl High School Invitational",
    "round": 1,
    "questions": [
        {
            "id": 1,
            "phase": "toss-up",
            "subject": "Earth and Space",
            "category": "multiple_choice",
            "question": "...",
            "choices": {
                "W": "...",
                "X": "...",
                "Y": "...",
                "Z": "..."
            },
            "answer": "W"
        }
    ]
}
```

## Error Handling

The script will:
- Check if the PDF file exists
- Verify AWS credentials are configured
- Check Bedrock model access permissions
- Validate the extracted JSON structure
- Provide helpful error messages

## Troubleshooting

### Access Denied Error

If you get an "AccessDeniedException":
1. Check your AWS credentials are correct
2. Verify you have requested access to the model in Bedrock console
3. Ensure your IAM user/role has `bedrock:InvokeModel` permission

### JSON Parse Error

If the LLM response isn't valid JSON:
- The script will show a preview of the response
- Try running again (LLM responses can vary)
- Consider using a different model (Opus is more reliable)

### Rate Limiting

If you hit rate limits:
- Add delays between requests
- Use Claude Haiku for faster processing
- Process files in batches

## Example: Batch Processing

```bash
# Process all PDF files in data/mit/
for pdf in data/mit/*.pdf; do
    python utils/pdf_to_json.py "$pdf"
done
```

