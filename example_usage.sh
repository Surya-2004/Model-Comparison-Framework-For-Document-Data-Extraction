#!/bin/bash
# Example usage script for the PDF Model Comparison System

echo "==================================="
echo "PDF Model Comparison System"
echo "==================================="
echo ""

# Check if API key is set
if [ -z "$OPENROUTER_API_KEY" ]; then
    echo "⚠️  Warning: OPENROUTER_API_KEY not set!"
    echo "   Set it with: export OPENROUTER_API_KEY='your-key-here'"
    echo ""
    exit 1
fi

# Create sample PDFs if they don't exist
if [ ! -f "model_inputs/your_document.pdf" ]; then
    echo "📄 Creating sample PDFs..."
    python3 create_multiple_pdfs.py
    echo ""
fi

# Show current configuration
echo "📋 Current Configuration:"
echo ""
echo "Models to compare (from models.txt):"
cat models.txt | grep -v "^#" | grep -v "^$" | nl
echo ""

echo "System Prompt (from system_prompt.txt):"
head -n 3 system_prompt.txt
echo "..."
echo ""

# Run comparison
echo "🚀 Starting model comparison..."
echo ""

python3 compare_models.py model_inputs/your_document.pdf

echo ""
echo "✅ Done! Check model_outputs/ folder for detailed results."

