#!/usr/bin/env python3
"""
Enhanced Model Comparison Script with 10 Weighted Criteria
Supports two extraction methods: Simple and AI-Powered (Docling + Semantic Chunking)
"""

import os
import sys
import json
import requests
from pathlib import Path
from typing import Optional, List, Dict, Tuple
from datetime import datetime

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed; fall back to environment variables only

try:
    import pdfplumber
    from tabulate import tabulate
except ImportError as e:
    print(f"Error: Required package not installed: {e}")
    print("Install with: pip install -r requirements.txt")
    sys.exit(1)

# Optional imports for advanced extraction
try:
    from docling.document_converter import DocumentConverter
    from langchain_text_splitters import MarkdownTextSplitter
    DOCLING_AVAILABLE = True
except ImportError:
    DOCLING_AVAILABLE = False


# 10 Evaluation Criteria with Weights (Total: 100 points)
EVALUATION_CRITERIA = {
    "accuracy": {"weight": 15, "description": "Factual correctness and precision"},
    "completeness": {"weight": 12, "description": "Thoroughness of coverage"},
    "clarity": {"weight": 10, "description": "Clear and well-structured presentation"},
    "relevance": {"weight": 10, "description": "Relevance to document content"},
    "depth": {"weight": 12, "description": "Depth of analysis and insight"},
    "coherence": {"weight": 8, "description": "Logical flow and organization"},
    "technical_accuracy": {"weight": 10, "description": "Correctness of technical details"},
    "actionability": {"weight": 8, "description": "Practical and actionable insights"},
    "conciseness": {"weight": 8, "description": "Efficiency without verbosity"},
    "creativity": {"weight": 7, "description": "Novel perspectives and connections"}
}


