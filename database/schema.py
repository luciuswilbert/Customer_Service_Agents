import boto3
import time
from botocore.exceptions import ClientError

def create_table_if_not_exists(dynamodb, table_name, key_schema, attribute_definitions):
    try:
        print(f"Creating table {table_name}...")
        table = dynamodb.create_table(
            TableName=table_name,
            KeySchema=key_schema,
            AttributeDefinitions=attribute_definitions,
            BillingMode='PAY_PER_REQUEST'
        )
        # Wait until the table exists.
        table.meta.client.get_waiter('table_exists').wait(TableName=table_name)
        print(f"Table {table_name} created successfully.")
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print(f"Table {table_name} already exists.")
        else:
            print(f"Unexpected error: {e}")

def create_all_tables():
    # Initialize a boto3 DynamoDB resource
    # Assumes AWS credentials are set up in the environment
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

    prefix = "CustomerServiceAgent_"

    tables = [
        {
            "TableName": f"{prefix}Customers",
            "KeySchema": [{'AttributeName': 'customer_id', 'KeyType': 'HASH'}],
            "AttributeDefinitions": [{'AttributeName': 'customer_id', 'AttributeType': 'S'}]
        },
        {
            "TableName": f"{prefix}VerificationSessions",
            "KeySchema": [{'AttributeName': 'verification_session_id', 'KeyType': 'HASH'}],
            "AttributeDefinitions": [{'AttributeName': 'verification_session_id', 'AttributeType': 'S'}]
        },
        {
            "TableName": f"{prefix}Orders",
            "KeySchema": [{'AttributeName': 'order_id', 'KeyType': 'HASH'}],
            "AttributeDefinitions": [{'AttributeName': 'order_id', 'AttributeType': 'S'}]
        },
        {
            "TableName": f"{prefix}SupportCases",
            "KeySchema": [{'AttributeName': 'case_id', 'KeyType': 'HASH'}],
            "AttributeDefinitions": [{'AttributeName': 'case_id', 'AttributeType': 'S'}]
        },
        {
            "TableName": f"{prefix}Escalations",
            "KeySchema": [{'AttributeName': 'escalation_id', 'KeyType': 'HASH'}],
            "AttributeDefinitions": [{'AttributeName': 'escalation_id', 'AttributeType': 'S'}]
        },
        {
            "TableName": f"{prefix}AuditLogs",
            "KeySchema": [{'AttributeName': 'log_id', 'KeyType': 'HASH'}],
            "AttributeDefinitions": [{'AttributeName': 'log_id', 'AttributeType': 'S'}]
        }
    ]

    for t in tables:
        create_table_if_not_exists(dynamodb, t["TableName"], t["KeySchema"], t["AttributeDefinitions"])

if __name__ == '__main__':
    print("Starting DynamoDB schema creation...")
    create_all_tables()
    print("Schema creation complete.")
