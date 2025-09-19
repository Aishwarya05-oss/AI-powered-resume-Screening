import streamlit as st
import boto3
import json
import time
import os
import requests

st.set_page_config(page_title="Resume Fit Checker")

S3_BUCKET = "your-resume-bucket"  # change
API_GATEWAY_URL = os.environ.get('API_GATEWAY_URL')
SAGEMAKER_ENDPOINT = os.environ.get('SAGEMAKER_ENDPOINT')

s3 = boto3.client('s3')
sm_runtime = boto3.client('sagemaker-runtime', region_name="ap-south-1")


def upload_to_s3_bytes(content_bytes, filename, prefix="uploads/"):
    key = f"{prefix}{int(time.time())}_{filename}"
    s3.put_object(Bucket=S3_BUCKET, Key=key, Body=content_bytes)
    return key

st.title("AI Resume Screening — Job Fit Predictor")

with st.form("upload_form"):
    uploaded_resume = st.file_uploader("Upload resume (PDF/DOCX/TXT)", type=['pdf','docx','txt'])
    uploaded_jd = st.file_uploader("Upload Job Description (TXT/PDF)", type=['txt','pdf'])
    submit = st.form_submit_button("Analyze")

if submit:
    if not uploaded_resume:
        st.error("Please upload a resume.")
    else:
        resume_bytes = uploaded_resume.read()
        resume_key = upload_to_s3_bytes(resume_bytes, uploaded_resume.name)
        st.write("Uploaded resume to S3:", resume_key)
        jd_key = None
        if uploaded_jd:
            jd_bytes = uploaded_jd.read()
            jd_key = upload_to_s3_bytes(jd_bytes, uploaded_jd.name)
            st.write("Uploaded JD to S3:", jd_key)
        if API_GATEWAY_URL:
            payload = {"resume_s3_key": resume_key, "jd_s3_key": jd_key}
            r = requests.post(API_GATEWAY_URL, json=payload)
            if r.status_code == 200:
                st.json(r.json())
            else:
                st.error(f"API error: {r.status_code} {r.text}")
        elif SAGEMAKER_ENDPOINT:
            try:
                resume_text = uploaded_resume.getvalue().decode('utf-8', errors='ignore')
            except:
                resume_text = "uploaded file (binary)"
            jd_text = ""
            if uploaded_jd:
                try:
                    jd_text = uploaded_jd.getvalue().decode('utf-8', errors='ignore')
                except:
                    jd_text = ""
            payload = json.dumps({"resume_text": resume_text, "jd_text": jd_text})
            resp = sm_runtime.invoke_endpoint(
                EndpointName=SAGEMAKER_ENDPOINT,
                ContentType='application/json',
                Body=payload
            )
            out = json.loads(resp['Body'].read().decode('utf-8'))
            st.metric("Fit Score", f"{out.get('score')}%")
            st.write("Matched skills:", out.get('matched_skills'))
            st.write("Missing skills:", out.get('missing_skills'))
            st.json(out)
        else:
            st.info("No API endpoint configured.")
