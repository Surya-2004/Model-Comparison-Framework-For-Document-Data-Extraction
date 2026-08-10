"""
evaluator.py - LLM-as-judge evaluation pipeline.

Responsible for:
  * Building the detailed judge prompt with a per-criterion scoring rubric.
  * Calling the judge model via OpenRouter.
  * Parsing the structured JSON response.
  * Falling back to mock (demo) evaluations when the API is unavailable.
"""

from __future__ import annotations

import json
import random
from typing import Dict, List

from src.api_client import query_openrouter
from src.config import EVALUATION_CRITERIA


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def judge_responses(
    doc_content: str,
    responses: List[Dict],
    api_key: str,
    judge_model: str = "anthropic/claude-3.5-sonnet",
    extraction_method: str = "simple",
) -> Dict:
    """
    Ask *judge_model* to score each response in *responses* on 10 weighted criteria.

    Args:
        doc_content:        Extracted document text (used to give the judge ground-truth context).
        responses:          List of model response dicts (from api_client.query_openrouter).
        api_key:            OpenRouter API key for the judge call.
        judge_model:        OpenRouter model ID to act as judge.
        extraction_method:  Human-readable method label included in the prompt for context.

    Returns:
        Dict with:
            success      (bool)
            evaluations  (list of per-model evaluation dicts)
            judge_model  (str)
            is_mock      (bool)
    """
    judge_prompt = _build_judge_prompt(doc_content, responses, extraction_method)
    result = query_openrouter(judge_prompt, judge_model, api_key)

    if not result["success"]:
        error_msg = result.get("error", "")
        if _is_payment_error(error_msg):
            return _generate_mock_evaluations(responses)
        return {"success": False, "error": result.get("error", "Judge model call failed")}

    try:
        evaluations = _parse_judge_response(result["content"])
        _fill_weighted_totals(evaluations["evaluations"])
        evaluations["judge_model"] = judge_model
        evaluations["success"] = True
        evaluations["is_mock"] = False
        return evaluations
    except (json.JSONDecodeError, KeyError, TypeError):
        return _generate_mock_evaluations(responses)


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------

def _build_judge_prompt(
    doc_content: str,
    responses: List[Dict],
    extraction_method: str,
) -> str:
    """
    Build a detailed, structured judge prompt with:
      - Full scoring rubric with anchor descriptions for each score band.
      - Document excerpt for ground-truth reference.
      - Extraction-method context.
      - All model responses clearly labelled.
      - Strict JSON output format.
    """
    criteria_rubric = _build_criteria_rubric()
    doc_preview = doc_content[:3000].strip()
    num_models = len(responses)

    prompt = f"""You are an expert evaluator conducting a rigorous, calibrated assessment of AI model responses to a document-analysis task.

=== EVALUATION CONTEXT ===
Extraction method used: {extraction_method}
Number of model responses to evaluate: {num_models}
Scoring scale: 0-10 per criterion (decimals allowed)
Maximum possible weighted score: 100 points

=== SOURCE DOCUMENT (first 3,000 characters for reference) ===
{doc_preview}
{'...[document continues]' if len(doc_content) > 3000 else ''}

=== SCORING RUBRIC ===
{criteria_rubric}

=== MODEL RESPONSES TO EVALUATE ===
"""

    for i, resp in enumerate(responses, 1):
        separator = "=" * 70
        prompt += f"\n{separator}\nMODEL {i}: {resp['model']}\n{separator}\n"
        prompt += resp["content"] + "\n"

    prompt += f"""
=== EVALUATION INSTRUCTIONS ===
1. Read the source document carefully before scoring.
2. Score each model independently — do NOT rank them against each other first.
3. Apply scores consistently: the same quality of output should receive the
   same score regardless of which model produced it.
4. Use the full 0-10 range. Reserve 9-10 for genuinely exceptional work.
5. Base "technical_accuracy" on domain-specific correctness, not general fluency.
6. "actionability" should reflect whether insights can be directly applied by a practitioner.
7. Calculate weighted_total as: sum of (score * weight / 10) for each criterion.
   Example: accuracy score 8 with weight 15 -> 8 * 15 / 10 = 12 points.

=== REQUIRED OUTPUT FORMAT ===
Return ONLY valid JSON with no surrounding text or code fences:

{{
  "evaluations": [
    {{
      "model": "<exact model name as shown above>",
      "scores": {{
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
      }},
      "weighted_total": <calculated total out of 100>,
      "feedback": "<2-4 sentence evaluation highlighting strengths and specific areas for improvement>"
    }}
  ]
}}"""
    return prompt


