#!/usr/bin/env python3
"""
compare_models_enhanced.py - Entry point for the Model Comparison Framework.

Usage:
    python compare_models_enhanced.py <pdf1> [pdf2 ...] [OPTIONS]

Options:
    --method  simple|docling|both|raw   PDF extraction method (default: both)
    --judge   <model>                   Judge model ID (default: qwen/qwen-2.5-72b-instruct)
    --delay   <seconds>                 Delay between model queries to avoid rate limits (default: 1.0)

Examples:
    python compare_models_enhanced.py model_inputs/paper.pdf
    python compare_models_enhanced.py model_inputs/paper.pdf --method simple
    python compare_models_enhanced.py model_inputs/*.pdf --method both
    python compare_models_enhanced.py doc1.pdf doc2.pdf --method raw
    python compare_models_enhanced.py doc1.pdf --judge anthropic/claude-3-opus
    python compare_models_enhanced.py doc1.pdf --delay 2.0

Extraction Methods:
    simple   Fast plain-text extraction with pdfplumber (always available).
    docling  AI-powered Markdown extraction with semantic chunking (requires docling).
    both     Run both simple and docling and compare results (default).
    raw      Send PDF pages directly as images; no text extraction
             (requires PyMuPDF and vision-capable models).

Configuration:
    models.txt         One OpenRouter model ID per line (2 or more models).
    system_prompt.txt  Analyst persona and additional analysis instructions.

Environment variables:
    OPENROUTER_API_KEY      Primary API key (required).
    OPENROUTER_API_KEY_2    Secondary API key (optional; spreads load).
    OPENROUTER_API_KEY_N    Any additional keys are also picked up (N = 3, 4, ...).

Rate limiting:
    The framework automatically retries on HTTP 429 / 5xx with exponential
    backoff. Use --delay to add a pause between consecutive model queries.
"""

from __future__ import annotations

