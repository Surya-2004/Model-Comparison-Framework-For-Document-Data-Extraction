#!/usr/bin/env python3
"""
Model Comparison Script
Compares multiple OpenRouter models on PDF analysis and judges their performance.
"""

import os
import sys
import json
import requests
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime

try:
    import pdfplumber
except ImportError:
    print("Error: pdfplumber is not installed. Install it with: pip install pdfplumber")
    sys.exit(1)


def read_config_file(filepath: str) -> List[str]:
    """
    Read configuration file and return non-empty, non-comment lines.
    
    Args:
        filepath: Path to the configuration file
        
    Returns:
        List of configuration values
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Configuration file not found: {filepath}")
    
    with open(filepath, 'r') as f:
        lines = f.readlines()
    
    # Filter out comments and empty lines
    return [line.strip() for line in lines 
            if line.strip() and not line.strip().startswith('#')]


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text content from a PDF file."""
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    if not pdf_path.lower().endswith('.pdf'):
        raise ValueError(f"File is not a PDF: {pdf_path}")
    
    text_content = []
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
    except Exception as e:
        raise ValueError(f"Error reading PDF file: {str(e)}")
    
    return "\n\n".join(text_content)


def query_openrouter(
    prompt: str,
    model: str,
    api_key: str,
    system_prompt: Optional[str] = None
) -> Dict:
    """
    Send prompt to OpenRouter API and get model response.
    
    Args:
        prompt: The user prompt/content
        model: The model identifier
        api_key: OpenRouter API key
        system_prompt: Optional system prompt
        
    Returns:
        Dictionary with response and metadata
    """
    url = "https://openrouter.ai/api/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com",
    }
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    payload = {
        "model": model,
        "messages": messages
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        
        if "choices" in result and len(result["choices"]) > 0:
            return {
                "success": True,
                "content": result["choices"][0]["message"]["content"],
                "model": model,
                "usage": result.get("usage", {})
            }
        else:
            return {
                "success": False,
                "error": "Unexpected response format",
                "model": model
            }
            
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": str(e),
            "model": model
        }


def judge_responses(
    pdf_content: str,
    responses: List[Dict],
    api_key: str,
    judge_model: str = "anthropic/claude-3.5-sonnet"
) -> Dict:
    """
    Use a judge model to evaluate and score the responses.
    
    Args:
        pdf_content: Original PDF content
        responses: List of model responses
        api_key: OpenRouter API key
        judge_model: Model to use as judge
        
    Returns:
        Dictionary with scores and evaluations
    """
    # Build the judge prompt
    judge_prompt = f"""You are an expert evaluator assessing AI model responses to a document analysis task.

ORIGINAL DOCUMENT:
{pdf_content[:2000]}... [truncated for length]

Please evaluate the following {len(responses)} model responses on these criteria:
1. ACCURACY (0-10): How factually correct is the response?
2. COMPLETENESS (0-10): How thoroughly does it cover the document?
3. CLARITY (0-10): How clear and well-structured is the response?
4. RELEVANCE (0-10): How relevant is the analysis to the content?
5. INSIGHT (0-10): How insightful and valuable are the observations?

"""
    
    for i, resp in enumerate(responses, 1):
        judge_prompt += f"\n{'='*60}\nMODEL {i}: {resp['model']}\n{'='*60}\n"
        judge_prompt += f"{resp['content']}\n"
    
    judge_prompt += """

Please provide your evaluation in the following JSON format:
{
  "evaluations": [
    {
      "model": "model_name",
      "scores": {
        "accuracy": <score 0-10>,
        "completeness": <score 0-10>,
        "clarity": <score 0-10>,
        "relevance": <score 0-10>,
        "insight": <score 0-10>
      },
      "total": <sum of all scores>,
      "feedback": "brief explanation"
    }
  ]
}

Provide ONLY the JSON output, no additional text."""
    
    # Query the judge model
    result = query_openrouter(judge_prompt, judge_model, api_key)
    
    if not result["success"]:
        return {
            "success": False,
            "error": result.get("error", "Judge model failed")
        }
    
    # Parse the judge's response
    try:
        # Extract JSON from the response
        content = result["content"].strip()
        
        # Try to find JSON in code blocks
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        evaluations = json.loads(content)
        evaluations["judge_model"] = judge_model
        evaluations["success"] = True
        return evaluations
        
    except json.JSONDecodeError as e:
        # If JSON parsing fails, return the raw content
        return {
            "success": False,
            "error": f"Failed to parse judge output: {str(e)}",
            "raw_output": result["content"]
        }


