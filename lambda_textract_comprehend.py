import json
import time
import boto3
import os
import uuid
from urllib.parse import unquote_plus

s3 = boto3.client('s3')
textract = boto3.client('textract')
comprehend = boto3.client('comprehend')
sagemaker_runtime = boto3.client('sagemaker-runtime')
dynamodb = boto3.resource('dynamodb')

RESULTS_TABLE = os.environ.get('RESULTS_TABLE', 'ResumeResults')
SAGEMAKER_ENDPOINT = os.environ.get('SAGEMAKER_ENDPOINT', 'resume-fit-endpoint')

SKILL_WHITELIST = [
    "python","java","c++","aws","aws cloud","sagemaker","docker","kubernetes","sql","ml","machine learning",
    "deep learning","nlp","javascript","react","node","tensorflow","pytorch","data analysis","excel"
]

def get_text_from_s3(bucket, key):
    resp = textract.start_document_text_detection(
        DocumentLocation={'S3Object': {'Bucket': bucket, 'Name': key}}
    )
    job_id = resp['JobId']
    for _ in range(30):
        status = textract.get_document_text_detection(JobId=job_id)
        if status['JobStatus'] in ('SUCCEEDED', 'FAILED'):
            break
        time.sleep(2)
    if status['JobStatus'] != 'SUCCEEDED':
        raise Exception("Textract job failed")
    text = []
    for block in status.get('Blocks', []):
        if block['BlockType']=='LINE':
            text.append(block['Text'])
    return "\n".join(text)

def extract_skills_with_comprehend(text):
    kp = []
    try:
        kpresp = comprehend.detect_key_phrases(Text=text, LanguageCode='en')
        kp = [p['Text'].lower() for p in kpresp.get('KeyPhrases', [])]
    except Exception as e:
        print("Comprehend error", e)
    found = set()
    for token in SKILL_WHITELIST:
        if token.lower() in text.lower():
            found.add(token.lower())
    found.update([p for p in kp if len(p.split())<=4])
    return list(found)

def call_sagemaker_for_score(resume_text, jd_text):
    payload = json.dumps({"resume_text": resume_text, "jd_text": jd_text})
    resp = sagemaker_runtime.invoke_endpoint(
        EndpointName=SAGEMAKER_ENDPOINT,
        ContentType='application/json',
        Body=payload
    )
    body = resp['Body'].read().decode('utf-8')
    return json.loads(body)

def write_result_to_dynamo(candidate_name, s3_key, jd_key, score_response):
    table = dynamodb.Table(RESULTS_TABLE)
    item = {
        'id': str(uuid.uuid4()),
        'candidate_name': candidate_name or 'Unknown',
        'resume_s3_key': s3_key,
        'jd_s3_key': jd_key,
        'score': score_response.get('score'),
        'matched_skills': score_response.get('matched_skills', []),
        'missing_skills': score_response.get('missing_skills', []),
        'raw': score_response
    }
    table.put_item(Item=item)
    return item

def lambda_handler(event, context):
    s3_record = event['Records'][0]['s3']
    bucket = s3_record['bucket']['name']
    key = unquote_plus(s3_record['object']['key'])
    job_desc_key = os.environ.get('DEFAULT_JD_KEY')
    resume_text = get_text_from_s3(bucket, key)
    resume_skills = extract_skills_with_comprehend(resume_text)
    jd_text = ""
    if job_desc_key:
        jd_obj = s3.get_object(Bucket=bucket, Key=job_desc_key)
        jd_text = jd_obj['Body'].read().decode('utf-8')
    else:
        jd_text = os.environ.get('SAMPLE_JD_TEXT', 'Looking for Python, AWS, ML engineer')
    score_response = call_sagemaker_for_score(resume_text, jd_text)
    item = write_result_to_dynamo(None, key, job_desc_key or 'inline', score_response)
    return {"status":"ok","dynamo_item":item}
