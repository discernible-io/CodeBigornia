# Error handling standard

**Created:** 2026-05-16  
**Last reviewed:** 2026-10-27

Contract for Node/Express HTTP API errors. **Reference:** `@example/auth-be` `errorResponse.sendError`. Example routes: [`src/app.js`](../src/app.js), [`src/protected/sample-portal.js`](../src/protected/sample-portal.js), [`src/protected/sample-admin.js`](../src/protected/sample-admin.js).

Field names are registered in [`vocabulary-standard.md`](vocabulary-standard.md). The log `error` object (`name`, `message`, `code`, `stack`) is a different shape; see [`logging-standard.md`](logging-standard.md#error-contract).

**Reference services (2026-10-22):** `sample-api`, `sample-portal`, and `sample-play-api` use `sendError()` on routes and global middleware. New API services use this contract from the first route. Browser SPAs and static sites are out of scope. A flat `{ "error": "..." }` string body, or ad hoc `res.status(...).json({ error, message?, requestId })`, is a gap.

## Response

```json
{
  "error": {
    "code": "HOLA_VALIDATION_FAILED",
    "message": "Token ID must be exactly 12 lowercase letters",
    "details": { "tokenId": "INVALID123" }
  },
  "requestId": "01HX9X0T9CS1EM0WQ7R6F5B2VY",
  "timestamp": "2026-04-15T08:21:45.000Z"
}
```

| Field | Rule |
| --- | --- |
| `error.code` | `SCREAMING_SNAKE_CASE` |
| `error.message` | What went wrong and why, not how to fix it |
| `error.details` | Omit unless it helps debug |
| `requestId` | ULID, always |
| `timestamp` | ISO 8601, always |

```javascript
const { sendError } = require("@example/auth-be").errorResponse;

router.get("/endpoint", (req, res) => {
  const requestId = req.requestId || ulid();
  if (!isValid) {
    return sendError(res, {
      statusCode: 400,
      requestId,
      code: "ERROR_CODE_NAME",
      message: "What went wrong and why",
    });
  }
  return res.status(200).json({ data, requestId });
});
```

Pass `details` on the same object when the caller needs it (`clientFee` / `serverFee` on `SIGNCLIENT_FEE_MISMATCH`).

## Error codes

### Authentication and authorization

| Code | Status | Meaning |
| --- | --- | --- |
| `UNAUTHORIZED` | 401 | Missing or invalid JWT |
| `FORBIDDEN` | 403 | Authenticated but lacks permission |
| `AUTH_SERVICE_UNAVAILABLE` | 503 | Authentication service unavailable |

### Token validation

| Code | Status | Meaning |
| --- | --- | --- |
| `INVALID_TOKEN_ID` | 400 | Token ID is not 12 lowercase letters |
| `TOKEN_NOT_FOUND` | 401 | Token does not exist on chain |
| `IDENTITY_NOT_FOUND` | 404 | HTTP identity not found |

### HOLA

| Code | Status | Meaning |
| --- | --- | --- |
| `HOLA_VALIDATION_FAILED` | 400 | Missing hola, envelope or shape, format, fields, checksum, token id, nonce hex, or length. See `error.details.reasonCode` |
| `HOLA_TIMESTAMP_INVALID` | 400 | HOLA line timestamp is not ISO-8601 or is outside the freshness window (`/api/testhola`). Use the ISO from `GET /api/holanonce16ts` for that line, not the login challenge `timestamp_iso` |
| `HOLA_SIGNATURE_INVALID` | 400 | HOLA line Ed25519 / base32 verification failed (`/api/testhola`) |
| `HOLA_RESPONSE_FAILED` | 400 | Server could not emit outbound test HOLA (`/api/testhola`) |

### Login (`POST /api/login`, HTTP 401 when failures are not silent)

| Code | Status | Meaning |
| --- | --- | --- |
| `LOGIN_CHALLENGE_TIMESTAMP_INVALID` | 401 | Login challenge Unix `timestamp` rejected. It must match the GET `/api/login/timestamp` pair used for signing |
| `LOGIN_BASE64URL_SIGNATURE_INVALID` | 401 | base64url signature did not verify over the UTF-8 payload (identifier + canonical `timestamp_iso` from that challenge) |

### Webhook, request, and service

| Code | Status | Meaning |
| --- | --- | --- |
| `WEBHOOK_SIGNATURE_INVALID` | 401 | Webhook Ed25519 signature did not verify |
| `INVALID_REQUEST` | 400 | Missing required parameter |
| `INVALID_PARAMETERS` | 400 | Parameter value out of range |
| `UNSUPPORTED_MEDIA_TYPE` | 415 | Content-Type is not `application/json` |
| `SERVICE_UNAVAILABLE` | 503 | Upstream unavailable |
| `AGENT_DISCOVERY_FAILED` | 500 | Failed to fetch the agent list |
| `LOGIN_FAILED` | 500 | Authentication service error |

## Silent login

`/api/login` honors `SECURITY_OPTIONS.SILENT_LOGIN_FAILURES`.

When it is `"true"`, guarded login failures return no error body. The server still records metrics and logs.

When it is `"false"`, those failures return a legacy flat payload, and only on this path:

```json
{
  "error": "LOGIN_PAYLOAD_DEPRECATED",
  "message": "Human-readable explanation",
  "requestId": "01HX9X0T9CS1EM0WQ7R6F5B2VY"
}
```
