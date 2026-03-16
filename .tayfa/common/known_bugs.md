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
