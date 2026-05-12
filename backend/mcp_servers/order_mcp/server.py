import boto3
from botocore.exceptions import ClientError
from mcp.server.fastmcp import FastMCP

# Initialize the FastMCP server
mcp = FastMCP("Customer Service Order MCP")

@mcp.tool()
def check_order_status(order_id: str) -> str:
    """
    Lookup the status of a customer's order using their order ID from DynamoDB.
    """
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    table = dynamodb.Table('CustomerServiceAgent_Orders')
    
    try:
        response = table.get_item(Key={'order_id': order_id})
        order = response.get('Item')
    except ClientError as e:
        return f"Error querying order {order_id}: {e}"
        
    if not order:
        return f"I'm sorry, but I couldn't find any information for order #{order_id}. Please check the order number and try again."
        
    status = order.get('order_status', 'Unknown')
    tracking = order.get('tracking_number', 'N/A')
    
    response_parts = [f"Order #{order_id} is currently marked as '{status}'."]
    
    if tracking and tracking != 'N/A':
        response_parts.append(f"The tracking number is {tracking}.")
        
    if status == 'Delivered':
        response_parts.append("It looks like this order has already been delivered.")
    elif status == 'Shipped':
        response_parts.append("It is currently in transit.")
        
    return " ".join(response_parts)

if __name__ == "__main__":
    # Binds to stdio for the client to connect
    mcp.run()
