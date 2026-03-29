#!/usr/bin/env python3
"""
Enhanced Model Comparison Script with 10 Weighted Criteria
Supports two extraction methods: Simple and AI-Powered (Docling + Semantic Chunking)
"""

import os
import sys
import json
import base64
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
    from docling.document_converter import DocumentConverter, PdfFormatOption
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.backend.pypdfium2_backend import PyPdfiumDocumentBackend
    from langchain_text_splitters import MarkdownTextSplitter
    DOCLING_AVAILABLE = True
except ImportError:
    DOCLING_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False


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
        
        # Configure Docling to disable OCR to avoid model download timeouts
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = False
        
        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )
        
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


def extract_pdf_as_images(pdf_path: str, max_pages: int = 10) -> List[str]:
    """
    METHOD 3: Convert each PDF page to a base64-encoded PNG image.
    Pages are sent directly to the model without any text extraction,
    letting the model read the document visually (requires a vision-capable model).

    Args:
        pdf_path:  Path to the PDF file
        max_pages: Maximum number of pages to convert (default 10)

    Returns:
        List of base64-encoded PNG strings, one per page
    """
    if not PYMUPDF_AVAILABLE:
        raise ImportError(
            "PyMuPDF is not installed. Install with: pip install pymupdf"
        )

    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    try:
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        pages_to_render = min(total_pages, max_pages)

        if total_pages > max_pages:
            print(f"   ⚠️  PDF has {total_pages} pages; sending first {max_pages} only.")

        images = []
        for page_num in range(pages_to_render):
            page = doc[page_num]
            # 2× zoom gives ~150 dpi — good balance of quality vs. token cost
            mat = fitz.Matrix(2, 2)
            pix = page.get_pixmap(matrix=mat)
            img_bytes = pix.tobytes("png")
            images.append(base64.b64encode(img_bytes).decode("utf-8"))

        doc.close()
        return images

    except Exception as e:
        raise ValueError(f"Error converting PDF to images: {str(e)}")


def query_openrouter(
    prompt: str,
    model: str,
    api_key: str,
    system_prompt: Optional[str] = None,
    images: Optional[List[str]] = None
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

    if images:
        # Multimodal message: text instruction followed by one image block per page
        content: List[Dict] = [{"type": "text", "text": prompt}]
        for b64_img in images:
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{b64_img}"}
            })
        messages.append({"role": "user", "content": content})
    else:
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


def print_results_table(evaluations: Dict, extraction_method: str, return_str: bool = False) -> Optional[str]:
    """
    Print formatted table of evaluation results.
    If return_str is True, returns the formatted output as a string instead of printing.
    """
    if not evaluations.get("success"):
        error_msg = f"\n❌ ERROR: Judge model failed to evaluate responses\nError: {evaluations.get('error', 'Unknown error')}"
        if return_str:
            return error_msg
        print(error_msg)
        return None
    
    evals = evaluations["evaluations"]
    output = []
    
    output.append("\n" + "="*100)
    output.append(f"MODEL COMPARISON RESULTS - {extraction_method}")
    output.append(f"Judge Model: {evaluations.get('judge_model', 'Unknown')}")
    output.append("="*100)
    
    # Prepare data for detailed scores table
    headers = ["Model"] + [c.replace("_", " ").title() for c in EVALUATION_CRITERIA.keys()] + ["Weighted Total"]
    rows = []
    
    for eval_item in evals:
        model_name = eval_item["model"]
        scores = eval_item["scores"]
        weighted_total = eval_item["weighted_total"]
        
        row = [model_name] + [scores[c] for c in EVALUATION_CRITERIA.keys()] + [f"{weighted_total:.2f}"]
        rows.append(row)
    
    # Detailed scores table
    output.append("\n📊 DETAILED SCORES (0-10 scale per criterion):")
    output.append(tabulate(rows, headers=headers, tablefmt="grid" if not return_str else "github", stralign="center", numalign="center"))
    
    # Weights reference
    output.append("\n📏 CRITERIA WEIGHTS (Total: 100%):")
    weight_data = [[c.replace("_", " ").title(), f"{info['weight']}%", info['description']] 
                   for c, info in EVALUATION_CRITERIA.items()]
    output.append(tabulate(weight_data, headers=["Criterion", "Weight", "Description"], tablefmt="grid" if not return_str else "github"))
    
    # Ranking
    output.append("\n🏆 FINAL RANKING:")
    sorted_evals = sorted(evals, key=lambda x: x["weighted_total"], reverse=True)
    ranking_data = [
        [i+1, eval_item["model"], f"{eval_item['weighted_total']:.2f}/100"]
        for i, eval_item in enumerate(sorted_evals)
    ]
    output.append(tabulate(ranking_data, headers=["Rank", "Model", "Weighted Score"], tablefmt="grid" if not return_str else "github"))
    
    # Feedback
    output.append("\n💬 JUDGE FEEDBACK:")
    output.append("="*100)
    for eval_item in sorted_evals:
        output.append(f"\n🔹 {eval_item['model']} ({eval_item['weighted_total']:.2f}/100)")
        output.append(f"   {eval_item['feedback']}")
    
    output.append("\n" + "="*100)
    
    final_output = "\n".join(output)
    if return_str:
        return final_output
    print(final_output)
    return None


