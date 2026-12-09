# CloudConfig REST API Guide

The CloudConfig API provides REST endpoints for creating, retrieving, updating, and deleting application configuration profiles.

**Base URL**

```text
https://api.cloudconfig.example.com/v1
```

---

## Authentication

All API requests require a bearer token in the `Authorization` header.

```http
Authorization: Bearer <access-token>
```

> **Security note:** Store tokens in environment variables or a secrets manager. Do not commit access tokens to source code, screenshots, or public repositories.

---

## Create a Configuration Profile

Creates a new configuration profile and validates mandatory fields before storing it.

```http
POST /configurations
```

### Request Headers

| Header | Required | Value |
|---|---|---|
| `Authorization` | Yes | `Bearer <access-token>` |
| `Content-Type` | Yes | `application/json` |

### Request Body Parameters

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Unique profile name (3 to 64 lowercase alphanumeric characters or hyphens). |
| `environment` | string | Yes | Target environment: `development`, `staging`, or `production`. |
| `serviceType` | string | Yes | Target service tier: `api-gateway`, `worker`, or `data-sync`. |
| `timeoutMs` | integer | No | Request timeout in milliseconds. Range: `100` to `30000`. Default: `5000`. |
| `retryPolicy` | object | No | Retry configuration containing `maxAttempts` (integer, `0` to `5`) and `backoffMs` (integer). |

### Example Request (`curl`)

```bash
curl -X POST "https://api.cloudconfig.example.com/v1/configurations" \
  -H "Authorization: Bearer $CLOUDCONFIG_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "prod-gateway-01",
    "environment": "production",
    "serviceType": "api-gateway",
    "timeoutMs": 3000,
    "retryPolicy": {
      "maxAttempts": 3,
      "backoffMs": 500
    }
  }'
```

### Example Request (Python)

```python
import os
import requests

url = "https://api.cloudconfig.example.com/v1/configurations"
headers = {
    "Authorization": f"Bearer {os.environ['CLOUDCONFIG_TOKEN']}",
    "Content-Type": "application/json",
}
payload = {
    "name": "prod-gateway-01",
    "environment": "production",
    "serviceType": "api-gateway",
    "timeoutMs": 3000,
    "retryPolicy": {"maxAttempts": 3, "backoffMs": 500},
}

response = requests.post(url, headers=headers, json=payload, timeout=10)
response.raise_for_status()
print(response.json())
```

### Example Response (`201 Created`)

```json
{
  "id": "cfg-12345",
  "name": "prod-gateway-01",
  "environment": "production",
  "serviceType": "api-gateway",
  "timeoutMs": 3000,
  "retryPolicy": {
    "maxAttempts": 3,
    "backoffMs": 500
  },
  "status": "active",
  "lastValidatedAt": "2026-10-14T09:15:00Z"
}
```

---

## Retrieve a Configuration Profile

Returns the full configuration object and validation status for a specific profile ID.

```http
GET /configurations/{configurationId}
```

### Path Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `configurationId` | string | Yes | Unique identifier of the configuration profile (for example, `cfg-12345`). |

### Example Request (`curl`)

```bash
curl -X GET "https://api.cloudconfig.example.com/v1/configurations/cfg-12345" \
  -H "Authorization: Bearer $CLOUDCONFIG_TOKEN"
```

### Example Request (Python)

```python
import os
import requests

configuration_id = "cfg-12345"
url = f"https://api.cloudconfig.example.com/v1/configurations/{configuration_id}"
headers = {"Authorization": f"Bearer {os.environ['CLOUDCONFIG_TOKEN']}"}

response = requests.get(url, headers=headers, timeout=10)
response.raise_for_status()
print(response.json())
```

### Example Response (`200 OK`)

```json
{
  "id": "cfg-12345",
  "name": "prod-gateway-01",
  "environment": "production",
  "serviceType": "api-gateway",
  "timeoutMs": 3000,
  "status": "active",
  "lastValidatedAt": "2026-10-14T09:15:00Z",
  "validationErrors": []
}
```

---

## Update a Configuration Profile

Updates one or more mutable fields on an existing configuration profile. Omitted fields remain unchanged.

```http
PATCH /configurations/{configurationId}
```

### Example Request (`curl`)

```bash
curl -X PATCH "https://api.cloudconfig.example.com/v1/configurations/cfg-12345" \
  -H "Authorization: Bearer $CLOUDCONFIG_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "timeoutMs": 4500
  }'
```

### Example Response (`200 OK`)

```json
{
  "id": "cfg-12345",
  "name": "prod-gateway-01",
  "timeoutMs": 4500,
  "status": "active",
  "lastValidatedAt": "2026-10-14T10:02:11Z"
}
```

---

## Delete a Configuration Profile

Permanently removes a configuration profile. Active profiles attached to a running workload cannot be deleted until detached.

```http
DELETE /configurations/{configurationId}
```

### Example Request (`curl`)

```bash
curl -X DELETE "https://api.cloudconfig.example.com/v1/configurations/cfg-12345" \
  -H "Authorization: Bearer $CLOUDCONFIG_TOKEN"
```

### Response

Returns `204 No Content` with an empty response body on success.

---

## HTTP Status Codes

| Code | Meaning | When It Occurs |
|---|---|---|
| `200` | OK | The `GET` or `PATCH` request succeeded. |
| `201` | Created | A new configuration profile was created. |
| `204` | No Content | The configuration profile was deleted. |
| `400` | Bad Request | Required fields are missing or fail schema validation. |
| `401` | Unauthorized | The bearer token is missing, malformed, or expired. |
| `404` | Not Found | No configuration profile matches the specified `configurationId`. |
| `409` | Conflict | A profile with the same `name` already exists, or the profile is still attached to a running service. |
| `500` | Internal Server Error | The server encountered an unexpected error. Retry with exponential backoff. |

---

## Error Handling

Failed requests return a JSON error payload containing a machine-readable `code`, human-readable `message`, and field-level `details` when validation fails.

```json
{
  "error": {
    "code": "INVALID_PARAMETER",
    "message": "Configuration validation failed.",
    "details": [
      {
        "field": "timeoutMs",
        "reason": "Value 45000 exceeds maximum allowed limit of 30000."
      }
    ]
  }
}
```

For `4xx` responses, fix the request payload or credentials before retrying. For `5xx` responses, retry using exponential backoff and include the `X-Request-Id` response header if opening a support ticket.
