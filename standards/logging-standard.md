# Logging standard

**Created:** 2026-05-16  
**Last reviewed:** 2026-10-27

Cause fields, verbosity, and redaction apply to frontend, backend, API, mobile, and smart-contract code. The Winston setup below is the Node API and Node backend binding. Terms: [`vocabulary-standard.md`](vocabulary-standard.md). One logger per app: [`coding-standard.md`](coding-standard.md). `LOG_LEVEL` resolution and the startup snapshot: [`configuration-standard.md`](configuration-standard.md). Funnel events that use this logger: [`funnel-standard.md`](funnel-standard.md). API error bodies are a different shape from the log `error` object: [`error-handling-standard.md`](error-handling-standard.md).

## SDK logger

`@example/auth-be` exports `logger.debug`, `logger.info`, `logger.warn`, `logger.error`, `logger.logWithContext`, `logger.errorWithContext`, `logger.warnWithContext`, `logger.infoWithContext`, `logger.debugWithContext`, plus `metric`, `logErrorWithMetrics`, and `createLogContext`.

It does not export `logger.event(...)` or `logger.formatError(...)`. Do not call them.

Node apps import that `logger`, build transports in app code, and call `logger.setLogger(customLogger)`. New code uses `logger.<level>WithContext(message, context, error?)`. Leave an existing `logger.info(message, meta)` call until that path is edited.

`debug` is diagnostics. `info` is expected lifecycle and successful operations. `warn` is recoverable or degraded. `error` is a failed operation, exception, or unavailable dependency. Message text is short (`Configuration validation passed`, `Request completed`). Put metadata in fields, not in a prefix such as `[MCP]`. No emojis.

Follow [`src/app.js`](../src/app.js). `LOG_LEVEL`, `LOKI_URL`, and related keys come from `config.get` only.

```javascript
const { logger } = require("@example/auth-be");
const winston = require("winston");
const LokiTransport = require("winston-loki");

const transports = [
  new winston.transports.Console({ format: winston.format.json(), level: logLevel }),
];
if (lokiUrl) {
  transports.push(new LokiTransport({ host: lokiUrl, json: true, level: logLevel }));
}

logger.setLogger(
  winston.createLogger({
    level: logLevel,
    format: winston.format.json(),
    transports,
  })
);

app.use((req, res, next) => {
  const start = Date.now();
  res.on("finish", () => {
    logger.infoWithContext("Request completed", {
      component: "API",
      requestId: req.requestId,
      method: req.method,
      path: req.originalUrl,
      statusCode: res.statusCode,
      duration: Date.now() - start,
    });
  });
  next();
});
```

`LOG_LEVEL` is `error`, `warn`, `info`, or `debug`. It is the maximum verbosity for console and Loki. **main** stays `info` unless that tier file sets another allowed level. Use `debug` for a short investigation, then revert. Do not branch logging on `process.env.NODE_ENV`. `LOKI_BASIC_AUTH` is never logged. Redaction for `debug` lines is the startup snapshot rule in [`configuration-standard.md`](configuration-standard.md#resolved-startup-snapshot-required).

## Other surfaces

| Surface | Logger | How to raise detail | `sourceId` |
| --- | --- | --- | --- |
| **API and Node backend** | SDK `logger` | `LOG_LEVEL` in configuration. **main** returns to `info` after the investigation | Module or component |
| **Frontend** | One app logger module | Public `LOG_LEVEL` in `.env.development` / `.env.main` (`debug` on development, `info` on main). Changing it is a config change, then a rebuild | Module or screen |
| **Mobile** | One app logger module | The same `LOG_LEVEL` values in the tier config file | Module or screen |
| **Smart contract** | Deploy log plus a chain event per state change. Revert text names the rule that failed | A verbosity flag in the tier deploy manifest. Revert reasons are present at every verbosity | Contract method |

No proven mobile or contract logger is referenced here. Follow the table and record the gap in the service `TODO.md`. Frontend removal of `console.*` dumps is in [`frontend-branch-env-migration.md`](frontend-branch-env-migration.md).

Runtime logs go through that surface logger. Early bootstrap may use one `console.*` line until the logger exists.

## Cause fields

Every structured line includes `component`. Request-scoped lines include `requestId`.

Every `warn` and `error` also includes:

| Field | Required value |
| --- | --- |
| `operation` | Logical action, `startup.validateConfig` style |
| `sourceId` | Caller, upstream, screen, or contract method. When the origin is the local module, use that module path or symbol |
| `result` | `success`, `failure`, `error`, or `source_error` |
| `resultText` or `error.message` | Short reason |

`failure` means the operation was rejected (invalid input, denied auth). `error` means this service faulted. `source_error` means an upstream dependency faulted, including a deadline expiry ([`coding-standard.md`](coding-standard.md#deadlines)). `success` on a warning means the action completed and still needs attention.

New `info` lines that record an outcome include `operation` and `result`. `Request completed` stays valid with `statusCode` and `duration`.

Existing `warn` and `error` sites that omit these fields are a gap. Fix the call site when you edit it, and record a repository-wide gap in the service `TODO.md`.

## Request logs

Emit one completion line per request with `component`, `requestId`, `method`, `path`, `statusCode`, and `duration`. Middleware and handlers keep the same `requestId`.

If another layer also logs that request (`PerformanceService`, SDK middleware), its message and `component` differ (`Request telemetry recorded`, `Trace started`, `Trace completed`). Metric lines from `logger.metric(...)` include `component`, `method`, path, status, and `requestId` when present. Instrumentation that is not the route handler sets `operation` to the instrumentation step. Public docs routes such as `/openapi.json` log as ordinary traffic.

## Error contract

```json
{
  "error": {
    "name": "ErrorName",
    "message": "Human readable message",
    "code": "OPTIONAL_MACHINE_CODE",
    "stack": "OPTIONAL_STACK_FOR_DEBUG"
  }
}
```

Always include `error.message`. Include `error.name` and `error.code` when the thrown value has them. Include `error.stack` only when the effective `LOG_LEVEL` and the sensitivity of the path justify it. Do not split the same failure across `errorMessage` and `errorCode`. Pass the `Error` as the third argument to `errorWithContext` / `logWithContext`, or build `{ name, message, code?, stack? }` at the call site.

## Redaction

Never log secrets, passwords, private keys, tokens, credentials, full auth headers, bearer tokens, or raw biometric payloads. Log presence or shape (`tokenPresent: true`, `[REDACTED]`). Prefer an allowlist over dumping an object.

## Review checklist

- Uses the surface logger (no routine runtime `console.*`).
- Verbosity comes from `LOG_LEVEL`.
- Structured lines include `component`. Request-scoped lines include `requestId`.
- `warn` and `error` include `operation`, `sourceId`, `result`, and `resultText` or `error.message`.
- Failures use the `error` object above.
- Secrets and biometric payloads stay out of the record.
