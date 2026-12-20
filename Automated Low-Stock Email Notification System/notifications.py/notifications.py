import os
import boto3
from botocore.exceptions import ClientError

# AWS SNS configuration
AWS_REGION = "ap-southeast-2"

SNS_TOPIC_ARN = os.getenv(
    "SNS_TOPIC_ARN",
    "arn:aws:sns:ap-southeast-2:444301506626:MediStock-LowStock-Alerts"
)

# Connect to AWS SNS using the EC2 IAM Role
sns_client = boto3.client(
    "sns",
    region_name=AWS_REGION
)


def send_low_stock_alert(medicine_name, quantity, threshold):
    """
    Send an email notification when medicine stock is low.
    """

    subject = "MediStock - Low Stock Alert"

    message = f"""
    LOW STOCK ALERT!

    Medicine Name: {medicine_name}
    Available Quantity: {quantity}
    Minimum Stock Level: {threshold}

    Please arrange medicine restocking.

    - MediStock Inventory Management System
    """

    try:
        response = sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=subject,
            Message=message
        )

        print("Low stock notification sent successfully!")

        return response

    except ClientError as error:
        print("SNS notification failed:", error)
        return None
