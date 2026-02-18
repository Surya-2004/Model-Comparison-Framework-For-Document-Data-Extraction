#!/usr/bin/env python3
"""
Script to create multiple sample PDF files with different content.
"""

import os

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
except ImportError:
    print("Error: reportlab is not installed. Install it with: pip install reportlab")
    exit(1)


def create_pdf_base(filename, title, content_pages):
    """
    Create a PDF with multiple pages of content.
    
    Args:
        filename: Output filename
        title: Document title
        content_pages: List of page contents (each page is a list of text lines)
    """
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    for page_num, page_content in enumerate(content_pages, 1):
        if page_num > 1:
            c.showPage()
        
        # Title on first page
        if page_num == 1:
            c.setFont("Helvetica-Bold", 20)
            c.drawString(50, height - 50, title)
            y_position = height - 100
        else:
            y_position = height - 50
        
        # Content
        c.setFont("Helvetica", 12)
        
        for line in page_content:
            if y_position < 50:
                c.showPage()
                y_position = height - 50
                c.setFont("Helvetica", 12)
            
            # Handle different font styles
            if line.startswith("##"):
                c.setFont("Helvetica-Bold", 16)
                line = line.replace("##", "").strip()
                y_position -= 5
            elif line.startswith("**"):
                c.setFont("Helvetica-Bold", 12)
                line = line.replace("**", "").strip()
            else:
                c.setFont("Helvetica", 12)
            
            c.drawString(50, y_position, line)
            y_position -= 20
    
    c.save()
    print(f"✓ Created: {filename}")


def create_machine_learning_pdf():
    """Create PDF about Machine Learning."""
    title = "Introduction to Machine Learning"
    
    page1 = [
        "Machine Learning (ML) is a subset of artificial intelligence that enables",
        "systems to learn and improve from experience without being explicitly",
        "programmed. It focuses on developing computer programs that can access",
        "data and use it to learn for themselves.",
        "",
        "## Core Concepts",
        "",
        "**Supervised Learning:**",
        "Learning from labeled data to make predictions. The algorithm learns from",
        "training data that includes both input and desired output. Common algorithms",
        "include Linear Regression, Decision Trees, and Neural Networks.",
        "",
        "**Unsupervised Learning:**",
        "Finding patterns in unlabeled data without predefined categories. Techniques",
        "include clustering, dimensionality reduction, and anomaly detection.",
        "K-means and hierarchical clustering are popular methods.",
        "",
        "**Reinforcement Learning:**",
        "Learning through interaction with an environment, receiving rewards or",
        "penalties. Used in robotics, game playing, and autonomous systems.",
    ]
    
    page2 = [
        "## Machine Learning Workflow",
        "",
        "**1. Data Collection:**",
        "Gathering relevant data from various sources. Quality and quantity of data",
        "significantly impact model performance. Data should be representative",
        "of the problem domain.",
        "",
        "**2. Data Preprocessing:**",
        "Cleaning, normalizing, and transforming data. Handle missing values,",
        "outliers, and feature scaling. Split data into training, validation,",
        "and test sets.",
        "",
        "**3. Model Selection:**",
        "Choose appropriate algorithms based on problem type, data characteristics,",
        "and performance requirements. Consider linear models, tree-based methods,",
        "ensemble techniques, or deep learning approaches.",
        "",
        "**4. Training and Evaluation:**",
        "Train models on training data and evaluate using validation set. Use",
        "metrics like accuracy, precision, recall, F1-score, or RMSE depending",
        "on the task.",
    ]
    
    page3 = [
        "## Popular ML Libraries and Frameworks",
        "",
        "**Python Ecosystem:**",
        "• Scikit-learn: Comprehensive ML library for traditional algorithms",
        "• TensorFlow: Google's deep learning framework",
        "• PyTorch: Facebook's flexible deep learning library",
        "• Keras: High-level neural networks API",
        "• Pandas: Data manipulation and analysis",
        "• NumPy: Numerical computing foundation",
        "",
        "**Applications:**",
        "Machine Learning powers numerous applications across industries:",
        "• Healthcare: Disease diagnosis, drug discovery",
        "• Finance: Fraud detection, algorithmic trading",
        "• E-commerce: Recommendation systems, demand forecasting",
        "• Transportation: Autonomous vehicles, route optimization",
        "• Natural Language: Chatbots, translation, sentiment analysis",
        "",
        "Modern ML systems increasingly rely on cloud infrastructure and",
        "automated ML pipelines to scale model development and deployment.",
    ]
    
    create_pdf_base("model_inputs/machine_learning.pdf", title, [page1, page2, page3])


