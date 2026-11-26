import os
from dotenv import load_dotenv
import boto3

load_dotenv(".env.silo")

senha = os.getenv("SILO_ROOT_USER")
print(senha)

client = boto3.client(
	"s3",
    endpoint_url="http://127.0.0.1:9000",
    aws_access_key_id=os.getenv("SILO_ROOT_USER"),
    aws_secret_access_key=os.getenv("SILO_ROOT_PASSWORD"),
    region_name="us-east-1",
)

response = client.list_buckets()

for bu in response["Buckets"]:
	print(f"-Buckets disponiveis {bu["Name"]}")