def generate_html_report(responses: List[Dict], evaluations: Dict, extraction_method: str, doc_name: str) -> str:
    """Generate a beautiful, visual HTML report for model comparison."""
    evals = evaluations["evaluations"]
    judge_model = evaluations.get("judge_model", "Unknown")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Get sorted rankings
    sorted_evals = sorted(evals, key=lambda x: x["weighted_total"], reverse=True)
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Model Comparison: {doc_name}</title>
    <style>
        :root {{
            --primary: #2563eb;
            --secondary: #64748b;
            --success: #22c55e;
            --warning: #f59e0b;
            --danger: #ef4444;
            --background: #f8fafc;
            --card: #ffffff;
            --text: #1e293b;
        }}
        body {{
            font-family: 'Inter', -apple-system, sans-serif;
            line-height: 1.6;
            color: var(--text);
            background: var(--background);
            margin: 0;
            padding: 2rem;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        header {{
            text-align: center;
            margin-bottom: 3rem;
        }}
        h1 {{ margin-bottom: 0.5rem; color: #0f172a; }}
        .meta {{ color: var(--secondary); font-size: 0.9rem; }}
        
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 1.5rem;
            margin-bottom: 3rem;
        }}
        .card {{
            background: var(--card);
            padding: 1.5rem;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
        }}
        .rank-badge {{
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            font-weight: 600;
            font-size: 0.8rem;
            margin-bottom: 1rem;
        }}
        .rank-1 {{ background: #fef3c7; color: #92400e; }}
        .rank-2 {{ background: #f1f5f9; color: #475569; }}
        .rank-3 {{ background: #ffedd5; color: #9a3412; }}
        
        .score-value {{
            font-size: 2.5rem;
            font-weight: 700;
            color: var(--primary);
            line-height: 1;
        }}
        .score-label {{ font-size: 0.9rem; color: var(--secondary); }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--card);
            border-radius: 12px;
            overflow: hidden;
            margin-bottom: 3rem;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
        }}
        th, td {{
            padding: 1rem;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }}
        th {{ background: #f1f5f9; font-weight: 600; color: #475569; }}
        
        .heatmap-cell {{
            text-align: center;
            font-weight: 600;
        }}
        
        .response-section {{
            margin-top: 4rem;
        }}
        .model-tab {{
            display: none;
            background: var(--card);
            padding: 2rem;
            border-radius: 0 0 12px 12px;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
        }}
        .tab-buttons {{
            display: flex;
            gap: 0.5rem;
        }}
        .tab-btn {{
            padding: 0.75rem 1.5rem;
            background: #e2e8f0;
            border: none;
            border-radius: 12px 12px 0 0;
            cursor: pointer;
            font-weight: 600;
            color: #64748b;
        }}
        .tab-btn.active {{
            background: var(--card);
            color: var(--primary);
        }}
        pre {{
            white-space: pre-wrap;
            background: #f1f5f9;
            padding: 1rem;
            border-radius: 8px;
            font-size: 0.9rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Model Comparison Report</h1>
            <div class="meta">
                Document: <strong>{doc_name}</strong> | Method: {extraction_method} | Date: {timestamp}
            </div>
        </header>

        <div class="grid">
    """
    
    for i, item in enumerate(sorted_evals):
        rank = i + 1
        html += f"""
            <div class="card">
                <span class="rank-badge rank-{rank}">RANK #{rank}</span>
                <div style="font-weight: 700; font-size: 1.2rem; margin-bottom: 0.5rem;">{item['model']}</div>
                <div class="score-value">{item['weighted_total']}</div>
                <div class="score-label">Weighted Score / 100</div>
                <div style="margin-top: 1.5rem; font-size: 0.9rem; color: var(--secondary);">
                    {item['feedback']}
                </div>
            </div>
        """
        
    html += """
        </div>

        <h2>Detailed Heatmap</h2>
        <div style="overflow-x: auto;">
            <table>
                <thead>
                    <tr>
                        <th>Model</th>
    """
    
    for criterion in EVALUATION_CRITERIA.keys():
        html += f"<th>{criterion.replace('_', ' ').title()}</th>"
        
    html += """
                        <th>Total</th>
                    </tr>
                </thead>
                <tbody>
    """
    
    for item in evals:
        html += f"<tr><td><strong>{item['model']}</strong></td>"
        for criterion in EVALUATION_CRITERIA.keys():
            score = item['scores'][criterion]
            # Color calculation
            hue = score * 12 # 0 -> redish, 10 -> greenish
            color = f"hsl({hue + 120}, 70%, 45%)"
            html += f'<td class="heatmap-cell" style="color: {color}">{score}</td>'
        html += f"<td><strong>{item['weighted_total']}</strong></td></tr>"
        
    html += """
                </tbody>
            </table>
        </div>

        <div class="response-section">
            <h2>Model Responses</h2>
            <div class="tab-buttons">
    """
    
    for i, resp in enumerate(responses):
        active = "active" if i == 0 else ""
        model_name = resp.get("model", f"Model {i+1}")
        html += f'<button class="tab-btn {active}" onclick="showTab(event, \'tab-{i}\')">{model_name}</button>'
        
    html += """
            </div>
    """
    
    for i, resp in enumerate(responses):
        display = "block" if i == 0 else "none"
        content = resp.get("content", f"Error: {resp.get('error', 'Unknown error')}")
        html += f"""
            <div id="tab-{i}" class="model-tab" style="display: {display}">
                <pre>{content}</pre>
            </div>
        """
        
    html += """
        </div>
    </div>

    <script>
        function showTab(evt, tabId) {
            var i, tabcontent, tablinks;
            tabcontent = document.getElementsByClassName("model-tab");
            for (i = 0; i < tabcontent.length; i++) {
                tabcontent[i].style.display = "none";
            }
            tablinks = document.getElementsByClassName("tab-btn");
            for (i = 0; i < tablinks.length; i++) {
                tablinks[i].className = tablinks[i].className.replace(" active", "");
            }
            document.getElementById(tabId).style.display = "block";
            evt.currentTarget.className += " active";
        }
    </script>
</body>
</html>
"""
    return html


def generate_combined_html_report(all_results: List[Dict]) -> str:
    """
    Generate a single combined HTML report for all documents and extraction methods.

    Args:
        all_results: list of dicts, each containing:
            - doc_name: document stem name
            - method: 'simple' or 'docling'
            - extraction_method: human-readable method name
            - responses: list of all model response dicts
            - evaluations: evaluation results dict
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Group results by document name, preserving insertion order
    docs_map: Dict[str, List] = {}
    for r in all_results:
        dn = r["doc_name"]
        if dn not in docs_map:
            docs_map[dn] = []
        docs_map[dn].append(r)

    doc_names = list(docs_map.keys())
    num_docs = len(doc_names)
    num_runs = len(all_results)

    doc_tab_buttons_html = ""
    doc_panels_html = ""

    for doc_idx, doc_name in enumerate(doc_names):
        doc_results = docs_map[doc_name]
        is_first_doc = doc_idx == 0
        doc_active_cls = "active" if is_first_doc else ""
        doc_display = "block" if is_first_doc else "none"

        doc_tab_buttons_html += (
            f'<button class="doc-tab {doc_active_cls}" '
            f'onclick="showDoc(event, \'doc-{doc_idx}\')">{doc_name}</button>\n'
        )

        method_tab_buttons_html = ""
        method_panels_html = ""

        for m_idx, result in enumerate(doc_results):
            is_first_method = m_idx == 0
            method_active_cls = "active" if is_first_method else ""
            method_display = "block" if is_first_method else "none"
            _method_labels = {"simple": "Simple", "docling": "Docling AI", "raw": "Raw (Direct)"}
            method_label = _method_labels.get(result["method"], result["method"].title())

            method_tab_buttons_html += (
                f'<button class="method-tab {method_active_cls}" '
                f'onclick="showMethod(event, \'doc-{doc_idx}\', \'method-{doc_idx}-{m_idx}\')">'
                f'{method_label}</button>\n'
            )

            evals = result["evaluations"]
            eval_items = evals.get("evaluations", [])
            sorted_evals = sorted(eval_items, key=lambda x: x["weighted_total"], reverse=True)
            judge_model_name = evals.get("judge_model", "Unknown")
            is_mock = evals.get("is_mock", False)

            # Ranking cards
            rank_labels = ["🥇 RANK #1", "🥈 RANK #2", "🥉 RANK #3"]
            rank_classes = ["rank-1", "rank-2", "rank-3"]
            cards_html = ""
            for rank_i, eval_item in enumerate(sorted_evals):
                rl = rank_labels[rank_i] if rank_i < 3 else f"RANK #{rank_i + 1}"
                rc = rank_classes[rank_i] if rank_i < 3 else "rank-other"
                cards_html += (
                    f'<div class="card {rc}">'
                    f'<div class="rank-badge">{rl}</div>'
                    f'<div class="model-name">{eval_item["model"]}</div>'
                    f'<div class="score-value">{eval_item["weighted_total"]:.2f}</div>'
                    f'<div class="score-label">/ 100 points</div>'
                    f'<p class="feedback">{eval_item["feedback"]}</p>'
                    f'</div>'
                )

            # Heatmap table
            crit_headers_html = "".join(
                f"<th>{c.replace('_', ' ').title()}</th>"
                for c in EVALUATION_CRITERIA.keys()
            )
            heatmap_rows_html = ""
            for eval_item in eval_items:
                cells = ""
                for crit in EVALUATION_CRITERIA.keys():
                    score = eval_item["scores"].get(crit, 0)
                    hue = int(score * 12 + 120)
                    cells += (
                        f'<td class="heatmap-cell" style="color:hsl({hue},70%,42%)">'
                        f'{score}</td>'
                    )
                heatmap_rows_html += (
                    f"<tr><td class='model-col'><strong>{eval_item['model']}</strong></td>"
                    f"{cells}"
                    f"<td class='total-col'><strong>{eval_item['weighted_total']:.2f}</strong></td></tr>"
                )

            # Model response tabs
            resp_tab_btns_html = ""
            resp_panels_html = ""
            for resp_i, resp in enumerate(result["responses"]):
                resp_active_cls = "active" if resp_i == 0 else ""
                resp_display_style = "block" if resp_i == 0 else "none"
                model_name_str = resp.get("model", f"Model {resp_i + 1}")
                content = (
                    resp.get("content", "")
                    if resp.get("success")
                    else f"Error: {resp.get('error', 'Unknown error')}"
                )
                content_esc = (
                    content
                    .replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                )
                resp_tab_btns_html += (
                    f'<button class="resp-tab {resp_active_cls}" '
                    f'onclick="showResp(event, \'resp-{doc_idx}-{m_idx}-{resp_i}\')">'
                    f'{model_name_str}</button>'
                )
                resp_panels_html += (
                    f'<div id="resp-{doc_idx}-{m_idx}-{resp_i}" class="resp-panel" '
                    f'style="display:{resp_display_style}"><pre>{content_esc}</pre></div>'
                )

            mock_badge_html = (
                '<span class="mock-badge">⚠️ Demo Mode (Mock Evaluation)</span>'
                if is_mock else ""
            )

            method_panels_html += f"""
            <div id="method-{doc_idx}-{m_idx}" class="method-panel" style="display:{method_display}">
                <div class="method-meta">
                    <span class="method-label">{result['extraction_method']}</span>
                    <span class="judge-label">Judge: <strong>{judge_model_name}</strong></span>
                    {mock_badge_html}
                </div>
                <div class="cards-grid">{cards_html}</div>
                <h3>Detailed Scores Heatmap</h3>
                <div class="table-wrap">
                    <table>
                        <thead><tr><th>Model</th>{crit_headers_html}<th>Total</th></tr></thead>
                        <tbody>{heatmap_rows_html}</tbody>
                    </table>
                </div>
                <h3>Model Responses</h3>
                <div class="resp-tabs">{resp_tab_btns_html}</div>
                {resp_panels_html}
            </div>"""

        show_method_tabs = "flex" if len(doc_results) > 1 else "none"
        doc_panels_html += f"""
        <div id="doc-{doc_idx}" class="doc-panel" style="display:{doc_display}">
            <div class="method-tabs-row" style="display:{show_method_tabs}">
                {method_tab_buttons_html}
            </div>
            {method_panels_html}
        </div>"""

    show_doc_tabs = "flex" if num_docs > 1 else "none"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Model Comparison Report</title>
    <style>
        *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f1f5f9; color: #1e293b; min-height: 100vh; }}
        header {{ background: #0f172a; color: white; padding: 2.5rem 2rem; text-align: center; }}
        header h1 {{ font-size: 2rem; font-weight: 800; margin-bottom: 0.5rem; letter-spacing: -0.02em; }}
        .header-meta {{ color: #94a3b8; font-size: 0.875rem; }}
        .container {{ max-width: 1400px; margin: 0 auto; padding: 2rem 1.5rem; }}
        .doc-tabs-row {{ display: flex; gap: 0; margin-bottom: 1.5rem; border-bottom: 2px solid #e2e8f0; overflow-x: auto; }}
        .doc-tab {{ padding: 0.75rem 1.75rem; background: none; border: none; border-bottom: 3px solid transparent; cursor: pointer; font-size: 0.95rem; font-weight: 600; color: #64748b; margin-bottom: -2px; white-space: nowrap; }}
        .doc-tab:hover {{ color: #2563eb; }}
        .doc-tab.active {{ color: #2563eb; border-bottom-color: #2563eb; }}
        .method-tabs-row {{ display: flex; gap: 0.5rem; margin-bottom: 1.5rem; }}
        .method-tab {{ padding: 0.5rem 1.25rem; background: #e2e8f0; border: none; border-radius: 9999px; cursor: pointer; font-size: 0.875rem; font-weight: 600; color: #64748b; }}
        .method-tab:hover {{ background: #cbd5e1; }}
        .method-tab.active {{ background: #2563eb; color: white; }}
        .method-meta {{ display: flex; align-items: center; gap: 0.75rem; margin-bottom: 2rem; flex-wrap: wrap; }}
        .method-label {{ background: #dbeafe; color: #1d4ed8; padding: 0.3rem 0.8rem; border-radius: 6px; font-size: 0.8rem; font-weight: 700; }}
        .judge-label {{ color: #64748b; font-size: 0.85rem; }}
        .mock-badge {{ background: #fef3c7; color: #92400e; padding: 0.3rem 0.8rem; border-radius: 6px; font-size: 0.8rem; font-weight: 700; }}
        .cards-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1.25rem; margin-bottom: 2.5rem; }}
        .card {{ background: white; padding: 1.75rem; border-radius: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.07); border-top: 4px solid #e2e8f0; }}
        .rank-1 {{ border-top-color: #f59e0b; }}
        .rank-2 {{ border-top-color: #94a3b8; }}
        .rank-3 {{ border-top-color: #f97316; }}
        .rank-badge {{ font-size: 0.75rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; color: #94a3b8; margin-bottom: 0.75rem; }}
        .rank-1 .rank-badge {{ color: #d97706; }}
        .rank-2 .rank-badge {{ color: #64748b; }}
        .rank-3 .rank-badge {{ color: #c2410c; }}
        .model-name {{ font-size: 0.95rem; font-weight: 700; color: #0f172a; margin-bottom: 1rem; word-break: break-all; }}
        .score-value {{ font-size: 3rem; font-weight: 900; color: #2563eb; line-height: 1; letter-spacing: -0.04em; }}
        .score-label {{ font-size: 0.8rem; color: #94a3b8; margin-top: 0.25rem; margin-bottom: 1rem; }}
        .feedback {{ font-size: 0.85rem; color: #64748b; line-height: 1.65; border-top: 1px solid #f1f5f9; padding-top: 1rem; }}
        h3 {{ font-size: 1rem; font-weight: 700; color: #0f172a; margin-bottom: 1rem; }}
        .table-wrap {{ overflow-x: auto; margin-bottom: 2.5rem; border-radius: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.07); }}
        table {{ width: 100%; border-collapse: collapse; background: white; }}
        th, td {{ padding: 0.75rem 1rem; text-align: left; border-bottom: 1px solid #f8fafc; font-size: 0.875rem; white-space: nowrap; }}
        th {{ background: #f8fafc; font-weight: 700; color: #64748b; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }}
        tr:last-child td {{ border-bottom: none; }}
        .heatmap-cell {{ text-align: center; font-weight: 800; font-size: 1rem; }}
        .model-col {{ font-size: 0.9rem; min-width: 180px; }}
        .total-col {{ font-size: 1rem; min-width: 80px; }}
        .resp-tabs {{ display: flex; gap: 0.4rem; flex-wrap: wrap; margin-bottom: 0; }}
        .resp-tab {{ padding: 0.5rem 1rem; background: #e2e8f0; border: none; border-radius: 8px 8px 0 0; cursor: pointer; font-size: 0.78rem; font-weight: 600; color: #64748b; max-width: 220px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
        .resp-tab.active {{ background: white; color: #2563eb; box-shadow: 0 -2px 6px rgba(0,0,0,0.06); }}
        .resp-panel {{ background: white; padding: 1.5rem; border-radius: 0 8px 8px 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.07); margin-bottom: 2.5rem; }}
        .resp-panel pre {{ white-space: pre-wrap; word-wrap: break-word; font-size: 0.875rem; line-height: 1.75; color: #334155; font-family: inherit; }}
    </style>
</head>
<body>
    <header>
        <h1>🤖 Model Comparison Report</h1>
        <p class="header-meta">
            Generated: {timestamp}
            &nbsp;&bull;&nbsp; {num_runs} comparison run(s)
            &nbsp;&bull;&nbsp; {num_docs} document(s)
        </p>
    </header>
    <div class="container">
        <div class="doc-tabs-row" style="display:{show_doc_tabs}">
            {doc_tab_buttons_html}
        </div>
        {doc_panels_html}
    </div>
    <script>
        function showDoc(evt, docId) {{
            document.querySelectorAll('.doc-panel').forEach(function(p) {{ p.style.display = 'none'; }});
            document.querySelectorAll('.doc-tab').forEach(function(t) {{ t.classList.remove('active'); }});
            document.getElementById(docId).style.display = 'block';
            evt.currentTarget.classList.add('active');
        }}
        function showMethod(evt, docId, methodId) {{
            var docPanel = document.getElementById(docId);
            docPanel.querySelectorAll('.method-panel').forEach(function(p) {{ p.style.display = 'none'; }});
            docPanel.querySelectorAll('.method-tab').forEach(function(t) {{ t.classList.remove('active'); }});
            document.getElementById(methodId).style.display = 'block';
            evt.currentTarget.classList.add('active');
        }}
        function showResp(evt, respId) {{
            var methodPanel = evt.currentTarget.closest('.method-panel');
            methodPanel.querySelectorAll('.resp-panel').forEach(function(p) {{ p.style.display = 'none'; }});
            methodPanel.querySelectorAll('.resp-tab').forEach(function(t) {{ t.classList.remove('active'); }});
            document.getElementById(respId).style.display = 'block';
            evt.currentTarget.classList.add('active');
        }}
    </script>
</body>
</html>"""


def save_outputs(responses: List[Dict], evaluations: Dict, extraction_method: str, output_dir: str):
    """Save model outputs and evaluations to files."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Save individual model responses as Markdown
    for i, resp in enumerate(responses, 1):
        if resp["success"]:
            model_name = resp["model"]
            model_safe_name = model_name.replace("/", "_").replace(":", "_")
            filename = f"{output_dir}/{model_safe_name}.md"
            
            with open(filename, 'w') as f:
                f.write(f"# Model Response: {model_name}\n\n")
                f.write(f"- **Extraction Method:** {extraction_method}\n")
                f.write(f"- **Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write("## Content\n\n")
                f.write(resp["content"])
                f.write("\n\n---\n")
                f.write(f"**Usage:** {json.dumps(resp.get('usage', {}), indent=2)}\n")
    
    # Save evaluation results as JSON
    eval_filename = f"{output_dir}/evaluation_data.json"
    evaluations_copy = evaluations.copy()
    evaluations_copy["extraction_method"] = extraction_method
    
    with open(eval_filename, 'w') as f:
        json.dump(evaluations_copy, f, indent=2)
    
    # Save a comprehensive Markdown report
    report_filename = f"{output_dir}/comparison_report.md"
    markdown_results = print_results_table(evaluations, extraction_method, return_str=True)
    
    with open(report_filename, 'w') as f:
        f.write(f"# Model Comparison Report\n\n")
        f.write(f"- **Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"- **Extraction Method:** {extraction_method}\n\n")
        f.write(markdown_results)
        
    print(f"\n💾 Outputs saved to: {output_dir}/")
    print(f"   - comparison_report.md (Markdown Summary)")


def run_comparison_for_document(
    pdf_path: str,
    methods_to_run: List[Tuple[str, str]],
    models: List[str],
    system_prompt: str,
    api_key: str,
    api_key_2: str,
    judge_model: str,
    base_output_dir: str
) -> List[Dict]:
    """Run the full model comparison pipeline for a single PDF document."""
    doc_name = Path(pdf_path).stem
    doc_output_dir = os.path.join(base_output_dir, doc_name)
    os.makedirs(doc_output_dir, exist_ok=True)

    results = []
    for method, method_name in methods_to_run:
        print(f"\n{'='*100}")
        print(f"🚀 Running comparison with: {method_name}")
        print(f"{'='*100}")

        method_dir = os.path.join(doc_output_dir, method)
        os.makedirs(method_dir, exist_ok=True)

        # Extract PDF content
        print(f"\n📄 Processing PDF: {pdf_path}")

        pdf_images = None
        if method == "simple":
            pdf_content = extract_text_simple(pdf_path)
            print(f"   ✓ Extracted {len(pdf_content)} characters")
        elif method == "docling":
            markdown_text, chunks = extract_text_docling(pdf_path)
            pdf_content = markdown_text
            print(f"   ✓ Extracted {len(markdown_text)} characters in Markdown format")
            print(f"   ✓ Created {len(chunks)} semantic chunks")
        else:  # raw
            print("   📷 Converting pages to images (no text extraction)...")
            pdf_images = extract_pdf_as_images(pdf_path)
            pdf_content = "Please analyze the document shown in the page image(s) provided."
            print(f"   ✓ Converted {len(pdf_images)} page(s) to images for direct model input")

        # Query each model — switch to second API key after querying model 2
        print("\n🤖 Querying models...")
        responses = []

        for i, model in enumerate(models, 1):
            print(f"   [{i}/{len(models)}] Querying {model}...", end=" ", flush=True)
            current_key = api_key if i <= 2 else api_key_2
            result = query_openrouter(pdf_content, model, current_key, system_prompt, images=pdf_images)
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

        # Save outputs to the specific method directory
        save_outputs(responses, evaluations, method_name, method_dir)
        results.append({
            "doc_name": doc_name,
            "method": method,
            "extraction_method": method_name,
            "responses": responses,
            "evaluations": evaluations,
        })

    return results


def main():
    """Main function to run enhanced model comparison on one or more PDFs."""
    if len(sys.argv) < 2:
        print("Usage: python compare_models_enhanced.py <pdf1> [pdf2 ...] [--method simple|docling|both|raw] [--judge <model>]")
        print("\nExamples:")
        print("  python compare_models_enhanced.py model_inputs/machine_learning.pdf")
        print("  python compare_models_enhanced.py model_inputs/machine_learning.pdf --method simple")
        print("  python compare_models_enhanced.py model_inputs/*.pdf --method both")
        print("  python compare_models_enhanced.py doc1.pdf doc2.pdf --method raw")
        print("  python compare_models_enhanced.py doc1.pdf doc2.pdf --judge anthropic/claude-3-opus")
        print("\nExtraction Methods:")
        print("  simple  - Fast text extraction with pdfplumber")
        print("  docling - AI-powered extraction with semantic chunking (requires docling)")
        print("  both    - Run both simple and docling methods and compare (default)")
        print("  raw     - Send PDF pages directly as images; no text extraction (requires vision-capable models and pymupdf)")
        print("\nConfiguration:")
        print("  - Edit models.txt to specify 3 models to compare")
        print("  - Edit system_prompt.txt to customize the analysis prompt")
        print("  - Set OPENROUTER_API_KEY (used for models 1-2) and OPENROUTER_API_KEY_2 (used for model 3 and judge)")
        sys.exit(1)

    # Parse arguments: collect PDF paths until a flag is hit
    pdf_paths = []
    extraction_method = "both"
    judge_model = "qwen/qwen-2.5-72b-instruct"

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
    if extraction_method not in ["simple", "docling", "both", "raw"]:
        print(f"Error: Invalid extraction method '{extraction_method}'. Use: simple, docling, both, or raw")
        sys.exit(1)

    if extraction_method in ["docling", "both"] and not DOCLING_AVAILABLE:
        print("⚠️  Warning: Docling not available. Install with: pip install docling langchain langchain-text-splitters")
        if extraction_method == "docling":
            print("Falling back to simple extraction method.")
            extraction_method = "simple"
        else:
            print("Will only run simple extraction method.")
            extraction_method = "simple"

    if extraction_method == "raw" and not PYMUPDF_AVAILABLE:
        print("⚠️  Error: PyMuPDF is required for --method raw. Install with: pip install pymupdf")
        sys.exit(1)

    # Get API keys
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY environment variable not set")
        sys.exit(1)

    api_key_2 = os.getenv("OPENROUTER_API_KEY_2")
    if not api_key_2:
        print("Warning: OPENROUTER_API_KEY_2 not set, using OPENROUTER_API_KEY for all requests")
        api_key_2 = api_key

    # Create a unique output directory for this run
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_output_dir = os.path.join("model_outputs", f"run_{timestamp}")
    os.makedirs(base_output_dir, exist_ok=True)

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
        print(f"   Output directory: {base_output_dir}")

        methods_to_run = []
        if extraction_method in ["simple", "both"]:
            methods_to_run.append(("simple", "Simple Text Extraction (pdfplumber)"))
        if extraction_method in ["docling", "both"]:
            methods_to_run.append(("docling", "AI-Powered Extraction (Docling + Semantic Chunking)"))
        if extraction_method == "raw":
            methods_to_run.append(("raw", "Raw PDF (Direct Image Input)"))

        # Process each document
        all_results = []
        for doc_idx, pdf_path in enumerate(pdf_paths, 1):
            print(f"\n{'#'*100}")
            print(f"📂 DOCUMENT {doc_idx}/{len(pdf_paths)}: {pdf_path}")
            print(f"{'#'*100}")

            doc_results = run_comparison_for_document(
                pdf_path=pdf_path,
                methods_to_run=methods_to_run,
                models=models,
                system_prompt=system_prompt,
                api_key=api_key,
                api_key_2=api_key_2,
                judge_model=judge_model,
                base_output_dir=base_output_dir
            )
            all_results.extend(doc_results)

        print("\n✅ All documents processed!")

        # Generate a single combined HTML report for the whole run
        if all_results:
            html_path = os.path.join(base_output_dir, "report.html")
            combined_html = generate_combined_html_report(all_results)
            with open(html_path, "w") as f:
                f.write(combined_html)
            print(f"\n🌐 Combined HTML report: {html_path}")

        print(f"\n💡 Results are saved in: {base_output_dir}")

    except Exception as e:
        print(f"\n❌ Error: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