def create_cloud_computing_pdf():
    """Create PDF about Cloud Computing."""
    title = "Cloud Computing Fundamentals"
    
    page1 = [
        "Cloud Computing delivers computing services including servers, storage,",
        "databases, networking, software, and analytics over the Internet (the cloud)",
        "to offer faster innovation, flexible resources, and economies of scale.",
        "",
        "## Service Models",
        "",
        "**Infrastructure as a Service (IaaS):**",
        "Provides virtualized computing resources over the internet. Users rent",
        "IT infrastructure on a pay-as-you-go basis. Examples include Amazon EC2,",
        "Google Compute Engine, and Microsoft Azure Virtual Machines.",
        "",
        "**Platform as a Service (PaaS):**",
        "Provides a platform allowing customers to develop, run, and manage",
        "applications without dealing with infrastructure complexity. Examples",
        "include Google App Engine, Heroku, and AWS Elastic Beanstalk.",
        "",
        "**Software as a Service (SaaS):**",
        "Delivers software applications over the internet on a subscription basis.",
        "Users access applications via web browsers. Examples include Salesforce,",
        "Microsoft 365, Google Workspace, and Dropbox.",
    ]
    
    page2 = [
        "## Major Cloud Providers",
        "",
        "**Amazon Web Services (AWS):**",
        "The largest cloud provider offering 200+ services. Key services include",
        "EC2 (compute), S3 (storage), RDS (databases), Lambda (serverless),",
        "and CloudFormation (infrastructure as code).",
        "",
        "**Microsoft Azure:**",
        "Strong integration with Microsoft ecosystem. Popular for hybrid cloud",
        "scenarios. Services include Azure VMs, Blob Storage, SQL Database,",
        "Azure Functions, and Azure DevOps.",
        "",
        "**Google Cloud Platform (GCP):**",
        "Known for data analytics and machine learning capabilities. Key services",
        "include Compute Engine, Cloud Storage, BigQuery, Cloud Functions,",
        "and Kubernetes Engine.",
        "",
        "**IBM Cloud and Oracle Cloud:**",
        "Enterprise-focused providers with strong legacy system integration",
        "and specialized industry solutions.",
    ]
    
    page3 = [
        "## Cloud Architecture Patterns",
        "",
        "**Microservices Architecture:**",
        "Breaking applications into small, independent services that communicate",
        "via APIs. Enables scalability, flexibility, and faster deployment cycles.",
        "",
        "**Serverless Computing:**",
        "Running code without managing servers. Pay only for actual compute time.",
        "Ideal for event-driven applications and variable workloads.",
        "",
        "**Multi-Cloud Strategy:**",
        "Using services from multiple cloud providers to avoid vendor lock-in",
        "and optimize costs. Requires robust orchestration and management tools.",
        "",
        "## Security and Compliance",
        "",
        "Cloud security follows a shared responsibility model:",
        "• Provider secures: Physical infrastructure, network, hypervisor",
        "• Customer secures: Data, applications, access management, encryption",
        "",
        "Key security practices include IAM policies, encryption at rest and",
        "in transit, regular audits, and compliance certifications (SOC 2,",
        "ISO 27001, HIPAA, GDPR).",
    ]
    
    create_pdf_base("model_inputs/cloud_computing.pdf", title, [page1, page2, page3])


