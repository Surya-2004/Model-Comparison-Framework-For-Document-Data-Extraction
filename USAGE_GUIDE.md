# Quick Start Guide

## 🎯 What This System Does

This system compares 3 AI models from OpenRouter on the same PDF analysis task and automatically evaluates their performance using a judge model.

## 📂 File Structure

```
Configuration Files (Edit These):
├── models.txt              ← Add 3 model names here
└── system_prompt.txt       ← Define what models should analyze

Input Folder:
└── model_inputs/           ← Put your PDFs here
    └── 6 sample PDFs       ← Pre-generated samples included

Scripts:
├── compare_models.py       ← Main comparison script (RUN THIS)
└── create_multiple_pdfs.py ← Generate sample PDFs

Output Folder:
└── model_outputs/          ← Results saved here
    ├── model1_timestamp.txt
    ├── model2_timestamp.txt
    ├── model3_timestamp.txt
    └── evaluation_timestamp.json
```

## ⚡ Quick Start (3 Steps)

### 1. Set API Key

```bash
export OPENROUTER_API_KEY="sk-or-v1-..."
```

### 2. Edit Configuration Files

**models.txt** - Choose 3 models:
```
openai/gpt-3.5-turbo
anthropic/claude-3-haiku
google/gemini-pro
```

**system_prompt.txt** - Define the task:
```
You are an expert analyst. Analyze this document and provide:
1. Key concepts summary
2. Important findings
3. Recommendations
```

### 3. Run Comparison

```bash
python compare_models.py model_inputs/your_document.pdf
```

Or use the example script:
```bash
./example_usage.sh
```

## 📊 What You'll Get

### Console Output

```
================================================================================
MODEL COMPARISON RESULTS
Judge Model: anthropic/claude-3.5-sonnet
================================================================================

Model                               Accuracy   Complete   Clarity    Relevance  Insight    Total     
-----------------------------------------------------------------------------------------------
openai/gpt-3.5-turbo                8          7          9          8          7          39        
anthropic/claude-3-haiku            9          8          8          9          8          42        
google/gemini-pro                   7          7          8          7          7          36        
-----------------------------------------------------------------------------------------------

DETAILED FEEDBACK:
- Model 1: Excellent clarity but lacks depth...
- Model 2: Most comprehensive analysis...
- Model 3: Good balance but could improve...
```

### Saved Files

- **Individual responses**: `model_outputs/openai_gpt-3.5-turbo_20260206_143022.txt`
- **Evaluation JSON**: `model_outputs/evaluation_20260206_143022.json`

## 🎨 Customization Examples

### Example 1: Compare GPT Models

**models.txt:**
```
openai/gpt-3.5-turbo
openai/gpt-4
openai/gpt-4-turbo
```

### Example 2: Compare Claude Versions

**models.txt:**
```
anthropic/claude-3-haiku
anthropic/claude-3-sonnet
anthropic/claude-3-opus
```

### Example 3: Technical Documentation Analysis

**system_prompt.txt:**
```
You are a technical documentation expert. Analyze this document and:
1. Identify the main technical concepts
2. List all technologies and tools mentioned
3. Explain the architecture or workflow
4. Suggest improvements or best practices
```

### Example 4: Use Different Judge Model

```bash
# Use GPT-4 as judge instead of Claude
python compare_models.py model_inputs/your_document.pdf openai/gpt-4
```

## 🔧 Advanced Features

### Evaluation Criteria

Each model is scored on (0-10 each):
- **Accuracy**: Factual correctness
- **Completeness**: Coverage of document
- **Clarity**: Structure and readability  
- **Relevance**: Stays on topic
- **Insight**: Depth of analysis

**Total**: Sum of all scores (max 50)

### Model Selection Tips

**For Speed:**
- `openai/gpt-3.5-turbo`
- `anthropic/claude-3-haiku`
- `google/gemini-flash`

**For Quality:**
- `openai/gpt-4`
- `anthropic/claude-3-opus`
- `anthropic/claude-3.5-sonnet`

**For Cost Balance:**
- `google/gemini-pro`
- `anthropic/claude-3-sonnet`
- `meta-llama/llama-3.1-70b-instruct`

## 🐛 Troubleshooting

### Problem: "models.txt must contain exactly 3 model names"

**Solution:** Make sure you have exactly 3 non-commented lines:
```
# This is a comment - ignored
openai/gpt-3.5-turbo          ← line 1
anthropic/claude-3-haiku      ← line 2
google/gemini-pro             ← line 3
```

### Problem: "OPENROUTER_API_KEY environment variable not set"

**Solution:**
```bash
export OPENROUTER_API_KEY="your-key-here"

# Or add to ~/.bashrc or ~/.zshrc for persistence:
echo 'export OPENROUTER_API_KEY="your-key"' >> ~/.bashrc
```

### Problem: Judge model returns unparseable output

**Solution:** Use a more reliable judge model:
```bash
python compare_models.py model_inputs/your_document.pdf anthropic/claude-3.5-sonnet
# or
python compare_models.py model_inputs/your_document.pdf openai/gpt-4
```

### Problem: Model comparison takes too long

**Solution:** Use faster models:
```
openai/gpt-3.5-turbo
anthropic/claude-3-haiku
google/gemini-flash-1.5
```

## 💡 Tips

1. **Start with sample PDFs**: Use any of the 6 included sample documents to test
2. **Organize inputs**: Place all your PDFs in `model_inputs/` folder
3. **Choose diverse models**: Mix different providers for better comparison
4. **Adjust system prompt**: Be specific about what you want analyzed
5. **Check OpenRouter docs**: [openrouter.ai/models](https://openrouter.ai/models) for model details

## 📖 Full Documentation

See `README.md` for complete documentation.

## 🆘 Need Help?

1. Verify API key is set: `echo $OPENROUTER_API_KEY`
2. Check models.txt has 3 valid model names
3. Test internet connection
4. Review OpenRouter model availability
5. Check API credits at openrouter.ai

## 🚀 Next Steps

1. Try the sample PDF: `python compare_models.py model_inputs/your_document.pdf`
2. Add your own PDFs to `model_inputs/` folder
3. Use your own PDF: `python compare_models.py model_inputs/your_file.pdf`
4. Customize prompts and models for your use case
5. Review outputs in `model_outputs/` folder
6. Iterate on prompt and model selection

Happy comparing! 🎉

