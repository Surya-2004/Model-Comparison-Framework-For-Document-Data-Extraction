"""
pipeline.py - Document processing pipeline.

Orchestrates extraction -> querying -> evaluation -> output for a single PDF.
Supports any number of comparison models (not limited to 3).
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from src.api_client import query_openrouter
from src.evaluator import judge_responses
from src.extractors import (
    extract_pdf_as_images,
    extract_text_docling,
    extract_text_simple,
)
from src.reporters import print_results_table, save_outputs


def build_user_prompt(
    doc_content: str,
    system_prompt: str,
    method: str,
    doc_name: str,
) -> str:
    """
    Construct a rich, method-aware prompt for deep, structured document analysis.

    Args:
        doc_content:   Extracted document text (or placeholder for raw/image mode).
        system_prompt: User-supplied analyst instructions from system_prompt.txt.
        method:        Extraction method key: "simple", "docling", or "raw".
        doc_name:      Base filename (without extension) of the source document.

    Returns:
        Complete user message string ready to send to the model.
    """
    method_context = {
        "simple": (
            "The document text has been extracted using a fast plain-text extractor. "
            "Some formatting details (table layouts, column boundaries) may be approximated."
        ),
        "docling": (
            "The document has been converted to structured Markdown using an AI-powered "
            "extractor (Docling). Tables, headers, and list hierarchies are preserved. "
            "Prioritise understanding the structured data in the Markdown."
        ),
        "raw": (
            "You are receiving the document as rendered page images. Carefully read each "
            "image, including all text, tables, charts, diagrams, and captions. "
            "Do not skip any page."
        ),
    }.get(method, "")

    doc_section = (
        "The document pages are attached as images. Analyse every page thoroughly."
        if method == "raw"
        else f"DOCUMENT CONTENT:\n\n{doc_content}"
    )

    return f"""You are conducting a comprehensive analysis of the document "{doc_name}".

Context: {method_context}

Your task is to produce a thorough, well-structured analysis following the format below.
Be precise, factual, and grounded in the document content. Do not invent information
not present in the document.

---

{doc_section}

---

ANALYSIS TEMPLATE (complete ALL sections):

## 1. Document Overview
- **Title / Topic:** (infer if not stated explicitly)
- **Type:** (research paper / technical report / article / manual / other)
- **Scope:** (what the document covers in 1-2 sentences)
- **Intended Audience:** (who this document is written for)

## 2. Executive Summary
Provide a concise 3-5 sentence summary capturing the core message and most
important findings or arguments.

## 3. Key Concepts and Terminology
List and briefly define the 5-10 most important concepts, terms, or technologies
introduced or used in the document.

## 4. Section-by-Section Breakdown
For each major section or chapter:
- **Section name / heading**
- Summary of content (2-4 sentences)
- Key data points, figures, or statistics cited

## 5. Technologies, Tools, and Methods
Enumerate all specific technologies, frameworks, algorithms, methodologies, or
tools mentioned. For each, note its role in the document.

## 6. Key Findings and Insights
List the most significant findings, conclusions, or arguments the document makes.
Distinguish between empirical results, theoretical claims, and opinions.

## 7. Data, Statistics, and Evidence
Extract all notable quantitative data, experimental results, benchmarks, or
statistical claims. Present these clearly (tables where helpful).

## 8. Best Practices and Recommendations
Identify any explicit or implicit best practices, guidelines, warnings, or
recommendations for practitioners.

## 9. Practical Applications
Describe how the content can be applied in real-world scenarios. Be specific
about the domains or use-cases where this knowledge is most relevant.

## 10. Critical Analysis
- **Strengths:** What the document does particularly well.
- **Limitations or Gaps:** What is missing, oversimplified, or potentially outdated.
- **Open Questions:** Topics raised but not fully addressed.

---

