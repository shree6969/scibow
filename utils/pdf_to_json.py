#!/usr/bin/env python3
"""
PDF to JSON Parser using AWS Bedrock
Parses Science Bowl PDF files and converts them to structured JSON format.
"""

import json
import argparse
import sys
from pathlib import Path
from typing import Dict, Any, List
import pdfplumber
import boto3
from botocore.exceptions import ClientError


class PDFToJSONParser:
    """Parser that uses AWS Bedrock to convert PDF to structured JSON"""
    
    def __init__(self, model_id: str = "google.gemma-3-12b-it", region: str = "us-east-1"):
        """
        Initialize the parser with AWS Bedrock client
        
        Args:
            model_id: AWS Bedrock model ID (default: Claude 3 Sonnet)
            region: AWS region for Bedrock
        """
        self.model_id = model_id
        self.region = region
        self.bedrock_runtime = boto3.client('bedrock-runtime', region_name=region)
    
    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """Extract text content from PDF file"""
        print(f"Extracting text from {pdf_path}...")
        full_text = ""
        
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text:
                    full_text += f"\n--- Page {i} ---\n{text}\n"
                print(f"  Processed page {i}/{len(pdf.pages)}")
        
        return full_text
    
    def create_prompt(self, pdf_text: str, round_number: int = None) -> str:
        """Create prompt for LLM to parse PDF content"""
        round_info = f"Round {round_number}" if round_number else "the round"
        
        prompt = f"""You are parsing a Science Bowl question PDF. Extract all questions and convert them to structured JSON format.

The PDF content is from {round_info} of the 2025 MIT Science Bowl High School Invitational.

Extract all questions (both TOSS-UP and BONUS) and structure them as JSON with the following format:

{{
    "tournament": "2025 MIT Science Bowl High School Invitational",
    "round": {round_number if round_number else 1},
    "questions": [
        {{
            "id": <question_number>,
            "phase": "toss-up" or "bonus",
            "subject": "<subject name>",
            "category": "multiple_choice" or "short_answer",
            "question": "<question text>",
            "choices": {{
                "W": "<option W>",
                "X": "<option X>",
                "Y": "<option Y>",
                "Z": "<option Z>"
            }},
            "answer": "<correct answer letter or text>"
        }}
    ]
}}

Important rules:
1. For multiple_choice questions, include all choices (W, X, Y, Z) in the choices object
2. For short_answer questions, omit the choices field
3. Extract the subject from the category line (e.g., "EARTHANDSPACE" -> "Earth and Space")
4. Extract phase as "toss-up" or "bonus" (case-insensitive)
5. Extract category as "multiple_choice" or "short_answer"
6. For answers, use the letter (W, X, Y, Z) for multiple choice, or the full answer text for short answer
7. Ensure question text is clean and properly formatted with spaces
8. Preserve the question ID numbering from the PDF

PDF Content:
{pdf_text}

Return ONLY valid JSON, no additional text or explanation."""

        return prompt
    
    def call_bedrock(self, prompt: str) -> str:
        """Call AWS Bedrock API with the prompt"""
        print("Calling AWS Bedrock...")
        
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 8000,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        try:
            response = self.bedrock_runtime.invoke_model(
                modelId=self.model_id,
                body=json.dumps(body)
            )
            
            response_body = json.loads(response['body'].read())
            content = response_body['content'][0]['text']
            
            print("Received response from Bedrock")
            return content
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            
            if error_code == 'AccessDeniedException':
                print(f"ERROR: Access denied. Please check your AWS credentials and Bedrock access permissions.")
                print(f"Make sure you have enabled access to {self.model_id} in AWS Bedrock.")
            else:
                print(f"ERROR: AWS Bedrock API call failed: {error_code} - {error_message}")
            
            raise
        except Exception as e:
            print(f"ERROR: Failed to call Bedrock: {str(e)}")
            raise
    
    def extract_json_from_response(self, response: str) -> Dict[str, Any]:
        """Extract JSON from LLM response"""
        print("Extracting JSON from response...")
        
        response = response.strip()
        
        if response.startswith("```json"):
            response = response[7:]
        elif response.startswith("```"):
            response = response[3:]
        
        if response.endswith("```"):
            response = response[:-3]
        
        response = response.strip()
        
        try:
            data = json.loads(response)
            return data
        except json.JSONDecodeError as e:
            print(f"ERROR: Failed to parse JSON from response: {e}")
            print(f"Response preview: {response[:500]}...")
            raise
    
    def parse_pdf(self, pdf_path: Path, round_number: int = None) -> Dict[str, Any]:
        """Parse PDF file and return structured JSON"""
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        pdf_text = self.extract_text_from_pdf(pdf_path)
        
        if not pdf_text.strip():
            raise ValueError(f"No text extracted from PDF: {pdf_path}")
        
        prompt = self.create_prompt(pdf_text, round_number)
        response = self.call_bedrock(prompt)
        json_data = self.extract_json_from_response(response)
        
        return json_data
    
    def save_json(self, data: Dict[str, Any], output_path: Path):
        """Save JSON data to file"""
        print(f"Saving JSON to {output_path}...")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Successfully saved {len(data.get('questions', []))} questions to {output_path}")


def extract_round_number(filename: str) -> int:
    """Extract round number from filename"""
    import re
    match = re.search(r'round\s*(\d+)', filename, re.IGNORECASE)
    if match:
        return int(match.group(1))
    
    match = re.search(r'Round\s*(\d+)', filename)
    if match:
        return int(match.group(1))
    
    return None


def main():
    parser = argparse.ArgumentParser(
        description='Parse Science Bowl PDF files to JSON using AWS Bedrock'
    )
    parser.add_argument(
        'input_pdf',
        type=str,
        help='Path to input PDF file'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Path to output JSON file (default: same as input with .json extension)'
    )
    parser.add_argument(
        '-r', '--round',
        type=int,
        help='Round number (if not specified, will try to extract from filename)'
    )
    parser.add_argument(
        '--model-id',
        type=str,
        default='anthropic.claude-3-sonnet-20240229-v1:0',
        help='AWS Bedrock model ID (default: Claude 3 Sonnet)'
    )
    parser.add_argument(
        '--region',
        type=str,
        default='us-east-1',
        help='AWS region (default: us-east-1)'
    )
    
    args = parser.parse_args()
    
    input_path = Path(args.input_pdf)
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        sys.exit(1)
    
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = input_path.with_suffix('.json')
    
    round_number = args.round
    if round_number is None:
        round_number = extract_round_number(input_path.name)
        if round_number:
            print(f"Extracted round number: {round_number}")
    
    try:
        parser = PDFToJSONParser(model_id=args.model_id, region=args.region)
        json_data = parser.parse_pdf(input_path, round_number)
        parser.save_json(json_data, output_path)
        
        print(f"\n✓ Successfully converted {input_path.name} to {output_path.name}")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()

