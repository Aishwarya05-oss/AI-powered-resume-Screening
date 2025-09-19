from fpdf import FPDF

# Create PDF
pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", size=12)

# Sample Job Description content
jd_text = """
Job Title: Data Scientist / ML Engineer

We are looking for a skilled Data Scientist to join our AI team. 
The ideal candidate will have experience in:

- Machine Learning (Supervised & Unsupervised)
- Deep Learning frameworks: PyTorch, TensorFlow
- Data preprocessing and feature engineering
- Cloud platforms: AWS (S3, Lambda, SageMaker, EC2)
- SQL & NoSQL databases
- Building, deploying, and monitoring ML models
- Collaborating with cross-functional teams
- Knowledge of NLP, computer vision, and recommendation systems
- Writing clean, maintainable, and scalable code

Responsibilities:

- Design and implement ML pipelines
- Analyze large datasets to extract insights
- Optimize model performance and scalability
- Deploy models to production using cloud services
- Communicate findings to stakeholders

Qualifications:

- Bachelor's or Master's degree in Computer Science, Data Science, or related field
- 2+ years of relevant experience
- Strong problem-solving and analytical skills
- Hands-on experience with Python, ML libraries, and cloud tools
"""

# Add text to PDF
pdf.multi_cell(0, 8, jd_text)

# Save PDF in your project folder
pdf_file = "job_description_sample.pdf"
pdf.output(pdf_file)

print(f"✅ Job Description PDF created: {pdf_file}")
