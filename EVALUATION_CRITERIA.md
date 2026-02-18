# Evaluation Criteria Documentation

## Overview

The enhanced model comparison system uses **10 weighted criteria** to evaluate model responses comprehensively. Total possible score: **100 points**.

---

## The 10 Weighted Criteria

### 1. Accuracy (Weight: 15%)
**Description**: Factual correctness and precision

**What it measures**:
- Are facts correct?
- Are numbers and statistics accurate?
- Is terminology used properly?
- Are there any factual errors?

**Scoring Guide**:
- 10: Perfect accuracy, no errors
- 7-9: Mostly accurate, minor imprecisions
- 4-6: Some factual errors present
- 1-3: Multiple significant errors
- 0: Highly inaccurate

**Weight Justification**: Most critical factor - incorrect information is worse than no information.

---

### 2. Completeness (Weight: 12%)
**Description**: Thoroughness of coverage

**What it measures**:
- Does it cover all main topics?
- Are important points addressed?
- Is any critical information missing?
- Breadth of analysis

**Scoring Guide**:
- 10: Comprehensive coverage
- 7-9: Most topics covered well
- 4-6: Several gaps in coverage
- 1-3: Many missing elements
- 0: Incomplete response

**Weight Justification**: High importance - users need complete information.

---

### 3. Clarity (Weight: 10%)
**Description**: Clear and well-structured presentation

**What it measures**:
- Is the response easy to understand?
- Is information well-organized?
- Are explanations clear?
- Is language accessible?

**Scoring Guide**:
- 10: Crystal clear, excellent structure
- 7-9: Clear with good organization
- 4-6: Somewhat unclear or disorganized
- 1-3: Confusing or poorly structured
- 0: Incomprehensible

**Weight Justification**: Communication quality affects usability.

---

### 4. Relevance (Weight: 10%)
**Description**: Relevance to document content

**What it measures**:
- Does it stay on topic?
- Is information pertinent to the document?
- Are examples relevant?
- No unnecessary tangents?

**Scoring Guide**:
- 10: Perfectly relevant throughout
- 7-9: Mostly relevant, minor digressions
- 4-6: Some irrelevant content
- 1-3: Frequently off-topic
- 0: Mostly irrelevant

**Weight Justification**: Responses must address the actual document.

---

### 5. Depth (Weight: 12%)
**Description**: Depth of analysis and insight

**What it measures**:
- Goes beyond surface-level?
- Provides meaningful analysis?
- Shows understanding of nuances?
- Explores implications?

**Scoring Guide**:
- 10: Deep, insightful analysis
- 7-9: Good depth, solid analysis
- 4-6: Surface-level with some depth
- 1-3: Superficial analysis
- 0: No real analysis

**Weight Justification**: Deep analysis provides more value than summaries.

---

### 6. Coherence (Weight: 8%)
**Description**: Logical flow and organization

**What it measures**:
- Does it flow logically?
- Are ideas connected well?
- Is progression natural?
- Internal consistency?

**Scoring Guide**:
- 10: Perfectly coherent flow
- 7-9: Good logical progression
- 4-6: Some logical gaps
- 1-3: Disjointed or incoherent
- 0: No logical structure

**Weight Justification**: Logical flow aids comprehension and retention.

---

### 7. Technical Accuracy (Weight: 10%)
**Description**: Correctness of technical details

**What it measures**:
- Are technical terms correct?
- Are technical concepts accurate?
- Are specifications precise?
- Is domain knowledge accurate?

**Scoring Guide**:
- 10: Technically flawless
- 7-9: Technically sound, minor issues
- 4-6: Some technical errors
- 1-3: Multiple technical mistakes
- 0: Technically incorrect

**Weight Justification**: Critical for technical documents - errors can mislead.

---

### 8. Actionability (Weight: 8%)
**Description**: Practical and actionable insights

**What it measures**:
- Can users act on the information?
- Are recommendations practical?
- Are next steps clear?
- Is it useful in practice?

**Scoring Guide**:
- 10: Highly actionable insights
- 7-9: Good practical value
- 4-6: Some actionable elements
- 1-3: Mostly theoretical
- 0: No practical value

**Weight Justification**: Practical value increases utility of analysis.

---

### 9. Conciseness (Weight: 8%)
**Description**: Efficiency without verbosity

**What it measures**:
- Gets to the point?
- No unnecessary repetition?
- Balanced length?
- Information density?

**Scoring Guide**:
- 10: Perfectly concise, efficient
- 7-9: Good balance, minimal fluff
- 4-6: Somewhat verbose or repetitive
- 1-3: Very wordy or redundant
- 0: Excessively verbose

**Weight Justification**: Efficient communication respects user time.

---

### 10. Creativity (Weight: 7%)
**Description**: Novel perspectives and connections

**What it measures**:
- Unique insights offered?
- Creative connections made?
- Fresh perspectives?
- Innovative thinking?

**Scoring Guide**:
- 10: Highly creative, novel insights
- 7-9: Good creative elements
- 4-6: Some originality
- 1-3: Mostly conventional
- 0: No original thinking

**Weight Justification**: Bonus for adding unique value beyond basic analysis.

---

## Weight Distribution Summary

```
Critical Factors (15%):
└─ Accuracy: 15%

High Importance (10-12%):
├─ Completeness: 12%
├─ Depth: 12%
├─ Clarity: 10%
├─ Relevance: 10%
└─ Technical Accuracy: 10%

Moderate Importance (8%):
├─ Coherence: 8%
├─ Actionability: 8%
└─ Conciseness: 8%

Bonus Factor (7%):
└─ Creativity: 7%

TOTAL: 100%
```

---

## Scoring Calculation

### Individual Criterion Score
Each criterion scored 0-10 (integer)

