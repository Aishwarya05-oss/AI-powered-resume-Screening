# AI Resume Screening System (AWS + ML)

## Overview
This project builds an AI-powered resume screening system on AWS. It extracts resume text, compares it to a job description, and predicts a Job Fit Score.

### AWS Services
- S3: store resumes/JDs
- Textract: extract text from resumes
- Comprehend: key phrase & entity extraction
- SageMaker: run ML model (sentence-transformers)
- Lambda: glue logic
- DynamoDB: store results
- API Gateway: expose API
- Streamlit: recruiter dashboard

## Quick Start
1. Create an S3 bucket and update `your-resume-bucket` in code.
2. Deploy `sagemaker_inference.py` as a SageMaker endpoint named `resume-fit-endpoint`.
3. Deploy `lambda_textract_comprehend.py` as a Lambda triggered by S3 uploads or API Gateway.
4. Run `streamlit run streamlit_frontend.py` for UI.

Update environment variables:
- RESULTS_TABLE
- SAGEMAKER_ENDPOINT
- API_GATEWAY_URL (optional)

## Local Testing
```
python sagemaker_inference.py
streamlit run streamlit_frontend.py
```

---
