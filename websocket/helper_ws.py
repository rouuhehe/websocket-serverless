import boto3
import os
import json
from botocore.exceptions import ClientError

def get_table():
    table_name = os.environ.get("CONNECTIONS_TABLE")
    if not table_name:
        print("[ERROR] CONNECTIONS_TABLE no está definida")
        return None

    dynamodb = boto3.resource("dynamodb")
    try:
        tbl = dynamodb.Table(table_name)
        # Probar que existe
        tbl.load()
        return tbl
    except Exception as e:
        print(f"[ERROR] No se pudo cargar la tabla '{table_name}': {e}")
        return None

table = get_table()

def save_connection(connection_id, tenant_id):
    if not table:
        print("[ERROR] No hay tabla, no guardo la conexión")
        return

    try:
        table.put_item(Item={
            "connectionId": connection_id,
            "tenantId": tenant_id
        })
    except Exception as e:
        print(f"[ERROR] put_item falló: {e}")

def delete_connection(connection_id):
    if not table:
        return
    try:
        table.delete_item(Key={"connectionId": connection_id})
    except Exception as e:
        print(f"[ERROR] delete_item falló: {e}")

def get_connections_for_tenant(tenant_id):
    if not table:
        return []
    try:
        resp = table.scan(
            FilterExpression="tenantId = :t",
            ExpressionAttributeValues={":t": tenant_id}
        )
        return [item["connectionId"] for item in resp.get("Items", [])]
    except Exception as e:
        print(f"[ERROR] scan falló: {e}")
        return []

def post_to_connection(endpoint, connection_id, payload):
    api = boto3.client("apigatewaymanagementapi", endpoint_url=endpoint)
    try:
        api.post_to_connection(
            ConnectionId=connection_id,
            Data=json.dumps(payload).encode("utf-8")
        )
        return True
    except ClientError as e:
        print(f"[ERROR] post_to_connection falló: {e}")
        if e.response["Error"]["Code"] == "GoneException":
            delete_connection(connection_id)
        return False
