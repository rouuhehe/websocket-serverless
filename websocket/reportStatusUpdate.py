import json
import boto3
import os
from websocket.helper_ws import get_connections_for_tenant, post_to_connection

def lambda_handler(event, context):
    print("EVENT RAW:", json.dumps(event))

    detail = event.get("detail", {})
    tenant_id = detail.get("tenant_id")
    order_id = detail.get("order_id")
    status = detail.get("status")

    if not tenant_id:
        return {
            "statusCode": 400,
            "body": "missing tenantId"
        }

    # Obtener conexiones
    connections = get_connections_for_tenant(tenant_id)

    endpoint = os.environ["WEBSOCKET_ENDPOINT"]

    payload = {
        "type": "ORDER_STATUS_UPDATE",
        "order_id": order_id,
        "status": status
    }

    sent = 0
    for cid in connections:
        ok = post_to_connection(endpoint, cid, payload)
        if ok:
            sent += 1

    return {
        "statusCode": 200,
        "body": json.dumps({"sent": sent})
    }
