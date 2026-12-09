# Release Notes: CloudConfig Service 4.2

**Release Date:** October 2026

Version 4.2 introduces pre-activation schema validation, richer status metadata in the Configuration API, and improved CLI diagnostics for troubleshooting profile activation failures.

---

## New Features

### Pre-Activation Schema and Dependency Validation
CloudConfig now validates mandatory fields, numeric limits (`timeoutMs`, `retryPolicy.maxAttempts`), and required service dependencies before activating a profile. Administrators can run `cloudconfig profile validate -f <file>` prior to deployment to catch configuration errors early.

### Extended Status Metadata in Configuration API
`GET /v1/configurations/{configurationId}` now returns two additional fields in the response body:
- `lastValidatedAt`: UTC timestamp of the most recent validation run.
- `validationErrors`: Array of field-level or dependency validation errors (empty when healthy).

---

## Improvements

- **Actionable API validation errors:** `400 Bad Request` responses now include a structured `error.details` array identifying the exact field name and failed constraint.
- **Faster profile filtering in the console:** Added environment and status filters to **Administration > Service Profiles** to locate `pending` profiles without scrolling across namespaces.
- **Structured CLI output:** `cloudconfig profile describe` now displays `Last Validated` timestamps and dependency health failures directly in the summary block.

---

## Fixed Issues

- Fixed an issue where service profiles could remain stuck in the `pending` state after a transient health-check failure cleared on a required dependency.
- Fixed an issue where `PATCH /v1/configurations/{configurationId}` returned an empty error message when `timeoutMs` exceeded `30000`.

---

## Upgrade and Compatibility Notes

- **CLI compatibility:** Upgrade `cloudconfig` CLI to `4.2.0` or later to use `cloudconfig profile validate`.
- **Backward compatibility:** Existing `v1` API clients continue to work without breaking changes. Clients that enforce strict JSON response schemas should allow the new `lastValidatedAt` and `validationErrors` fields.

---

## Related Documentation

- [Product Configuration Guide](../product-documentation/Product-Configuration-Guide.md)
- [CloudConfig REST API Guide](../api-documentation/REST-API-Guide.md)
- [Troubleshooting Guide](../troubleshooting/Troubleshooting-Guide.md)
