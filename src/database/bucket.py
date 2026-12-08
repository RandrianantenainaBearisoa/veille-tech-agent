import os

import boto3
from botocore.client import BaseClient
from dotenv import load_dotenv

load_dotenv()
SUPABASE_S3_ENDPOINT = os.environ["SUPABASE_S3_ENDPOINT"]
SUPABASE_S3_REGION = os.environ["SUPABASE_S3_REGION"]
SUPABASE_S3_ACCESS_KEY_ID = os.environ["SUPABASE_S3_ACCESS_KEY_ID"]
SUPABASE_S3_SECRET_KEY = os.environ["SUPABASE_S3_SECRET_KEY"]
SUPABASE_S3_BUCKET_NAME = os.environ["SUPABASE_S3_BUCKET_NAME"]


def create_supabase_s3_client() -> BaseClient:
    return boto3.client(
        "s3",
        endpoint_url=SUPABASE_S3_ENDPOINT,
        region_name=SUPABASE_S3_REGION,
        aws_access_key_id=SUPABASE_S3_ACCESS_KEY_ID,
        aws_secret_access_key=SUPABASE_S3_SECRET_KEY,
    )
