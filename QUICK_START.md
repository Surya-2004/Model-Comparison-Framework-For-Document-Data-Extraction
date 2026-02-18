# Quick Start Guide - Enhanced Model Comparison

## Get Started in 3 Steps

### Step 1: Install Dependencies

```bash
# Basic installation (simple extraction only)
pip install requests pdfplumber tabulate

# Full installation (includes Docling AI extraction)
pip install -r requirements.txt
```

### Step 2: Set API Key

```bash
export OPENROUTER_API_KEY="your-api-key-here"
```

### Step 3: Run Comparison

```bash
# Try with a sample PDF
python compare_models_enhanced.py model_inputs/machine_learning.pdf simple
```

That's it! 🎉

---

## What You'll See

### Output on Console

**Table 1: Detailed Scores**
```
┌───────────────┬──────────┬──────────────┬───────┬...┬────────────────┐
│ Model         │ Accuracy │ Completeness │ Depth │...│ Weighted Total │
├───────────────┼──────────┼──────────────┼───────┼...┼────────────────┤
│ gpt-4         │    9     │      8       │   8   │...│     83.60      │
│ claude        │    9     │      9       │   9   │...│     88.10      │
│ gemini-pro    │    8     │      7       │   7   │...│     75.20      │
└───────────────┴──────────┴──────────────┴───────┴...┴────────────────┘
```

**Table 2: Criteria Weights**
Shows what each criterion measures and its weight.

**Table 3: Final Ranking**
Models sorted by weighted score (best first).

**Plus**: Detailed feedback from judge model for each model.

### Saved Files

```
model_outputs/
├── openai_gpt-4_simple_20260206_143022.txt
├── anthropic_claude_simple_20260206_143022.txt
├── google_gemini-pro_simple_20260206_143022.txt
└── evaluation_simple_20260206_143022.json
```

---

## Extraction Methods Explained

### Simple (Fast) ⚡

```bash
python compare_models_enhanced.py model_inputs/document.pdf simple
```

- **Speed**: Instant
- **Method**: Direct text extraction
- **Best for**: Simple documents, quick tests

### Docling (AI-Powered) 🤖

```bash
python compare_models_enhanced.py model_inputs/document.pdf docling
```

- **Speed**: Slower (AI processing)
- **Method**: Structure-preserving extraction
- **Best for**: Documents with tables, complex structure

### Both (Compare) 📊

```bash
python compare_models_enhanced.py model_inputs/document.pdf both
```

- Runs comparison twice with each method
- Shows how extraction affects model performance
- Best for benchmarking

---

## Configuration

### Choose Models to Compare

Edit `models.txt` (must have exactly 3 models):

```
openai/gpt-4
anthropic/claude-3-sonnet
google/gemini-pro
```

### Customize Analysis Task

Edit `system_prompt.txt`:

```
You are an expert analyst. Analyze this document and provide:
1. Key concepts summary
2. Technical details
3. Recommendations
```

---

## Command Reference

### Basic Commands

```bash
# Simple extraction
python compare_models_enhanced.py model_inputs/doc.pdf simple

# Docling extraction
python compare_models_enhanced.py model_inputs/doc.pdf docling

# Both methods
python compare_models_enhanced.py model_inputs/doc.pdf both

# Custom judge model
python compare_models_enhanced.py model_inputs/doc.pdf simple openai/gpt-4
```

### With Specific PDFs

```bash
# Machine Learning
python compare_models_enhanced.py model_inputs/machine_learning.pdf docling

# Cloud Computing
python compare_models_enhanced.py model_inputs/cloud_computing.pdf simple

# Blockchain
python compare_models_enhanced.py model_inputs/blockchain_technology.pdf both
```

---

## Sample PDFs Included

6 pre-generated PDFs in `model_inputs/`:

1. **your_document.pdf** - Data Engineering
2. **machine_learning.pdf** - ML concepts and workflows
3. **cloud_computing.pdf** - Cloud platforms and architectures
4. **software_development.pdf** - Development best practices
5. **cybersecurity.pdf** - Security principles and threats
6. **blockchain_technology.pdf** - Blockchain fundamentals

Each is 2-3 pages with comprehensive technical content.

---

## Understanding Scores

### Score Interpretation

| Score | Grade | Meaning |
|-------|-------|---------|
| 90-100 | A+ | Exceptional |
| 80-89 | A | Excellent |
| 70-79 | B | Good |
| 60-69 | C | Acceptable |
| Below 60 | D-F | Needs improvement |

### 10 Criteria (Weighted)

Top criteria by weight:
- **Accuracy** (15%) - Most critical
- **Completeness** (12%) - Coverage
- **Depth** (12%) - Analysis quality
- **Technical Accuracy** (10%)
- **Clarity** (10%)
- ... 5 more (see EVALUATION_CRITERIA.md)

**Total**: 100 points

---

## Troubleshooting

### Problem: API Key Error
```
Error: OPENROUTER_API_KEY environment variable not set
```

**Solution**:
```bash
export OPENROUTER_API_KEY="your-key-here"
```

### Problem: Docling Not Found
```
⚠️  Warning: Docling not available
```

**Solution**:
```bash
pip install docling langchain langchain-text-splitters
```

Or just use simple extraction:
```bash
python compare_models_enhanced.py model_inputs/doc.pdf simple
```

### Problem: Models.txt Error
```
Error: models.txt must contain exactly 3 model names
```

**Solution**: Edit `models.txt` to have exactly 3 non-comment lines.

---

## Next Steps

1. ✅ Try the enhanced version with a sample PDF
2. 📝 Customize `system_prompt.txt` for your use case
3. 🔧 Try different model combinations in `models.txt`
4. 🤖 Compare simple vs. docling extraction
5. 📊 Review saved outputs in `model_outputs/`
6. 📚 Read full documentation:
   - [README.md](README.md) - Complete reference
   - [EXTRACTION_METHODS.md](EXTRACTION_METHODS.md) - Extraction details
   - [EVALUATION_CRITERIA.md](EVALUATION_CRITERIA.md) - Criteria explained

---

## Tips for Best Results

1. **Choose diverse models**: Mix different providers (OpenAI, Anthropic, Google)
2. **Use Docling for complex docs**: Especially with tables and structured content
3. **Run "both" for comparison**: See extraction method impact
4. **Customize prompts**: Specific prompts get better results
5. **Check judge feedback**: Understand why scores differ

---

## Example Session

```bash
# 1. Set API key
export OPENROUTER_API_KEY="sk-or-v1-..."

# 2. Run comparison with Docling (best for technical docs)
python compare_models_enhanced.py model_inputs/machine_learning.pdf docling

# 3. Output shows:
# - Docling extracts structured content
# - 3 models analyze the document
# - Judge evaluates on 10 criteria
# - Tables show detailed scores and ranking
# - Files saved to model_outputs/

# 4. Review results
cat model_outputs/evaluation_docling_*.json

# 5. Try different models
nano models.txt  # Edit to change models
python compare_models_enhanced.py model_inputs/cloud_computing.pdf docling
```

---

Happy comparing! 🚀

For detailed documentation, see:
- **[Complete README](README.md)**
- **[Extraction Methods](EXTRACTION_METHODS.md)**
- **[Evaluation Criteria](EVALUATION_CRITERIA.md)**

