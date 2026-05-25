# API Guidelines

## Versioning

APIs are versioned in the URL path: `/api/v1/`, `/api/v2/`. Breaking changes
require a new version.

## Rate Limiting

Default rate limit is 1000 requests per hour per API key. Higher limits available
on enterprise plans.

## Error Handling

Errors return standard HTTP status codes and a JSON body:
{"error": "description", "code": "ERROR_CODE"}
