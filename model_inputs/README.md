# Model Inputs Folder

This folder contains PDF files that will be analyzed by the AI models.

## Usage

Place your PDF files in this folder for easy organization and reference.

### Example Structure

```
model_inputs/
├── your_document.pdf           # Sample PDF about Data Engineering
├── research_paper.pdf          # Your research documents
├── technical_spec.pdf          # Technical specifications
└── meeting_notes.pdf           # Meeting notes or reports
```

## Running Comparisons

To analyze a PDF from this folder:

```bash
python compare_models.py model_inputs/your_document.pdf
```

Or for single-model analysis:

```bash
python pdf_to_openrouter.py model_inputs/your_file.pdf
```

## Tips

1. **Organize by topic**: Create subdirectories for different document types
2. **Use descriptive names**: Name files clearly (e.g., `2026_q1_report.pdf`)
3. **Keep backups**: This folder is for working files
4. **Check file size**: Very large PDFs may take longer to process

## Sample PDFs

This folder includes 6 sample documents covering different technology topics:

1. **your_document.pdf** - Data Engineering
   - Data engineering fundamentals and responsibilities
   - Technologies: Spark, Kafka, Airflow
   - Storage solutions and cloud platforms

2. **machine_learning.pdf** - Machine Learning
   - ML concepts: supervised, unsupervised, reinforcement learning
   - ML workflow and best practices
   - Popular libraries: TensorFlow, PyTorch, Scikit-learn

3. **cloud_computing.pdf** - Cloud Computing
   - Service models: IaaS, PaaS, SaaS
   - Major providers: AWS, Azure, GCP
   - Architecture patterns and security

4. **software_development.pdf** - Software Development
   - SOLID principles and clean code
   - Development methodologies: Agile, TDD, CI/CD
   - Version control and documentation

5. **cybersecurity.pdf** - Cybersecurity
   - Security principles: CIA triad, defense in depth
   - Common threats: malware, phishing, DDoS
   - Best practices for authentication and data protection

6. **blockchain_technology.pdf** - Blockchain
   - Fundamental concepts: decentralization, immutability
   - Consensus mechanisms: PoW, PoS, DPoS
   - Use cases: cryptocurrencies, smart contracts, supply chain

Each document is 3 pages long with comprehensive content. Feel free to add your own PDFs for analysis.

