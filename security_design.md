# Security design

- Treat all uploaded content and extracted text as untrusted.
- Parse files in a separate container with an internal-only Docker network.
- Do not execute uploaded files or embedded content.
- Enforce file size, extension, and PDF page limits.
- Use deterministic rules as indicators, not proof of maliciousness.
- Redact common sensitive patterns before any future external AI call.
- Keep vendor approval local and user-controlled.
- Do not automatically send email or initiate payments.