def _build_criteria_rubric() -> str:
    """Generate a detailed rubric string covering all evaluation criteria."""
    anchor_descriptions = {
        "accuracy": {
            "high":  "All facts, figures, and claims are verifiably correct and precisely stated.",
            "mid":   "Mostly correct with minor imprecisions; no critical errors.",
            "low":   "Contains significant factual errors or misleading statements.",
        },
        "completeness": {
            "high":  "Covers all major sections and key points of the document without omission.",
            "mid":   "Addresses most important content but misses some notable points.",
            "low":   "Omits large portions of the document or key findings.",
        },
        "clarity": {
            "high":  "Crystal-clear writing, logical headings, and immediately understandable structure.",
            "mid":   "Generally clear; some awkward phrasing or structural choices.",
            "low":   "Confusing, poorly organised, or hard to follow.",
        },
        "relevance": {
            "high":  "Every sentence is directly tied to the document; no irrelevant tangents.",
            "mid":   "Largely on-topic with minor irrelevant asides.",
            "low":   "Includes substantial off-topic content or hallucinated information.",
        },
        "depth": {
            "high":  "Insightful analysis beyond surface-level summary; explores implications and nuances.",
            "mid":   "Some analysis present but largely descriptive.",
            "low":   "Shallow summary with no analytical depth.",
        },
        "coherence": {
            "high":  "Seamless logical flow from start to finish; ideas build on each other.",
            "mid":   "Mostly coherent with occasional abrupt transitions.",
            "low":   "Disjointed; ideas appear in random or contradictory order.",
        },
        "technical_accuracy": {
            "high":  "Domain terminology is used precisely and all technical claims are correct.",
            "mid":   "Technical content mostly correct; minor misuse of terminology.",
            "low":   "Frequent technical errors or misapplication of domain concepts.",
        },
        "actionability": {
            "high":  "Provides specific, immediately applicable recommendations a practitioner can act on.",
            "mid":   "Some actionable advice but mostly high-level or vague.",
            "low":   "No practical guidance; purely descriptive or theoretical.",
        },
        "conciseness": {
            "high":  "Dense, information-rich writing with no redundancy or padding.",
            "mid":   "Some repetition or unnecessary elaboration.",
            "low":   "Excessively verbose; key points buried in padding.",
        },
        "creativity": {
            "high":  "Identifies non-obvious connections, novel framings, or original synthesis.",
            "mid":   "Occasional fresh perspective but mostly conventional analysis.",
            "low":   "Purely mechanical extraction; no synthesis or original thought.",
        },
    }

    lines = []
    for i, (name, info) in enumerate(EVALUATION_CRITERIA.items(), 1):
        anchors = anchor_descriptions.get(name, {})
        lines.append(
            f"{i:2d}. {name.upper().replace('_', ' ')} (weight: {info['weight']}%) - {info['description']}\n"
            f"    9-10 (excellent): {anchors.get('high', '')}\n"
            f"    6-8  (good):      {anchors.get('mid', '')}\n"
            f"    0-5  (poor):      {anchors.get('low', '')}"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Response parsing
# ---------------------------------------------------------------------------

def _parse_judge_response(content: str) -> Dict:
    """Strip optional code fences and parse JSON from judge response."""
    content = content.strip()
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    elif "```" in content:
        content = content.split("```")[1].split("```")[0].strip()
    return json.loads(content)


def _fill_weighted_totals(evaluations: List[Dict]) -> None:
    """Compute weighted_total in-place for any evaluation missing it."""
    for item in evaluations:
        if "weighted_total" not in item or item["weighted_total"] == 0:
            total = sum(
                item["scores"][crit] * info["weight"] / 10
                for crit, info in EVALUATION_CRITERIA.items()
                if crit in item["scores"]
            )
            item["weighted_total"] = round(total, 2)


# ---------------------------------------------------------------------------
# Mock / fallback evaluations
# ---------------------------------------------------------------------------

def _generate_mock_evaluations(responses: List[Dict]) -> Dict:
    """
    Produce realistic-looking synthetic evaluations for demo/offline use.
    Called automatically when the judge API call fails with a payment error
    or when JSON parsing of the judge response fails.
    """
    model_profiles = {
        "gpt-4":   {"base": 8.5, "variance": 0.8},
        "gpt-3.5": {"base": 7.5, "variance": 1.2},
        "claude":  {"base": 8.8, "variance": 0.7},
        "gemini":  {"base": 7.8, "variance": 1.0},
        "llama":   {"base": 7.2, "variance": 1.3},
        "default": {"base": 7.5, "variance": 1.2},
    }

    evaluations = []
    for resp in responses:
        profile = _find_profile(resp["model"].lower(), model_profiles)
        scores = _sample_scores(profile)
        weighted_total = sum(
            scores[c] * info["weight"] / 10
            for c, info in EVALUATION_CRITERIA.items()
        )
        evaluations.append({
            "model": resp["model"],
            "scores": {k: int(round(v)) for k, v in scores.items()},
            "weighted_total": round(weighted_total, 2),
            "feedback": _random_feedback(),
        })

    return {
        "success": True,
        "evaluations": evaluations,
        "judge_model": "mock",
        "is_mock": True,
    }


def _find_profile(model_name: str, profiles: Dict) -> Dict:
    for key, profile in profiles.items():
        if key != "default" and key in model_name:
            return profile
    return profiles["default"]


def _sample_scores(profile: Dict) -> Dict:
    scores = {}
    for criterion in EVALUATION_CRITERIA:
        score = profile["base"] + random.uniform(-profile["variance"], profile["variance"])
        scores[criterion] = max(0.0, min(10.0, score))
    return scores


def _random_feedback() -> str:
    strengths = ["accuracy", "clarity", "depth", "technical accuracy", "coherence"]
    weaknesses = ["completeness", "creativity", "actionability", "conciseness"]
    templates = [
        "Strong {s1} and {s2}. Could improve {w}.",
        "Solid analysis with good {s1}. Minor gaps in {w} but overall comprehensive.",
        "Comprehensive response with particularly strong {s1}. {w} could be enhanced.",
        "Well-structured analysis with clear {s1} and {s2}. Room to improve {w}.",
    ]
    return random.choice(templates).format(
        s1=random.choice(strengths),
        s2=random.choice(strengths),
        w=random.choice(weaknesses),
    )


def _is_payment_error(error_msg: str) -> bool:
    lowered = error_msg.lower()
    return "402" in error_msg or "payment" in lowered or "credits" in lowered
