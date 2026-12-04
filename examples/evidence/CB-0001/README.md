# Evidence for CB-0001

> Illustrative example. `sample-api` does not exist. The target commit and the command output are invented. In a real audit, `check-output.txt` and `todo-row.md` are separate files beside this one.

Date: 2026-11-12

# Summary

The request process of `sample-api` starts the expired-hold sweep on a timer. The observation below shows it. No check for this rule exists, so the confirmed output is a `TODO.md` row that names the missing gate.

# Commits

- Target: `a1b2c3d` (invented)
- Standards: `1c6ed12`

# Check

- Kind: `search`
- Named by: none. `standards/coding-standard.md` § One-off work names no command. `standards/decisions/run-one-off-work-as-a-separate-process.md` names the review checklist under Consequences. `itemdb/notes/validation-model.md` lists no script, test, or CI job in the target for this rule.

# Commands executed

Run read-only from the workspace root against `src/`.

    rg -n 'setInterval\(|node-cron|node-schedule|cron\.schedule' src --glob '!**/*.test.js'
    rg -n 'listen\(' src
    rg -n -A4 '"scripts"' src/package.json

# Observed result

`check-output.txt`:

    $ rg -n 'setInterval\(|node-cron|node-schedule|cron\.schedule' src --glob '!**/*.test.js'
    src/app.js:41:setInterval(sweepExpiredHolds, config.get("HOLD_SWEEP_INTERVAL_MS"));

    $ rg -n 'listen\(' src
    src/app.js:38:const server = app.listen(config.get("PORT"));

    $ rg -n -A4 '"scripts"' src/package.json
    6:  "scripts": {
    7-    "start": "node src/app.js",
    8-    "test": "node --test"
    9-  },

# Conclusion

`CONFIRMED`.

- Confirms when: a scheduler call sits in a file reachable from the entry that calls `listen(`, and its callback is a service-wide job. Observed: `src/app.js:41`, in the file that calls `listen(` at line 38. `sweepExpiredHolds` takes no request.
- Rejects when: no scheduler call is reachable from that entry, or every match is scoped to one request. Not observed.

# Proposed TODO.md row

`todo-row.md`:

    - [ ] Run the expired-hold sweep as its own process. `src/app.js:41` starts `sweepExpiredHolds` on a timer in the process that serves requests (`standards/coding-standard.md` § One-off work). Missing gate: nothing fails CI when a request-process entry starts a timer. Until a gate exists, repeat the search in `itemdb/evidence/CB-0001/README.md`. (CB-0001, `coding/one-off-work:src/app.js#sweepExpiredHolds`)

# Files

- `README.md`
- `check-output.txt`
- `todo-row.md`

# Limitations

The search matches the scheduler names in the command. A scheduler started through another package would not match. The target was read, not run.
