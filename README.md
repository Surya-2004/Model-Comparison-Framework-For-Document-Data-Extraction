# PDF Model Comparison System

A comprehensive system to compare multiple AI models from OpenRouter on PDF document analysis, with automated evaluation and scoring.

## 🎯 Features

### Core Capabilities
- Compare 3 different AI models simultaneously on the same PDF document
- **NEW**: 10 weighted evaluation criteria (100 points total)
- **NEW**: Two PDF extraction methods (Simple vs. AI-Powered Docling)
- Automatic evaluation using a judge model
- Results displayed in formatted tables
- Individual model outputs saved for review
- Customizable system prompts

### Evaluation System
- **10 Weighted Criteria**: Accuracy (15%), Completeness (12%), Clarity (10%), Relevance (10%), Depth (12%), Coherence (8%), Technical Accuracy (10%), Actionability (8%), Conciseness (8%), Creativity (7%)
- **Tabular Output**: Clear comparison tables on console
- **Comprehensive Scoring**: Weighted totals out of 100 points

### Extraction Methods
1. **Simple Extraction**: Fast text extraction with pdfplumber
2. **Docling AI Extraction**: Structure-preserving extraction with semantic chunking
   - AI-powered document understanding
   - Markdown output with preserved tables and headers
   - Semantic chunking that keeps tables intact

## 📁 Project Structure

```
fp/
├── compare_models.py              # Original comparison script (5 criteria)
├── compare_models_enhanced.py     # 🌟 NEW: Enhanced version (10 criteria + 2 methods)
├── create_multiple_pdfs.py        # Generate sample PDFs for testing
├── models.txt                     # Configuration: 3 models to compare
├── system_prompt.txt              # System prompt for all models
├── model_inputs/                  # Folder for input PDFs (6 sample PDFs included)
├── model_outputs/                 # Folder for model responses and evaluations
├── requirements.txt               # Python dependencies
└── Documentation/
    ├── README.md                  # This file
    ├── USAGE_GUIDE.md             # Quick start guide
    ├── EXTRACTION_METHODS.md      # 🌟 NEW: Extraction methods explained
    └── EVALUATION_CRITERIA.md     # 🌟 NEW: 10 criteria documentation
```

## 🚀 Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set your OpenRouter API key:**
   ```bash
   export OPENROUTER_API_KEY="your-api-key-here"
   ```
   
   On Windows:
   ```bash
   set OPENROUTER_API_KEY=your-api-key-here
   ```

