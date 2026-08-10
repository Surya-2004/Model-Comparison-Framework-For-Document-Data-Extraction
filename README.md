# Model Comparison Framework for Document Data Extraction

Compare any number of AI models on PDF document analysis using OpenRouter.
Each model analyses the same document, then a judge model scores all responses
across 10 weighted criteria and generates a visual HTML report.

---

## Project Structure

```
.
├── compare_models_enhanced.py   # Entry point
├── models.txt                   # List of models to compare (2+)
├── system_prompt.txt            # Analyst persona & instructions
├── model_inputs/                # Put your PDF files here
├── model_outputs/               # Generated reports land here
│   └── run_<timestamp>/
│       ├── report.html          # Combined visual report (open in browser)
│       └── <doc_name>/
│           └── <method>/
│               ├── comparison_report.md
│               ├── evaluation_data.json
│               └── <model_name>.md
└── src/                         # Modular source package
    ├── config.py                # Evaluation criteria & config loading
    ├── extractors.py            # PDF extraction strategies
    ├── api_client.py            # OpenRouter HTTP client (with retry)
    ├── evaluator.py             # Judge prompt + evaluation logic
    ├── reporters.py             # Console tables, Markdown & HTML output
    └── pipeline.py              # Orchestration per document
```

---

## Setup

**1. Install dependencies**

```bash
pip install -r requirements.txt
```

For Docling AI extraction (optional but recommended for complex docs):

```bash
pip install docling langchain langchain-text-splitters
```

For raw image mode (optional):

```bash
pip install pymupdf
```

**2. Set your OpenRouter API key**

```bash
export OPENROUTER_API_KEY="your-key-here"
```

Add a second (or more) keys to spread load and reduce rate limiting:

```bash
export OPENROUTER_API_KEY_2="your-second-key-here"
export OPENROUTER_API_KEY_3="your-third-key-here"   # optional
```

On Windows use `set` instead of `export`, or create a `.env` file:

```
OPENROUTER_API_KEY=your-key-here
OPENROUTER_API_KEY_2=your-second-key-here
```

**3. Configure models**

Edit `models.txt` — one OpenRouter model ID per line, 2 or more:

```
google/gemini-2.0-flash-lite-001
openai/gpt-3.5-turbo
anthropic/claude-3-haiku
meta-llama/llama-3.1-70b-instruct
```