### Weighted Score Calculation
```
Weighted Points = (Score × Weight) / 10
```

**Example**:
- Accuracy score: 8/10
- Accuracy weight: 15%
- Weighted points: (8 × 15) / 10 = 12 points

### Total Weighted Score
```
Total = Sum of all weighted points
Maximum: 100 points
```

**Full Example**:
```
Criterion            Score  Weight  Weighted Points
─────────────────────────────────────────────────
Accuracy              8      15%    12.0
Completeness          7      12%    8.4
Clarity               9      10%    9.0
Relevance             8      10%    8.0
Depth                 7      12%    8.4
Coherence             8      8%     6.4
Technical Accuracy    9      10%    9.0
Actionability         7      8%     5.6
Conciseness           8      8%     6.4
Creativity            6      7%     4.2
─────────────────────────────────────────────────
TOTAL                              77.4/100
```

---

## Output Format

### Console Output (Tabular)

The system displays results in **three formatted tables**:

#### Table 1: Detailed Scores
```
┌─────────────────┬──────────┬──────────────┬─────────┬───────────┬───────┬───────────┬────────────────────┬──────────────┬─────────────┬────────────┬────────────────┐
│ Model           │ Accuracy │ Completeness │ Clarity │ Relevance │ Depth │ Coherence │ Technical Accuracy │ Actionability│ Conciseness │ Creativity │ Weighted Total │
├─────────────────┼──────────┼──────────────┼─────────┼───────────┼───────┼───────────┼────────────────────┼──────────────┼─────────────┼────────────┼────────────────┤
│ Model 1         │    8     │      7       │    9    │     8     │   7   │     8     │         9          │      7       │      8      │     6      │     77.40      │
│ Model 2         │    9     │      8       │    8    │     9     │   8   │     9     │         8          │      8       │      7      │     7      │     82.10      │
│ Model 3         │    7     │      7       │    8    │     7     │   7   │     7     │         7          │      7       │      8      │     6      │     71.50      │
└─────────────────┴──────────┴──────────────┴─────────┴───────────┴───────┴───────────┴────────────────────┴──────────────┴─────────────┴────────────┴────────────────┘
```

#### Table 2: Weights Reference
Shows what each criterion measures and its weight.

#### Table 3: Final Ranking
Models sorted by total weighted score with ranks.

---

## Interpretation Guide

### Score Ranges

| Score Range | Grade | Interpretation |
|-------------|-------|----------------|
| 90-100 | A+ | Exceptional - Outstanding performance |
| 80-89 | A | Excellent - High quality response |
| 70-79 | B | Good - Solid performance |
| 60-69 | C | Acceptable - Meets basic requirements |
| 50-59 | D | Needs Improvement - Below expectations |
| 0-49 | F | Poor - Significant issues |

### What Scores Mean

**85+ points**: Model provides excellent analysis with high accuracy, completeness, and depth. Suitable for critical applications.

**70-84 points**: Model provides good analysis with minor issues. Suitable for most applications with review.

**60-69 points**: Model provides acceptable analysis but has notable gaps. Requires careful review.

**Below 60**: Model struggles with the task. Consider different models or prompts.

---

## Comparison Examples

### Example 1: Technical Documentation

**Document**: Software API Specification

| Model | Accuracy | Tech Acc | Depth | Total | Best For |
|-------|----------|----------|-------|-------|----------|
| GPT-4 | 9 | 9 | 8 | 85.2 | Comprehensive |
| Claude | 9 | 10 | 9 | 89.5 | **Winner** - Deep technical |
| Gemini | 8 | 8 | 7 | 76.3 | Quick overview |

**Winner**: Claude (89.5) - Best technical accuracy and depth

---

### Example 2: Business Report

**Document**: Quarterly Financial Summary

| Model | Accuracy | Complete | Clarity | Total | Best For |
|-------|----------|----------|---------|-------|----------|
| GPT-4 | 9 | 9 | 10 | 87.8 | **Winner** - Clear |
| Claude | 9 | 8 | 9 | 84.1 | Thorough |
| Gemini | 8 | 7 | 8 | 74.5 | Quick facts |

**Winner**: GPT-4 (87.8) - Best clarity and presentation

---

## Why These 10 Criteria?

### Comprehensive Coverage
- **Content Quality**: Accuracy, Completeness, Technical Accuracy
- **Presentation**: Clarity, Coherence, Conciseness
- **Value**: Depth, Relevance, Actionability, Creativity

### Balanced Weighting
- Critical factors weighted higher (Accuracy: 15%)
- Important factors well-represented (10-12%)
- Enhancement factors included (Creativity: 7%)

### Industry Standard
Based on evaluation frameworks used in:
- Academic research
- AI benchmarking (MMLU, Big-Bench)
- Professional analysis standards
- User satisfaction metrics

---

## Customization

To modify criteria or weights, edit `compare_models_enhanced.py`:

```python
EVALUATION_CRITERIA = {
    "accuracy": {"weight": 15, "description": "..."},
    "your_criterion": {"weight": 10, "description": "..."},
    # Add or modify criteria
}
```

**Important**: Ensure total weight = 100%

---

## Best Practices

1. **Consistent Judging**: Use the same judge model for fair comparison
2. **Multiple Runs**: Run 2-3 times for reliability (judge models vary slightly)
3. **Context Matters**: Consider document type when interpreting scores
4. **Weighted Scores**: Always use weighted totals, not raw score averages
5. **Feedback Review**: Read judge feedback to understand scoring rationale

---

## Summary

- **10 criteria** covering all aspects of response quality
- **Weighted scoring** (100 points total) reflects importance
- **Tabular output** for easy comparison
- **Comprehensive evaluation** beyond simple accuracy
- **Actionable results** to select the best model for your use case