def create_software_development_pdf():
    """Create PDF about Software Development Best Practices."""
    title = "Software Development Best Practices"
    
    page1 = [
        "Software development best practices are proven methods and techniques",
        "that lead to high-quality, maintainable, and scalable code. Following",
        "these practices reduces bugs, improves collaboration, and accelerates",
        "development velocity.",
        "",
        "## Code Quality Principles",
        "",
        "**SOLID Principles:**",
        "• Single Responsibility: Each class should have one job",
        "• Open/Closed: Open for extension, closed for modification",
        "• Liskov Substitution: Subtypes must be substitutable for base types",
        "• Interface Segregation: Many specific interfaces over one general",
        "• Dependency Inversion: Depend on abstractions, not concretions",
        "",
        "**Clean Code:**",
        "Write code that is easy to read and understand. Use meaningful variable",
        "names, keep functions small and focused, minimize comments by making",
        "code self-documenting, and follow consistent formatting conventions.",
        "",
        "**DRY Principle (Don't Repeat Yourself):**",
        "Avoid code duplication by extracting common functionality into reusable",
        "components, functions, or modules.",
    ]
    
    page2 = [
        "## Development Methodologies",
        "",
        "**Agile Development:**",
        "Iterative approach with short development cycles (sprints). Emphasizes",
        "collaboration, flexibility, and continuous feedback. Daily standups,",
        "sprint planning, and retrospectives are key ceremonies.",
        "",
        "**Test-Driven Development (TDD):**",
        "Write tests before writing code. Follow the Red-Green-Refactor cycle:",
        "write a failing test, make it pass, then refactor. Results in better",
        "design and comprehensive test coverage.",
        "",
        "**Continuous Integration/Continuous Deployment (CI/CD):**",
        "Automate building, testing, and deployment. Every code change triggers",
        "automated tests. Successful builds deploy automatically to staging",
        "or production. Tools include Jenkins, GitLab CI, GitHub Actions.",
        "",
        "**Code Reviews:**",
        "Peer review of code changes before merging. Catches bugs early,",
        "ensures consistency, and facilitates knowledge sharing. Use pull",
        "requests and establish review guidelines.",
    ]
    
    page3 = [
        "## Version Control Best Practices",
        "",
        "**Git Workflow:**",
        "Use feature branches for new work. Keep commits small and atomic.",
        "Write clear commit messages explaining why, not just what. Common",
        "workflows include Git Flow, GitHub Flow, and trunk-based development.",
        "",
        "**Branching Strategy:**",
        "• main/master: Production-ready code",
        "• develop: Integration branch for features",
        "• feature/*: Individual feature development",
        "• hotfix/*: Emergency fixes for production",
        "",
        "## Documentation",
        "",
        "Maintain multiple levels of documentation:",
        "• Code comments: Explain complex logic",
        "• README: Project overview, setup instructions",
        "• API documentation: Endpoints, parameters, responses",
        "• Architecture diagrams: System design and data flow",
        "• Runbooks: Operational procedures and troubleshooting",
        "",
        "Good documentation reduces onboarding time and prevents knowledge silos.",
    ]
    
    create_pdf_base("model_inputs/software_development.pdf", title, [page1, page2, page3])


def create_cybersecurity_pdf():
    """Create PDF about Cybersecurity."""
    title = "Cybersecurity Essentials"
    
    page1 = [
        "Cybersecurity protects systems, networks, and data from digital attacks,",
        "unauthorized access, and damage. As cyber threats grow in sophistication",
        "and frequency, robust security practices are essential for all organizations.",
        "",
        "## Core Security Principles",
        "",
        "**CIA Triad:**",
        "• Confidentiality: Protect data from unauthorized access",
        "• Integrity: Ensure data accuracy and prevent tampering",
        "• Availability: Ensure systems and data are accessible when needed",
        "",
        "**Defense in Depth:**",
        "Multiple layers of security controls throughout an IT system. If one",
        "layer fails, others continue to provide protection. Layers include",
        "physical security, network security, application security, and user",
        "education.",
        "",
        "**Least Privilege Principle:**",
        "Users and systems should have only the minimum access rights needed",
        "to perform their functions. Regularly review and revoke unnecessary",
        "permissions.",
    ]
    
    page2 = [
        "## Common Cyber Threats",
        "",
        "**Malware:**",
        "Malicious software including viruses, worms, trojans, ransomware,",
        "and spyware. Ransomware encrypts data and demands payment for decryption.",
        "Prevention includes antivirus software, email filtering, and user training.",
        "",
        "**Phishing:**",
        "Fraudulent attempts to obtain sensitive information by disguising as",
        "trustworthy entities. Spear phishing targets specific individuals.",
        "Defenses include email authentication (SPF, DKIM), security awareness",
        "training, and multi-factor authentication.",
        "",
        "**DDoS Attacks:**",
        "Distributed Denial of Service attacks overwhelm systems with traffic,",
        "making services unavailable. Mitigation includes rate limiting, content",
        "delivery networks, and DDoS protection services.",
        "",
        "**Insider Threats:**",
        "Threats from employees or contractors with legitimate access. Can be",
        "malicious or accidental. Monitor user activity, implement access controls,",
        "and conduct background checks.",
    ]
    
    page3 = [
        "## Security Best Practices",
        "",
        "**Authentication and Access Control:**",
        "• Implement multi-factor authentication (MFA)",
        "• Use strong, unique passwords or passphrases",
        "• Employ password managers",
        "• Implement role-based access control (RBAC)",
        "• Regular access reviews and deprovisioning",
        "",
        "**Data Protection:**",
        "• Encrypt data at rest and in transit",
        "• Regular backups with offline copies",
        "• Data classification and handling policies",
        "• Secure data disposal procedures",
        "",
        "**Network Security:**",
        "• Firewalls and intrusion detection systems",
        "• Network segmentation and VLANs",
        "• VPNs for remote access",
        "• Regular security patches and updates",
        "",
        "**Incident Response:**",
        "Develop and test incident response plans. Define roles, communication",
        "procedures, and recovery steps. Conduct regular security drills.",
    ]
    
    create_pdf_base("model_inputs/cybersecurity.pdf", title, [page1, page2, page3])


