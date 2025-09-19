import json
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)

SKILL_LIST = [
    "python","java","c++","aws","sagemaker","docker","kubernetes","sql","machine learning","deep learning",
    "nlp","pytorch","tensorflow","react","node","data analysis","excel"
]

def extract_skills(text):
    text_lower = text.lower()
    return [s for s in SKILL_LIST if s in text_lower]

def predict_fit(resume_text, jd_text):
    texts = [resume_text, jd_text]
    embeddings = model.encode(texts, convert_to_numpy=True)
    res_emb, jd_emb = embeddings[0].reshape(1,-1), embeddings[1].reshape(1,-1)
    sim = float(cosine_similarity(res_emb, jd_emb)[0][0])
    score = round(sim*100,2)
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)
    matched = list(set(resume_skills).intersection(set(jd_skills)))
    missing = [s for s in jd_skills if s not in resume_skills]
    return {
        "score": score,
        "similarity": sim,
        "matched_skills": matched,
        "missing_skills": missing,
        "resume_skills": resume_skills,
        "jd_skills": jd_skills
    }

def model_fn(model_dir):
    return model

def input_fn(request_body, request_content_type='application/json'):
    if request_content_type == 'application/json':
        return json.loads(request_body)
    raise ValueError("Unsupported content type: " + request_content_type)

def predict_fn(input_obj, model):
    return predict_fit(input_obj.get('resume_text',''), input_obj.get('jd_text',''))

def output_fn(prediction, response_content_type='application/json'):
    return json.dumps(prediction), response_content_type

if __name__ == "__main__":
    r = "I am a python developer experienced with AWS SageMaker, Docker and ML"
    j = "Looking for Python, AWS, SageMaker, and ML skills"
    print(json.dumps(predict_fit(r,j), indent=2))
