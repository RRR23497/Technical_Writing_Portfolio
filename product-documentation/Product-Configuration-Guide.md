# CloudConfig Service Configuration Guide

Use this guide to define, validate, and activate a service profile in CloudConfig Service 4.2 using a declarative YAML manifest and the `cloudconfig` CLI.

---

## Prerequisites

Before you begin, confirm the following:

- You have the `config-admin` role assigned in your target namespace.
- `cloudconfig` CLI version `4.2.0` or later is installed and authenticated (`cloudconfig auth status`).
- Target dependent services (such as the policy engine or telemetry collector) are running and reachable from the cluster.

---

## Step 1: Define the Service Profile Manifest

Create a file named `prod-gateway-profile.yaml` with the required service parameters:

```yaml
apiVersion: cloudconfig.example.com/v1
kind: ServiceProfile
metadata:
  name: prod-gateway-01
  namespace: production
spec:
  serviceType: api-gateway
  timeoutMs: 3000
  retryPolicy:
    maxAttempts: 3
    backoffMs: 500
  dependencies:
    - name: auth-service
      required: true
    - name: metrics-collector
      required: false
```

### Key Configuration Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `metadata.name` | string | Yes | Unique profile identifier within the namespace. |
| `metadata.namespace` | string | Yes | Target deployment namespace (`development`, `staging`, or `production`). |
| `spec.serviceType` | string | Yes | Workload profile type: `api-gateway`, `worker`, or `data-sync`. |
| `spec.timeoutMs` | integer | No | Upstream request timeout in milliseconds (`100` to `30000`). Defaults to `5000`. |
| `spec.retryPolicy.maxAttempts` | integer | No | Maximum retry attempts on transient `5xx` errors (`0` to `5`). |
| `spec.dependencies[].required` | boolean | No | If `true`, activation fails when the dependency health check does not pass. |

---

## Step 2: Validate the Configuration

Run pre-activation validation to check schema compliance, allowed value ranges, and dependency reachability before applying the profile:

```bash
cloudconfig profile validate -f prod-gateway-profile.yaml
```

### Expected Output

```text
Validating prod-gateway-profile.yaml...
[PASS] Schema check (v1)
[PASS] Field constraints (timeoutMs=3000, maxAttempts=3)
[PASS] Required dependency reachable: auth-service
Validation succeeded with 0 errors.
```

If validation reports an error, update the flagged field in `prod-gateway-profile.yaml` and re-run the command until all checks pass.

---

## Step 3: Apply and Activate the Profile

Apply the validated manifest to create and activate the service profile:

```bash
cloudconfig profile apply -f prod-gateway-profile.yaml
```

*(Alternatively, in the web console, navigate to **Administration > Service Profiles > Import YAML**, upload `prod-gateway-profile.yaml`, select **Validate**, and click **Save and Activate**.)*

---

## Step 4: Verify Active Status

Confirm that the profile transitioned from `pending` to `active`:

```bash
cloudconfig profile describe prod-gateway-01 -n production
```

### Expected Output

```text
Name:             prod-gateway-01
Namespace:        production
Service Type:     api-gateway
Status:           active
Last Validated:   2026-10-14T09:15:00Z
Validation Errors: none
```

If the profile remains in the `pending` state for more than 60 seconds, see the [Troubleshooting Guide](../troubleshooting/Troubleshooting-Guide.md).