Find model IDs at [openrouter.ai/models](https://openrouter.ai/models).

**4. (Optional) Customise the analysis prompt**

Edit `system_prompt.txt` to adjust the analyst persona and instructions.
The default prompt enforces accuracy, depth, technical rigour, and actionability.

---

## Usage

```bash
python compare_models_enhanced.py <pdf> [pdf2 ...] [OPTIONS]
```

| Option | Values | Default | Description |
|--------|--------|---------|-------------|
| `--method` | `simple` `docling` `both` `raw` | `both` | PDF extraction strategy |
| `--judge` | any OpenRouter model ID | `qwen/qwen-2.5-72b-instruct` | Model used to score responses |
| `--delay` | seconds (float) | `1.0` | Pause between consecutive model queries |

### Examples

```bash
# Run on a single PDF (both extraction methods)
python compare_models_enhanced.py model_inputs/paper.pdf

# Fast plain-text extraction only
python compare_models_enhanced.py model_inputs/paper.pdf --method simple

# AI-powered Docling extraction
python compare_models_enhanced.py model_inputs/paper.pdf --method docling

# Send pages as images (requires vision-capable models)
python compare_models_enhanced.py model_inputs/paper.pdf --method raw

# Multiple PDFs in one run
python compare_models_enhanced.py model_inputs/*.pdf --method simple

# Custom judge model and 2-second delay between requests
python compare_models_enhanced.py model_inputs/paper.pdf \
    --judge meta-llama/llama-3.3-70b-instruct:free \
    --delay 2.0
```

---

## Extraction Methods

| Method | Tool | Best For |
|--------|------|----------|
| `simple` | pdfplumber | Fast; plain-text documents |
| `docling` | Docling + LangChain | Complex docs with tables, headers, charts |
| `both` | both above | Comparing extraction impact on model scores |
| `raw` | PyMuPDF | Vision-capable models; diagrams / scanned PDFs |

The `docling` method converts the PDF to structured Markdown before sending it
to models, which typically yields 10-20% higher scores on documents with tables.

---

## Evaluation Criteria (100 points total)

| Criterion | Weight | Description |
|-----------|--------|-------------|
| Accuracy | 15% | Factual correctness and precision |
| Completeness | 12% | Thoroughness of coverage |
| Depth | 12% | Depth of analysis and insight |
| Clarity | 10% | Clear, well-structured presentation |
| Relevance | 10% | Fidelity to the source document |
| Technical Accuracy | 10% | Correctness of domain-specific details |
| Coherence | 8% | Logical flow and organisation |
| Actionability | 8% | Practical, concrete insights |
| Conciseness | 8% | Economy of expression |
| Creativity | 7% | Novel synthesis and connections |

Each criterion is scored 0-10 by the judge model. The weighted total is computed
as `sum(score * weight / 10)` giving a final score out of 100.

---

## Rate Limiting

The framework handles rate limits automatically:

- **Automatic retry** — HTTP 429 and 5xx responses trigger up to 4 retries
  with exponential backoff (2s, 4s, 8s, 16s) plus jitter. The `Retry-After`
  header is respected when present.
- **Request delay** — Use `--delay <seconds>` to insert a pause between
  consecutive model queries (default: 1 second).
- **Key rotation** — API keys are distributed round-robin across model calls.
  Add `OPENROUTER_API_KEY_2`, `OPENROUTER_API_KEY_3`, etc. to spread load
  across multiple keys and avoid per-key rate limits.

Recommended settings for large runs:

```bash
# 3 PDFs, 5 models, 2-second pause, 2 API keys in environment
python compare_models_enhanced.py model_inputs/*.pdf --method simple --delay 2.0
```

---

## Outputs

After each run a timestamped directory is created under `model_outputs/`:

```
model_outputs/run_20260401_143000/
├── report.html                          ← open this in a browser
└── my_document/
    ├── simple/
    │   ├── comparison_report.md
    │   ├── evaluation_data.json
    │   ├── openai_gpt-3.5-turbo.md
    │   └── anthropic_claude-3-haiku.md
    └── docling/
        └── ...
```

- **`report.html`** — tabbed visual report with score heatmaps, rankings, and
  full model responses. Open in any browser.
- **`comparison_report.md`** — Markdown summary with tables and judge feedback.
- **`evaluation_data.json`** — Raw scores for further analysis.
- **`<model>.md`** — Individual model response for each model.

---

## Troubleshooting

| Error | Fix |
|-------|-----|
| `OPENROUTER_API_KEY not set` | `export OPENROUTER_API_KEY="your-key"` |
| `models.txt must contain at least 2 model names` | Add more lines to `models.txt` |
| `Docling not available` | `pip install docling langchain langchain-text-splitters` |
| `PyMuPDF is required` | `pip install pymupdf` |
| All models failed | Check model IDs at openrouter.ai/models; verify API key credits |
| Judge returns mock scores | API credits exhausted — system auto-falls back to demo mode |

---

## Adding More Models

Simply add more lines to `models.txt`. There is no limit:

```
openai/gpt-4o
openai/gpt-4o-mini
anthropic/claude-3.5-sonnet
anthropic/claude-3-haiku
google/gemini-pro-1.5
meta-llama/llama-3.1-70b-instruct
mistralai/mistral-large
```

The HTML report automatically adapts to show all models in the heatmap and
response tabs.

---

## Modifying Evaluation Criteria

Edit `EVALUATION_CRITERIA` in `src/config.py`. Ensure weights sum to 100:

```python
EVALUATION_CRITERIA = {
    "accuracy":     {"weight": 20, "description": "..."},
    "my_criterion": {"weight": 10, "description": "..."},
    # ...
}
```