{system_prompt}
"""


def run_comparison_for_document(
    pdf_path: str,
    methods_to_run: List[Tuple[str, str]],
    models: List[str],
    system_prompt: str,
    api_keys: List[str],
    judge_model: str,
    base_output_dir: str,
    request_delay: float = 1.0,
) -> List[Dict]:
    """
    Run the full comparison pipeline for a single PDF document.

    Supports any number of models. API keys are distributed in round-robin
    fashion across model calls to spread load and avoid per-key rate limits.
    A configurable delay is inserted between consecutive model queries.

    For each extraction method in *methods_to_run*:
      1. Extract content from the PDF.
      2. Query all models with a rich structured prompt.
      3. Judge responses with a detailed rubric.
      4. Print results and save outputs.

    Args:
        pdf_path:        Path to the source PDF file.
        methods_to_run:  List of (method_key, method_label) tuples.
        models:          OpenRouter model IDs to compare (any count >= 2).
        system_prompt:   Analyst persona / instructions from system_prompt.txt.
        api_keys:        One or more OpenRouter API keys (round-robin distributed).
        judge_model:     OpenRouter model ID to use as evaluator.
        base_output_dir: Root directory for all output files.
        request_delay:   Seconds to wait between consecutive model queries (default 1.0).

    Returns:
        List of result dicts, one per extraction method.
    """
    doc_name = Path(pdf_path).stem
    doc_output_dir = os.path.join(base_output_dir, doc_name)
    os.makedirs(doc_output_dir, exist_ok=True)

    results: List[Dict] = []

    for method, method_name in methods_to_run:
        print(f"\n{'=' * 100}")
        print(f"Running comparison with: {method_name}")
        print(f"{'=' * 100}")

        method_dir = os.path.join(doc_output_dir, method)
        os.makedirs(method_dir, exist_ok=True)

        # --- Extract content -------------------------------------------------
        print(f"\nProcessing PDF: {pdf_path}")
        pdf_images: Optional[List[str]] = None

        if method == "simple":
            pdf_content = extract_text_simple(pdf_path)
            print(f"   Extracted {len(pdf_content):,} characters (plain text)")

        elif method == "docling":
            markdown_text, chunks = extract_text_docling(pdf_path)
            pdf_content = markdown_text
            print(f"   Extracted {len(markdown_text):,} characters in {len(chunks)} semantic chunks")

        else:  # raw
            print("   Converting pages to images (no text extraction)...")
            pdf_images = extract_pdf_as_images(pdf_path)
            pdf_content = "Please analyse the document shown in the attached page images."

        # --- Build user prompt -----------------------------------------------
        user_prompt = build_user_prompt(pdf_content, system_prompt, method, doc_name)

        # --- Query models (with per-request delay and key rotation) ----------
        print(f"\nQuerying {len(models)} model(s) [delay: {request_delay}s between requests]...")
        responses: List[Dict] = []

        for i, model in enumerate(models):
            if i > 0 and request_delay > 0:
                time.sleep(request_delay)

            # Round-robin across all available API keys
            key = api_keys[i % len(api_keys)]
            print(f"   [{i + 1}/{len(models)}] {model}...", end=" ", flush=True)

            result = query_openrouter(
                prompt=user_prompt,
                model=model,
                api_key=key,
                images=pdf_images,
            )
            responses.append(result)
            print("OK" if result["success"] else f"FAILED ({result.get('error', '?')})")

        successful = [r for r in responses if r["success"]]
        if not successful:
            print("\nAll models failed to respond - skipping this method.")
            continue

        print(f"\n   {len(successful)}/{len(models)} models responded successfully")

        # --- Judge responses -------------------------------------------------
        # Always use the last API key for the judge to keep primary key free
        judge_key = api_keys[-1]
        print(f"\nEvaluating responses with {judge_model}...")
        evaluations = judge_responses(
            doc_content=pdf_content,
            responses=successful,
            api_key=judge_key,
            judge_model=judge_model,
            extraction_method=method_name,
        )

        # --- Display & save --------------------------------------------------
        print_results_table(evaluations, method_name)
        save_outputs(responses, evaluations, method_name, method_dir)

        results.append({
            "doc_name": doc_name,
            "method": method,
            "extraction_method": method_name,
            "responses": responses,
            "evaluations": evaluations,
        })

    return results