3. **Configure models to compare:**
   
   Edit `models.txt` with exactly 3 model names (one per line):
   ```
   openai/gpt-3.5-turbo
   anthropic/claude-3-haiku
   google/gemini-pro
   ```
   
   See [OpenRouter's model list](https://openrouter.ai/models) for available models.

4. **Customize the system prompt:**
   
   Edit `system_prompt.txt` to define what you want the models to analyze:
   ```
   You are an expert data analyst. Please analyze the following document and provide:
   1. A comprehensive summary of the key concepts
   2. Important technologies mentioned
   3. Best practices and recommendations
   4. Practical applications
   ```

## 💻 Usage

### Enhanced Comparison (Recommended)

Run with **10 weighted criteria** and choice of extraction method. The script supports explicit flags for methods and judge models:

```bash
# Simple extraction (fast)
python compare_models_enhanced.py model_inputs/your_document.pdf --method simple

# Docling AI extraction (better for complex docs)
python compare_models_enhanced.py model_inputs/your_document.pdf --method docling

# Use a specific judge model (e.g. Llama 3.3 70B Free)
python compare_models_enhanced.py model_inputs/your_document.pdf --judge meta-llama/llama-3.3-70b-instruct:free

# Both methods (compare extraction impact)
python compare_models_enhanced.py model_inputs/your_document.pdf --method both
```

**New Features:**
- ⚠️ **Transparency**: If a judge model fails (due to credits or API errors), the script now prints a clear warning before falling back to mock evaluations.
- 🛡️ **Credit Protection**: Added `max_tokens` limits (1000) to API calls to prevent unexpected credit drain on expensive models.
- 🆓 **Free Model Support**: Recommended for users with low credits. Use `--judge meta-llama/llama-3.3-70b-instruct:free` for cost-effective evaluation.

**Output includes:**
- 📊 **Three formatted tables**: Detailed scores, weights reference, final ranking
- 💬 Judge feedback for each model
- 💾 Individual model responses saved to `model_outputs/`
- 🌐 **HTML Report**: A beautiful, visual report generated in `model_outputs/` for easy viewing in any browser.
- 📈 JSON evaluation results with weighted scores

### Original Comparison (5 Criteria)

Run the original comparison script:

```bash
python compare_models.py model_inputs/your_document.pdf
```

Or specify a custom judge model:

```bash
python compare_models.py model_inputs/your_document.pdf anthropic/claude-3-opus
```

### Generate Sample PDFs

Create all sample PDF documents:

```bash
python create_multiple_pdfs.py
```

This will create 5 sample PDFs in `model_inputs/` covering Machine Learning, Cloud Computing, Software Development, Cybersecurity, and Blockchain topics.

## 📊 Evaluation Criteria

### Enhanced System (10 Weighted Criteria)

The enhanced version evaluates on **10 criteria** with **weights** (total: 100 points):

| Criterion | Weight | Description |
|-----------|--------|-------------|
| **Accuracy** | 15% | Factual correctness and precision |
| **Completeness** | 12% | Thoroughness of coverage |
| **Depth** | 12% | Depth of analysis and insight |
| **Clarity** | 10% | Clear and well-structured presentation |
| **Relevance** | 10% | Relevance to document content |
| **Technical Accuracy** | 10% | Correctness of technical details |
| **Coherence** | 8% | Logical flow and organization |
| **Actionability** | 8% | Practical and actionable insights |
| **Conciseness** | 8% | Efficiency without verbosity |
| **Creativity** | 7% | Novel perspectives and connections |

**Scoring**: Each criterion scored 0-10, multiplied by weight, totaled to 100 points.

**Example**: Accuracy score of 8/10 with 15% weight = 12 points

📖 **[Full Criteria Documentation](EVALUATION_CRITERIA.md)**

### Original System (5 Criteria)

Simple evaluation on 5 criteria (0-10 each, max 50 points):
- Accuracy, Completeness, Clarity, Relevance, Insight

## 📝 Example Output

### Enhanced Version (10 Criteria, Tabular Format)

```
====================================================================================================
MODEL COMPARISON RESULTS - AI-Powered Extraction (Docling + Semantic Chunking)
Judge Model: anthropic/claude-3.5-sonnet
====================================================================================================

📊 DETAILED SCORES (0-10 scale per criterion):
┌──────────────────────┬──────────┬──────────────┬───────┬───────────┬───────┬───────────┬────────────────────┬───────────────┬─────────────┬────────────┬────────────────┐
│ Model                │ Accuracy │ Completeness │ Depth │ Clarity   │ Relev │ Coherence │ Technical Accuracy │ Actionability │ Conciseness │ Creativity │ Weighted Total │
├──────────────────────┼──────────┼──────────────┼───────┼───────────┼───────┼───────────┼────────────────────┼───────────────┼─────────────┼────────────┼────────────────┤
│ openai/gpt-4         │    9     │      8       │   8   │     9     │   9   │     9     │         8          │       8       │      8      │     7      │     83.60      │
│ anthropic/claude     │    9     │      9       │   9   │     9     │   9   │     9     │         9          │       8       │      8      │     8      │     88.10      │
│ google/gemini-pro    │    8     │      7       │   7   │     8     │   8   │     8     │         7          │       7       │      8      │     6      │     75.20      │
└──────────────────────┴──────────┴──────────────┴───────┴───────────┴───────┴───────────┴────────────────────┴───────────────┴─────────────┴────────────┴────────────────┘

🏆 FINAL RANKING:
┌──────┬───────────────────────┬───────────────┐
│ Rank │ Model                 │ Weighted Score│
├──────┼───────────────────────┼───────────────┤
│  1   │ anthropic/claude      │   88.10/100   │
│  2   │ openai/gpt-4          │   83.60/100   │
│  3   │ google/gemini-pro     │   75.20/100   │
└──────┴───────────────────────┴───────────────┘

💬 JUDGE FEEDBACK:
====================================================================================================

🔹 anthropic/claude (88.10/100)
   Exceptional analysis with outstanding technical accuracy and depth. Excellent structure
   preservation from Docling extraction allowed for comprehensive table analysis.

🔹 openai/gpt-4 (83.60/100)
   Strong performance across all criteria with particularly clear presentation. Minor gaps
   in depth compared to Claude but highly reliable.

🔹 google/gemini-pro (75.20/100)
   Good solid analysis but less comprehensive. Could benefit from deeper technical insights
   and more complete coverage of advanced topics.
====================================================================================================
```

## 🔬 PDF Extraction Methods

### Method 1: Simple Extraction (Fast)

**Technology**: pdfplumber  
**Process**: Direct text extraction  
**Speed**: ⚡ Instant  
**Best for**: Simple documents, quick analysis

```bash
python compare_models_enhanced.py model_inputs/document.pdf simple
```

### Method 2: Docling AI Extraction (Advanced)

**Technology**: Docling + LangChain  
**Process**: 2-Step AI-powered extraction

**Step 1 - Docling (AI Document Understanding)**:
- Input: Raw PDF
- AI "sees" document structure
- Output: Clean Markdown with preserved tables and headers

**Step 2 - Semantic Chunking**:
- Input: Markdown from Step 1
- Tool: LangChain MarkdownTextSplitter
- **Crucial Logic**: 
  - ✅ Keeps tables intact (won't split `| table |` in the middle)
  - ✅ Keeps headers with their content (`# Header` stays with section)
  - ✅ Semantic boundaries (meaningful chunks)
- Output: Semantic chunks that make logical sense

```bash
python compare_models_enhanced.py model_inputs/document.pdf docling
```

**Performance Impact**: Models typically score **10-20% higher** with Docling on complex documents with tables.

📖 **[Full Extraction Methods Documentation](EXTRACTION_METHODS.md)**

### Compare Both Methods

```bash
python compare_models_enhanced.py model_inputs/document.pdf both
```

This runs comparison twice (simple + docling) to show how extraction method affects model performance.

## 🎨 Customization

### Change Judge Model

The default judge model is `anthropic/claude-3.5-sonnet`. To use a different judge:

```bash
# Original version
python compare_models.py model_inputs/your_document.pdf openai/gpt-4

# Enhanced version
python compare_models_enhanced.py model_inputs/your_document.pdf simple openai/gpt-4
```

### Modify Evaluation Criteria

Enhanced version - Edit `EVALUATION_CRITERIA` dictionary in `compare_models_enhanced.py`:

```python
EVALUATION_CRITERIA = {
    "accuracy": {"weight": 15, "description": "..."},
    "your_criterion": {"weight": 10, "description": "..."},
}
```

**Important**: Ensure total weight = 100%

Original version - Edit the `judge_responses()` function in `compare_models.py`.

### Different Number of Models

The system is designed for 3 models. To compare more or fewer, modify:
1. `models.txt` - add/remove model names
2. Update the validation in `main()` function

## 🔒 Security

- API keys are read from environment variables (never hardcoded)
- All file paths are validated before processing
- Input sanitization follows secure coding practices
- No eval/exec usage on user input

## 🛠️ Troubleshooting

**"models.txt must contain exactly 3 model names"**
- Ensure `models.txt` has exactly 3 non-comment lines

**"OPENROUTER_API_KEY environment variable not set"**
- Set your API key: `export OPENROUTER_API_KEY="your-key"`

**"All models failed to respond"**
- Check your internet connection
- Verify model names are correct (see OpenRouter docs)
- Ensure your API key has sufficient credits

**"Docling not available"**
- Install Docling: `pip install docling langchain langchain-text-splitters`
- Or use simple extraction: `python compare_models_enhanced.py doc.pdf simple`

**"402 Payment Required" / Insufficient Credits**
- System automatically switches to **Demo Mode** with mock evaluations
- See full comparison output with realistic scores (for testing/demo)
- Add credits at [openrouter.ai/credits](https://openrouter.ai/credits) to use real judge model
- Read [DEMO_MODE.md](DEMO_MODE.md) for details

**Judge model fails to parse**
- Some models may not follow JSON format perfectly
- System automatically falls back to demo mode with mock data
- Try a different judge model (Claude or GPT-4 work best)

## 📚 Available Models

Popular model options from OpenRouter:

**GPT Models:**
- `openai/gpt-3.5-turbo`
- `openai/gpt-4`
- `openai/gpt-4-turbo`

**Claude Models:**
- `anthropic/claude-3-haiku`
- `anthropic/claude-3-sonnet`
- `anthropic/claude-3-opus`
- `anthropic/claude-3.5-sonnet`

**Google Models:**
- `google/gemini-pro`
- `google/gemini-pro-1.5`

**Other Models:**
- `meta-llama/llama-3.1-70b-instruct`
- `mistralai/mistral-large`
- `cohere/command-r-plus`

Visit [openrouter.ai/models](https://openrouter.ai/models) for the complete list.

## 📚 Complete Documentation

- **[QUICK_START.md](QUICK_START.md)** - Get started in 3 steps
- **[FEATURES.md](FEATURES.md)** - Complete features overview  
- **[EVALUATION_CRITERIA.md](EVALUATION_CRITERIA.md)** - 10 criteria explained in detail
- **[EXTRACTION_METHODS.md](EXTRACTION_METHODS.md)** - Deep dive into extraction methods
- **[DEMO_MODE.md](DEMO_MODE.md)** - 🆕 Demo mode with mock evaluations (no API credits needed!)
- **[USAGE_GUIDE.md](USAGE_GUIDE.md)** - Usage examples and tips
- **[README.md](README.md)** - This file (main reference)

## 📄 License

Open source - feel free to modify and use as needed.
