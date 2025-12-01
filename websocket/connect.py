import os
from urllib.parse import urlparse, parse_qs
from websocket.helper_ws import save_connection

def lambda_handler(event, context):
    # event['requestContext']['connectionId']
    conn_id = event["requestContext"]["connectionId"]
    # extraer tenantId si tu front la pasa como querystring en la conexión: wss://.../?tenantId=abc
    qs = event.get("queryStringParameters") or {}
    tenant_id = qs.get("tenantId", "default")
    save_connection(conn_id, tenant_id)
    return {
        "statusCode": 200,
        "body": "Connected"
    }
