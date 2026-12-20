
import boto3

# AWS Region
AWS_REGION = "ap-southeast-2"

# Connect to DynamoDB
# Local: uses the medistock AWS profile
# EC2: automatically uses the attached IAM role
session = boto3.Session(region_name=AWS_REGION)

if session.get_credentials() is None:
    session = boto3.Session(
        profile_name="medistock",
        region_name=AWS_REGION
    )

dynamodb = session.resource("dynamodb")


# Existing MediStock inventory table
def get_inventory_table():
    return dynamodb.Table("MediStock_Inventory")


# Existing MediStock users table
def get_users_table():
    return dynamodb.Table("MediStock_Users")
