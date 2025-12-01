from websocket.helper_ws import delete_connection

def lambda_handler(event, context):
    conn_id = event["requestContext"]["connectionId"]
    delete_connection(conn_id)
    return {"statusCode": 200, "body": "Disconnected"}