def create_blockchain_pdf():
    """Create PDF about Blockchain Technology."""
    title = "Blockchain Technology Overview"
    
    page1 = [
        "Blockchain is a distributed ledger technology that maintains a growing",
        "list of records (blocks) linked using cryptography. Each block contains",
        "a cryptographic hash of the previous block, timestamp, and transaction data.",
        "",
        "## Fundamental Concepts",
        "",
        "**Decentralization:**",
        "No central authority controls the blockchain. Data is distributed across",
        "a network of nodes, each maintaining a copy of the ledger. This eliminates",
        "single points of failure and reduces vulnerability to attacks.",
        "",
        "**Immutability:**",
        "Once data is recorded in a block and added to the chain, it becomes",
        "extremely difficult to alter. Any change would require modifying all",
        "subsequent blocks and gaining consensus from the network.",
        "",
        "**Transparency:**",
        "All transactions are visible to network participants. Public blockchains",
        "allow anyone to view the complete transaction history, promoting",
        "accountability and trust.",
    ]
    
    page2 = [
        "## Consensus Mechanisms",
        "",
        "**Proof of Work (PoW):**",
        "Miners compete to solve complex mathematical puzzles. First to solve",
        "adds the next block and receives rewards. Used by Bitcoin. Energy-intensive",
        "but highly secure.",
        "",
        "**Proof of Stake (PoS):**",
        "Validators are chosen based on their stake in the network. More",
        "energy-efficient than PoW. Used by Ethereum 2.0. Reduces environmental",
        "impact while maintaining security.",
        "",
        "**Delegated Proof of Stake (DPoS):**",
        "Token holders vote for delegates who validate transactions. Faster",
        "and more scalable than traditional PoS. Used by EOS and TRON.",
        "",
        "## Blockchain Types",
        "",
        "**Public Blockchains:**",
        "Open to anyone. Fully decentralized. Examples: Bitcoin, Ethereum.",
        "High transparency but slower transaction speeds.",
    ]
    
    page3 = [
        "**Private Blockchains:**",
        "Restricted access, controlled by specific organizations. Faster",
        "transactions and more privacy. Used for enterprise applications.",
        "Examples: Hyperledger Fabric, R3 Corda.",
        "",
        "## Use Cases and Applications",
        "",
        "**Cryptocurrencies:**",
        "Digital currencies like Bitcoin and Ethereum. Enable peer-to-peer",
        "transactions without intermediaries. Market capitalization in trillions.",
        "",
        "**Smart Contracts:**",
        "Self-executing contracts with terms directly written in code. Automatically",
        "enforce agreements when conditions are met. Eliminate intermediaries",
        "and reduce transaction costs.",
        "",
        "**Supply Chain Management:**",
        "Track products from origin to consumer. Verify authenticity, prevent",
        "counterfeiting, and ensure ethical sourcing. Companies like Walmart",
        "and Maersk use blockchain for supply chain transparency.",
        "",
        "**Digital Identity:**",
        "Secure, portable digital identities. Users control their personal data.",
        "Applications in healthcare records, voting systems, and credential",
        "verification.",
    ]
    
    create_pdf_base("model_inputs/blockchain_technology.pdf", title, [page1, page2, page3])


def main():
    """Generate all sample PDFs."""
    print("\n🔨 Creating sample PDF documents...")
    print("="*60)
    
    # Ensure model_inputs directory exists
    os.makedirs("model_inputs", exist_ok=True)
    
    # Create all PDFs
    create_machine_learning_pdf()
    create_cloud_computing_pdf()
    create_software_development_pdf()
    create_cybersecurity_pdf()
    create_blockchain_pdf()
    
    print("="*60)
    print("\n✅ All PDFs created successfully!")
    print("\nGenerated files:")
    print("  1. model_inputs/machine_learning.pdf")
    print("  2. model_inputs/cloud_computing.pdf")
    print("  3. model_inputs/software_development.pdf")
    print("  4. model_inputs/cybersecurity.pdf")
    print("  5. model_inputs/blockchain_technology.pdf")
    print("  + model_inputs/your_document.pdf (Data Engineering - already exists)")
    print("\nTotal: 6 PDF documents available for analysis\n")


if __name__ == "__main__":
    main()