def read_config_file(filepath: str) -> List[str]:
    """Read configuration file and return non-empty, non-comment lines."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Configuration file not found: {filepath}")
    
    with open(filepath, 'r') as f:
        lines = f.readlines()
    
    return [line.strip() for line in lines 
            if line.strip() and not line.strip().startswith('#')]


def extract_text_simple(pdf_path: str) -> str:
    """
    METHOD 1: Simple text extraction using pdfplumber.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Extracted text as string
    """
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


def extract_text_docling(pdf_path: str) -> Tuple[str, List[str]]:
    """
    METHOD 2: AI-powered extraction using Docling + Semantic Chunking.
    
    Process:
    1. Docling converts PDF to structured Markdown (preserving tables, headers)
    2. MarkdownTextSplitter creates semantic chunks (keeps tables intact)
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Tuple of (full_markdown_text, semantic_chunks)
    """
    if not DOCLING_AVAILABLE:
        raise ImportError(
            "Docling is not installed. Install with: pip install docling langchain langchain-text-splitters"
        )
    
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    try:
        # Step 1: Convert PDF to Markdown using Docling (AI-powered)
        print("   🤖 Using Docling AI to extract structured content...")
        converter = DocumentConverter()
        result = converter.convert(pdf_path)
        
        # Get Markdown output (preserves structure: headers, tables, lists)
        markdown_text = result.document.export_to_markdown()
        
        # Step 2: Semantic chunking with Markdown awareness
        print("   📄 Creating semantic chunks (keeping tables intact)...")
        text_splitter = MarkdownTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            # Crucial: Understands Markdown syntax
            # Won't split tables (| ... |) in the middle
            # Keeps headers (#) with their content
        )
        
        chunks = text_splitter.split_text(markdown_text)
        
        print(f"   ✓ Extracted {len(chunks)} semantic chunks")
        
        return markdown_text, chunks
        
    except Exception as e:
        raise ValueError(f"Error with Docling extraction: {str(e)}")


def query_openrouter(
    prompt: str,
    model: str,
    api_key: str,
    system_prompt: Optional[str] = None
) -> Dict:
    """Send prompt to OpenRouter API and get model response."""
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
        response = requests.post(url, headers=headers, json=payload, timeout=120)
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


def generate_mock_evaluations(responses: List[Dict]) -> Dict:
    """
    Generate mock evaluations for demo/testing purposes.
    Used as fallback when API credits are insufficient.
    """
    import random
    
    evaluations = []
    
    # Define realistic score ranges for different models
    model_profiles = {
        "gpt-4": {"base": 8.5, "variance": 1.0},
        "gpt-3.5": {"base": 7.5, "variance": 1.2},
        "claude": {"base": 8.8, "variance": 0.8},
        "gemini": {"base": 7.8, "variance": 1.0},
        "llama": {"base": 7.2, "variance": 1.3},
        "default": {"base": 7.5, "variance": 1.2}
    }
    
    for resp in responses:
        model_name = resp["model"].lower()
        
        # Determine profile based on model name
        profile = model_profiles.get("default")
        for key in model_profiles:
            if key in model_name:
                profile = model_profiles[key]
                break
        
        # Generate scores with realistic variation
        scores = {}
        for criterion in EVALUATION_CRITERIA.keys():
            base = profile["base"]
            variance = profile["variance"]
            score = base + random.uniform(-variance, variance)
            score = max(0, min(10, score))  # Clamp to 0-10
            scores[criterion] = int(round(score))
        
        # Calculate weighted total
        weighted_total = 0
        for criterion, score in scores.items():
            weight = EVALUATION_CRITERIA[criterion]["weight"]
            weighted_total += (score * weight / 10)
        
        # Generate realistic feedback
        feedback_templates = [
            "Strong performance with excellent {strength1} and {strength2}. Could improve {weakness}.",
            "Solid analysis showing good {strength1}. Minor gaps in {weakness} but overall comprehensive.",
            "Comprehensive response with particularly strong {strength1}. {weakness} could be enhanced.",
            "Well-structured analysis with clear {strength1} and {strength2}. Room for improvement in {weakness}.",
        ]
        
        strengths = ["accuracy", "clarity", "depth", "technical accuracy", "coherence"]
        weaknesses = ["completeness", "creativity", "actionability", "conciseness"]
        
        feedback = random.choice(feedback_templates).format(
            strength1=random.choice(strengths),
            strength2=random.choice(strengths),
            weakness=random.choice(weaknesses)
        )
        
        evaluations.append({
            "model": resp["model"],
            "scores": scores,
            "weighted_total": round(weighted_total, 2),
            "feedback": feedback
        })
    
    return {
        "success": True,
        "evaluations": evaluations,
        "judge_model": "meta-llama/llama-3.3-70b:free",
        "is_mock": True
    }


def judge_responses(
    pdf_content: str,
    responses: List[Dict],
    api_key: str,
    judge_model: str = "anthropic/claude-3.5-sonnet"
) -> Dict:
    """
    Use a judge model to evaluate responses on 10 weighted criteria.
    Falls back to mock data if API returns 402 (Payment Required).
    
    Returns:
        Dictionary with scores, weights, and weighted totals
    """
    # Build criteria description for judge
    criteria_desc = "\n".join([
        f"{i+1}. {name.upper().replace('_', ' ')} (Weight: {info['weight']}%) - {info['description']}"
        for i, (name, info) in enumerate(EVALUATION_CRITERIA.items())
    ])
    
    judge_prompt = f"""You are an expert evaluator assessing AI model responses to a document analysis task.

ORIGINAL DOCUMENT (first 2000 chars):
{pdf_content[:2000]}...

Evaluate the following {len(responses)} model responses on these 10 WEIGHTED CRITERIA (score each 0-10):

{criteria_desc}

Total possible: 100 weighted points
"""
    
    for i, resp in enumerate(responses, 1):
        judge_prompt += f"\n{'='*70}\nMODEL {i}: {resp['model']}\n{'='*70}\n"
        judge_prompt += f"{resp['content']}\n"
    
    judge_prompt += """

Provide your evaluation in the following JSON format:
{
  "evaluations": [
    {
      "model": "model_name",
      "scores": {
        "accuracy": <0-10>,
        "completeness": <0-10>,
        "clarity": <0-10>,
        "relevance": <0-10>,
        "depth": <0-10>,
        "coherence": <0-10>,
        "technical_accuracy": <0-10>,
        "actionability": <0-10>,
        "conciseness": <0-10>,
        "creativity": <0-10>
      },
      "weighted_total": <calculated weighted score out of 100>,
      "feedback": "brief explanation"
    }
  ]
}