import os
import sys
from datetime import datetime

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def _collect_api_keys() -> list[str]:
    """
    Gather all configured OpenRouter API keys from environment variables.

    Looks for OPENROUTER_API_KEY, OPENROUTER_API_KEY_2, OPENROUTER_API_KEY_3, ...
    Returns a deduplicated list preserving insertion order.
    """
    keys: list[str] = []
    seen: set[str] = set()

    # Primary key
    primary = os.getenv("OPENROUTER_API_KEY", "")
    if primary and primary not in seen:
        keys.append(primary)
        seen.add(primary)

    # Additional numbered keys
    n = 2
    while True:
        key = os.getenv(f"OPENROUTER_API_KEY_{n}", "")
        if not key:
            break
        if key not in seen:
            keys.append(key)
            seen.add(key)
        n += 1

    return keys


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    # -----------------------------------------------------------------------
    # Parse arguments
    # -----------------------------------------------------------------------
    pdf_paths: list[str] = []
    extraction_method = "both"
    judge_model = "qwen/qwen-2.5-72b-instruct"
    request_delay = 1.0

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--method" and i + 1 < len(args):
            extraction_method = args[i + 1].lower()
            i += 2
        elif args[i] == "--judge" and i + 1 < len(args):
            judge_model = args[i + 1]
            i += 2
        elif args[i] == "--delay" and i + 1 < len(args):
            try:
                request_delay = float(args[i + 1])
            except ValueError:
                print(f"Error: --delay must be a number, got '{args[i + 1]}'")
                sys.exit(1)
            i += 2
        else:
            pdf_paths.append(args[i])
            i += 1

    if not pdf_paths:
        print("Error: No PDF files specified.")
        sys.exit(1)

    valid_methods = {"simple", "docling", "both", "raw"}
    if extraction_method not in valid_methods:
        print(f"Error: Invalid --method '{extraction_method}'. Choose from: {', '.join(sorted(valid_methods))}")
        sys.exit(1)

    # -----------------------------------------------------------------------
    # Deferred imports (after dotenv is loaded)
    # -----------------------------------------------------------------------
    from src.config import read_config_file
    from src.extractors import DOCLING_AVAILABLE, PYMUPDF_AVAILABLE
    from src.pipeline import run_comparison_for_document
    from src.reporters import generate_combined_html_report

    # -----------------------------------------------------------------------
    # Validate optional dependencies
    # -----------------------------------------------------------------------
    if extraction_method in {"docling", "both"} and not DOCLING_AVAILABLE:
        print(
            "Warning: Docling is not installed. "
            "Install with: pip install docling langchain langchain-text-splitters"
        )
        extraction_method = "simple"
        print("Falling back to simple extraction only.")

    if extraction_method == "raw" and not PYMUPDF_AVAILABLE:
        print("Error: PyMuPDF is required for --method raw. Install with: pip install pymupdf")
        sys.exit(1)

    # -----------------------------------------------------------------------
    # API keys
    # -----------------------------------------------------------------------
    api_keys = _collect_api_keys()
    if not api_keys:
        print("Error: OPENROUTER_API_KEY environment variable not set.")
        sys.exit(1)

    if len(api_keys) == 1:
        print("Note: Only one API key configured. Add OPENROUTER_API_KEY_2 to spread load.")

    # -----------------------------------------------------------------------
    # Output directory
    # -----------------------------------------------------------------------
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_output_dir = os.path.join("model_outputs", f"run_{timestamp}")
    os.makedirs(base_output_dir, exist_ok=True)

    try:
        # -------------------------------------------------------------------
        # Load configuration
        # -------------------------------------------------------------------
        print("\nLoading configuration...")
        models = read_config_file("models.txt")

        if len(models) < 2:
            print(f"Error: models.txt must contain at least 2 model names (found {len(models)}).")
            sys.exit(1)

        system_prompt_lines = read_config_file("system_prompt.txt")
        system_prompt = "\n".join(system_prompt_lines)

        print(f"   Models ({len(models)}):    {', '.join(models)}")
        print(f"   Judge:             {judge_model}")
        print(f"   Extraction method: {extraction_method}")
        print(f"   Request delay:     {request_delay}s")
        print(f"   API keys loaded:   {len(api_keys)}")
        print(f"   Documents:         {len(pdf_paths)}")
        print(f"   Output directory:  {base_output_dir}")

        # Build (method_key, human_label) pairs
        methods_to_run: list[tuple[str, str]] = []
        if extraction_method in {"simple", "both"}:
            methods_to_run.append(("simple", "Simple Text Extraction (pdfplumber)"))
        if extraction_method in {"docling", "both"}:
            methods_to_run.append(("docling", "AI-Powered Extraction (Docling + Semantic Chunking)"))
        if extraction_method == "raw":
            methods_to_run.append(("raw", "Raw PDF (Direct Image Input)"))

        # -------------------------------------------------------------------
        # Process each document
        # -------------------------------------------------------------------
        all_results: list[dict] = []
        for doc_idx, pdf_path in enumerate(pdf_paths, 1):
            print(f"\n{'#' * 100}")
            print(f"DOCUMENT {doc_idx}/{len(pdf_paths)}: {pdf_path}")
            print(f"{'#' * 100}")

            doc_results = run_comparison_for_document(
                pdf_path=pdf_path,
                methods_to_run=methods_to_run,
                models=models,
                system_prompt=system_prompt,
                api_keys=api_keys,
                judge_model=judge_model,
                base_output_dir=base_output_dir,
                request_delay=request_delay,
            )
            all_results.extend(doc_results)

        print("\nAll documents processed!")

        # -------------------------------------------------------------------
        # Generate combined HTML report
        # -------------------------------------------------------------------
        if all_results:
            html_path = os.path.join(base_output_dir, "report.html")
            with open(html_path, "w") as fh:
                fh.write(generate_combined_html_report(all_results))
            print(f"\nCombined HTML report: {html_path}")

        print(f"\nResults saved in: {base_output_dir}")

    except Exception as exc:
        print(f"\nError: {exc}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
