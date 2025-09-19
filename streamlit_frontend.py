import streamlit as st
import os
import re
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from PyPDF2 import PdfReader
from docx import Document
from fpdf import FPDF
import tempfile

st.set_page_config(page_title="AI Resume Fit Analyzer", layout="wide")

# --- Local Folder to Save Uploads ---
LOCAL_FOLDER = "uploaded_resumes"
if not os.path.exists(LOCAL_FOLDER):
    os.makedirs(LOCAL_FOLDER)

# --- Helper Functions ---
def save_uploaded_file(uploaded_file):
    path = os.path.join(LOCAL_FOLDER, uploaded_file.name)
    with open(path, "wb") as f:
        f.write(uploaded_file.read())
    return path

def extract_text(file_path):
    ext = file_path.split('.')[-1].lower()
    text = ""
    try:
        if ext == "pdf":
            reader = PdfReader(file_path)
            for page in reader.pages:
                text += page.extract_text() + " "
        elif ext == "docx":
            doc = Document(file_path)
            for para in doc.paragraphs:
                text += para.text + " "
        elif ext == "txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        return re.findall(r"\w[\w\-\+#]*", text.lower())
    except:
        return []

def calculate_fit(resume_words, jd_words):
    matched = set(resume_words) & set(jd_words)
    missing = set(jd_words) - set(resume_words)
    fit_score = round(len(matched) / len(set(jd_words)) * 100, 2) if jd_words else 0
    return matched, missing, fit_score

def display_wordcloud(words, title):
    if words:
        wc = WordCloud(width=600, height=300, background_color="white").generate(" ".join(words))
        plt.figure(figsize=(10,5))
        plt.imshow(wc, interpolation="bilinear")
        plt.axis("off")
        st.subheader(title)
        st.pyplot(plt)

# --- PDF Report Generation with Colors + Skill Gap ---
def generate_pdf_report(resume_file, jd_file, fit_score, matched, missing, critical_skills_missing, skill_gap_suggestions):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "AI Resume Fit Analysis Report", ln=True, align="C")
    
    pdf.set_font("Arial", "", 12)
    pdf.ln(10)
    pdf.cell(0, 10, f"Resume File: {resume_file}", ln=True)
    pdf.cell(0, 10, f"Job Description File: {jd_file}", ln=True)
    pdf.cell(0, 10, f"Overall Fit Score: {fit_score}%", ln=True)
    
    pdf.ln(5)
    
    pdf.set_text_color(0,128,0)  # Green
    pdf.cell(0, 10, "Matched Skills:", ln=True)
    pdf.set_text_color(0,0,0)
    pdf.multi_cell(0, 8, ", ".join(matched) if matched else "None")
    
    pdf.set_text_color(255,0,0)  # Red
    pdf.cell(0, 10, "Missing Skills:", ln=True)
    pdf.set_text_color(0,0,0)
    pdf.multi_cell(0, 8, ", ".join(missing) if missing else "None")
    
    pdf.set_text_color(255,0,0)
    pdf.cell(0, 10, "Critical Skills Missing:", ln=True)
    pdf.set_text_color(0,0,0)
    pdf.multi_cell(0, 8, ", ".join(critical_skills_missing) if critical_skills_missing else "None")
    
    pdf.set_text_color(0,0,255)
    pdf.cell(0, 10, "Skill Gap Suggestions:", ln=True)
    pdf.set_text_color(0,0,0)
    pdf.multi_cell(0, 8, ", ".join(skill_gap_suggestions) if skill_gap_suggestions else "None")
    
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(tmp_file.name)
    return tmp_file.name

# --- Streamlit UI ---
st.title("🚀 AI Resume Fit Analyzer — Local Version")
st.write("Upload your Resume and Job Description (JD). Analysis is done **locally**, no AWS required!")

with st.form("upload_form"):
    resume_file = st.file_uploader("Upload Resume (PDF/DOCX/TXT)", type=["pdf","docx","txt"])
    jd_file = st.file_uploader("Upload Job Description (PDF/TXT/DOCX)", type=["txt","pdf","docx"])
    submitted = st.form_submit_button("Analyze")

if submitted:
    if not resume_file:
        st.error("Please upload a resume.")
    elif not jd_file:
        st.error("Please upload a Job Description.")
    else:
        resume_path = save_uploaded_file(resume_file)
        jd_path = save_uploaded_file(jd_file)

        st.success(f"✅ Files saved locally: \n- Resume: {resume_file.name}\n- JD: {jd_file.name}")

        # --- Extract words ---
        resume_words = extract_text(resume_path)
        jd_words = extract_text(jd_path)

        # --- Calculate Fit ---
        matched, missing, fit_score = calculate_fit(resume_words, jd_words)

        # --- Display Fit Score ---
        st.metric("Overall Fit Score", f"{fit_score}%")

        # --- Highlight Matched & Missing Skills ---
        st.subheader("Matched Skills ✅")
        st.write(list(matched))

        st.subheader("Missing Skills ⚠️")
        st.write(list(missing))

        # --- Critical Skills Check ---
        critical_skills = ["python", "aws", "ml", "docker", "tensorflow", "sagemaker"]
        missing_critical = [skill for skill in critical_skills if skill in missing]
        if missing_critical:
            st.warning(f"⚠️ Missing critical skills: {missing_critical}")
        else:
            st.success("All critical skills present!")

        # --- Skill Gap Suggestions ---
        # Suggest learning missing skills plus common related skills
        skill_gap_suggestions = missing_critical + [skill for skill in missing if skill not in critical_skills]
        if skill_gap_suggestions:
            st.subheader("💡 Skill Gap Suggestions")
            st.write(skill_gap_suggestions)

        # --- Top Keywords ---
        resume_counter = Counter(resume_words)
        st.subheader("Top Keywords in Resume")
        st.write(resume_counter.most_common(10))

        # --- Word Clouds ---
        display_wordcloud(resume_words, "Resume Word Cloud")
        display_wordcloud(jd_words, "JD Word Cloud")
        display_wordcloud(list(matched), "Matched Skills Word Cloud")

        # --- Recruiter Recommendation ---
        st.subheader("Recruiter Recommendation")
        if fit_score >= 80:
            st.success("✅ Highly Recommended")
        elif fit_score >= 50:
            st.info("⚡ Recommended with gaps")
        else:
            st.error("❌ Not suitable")

        # --- Generate PDF Report ---
        pdf_file = generate_pdf_report(resume_file.name, jd_file.name, fit_score, list(matched), list(missing), missing_critical, skill_gap_suggestions)
        st.download_button("📄 Download PDF Report", pdf_file, file_name="resume_fit_report.pdf", mime="application/pdf")

        st.info("All processing done locally. No AWS connection required.")
