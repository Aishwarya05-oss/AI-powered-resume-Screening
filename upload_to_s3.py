import boto3
import argparse
import os
import uuid

s3 = boto3.client('s3')
BUCKET = 'your-resume-bucket'  # <-- change

def upload_file(path, prefix='uploads/'):
    fname = os.path.basename(path)
    key = f"{prefix}{uuid.uuid4().hex}_{fname}"
    s3.upload_file(path, BUCKET, key)
    print("Uploaded:", key)
    return key

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('path')
    args = parser.parse_args()
    upload_file(args.path)
