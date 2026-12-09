# CloudConfig Troubleshooting Guide

Use these diagnostic playbooks to resolve common profile activation and API validation issues in CloudConfig Service 4.2.

---

## Service Profile Remains Stuck in `pending` State

### Symptom

After running `cloudconfig profile apply` or saving a profile in the web console, the profile status remains `pending` instead of transitioning to `active`.

### Common Causes

- A required dependency defined under `spec.dependencies` is unreachable or failing health checks.
- A mandatory configuration field failed server-side validation.
- The profile references an unsupported `serviceType` or out-of-range numeric parameter.

### Diagnosis and Resolution

1. Inspect the profile status and recent validation events:

   ```bash
   cloudconfig profile describe prod-gateway-01 -n production
   ```

   Look for the `Validation Errors` or `Events` section in the output:

   ```text
   Status:           pending
   Last Validated:   2026-10-14T09:18:42Z
   Validation Errors:
     - DEPENDENCY_UNAVAILABLE: auth-service failed health check (HTTP 503)
   ```

2. Check the health of any flagged dependent service:

   ```bash
   cloudconfig service health auth-service -n production
   ```

3. If a dependency is unhealthy, restore the dependent service (or set `required: false` only if the dependency is non-critical in your environment).
4. If the output flags a configuration error instead, run local schema validation against your manifest to locate the invalid field:

   ```bash
   cloudconfig profile validate -f prod-gateway-profile.yaml
   ```

5. Fix the reported fields and re-apply the profile:

   ```bash
   cloudconfig profile apply -f prod-gateway-profile.yaml
   ```

6. Verify that `Status` changes to `active`.

---

## API Returns `400 Bad Request` (`INVALID_PARAMETER`)

### Symptom

Calls to `POST /v1/configurations` or `PATCH /v1/configurations/{configurationId}` fail with HTTP `400` and error code `INVALID_PARAMETER`.

### Example Error Payload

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

### Resolution

1. Read the `error.details` array to identify the exact failing field and constraint.
2. Compare your payload against the allowed types and limits in the [REST API Guide](../api-documentation/REST-API-Guide.md).
3. Correct the payload and resend the request.

---

## Escalating an Unresolved Issue

If the issue persists after completing the steps above, collect the following diagnostic bundle before opening an engineering or support ticket:

- Profile ID or name and target namespace (for example, `prod-gateway-01` / `production`)
- Exact UTC timestamp of the failed activation or API call
- Full output of `cloudconfig profile describe <profile-name> -n <namespace>`
- `X-Request-Id` header value (for REST API failures)
- Recent controller logs from the failure window:

  ```bash
  cloudconfig logs --component profile-controller --since 15m
  ```

- Summary of troubleshooting steps already performed
