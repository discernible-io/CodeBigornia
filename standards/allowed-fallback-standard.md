# Allowed Fallback Standard

**Created:** 2026-05-16  
**Last reviewed:** 2026-10-27

Two fallbacks are allowed. Any other fallback is forbidden, including silent retries on an unrelated path and a second hidden way to get the same outcome. Fail and surface the error.

1. **Config fallback** — the resolution order in [`configuration-standard.md`](configuration-standard.md#priority-order-effective-value-per-key). Use `??` so `""`, `0`, and `false` are kept.
2. **RPC fallback** — one primary endpoint and one alternate. At most one is used for a call.

When a call takes the fallback, log what failed and what was used ([`logging-standard.md`](logging-standard.md#cause-fields)). A silent fallback is forbidden.

Inside one repository, one essential behavior has one implementation ([`coding-standard.md`](coding-standard.md#one-implementation)). Two mechanisms for one outcome are allowed only when this standard lists them and at most one runs in that context.
