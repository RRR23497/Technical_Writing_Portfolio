# Documentation Style Guide

This guide defines voice, structure, technical formatting, and editorial review standards for product and developer documentation.

---

## Voice and Tone

Use clear, concise, active, task-oriented language. Address the reader directly as "you."

**Prefer:**

> Select **Save** to create the service profile.

**Avoid:**

> You should now go ahead and click on the Save button so that the profile can be created.

---

## Headings and Scannability

Write headings that clearly describe the task or technical concept so both human readers and search systems can locate answers quickly.

**Prefer:**

```text
Configure a Service Profile
Resolve Pending Profile Activation
```

**Avoid:**

```text
Things to Know
Additional Information
```

- Maintain sequential heading levels (`H1` -> `H2` -> `H3`) without skipping levels.
- Keep paragraphs short (2 to 4 lines) and use tables for multi-attribute parameter references.

---

## Procedures and Lists

- Use **numbered lists** for sequential tasks where order matters.
- Use **bulleted lists** for unordered options, prerequisites, or itemized features.
- State prerequisites before Step 1 and include a verification step or expected output at the end of a procedure.

---

## UI Elements

Use **bold** formatting for visible interface labels and navigation paths:

- **Save**
- **Settings**
- **Administration > Service Profiles**

---

## Code, CLI, and API Formatting

- Use inline backticks for CLI commands, flags, API endpoints, JSON/YAML fields, HTTP status codes, environment variables, and file paths (for example, `POST /v1/configurations`, `timeoutMs`, `prod-gateway-profile.yaml`).
- Always add a language identifier to fenced code blocks (`bash`, `yaml`, `json`, `python`, `http`, or `text`).
- Break long `curl` or CLI commands across multiple lines with `\` so readers can inspect headers and flags cleanly.
- Include realistic request and response payloads alongside required types, defaults, and value limits.

---

## Security and Placeholders

- Use clearly marked placeholders (`<access-token>`, `<profile-name>`) or environment variables (`$CLOUDCONFIG_TOKEN`) in all commands and code snippets.
- Do not include real API keys, bearer tokens, passwords, customer identifiers, or restricted internal URLs in documentation or screenshots.

---

## Terminology

Use one term consistently for the same concept across all guides, API docs, and release notes.

For example, if the product defines **service profile**, do not alternate between:

- service profile
- service configuration
- service template

unless those terms refer to distinct product objects.

---

## Links

Use descriptive link text that tells the reader where the link leads.

- **Prefer:** See the [Troubleshooting Guide](../troubleshooting/Troubleshooting-Guide.md).
- **Avoid:** Click [here](../troubleshooting/Troubleshooting-Guide.md) for troubleshooting.

---

## Error Messages and Troubleshooting

Structure every troubleshooting entry around four elements:

1. **Symptom:** What the user observes (status, HTTP code, or log line).
2. **Common causes:** Why the failure occurs.
3. **Resolution:** Concrete diagnostic commands and corrective steps.
4. **Escalation bundle:** Specific IDs, timestamps, headers, or logs to collect if the issue persists.

---

## Editorial Review Checklist

Before merging or publishing documentation, verify:

- [ ] Technical behavior, CLI commands, and code snippets are verified against source material or testing
- [ ] Terminology and capitalization are consistent across related topics
- [ ] Prerequisites, permissions, and expected results are complete
- [ ] UI labels, code blocks, and placeholders follow formatting standards
- [ ] No credentials, secrets, or restricted internal references appear in examples
- [ ] Internal relative links and anchors resolve cleanly
- [ ] Technical (SME) review and editorial review are complete
