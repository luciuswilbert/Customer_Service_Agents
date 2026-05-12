import boto3
import time
from botocore.exceptions import ClientError
from datetime import datetime

def seed_orders():
    # Initialize a boto3 DynamoDB resource
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    table_name = "CustomerServiceAgent_Orders"
    
    print(f"Connecting to table {table_name}...")
    table = dynamodb.Table(table_name)
    
    # Dummy orders matching the test router input ("order #99283")
    orders = [
        {
            "order_id": "99283",
            "customer_id": "CUST-001",
            "order_status": "Shipped",
            "tracking_number": "1Z9999999999999999",
            "shipping_address_summary": "123 Main St, New York, NY 10001",
            "last_updated": datetime.utcnow().isoformat() + "Z"
        },
        {
            "order_id": "99284",
            "customer_id": "CUST-002",
            "order_status": "Processing",
            "tracking_number": "N/A",
            "shipping_address_summary": "456 Market St, San Francisco, CA 94104",
            "last_updated": datetime.utcnow().isoformat() + "Z"
        },
        {
            "order_id": "99285",
            "customer_id": "CUST-003",
            "order_status": "Delivered",
            "tracking_number": "1Z8888888888888888",
            "shipping_address_summary": "789 Pine Ln, Seattle, WA 98101",
            "last_updated": datetime.utcnow().isoformat() + "Z"
        }
    ]
    
    print("Inserting mock orders...")
    for order in orders:
        try:
            table.put_item(Item=order)
            print(f"Inserted order: {order['order_id']}")
        except ClientError as e:
            print(f"Failed to insert order {order['order_id']}: {e}")
            
    print("Seed complete.")

if __name__ == '__main__':
    seed_orders()