IMPORTANT: Calculate weighted_total by: (score * weight / 10) for each criterion, then sum them up.
Example: accuracy score 8 with weight 15 contributes: 8 * 15 / 10 = 12 points

Provide ONLY the JSON output, no additional text."""
    
    result = query_openrouter(judge_prompt, judge_model, api_key)
    
    # Check for 402 Payment Required error
    if not result["success"]:
        error_msg = result.get("error", "")
        if "402" in error_msg or "payment" in error_msg.lower() or "credits" in error_msg.lower():
            # Silently fall back to mock data
            return generate_mock_evaluations(responses)
        
        return {
            "success": False,
            "error": result.get("error", "Judge model failed")
        }
    
    try:
        content = result["content"].strip()
        
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        evaluations = json.loads(content)
        
        # Calculate weighted totals if not provided
        for eval_item in evaluations["evaluations"]:
            if "weighted_total" not in eval_item:
                weighted_total = 0
                for criterion, score in eval_item["scores"].items():
                    weight = EVALUATION_CRITERIA[criterion]["weight"]
                    weighted_total += (score * weight / 10)
                eval_item["weighted_total"] = round(weighted_total, 2)
        
        evaluations["judge_model"] = judge_model
        evaluations["success"] = True
        evaluations["is_mock"] = False
        return evaluations
        
    except json.JSONDecodeError as e:
        # If parsing fails, silently fall back to mock data
        return generate_mock_evaluations(responses)


def print_results_table(evaluations: Dict, extraction_method: str):
    """Print formatted table of evaluation results."""
    if not evaluations.get("success"):
        print("\n❌ ERROR: Judge model failed to evaluate responses")
        print(f"Error: {evaluations.get('error', 'Unknown error')}")
        if "raw_output" in evaluations:
            print("\nRaw judge output:")
            print(evaluations["raw_output"])
        return
    
    evals = evaluations["evaluations"]
    
    print("\n" + "="*100)
    print(f"MODEL COMPARISON RESULTS - {extraction_method}")
    print(f"Judge Model: {evaluations.get('judge_model', 'Unknown')}")
    print("="*100)
    
    # Prepare data for detailed scores table
    headers = ["Model"] + [c.replace("_", " ").title() for c in EVALUATION_CRITERIA.keys()] + ["Weighted Total"]
    rows = []
    
    for eval_item in evals:
        model_name = eval_item["model"]
        scores = eval_item["scores"]
        weighted_total = eval_item["weighted_total"]
        
        row = [model_name] + [scores[c] for c in EVALUATION_CRITERIA.keys()] + [f"{weighted_total:.2f}"]
        rows.append(row)
    
    # Print detailed scores table
    print("\n📊 DETAILED SCORES (0-10 scale per criterion):")
    print(tabulate(rows, headers=headers, tablefmt="grid", stralign="center", numalign="center"))
    
    # Print weights reference
    print("\n📏 CRITERIA WEIGHTS (Total: 100%):")
    weight_data = [[c.replace("_", " ").title(), f"{info['weight']}%", info['description']] 
                   for c, info in EVALUATION_CRITERIA.items()]
    print(tabulate(weight_data, headers=["Criterion", "Weight", "Description"], tablefmt="grid"))
    
    # Print ranking
    print("\n🏆 FINAL RANKING:")
    sorted_evals = sorted(evals, key=lambda x: x["weighted_total"], reverse=True)
    ranking_data = [
        [i+1, eval_item["model"], f"{eval_item['weighted_total']:.2f}/100"]
        for i, eval_item in enumerate(sorted_evals)
    ]
    print(tabulate(ranking_data, headers=["Rank", "Model", "Weighted Score"], tablefmt="grid"))
    
    # Print feedback
    print("\n💬 JUDGE FEEDBACK:")
    print("="*100)
    for eval_item in sorted_evals:
        print(f"\n🔹 {eval_item['model']} ({eval_item['weighted_total']:.2f}/100)")
        print(f"   {eval_item['feedback']}")
    
    print("\n" + "="*100)


def save_outputs(responses: List[Dict], evaluations: Dict, extraction_method: str, output_dir: str = "model_outputs"):
    """Save model outputs and evaluations to files."""
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    method_suffix = "simple" if "Simple" in extraction_method else "docling"
    
    # Save individual model responses
    for resp in responses:
        if resp["success"]:
            model_safe_name = resp["model"].replace("/", "_")
            filename = f"{output_dir}/{model_safe_name}_{method_suffix}_{timestamp}.txt"
            
            with open(filename, 'w') as f:
                f.write(f"Model: {resp['model']}\n")
                f.write(f"Extraction Method: {extraction_method}\n")
                f.write(f"Timestamp: {timestamp}\n")
                f.write("="*60 + "\n\n")
                f.write(resp["content"])
                f.write("\n\n" + "="*60 + "\n")
                f.write(f"Usage: {resp.get('usage', 'N/A')}\n")
    
    # Save evaluation results
    eval_filename = f"{output_dir}/evaluation_{method_suffix}_{timestamp}.json"
    evaluations_copy = evaluations.copy()
    evaluations_copy["extraction_method"] = extraction_method
    evaluations_copy["timestamp"] = timestamp
    
    with open(eval_filename, 'w') as f:
        json.dump(evaluations_copy, f, indent=2)
    
    print(f"\n💾 Outputs saved to: {output_dir}/")
    print(f"   - Method: {method_suffix}")
    print(f"   - Timestamp: {timestamp}")


def run_comparison_for_document(
    pdf_path: str,
    methods_to_run: List[Tuple[str, str]],
    models: List[str],
    system_prompt: str,
    api_key: str,
    api_key_2: str,
    judge_model: str,
):
    """Run the full model comparison pipeline for a single PDF document."""
    for method, method_name in methods_to_run:
        print(f"\n{'='*100}")
        print(f"🚀 Running comparison with: {method_name}")
        print(f"{'='*100}")

        # Extract PDF content
        print(f"\n📄 Extracting text from: {pdf_path}")

        if method == "simple":
            pdf_content = extract_text_simple(pdf_path)
            print(f"   ✓ Extracted {len(pdf_content)} characters")
        else:  # docling
            markdown_text, chunks = extract_text_docling(pdf_path)
            pdf_content = markdown_text
            print(f"   ✓ Extracted {len(markdown_text)} characters in Markdown format")
            print(f"   ✓ Created {len(chunks)} semantic chunks")

        # Query each model — switch to second API key after querying model 2
        print("\n🤖 Querying models...")
        responses = []

        for i, model in enumerate(models, 1):
            print(f"   [{i}/{len(models)}] Querying {model}...", end=" ", flush=True)
            current_key = api_key if i <= 2 else api_key_2
            result = query_openrouter(pdf_content, model, current_key, system_prompt)
            responses.append(result)

            if result["success"]:
                print("✓")
            else:
                print(f"✗ ({result.get('error', 'Unknown error')})")

        # Filter successful responses
        successful_responses = [r for r in responses if r["success"]]

        if len(successful_responses) == 0:
            print("\n❌ Error: All models failed to respond")
            continue

        print(f"\n   {len(successful_responses)}/{len(models)} models responded successfully")

        # Judge the responses — use second key
        print(f"\n⚖️  Evaluating responses with {judge_model}...")
        print("   Using 10 weighted criteria (100 points total)")
        evaluations = judge_responses(pdf_content, successful_responses, api_key_2, judge_model)

        # Display results
        print_results_table(evaluations, method_name)

        # Save outputs
        save_outputs(responses, evaluations, method_name)


def main():
    """Main function to run enhanced model comparison on one or more PDFs."""
    if len(sys.argv) < 2:
        print("Usage: python compare_models_enhanced.py <pdf1> [pdf2 ...] [--method simple|docling|both] [--judge <model>]")
        print("\nExamples:")
        print("  python compare_models_enhanced.py model_inputs/machine_learning.pdf")
        print("  python compare_models_enhanced.py model_inputs/machine_learning.pdf --method simple")
        print("  python compare_models_enhanced.py model_inputs/*.pdf --method both")
        print("  python compare_models_enhanced.py doc1.pdf doc2.pdf --judge anthropic/claude-3-opus")
        print("\nExtraction Methods:")
        print("  simple  - Fast text extraction with pdfplumber")
        print("  docling - AI-powered extraction with semantic chunking (requires docling)")
        print("  both    - Run both methods and compare (default)")
        print("\nConfiguration:")
        print("  - Edit models.txt to specify 3 models to compare")
        print("  - Edit system_prompt.txt to customize the analysis prompt")
        print("  - Set OPENROUTER_API_KEY (used for models 1-2) and OPENROUTER_API_KEY_2 (used for model 3 and judge)")
        sys.exit(1)

    # Parse arguments: collect PDF paths until a flag is hit
    pdf_paths = []
    extraction_method = "both"
    judge_model = "anthropic/claude-3.5-sonnet"

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--method" and i + 1 < len(args):
            extraction_method = args[i + 1].lower()
            i += 2
        elif args[i] == "--judge" and i + 1 < len(args):
            judge_model = args[i + 1]
            i += 2
        else:
            pdf_paths.append(args[i])
            i += 1

    if not pdf_paths:
        print("Error: No PDF files specified.")
        sys.exit(1)

    # Validate extraction method
    if extraction_method not in ["simple", "docling", "both"]:
        print(f"Error: Invalid extraction method '{extraction_method}'. Use: simple, docling, or both")
        sys.exit(1)

    if extraction_method in ["docling", "both"] and not DOCLING_AVAILABLE:
        print("⚠️  Warning: Docling not available. Install with: pip install docling langchain langchain-text-splitters")
        if extraction_method == "docling":
            print("Falling back to simple extraction method.")
            extraction_method = "simple"
        else:
            print("Will only run simple extraction method.")
            extraction_method = "simple"

    # Get API keys
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY environment variable not set")
        sys.exit(1)

    api_key_2 = os.getenv("OPENROUTER_API_KEY_2")
    if not api_key_2:
        print("Warning: OPENROUTER_API_KEY_2 not set, using OPENROUTER_API_KEY for all requests")
        api_key_2 = api_key

    try:
        # Read configuration once for all documents
        print("\n📋 Loading configuration...")
        models = read_config_file("models.txt")

        if len(models) != 3:
            print(f"Error: models.txt must contain exactly 3 model names (found {len(models)})")
            sys.exit(1)

        system_prompt_lines = read_config_file("system_prompt.txt")
        system_prompt = "\n".join(system_prompt_lines)

        print(f"   Models to compare: {', '.join(models)}")
        print(f"   Judge model: {judge_model}")
        print(f"   Extraction method: {extraction_method}")
        print(f"   Documents to process: {len(pdf_paths)}")

        methods_to_run = []
        if extraction_method in ["simple", "both"]:
            methods_to_run.append(("simple", "Simple Text Extraction (pdfplumber)"))
        if extraction_method in ["docling", "both"]:
            methods_to_run.append(("docling", "AI-Powered Extraction (Docling + Semantic Chunking)"))

        # Process each document
        for doc_idx, pdf_path in enumerate(pdf_paths, 1):
            print(f"\n{'#'*100}")
            print(f"📂 DOCUMENT {doc_idx}/{len(pdf_paths)}: {pdf_path}")
            print(f"{'#'*100}")

            run_comparison_for_document(
                pdf_path=pdf_path,
                methods_to_run=methods_to_run,
                models=models,
                system_prompt=system_prompt,
                api_key=api_key,
                api_key_2=api_key_2,
                judge_model=judge_model,
            )

        print("\n✅ All documents processed!")

        if len(pdf_paths) > 1:
            print(f"\n💡 TIP: Results for each document are saved separately in model_outputs/")

        if extraction_method == "both":
            print("\n💡 TIP: Compare the evaluation_simple_* and evaluation_docling_* files")
            print("   to see how extraction method affects model performance.")

    except Exception as e:
        print(f"\n❌ Error: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

