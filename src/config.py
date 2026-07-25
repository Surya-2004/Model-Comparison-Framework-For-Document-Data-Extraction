"""
config.py - Evaluation criteria definitions and configuration file loading.
"""

from __future__ import annotations

import os
from typing import List


# 10 Evaluation Criteria with Weights (Total: 100 points)
EVALUATION_CRITERIA: dict = {
    "accuracy":           {"weight": 15, "description": "Factual correctness and precision of extracted information"},
    "completeness":       {"weight": 12, "description": "Thoroughness of coverage across all document sections"},
    "clarity":            {"weight": 10, "description": "Clear, well-structured, and readable presentation"},
    "relevance":          {"weight": 10, "description": "Relevance and fidelity to the source document content"},
    "depth":              {"weight": 12, "description": "Depth of analysis, insight, and critical thinking"},
    "coherence":          {"weight":  8, "description": "Logical flow, organisation, and internal consistency"},
    "technical_accuracy": {"weight": 10, "description": "Correctness of domain-specific and technical details"},
    "actionability":      {"weight":  8, "description": "Practical, concrete, and actionable insights"},
    "conciseness":        {"weight":  8, "description": "Economy of expression without sacrificing substance"},
    "creativity":         {"weight":  7, "description": "Novel perspectives, connections, and synthesis"},
}


def read_config_file(filepath: str) -> List[str]:
    """Return non-empty, non-comment lines from *filepath*."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Configuration file not found: {filepath}")
    with open(filepath, "r") as fh:
        lines = fh.readlines()
    return [
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    ]