def print_results_table(evaluations: Dict):
    """Print a formatted table of evaluation results."""
    if not evaluations.get("success"):
        print("\n❌ ERROR: Judge model failed to evaluate responses")
        print(f"Error: {evaluations.get('error', 'Unknown error')}")
        if "raw_output" in evaluations:
            print("\nRaw judge output:")
            print(evaluations["raw_output"])
        return
    
    evals = evaluations["evaluations"]
    
    print("\n" + "="*80)
    print("MODEL COMPARISON RESULTS")
    print(f"Judge Model: {evaluations.get('judge_model', 'Unknown')}")
    print("="*80)
    
    # Print header
    print(f"\n{'Model':<35} {'Accuracy':<10} {'Complete':<10} {'Clarity':<10} {'Relevance':<10} {'Insight':<10} {'Total':<10}")
    print("-" * 95)
    
    # Print scores for each model
    for eval_item in evals:
        model_name = eval_item["model"]
        scores = eval_item["scores"]
        total = eval_item["total"]
        
        print(f"{model_name:<35} "
              f"{scores['accuracy']:<10} "
              f"{scores['completeness']:<10} "
              f"{scores['clarity']:<10} "
              f"{scores['relevance']:<10} "
              f"{scores['insight']:<10} "
              f"{total:<10}")
    
    print("-" * 95)
    
    # Print feedback
    print("\n" + "="*80)
    print("DETAILED FEEDBACK")
    print("="*80)
    
    for eval_item in evals:
        print(f"\n{eval_item['model']}:")
        print(f"  {eval_item['feedback']}")
    
    print("\n" + "="*80)


def save_outputs(responses: List[Dict], evaluations: Dict, output_dir: str = "model_outputs"):
    """Save model outputs and evaluations to files."""
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save individual model responses
    for resp in responses:
        if resp["success"]:
            model_safe_name = resp["model"].replace("/", "_")
            filename = f"{output_dir}/{model_safe_name}_{timestamp}.txt"
            
            with open(filename, 'w') as f:
                f.write(f"Model: {resp['model']}\n")
                f.write(f"Timestamp: {timestamp}\n")
                f.write("="*60 + "\n\n")
                f.write(resp["content"])
                f.write("\n\n" + "="*60 + "\n")
                f.write(f"Usage: {resp.get('usage', 'N/A')}\n")
    
    # Save evaluation results
    eval_filename = f"{output_dir}/evaluation_{timestamp}.json"
    with open(eval_filename, 'w') as f:
        json.dump(evaluations, f, indent=2)
    
    print(f"\n✓ Outputs saved to: {output_dir}/")
    print(f"  - Individual responses: *_{timestamp}.txt")
    print(f"  - Evaluation results: evaluation_{timestamp}.json")


def main():
    """Main function to run model comparison."""
    if len(sys.argv) < 2:
        print("Usage: python compare_models.py <path_to_pdf> [judge_model]")
        print("\nExample:")
        print("  python compare_models.py your_document.pdf")
        print("  python compare_models.py your_document.pdf anthropic/claude-3-opus")
        print("\nConfiguration:")
        print("  - Edit models.txt to specify 3 models to compare")
        print("  - Edit system_prompt.txt to customize the analysis prompt")
        print("  - Set OPENROUTER_API_KEY environment variable")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    judge_model = sys.argv[2] if len(sys.argv) > 2 else "anthropic/claude-3.5-sonnet"
    
    # Get API key
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY environment variable not set")
        sys.exit(1)
    
    try:
        # Read configuration
        print("📋 Loading configuration...")
        models = read_config_file("models.txt")
        
        if len(models) != 3:
            print(f"Error: models.txt must contain exactly 3 model names (found {len(models)})")
            sys.exit(1)
        
        system_prompt_lines = read_config_file("system_prompt.txt")
        system_prompt = "\n".join(system_prompt_lines)
        
        print(f"   Models to compare: {', '.join(models)}")
        print(f"   Judge model: {judge_model}")
        
        # Extract PDF content
        print(f"\n📄 Extracting text from: {pdf_path}")
        pdf_content = extract_text_from_pdf(pdf_path)
        print(f"   Extracted {len(pdf_content)} characters")
        
        # Query each model
        print("\n🤖 Querying models...")
        responses = []
        
        for i, model in enumerate(models, 1):
            print(f"   [{i}/3] Querying {model}...", end=" ", flush=True)
            
            result = query_openrouter(pdf_content, model, api_key, system_prompt)
            responses.append(result)
            
            if result["success"]:
                print("✓")
            else:
                print(f"✗ ({result.get('error', 'Unknown error')})")
        
        # Filter successful responses
        successful_responses = [r for r in responses if r["success"]]
        
        if len(successful_responses) == 0:
            print("\n❌ Error: All models failed to respond")
            sys.exit(1)
        
        print(f"\n   {len(successful_responses)}/{len(models)} models responded successfully")
        
        # Judge the responses
        print(f"\n⚖️  Evaluating responses with {judge_model}...")
        evaluations = judge_responses(pdf_content, successful_responses, api_key, judge_model)
        
        # Display results
        print_results_table(evaluations)
        
        # Save outputs
        save_outputs(responses, evaluations)
        
        print("\n✅ Comparison complete!")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

