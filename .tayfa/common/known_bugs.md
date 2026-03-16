# Known Bugs & Lessons Learned

This file is auto-injected into every task prompt.
Agents MUST check this list before marking any task as done.
If you fixed a bug that is NOT listed here — **add it** following the format below.

---

## KB-001: Alembic Double Enum Creation (DuplicateObject)

**Symptom:** `psycopg2.errors.DuplicateObject: type "typename" already exists` during `alembic upgrade head`.

**Root Cause:** In Alembic migrations, if you explicitly call `sa.Enum(...).create(bind, checkfirst=True)` to create a PostgreSQL enum type, and then reference the same enum name in `op.create_table(...)` using `sa.Enum(*values, name='typename', ...)`, SQLAlchemy's `_on_table_create` event fires and tries to CREATE TYPE again — this time without `checkfirst=True` — causing a DuplicateObject error.

**Prevention:** In `op.create_table(...)` column definitions, use `postgresql.ENUM(name='typename', create_type=False)` instead of `sa.Enum(...)` when the type was already created explicitly above. This tells SQLAlchemy the type already exists and skips auto-creation.

```python
# WRONG — triggers double CREATE TYPE
sa.Column('col', sa.Enum(*VALUES, name='mytype', create_constraint=False), nullable=False)

# CORRECT — skips type creation since type was already created
from sqlalchemy.dialects import postgresql
sa.Column('col', postgresql.ENUM(*VALUES, name='mytype', create_type=False), nullable=False)
```

**Recurred:** 1 time / Sprint S005 (T030)

---

## KB-002: Frontend Pagination Params Mismatch (limit/offset vs page/page_size)

**Symptom:** Paginated API calls return page 1 data regardless of pagination state; page 2+ never loads. Backend ignores unknown `limit`/`offset` params and uses defaults.

**Root Cause:** Frontend `ops-api.ts` fetch functions used `limit` and `offset` query params, but the backend FastAPI endpoints expect `page` (1-based) and `page_size`. The backend silently ignores unrecognized query params and falls back to defaults (page=1).

**Prevention:** When adding new paginated fetch functions, always check the backend endpoint signature first. Use the `GridParams` interface and `buildGridQS()` helper from `ops-api.ts` which correctly maps to `page`, `page_size`, `sort_by`, `sort_dir`, `search`, `filters`.

```typescript
// WRONG — backend ignores these params
fetch(`${API_BASE}/ops/orders?fund_id=${fundId}&limit=${limit}&offset=${offset}`)

// CORRECT — matches backend GridRequest model
fetch(`${API_BASE}/ops/orders?fund_id=${fundId}&page=${page}&page_size=${pageSize}`)
```

**Recurred:** 1 time / Sprint S017 (T096) — affected fetchOrders, fetchLedgerEntries, fetchCorporateActions

---

<!--
FORMAT FOR NEW ENTRIES:

## KB-XXX: Short Title

**Symptom:** What the user sees
**Root Cause:** Why it happens
**Prevention:** Steps to avoid it
**Recurred:** How many times / which sprints

===

FUTURE SPECIALIZATION:
Currently this file is shared by ALL agents. In the future, it can be split
into role-specific files for teams with diverse specialists:
  - known_bugs.md              (shared, cross-role issues)
  - known_bugs_developer.md    (code-level patterns)
  - known_bugs_tester.md       (testing anti-patterns)
  - known_bugs_sql.md          (SQL-specific issues)
  - known_bugs_frontend.md     (UI/UX patterns)
The orchestrator (tasks.py) would then inject only the relevant file(s)
based on the agent's role.
-->
