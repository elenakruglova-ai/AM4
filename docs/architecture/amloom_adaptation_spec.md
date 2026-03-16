# AMLoom Adaptation Specification
## Mapping 11 AI Agents to Loom Framework — Agents, Tools, HiL, Kafka, Memory
### Source: ai_agents.md (T012), systems_and_integrations.md (T013), business_processes.md (T011), Loom codebase (amloom/)

> **Purpose:** Technical specification for adapting the Loom multi-agent framework to serve as the AI runtime for a securities ZPIF asset management company (UK). This document maps each of the 11 agents (AG-00..AG-10) to Loom's `AgentConfig` YAML format, specifies 8 new domain-specific tool factories, defines 4 HiL interface pages, and lays out Kafka integration and memory namespace strategies.

---

## 1. Agent Mapping Table

Each agent maps to a Loom `AgentConfig` persisted in `data/workspaces/{slug}/agent.yaml`. The system prompt is injected via `_build_system_prompt()` in `agent_runtime.py`. Tools are conditionally wired in `create_agent_graph()`.

| agent_id (slug) | Name | System Prompt Summary | tools[] | proactive | priority |
|---|---|---|---|---|---|
| `ag-00-supervisor` | Supervisor Agent | Meta-orchestrator. Monitors all 10 agents via heartbeat (30s), manages system modes (NORMAL/ALERT/HALT/EMERGENCY), resolves inter-agent conflicts, escalates to HiL. Logs every decision with timestamp + rationale per 577-P sec.1.7. | `ask_agent`, `event_publish`, `event_subscribe`, `memory_search`, `memory_save`, `hil_task_create`, `audit_log`, `show_chart`, `show_table`, `cron_create`, `cron_list` | **true** / `*/30 * * * * *` (heartbeat check every 30s) | **critical** |
| `ag-01-portfolio-mgr` | Portfolio Manager | Makes investment decisions for ZPIF within declaration limits. Analyzes market via MOEX ISS API, generates trade signals, creates investment orders with documented rationale. Operates during MOEX trading sessions (10:00-18:50 MSK). | `moex_market_data`, `memory_search`, `memory_save`, `kb_search`, `kb_read`, `event_publish`, `ask_agent`, `show_chart`, `show_table`, `compliance_check`, `nav_calculate` | **true** / `0 9 * * 1-5` (morning analysis), `0 17 * * 5` (Friday rebalance) | **high** |
| `ag-02-risk-mgr` | Risk Manager | Pre-trade and post-trade limit control. Absolute veto over AG-01 and AG-03 for hard limits (declaration breaches). Calculates VaR/CVaR daily, stress-tests weekly. Cannot be overridden by AG-00 on hard limits. | `compliance_check`, `moex_market_data`, `memory_search`, `memory_save`, `event_publish`, `event_subscribe`, `audit_log`, `show_chart`, `show_table` | **true** / `0 19 * * 1-5` (post-trade EOD check) | **critical** |
| `ag-03-trader` | Trader Agent | Executes approved orders on MOEX via FIX 4.4. Splits large orders (TWAP/VWAP). No investment decision authority. Triggers CPL-04 on price deviation >=5%. Records every trade per 577-P sec.2.1. | `moex_market_data`, `audit_log`, `event_publish`, `event_subscribe`, `compliance_check` | false | **critical** |
| `ag-04-back-office` | Back-Office Agent | Internal accounting per 577-P. Calculates daily NAV (market value - liabilities). Reconciles with RBRU daily. Manages unit holder sub-ledgers and fee accruals. 100% deterministic calculations (Decimal only). | `nav_calculate`, `audit_log`, `event_publish`, `event_subscribe`, `memory_save`, `hil_task_create`, `show_chart`, `show_table` | **true** / `30 19 * * 1-5` (EOD NAV calc at 19:30 MSK) | **critical** |
| `ag-05-compliance` | Compliance Officer | Real-time monitoring: declaration limits, AML/KYC (115-FZ), sanctions screening, information disclosure. Files STR to Rosfinmonitoring via EGAIS. Generates Form 0420511 for off-market transactions >5%. | `compliance_check`, `garant_search`, `audit_log`, `event_publish`, `event_subscribe`, `hil_task_create`, `memory_search`, `memory_save`, `kb_search`, `kb_read` | **true** / `0 8 * * 1-5` (daily sanctions list update) | **critical** |
| `ag-06-reporting` | Reporting Agent | Prepares and submits 15 XBRL forms to CBR per 6292-U. Validates control ratios before submission. Manages reporting calendar with deadlines. Requires KEP signature from HiL for submission. | `xbrl_report`, `nav_calculate`, `audit_log`, `event_publish`, `event_subscribe`, `hil_task_create`, `kep_sign_request`, `memory_search`, `show_table` | **true** / cron per reporting calendar (see ai_agents.md sec.2 form table) | **high** |
| `ag-07-client-mgr` | Client Manager | Onboards ZPIF unit holders: KYC/CDD, investment profile (482-P), document signing. Communicates with registrar (NRD). Routes high-risk AML clients to AG-05 for human approval. | `hil_task_create`, `event_publish`, `event_subscribe`, `audit_log`, `memory_search`, `memory_save`, `kb_search`, `show_form` | false | **medium** |
| `ag-08-legal` | Legal Agent | Prepares legal documents (PDU, contracts), manages KEP signing workflows. Monitors NPA changes via Garant API weekly. Notifies CBR on management changes (798-P sec.3.10, 3 business days). | `garant_search`, `kep_sign_request`, `hil_task_create`, `event_publish`, `event_subscribe`, `audit_log`, `memory_search`, `memory_save`, `kb_search`, `kb_read` | **true** / `0 10 * * 1` (weekly NPA monitoring) | **medium** |
| `ag-09-cfo` | CFO Agent | Accounting for the UK entity (not the fund) per 402-FZ/RSBU. Calculates own funds per 4373-U (MRSS >= 5M RUB). Critical alert if own funds < 6M RUB. Prepares tax returns for FTS. | `nav_calculate`, `audit_log`, `event_publish`, `event_subscribe`, `hil_task_create`, `memory_save`, `show_chart`, `show_table` | **true** / `0 20 * * 1-5` (daily accounting close) | **high** |
| `ag-10-infosec` | InfoSec Agent | Information security monitoring per 757-P. Incident detection/response (24h CBR notification). Access reviews monthly. Can block any agent upon compromise detection. | `audit_log`, `event_publish`, `event_subscribe`, `memory_search`, `memory_save`, `hil_task_create`, `show_table` | **true** / `0 0 1 * *` (monthly access review) | **critical** |

---

## 2. New Tool Factories

All tools follow the existing pattern in `amloom/src/runtime/tools.py`: a factory function `make_xxx_tool(manager, agent_slug)` returns a `@tool`-decorated closure. Each tool returns a string (JSON or Markdown).

### 2.1 `make_garant_search_tool`

```python
def make_garant_search_tool(agent_slug: str):
    """Factory: tool for searching NPA (normative legal acts) via Garant API."""

    @tool
    async def garant_search(query: str, doc_type: str = "", date_from: str = "") -> str:
        """Search Russian legal documents (NPA) via the Garant API.

        Use this to find regulatory acts, CBR instructions, federal laws relevant
        to asset management (156-FZ, 115-FZ, 577-P, etc.).

        Args:
            query: Search query (e.g., '156-FZ article 17 investment declaration')
            doc_type: Filter by document type: 'law', 'instruction', 'order' (optional)
            date_from: Only documents after this date, ISO format (optional)
        """
        # Implementation: calls garant_client/ REST wrapper
        # Returns: JSON { results: [{ doc_id, title, date, snippet, url }], total }
    return garant_search
```

**Output schema:** `{ "results": [{"doc_id": str, "title": str, "date": str, "snippet": str, "url": str}], "total": int }`
**Used by:** AG-05 (Compliance), AG-08 (Legal)

### 2.2 `make_moex_market_data_tool`

```python
def make_moex_market_data_tool(agent_slug: str):
    """Factory: tool for fetching MOEX ISS market data (quotes, order books, EOD)."""

    @tool
    async def moex_market_data(
        action: str, ticker: str = "", isin: str = "", date: str = ""
    ) -> str:
        """Fetch market data from MOEX ISS API.

        Args:
            action: 'quote' (last price), 'orderbook' (bid/ask), 'eod' (end-of-day),
                    'history' (OHLCV series), 'securities' (instrument search)
            ticker: MOEX ticker (e.g., 'SBER', 'OFZ26238')
            isin: ISIN code (alternative to ticker)
            date: Date for EOD/history, ISO format (optional, defaults to today)
        """
        # Implementation: async httpx calls to MOEX ISS REST API
        # Returns JSON with price data, order book levels, or OHLCV series
    return moex_market_data
```

**Output schema:** Varies by action. `quote`: `{"ticker": str, "last": float, "bid": float, "ask": float, "volume": int, "timestamp": str}`. `eod`: `{"ticker": str, "open": float, "high": float, "low": float, "close": float, "volume": int}`.
**Used by:** AG-01 (Portfolio Manager), AG-02 (Risk Manager), AG-03 (Trader)

### 2.3 `make_nav_calculate_tool`

```python
def make_nav_calculate_tool(agent_slug: str):
    """Factory: tool for calculating Net Asset Value (NAV) of the ZPIF."""

    @tool
    async def nav_calculate(
        as_of_date: str = "", include_breakdown: bool = True
    ) -> str:
        """Calculate ZPIF Net Asset Value (SCH) per CBR methodology.

        Formula: NAV = Sum(position_qty * market_price) - total_liabilities
        Uses Decimal arithmetic exclusively (no float) per 577-P.

        Args:
            as_of_date: Calculation date, ISO format (defaults to today)
            include_breakdown: Include per-position breakdown (default: true)
        """
        # Implementation: queries SYS-04 positions + SYS-10 EOD prices
        # Returns JSON with NAV, unit_value, gross_assets, liabilities, positions[]
    return nav_calculate
```

**Output schema:** `{"nav": str, "unit_value": str, "gross_assets": str, "liabilities": str, "units_outstanding": int, "as_of_date": str, "positions": [{"isin": str, "ticker": str, "qty": int, "price": str, "market_value": str, "weight_pct": str}]}`
**Used by:** AG-04 (Back-Office), AG-06 (Reporting), AG-09 (CFO), AG-01 (Portfolio Manager)

### 2.4 `make_compliance_check_tool`

```python
def make_compliance_check_tool(agent_slug: str):
    """Factory: tool for pre-trade and post-trade compliance checks."""

    @tool
    async def compliance_check(
        check_type: str,
        order_json: str = "",
        portfolio_date: str = "",
    ) -> str:
        """Run compliance check against investment declaration limits.

        Args:
            check_type: 'pre_trade' (before order), 'post_trade' (EOD portfolio),
                        'aml_screen' (client sanctions check), 'concentration' (issuer limits)
            order_json: For pre_trade: JSON with {ticker, side, quantity, price_limit}
            portfolio_date: For post_trade: date to check, ISO format
        """
        # Implementation: calls SYS-03 Risk Engine gRPC (pre_trade, <=100ms SLA)
        # or runs declaration limit rules engine
        # Returns: APPROVED/REJECTED with reason codes
    return compliance_check
```

**Output schema:** `{"result": "APPROVED"|"REJECTED", "reason_code": str, "reason_text": str, "limits_checked": [{"limit_name": str, "current_value": str, "max_value": str, "status": "ok"|"breach"|"warning"}], "checked_at": str}`
**Used by:** AG-02 (Risk Manager), AG-05 (Compliance), AG-01 (Portfolio Manager), AG-03 (Trader)

### 2.5 `make_audit_log_tool`

```python
def make_audit_log_tool(agent_slug: str):
    """Factory: tool for writing immutable audit events to PostgreSQL/Kafka."""

    @tool
    async def audit_log(
        event_type: str,
        decision_type: str,
        payload_json: str,
        regulatory_refs: str = "",
        human_review_required: bool = False,
    ) -> str:
        """Write an immutable audit log entry per 577-P sec.1.7 requirements.

        Every agent decision must be recorded with timestamp and rationale.
        Entries are written to both PostgreSQL (audit_events) and Kafka (audit.events).

        Args:
            event_type: e.g., 'ORDER_CREATED', 'NAV_CALCULATED', 'COMPLIANCE_CHECK'
            decision_type: e.g., 'INVESTMENT_ORDER', 'RISK_VETO', 'AML_ALERT'
            payload_json: JSON string with decision details and reasoning_trace
            regulatory_refs: Comma-separated regulatory references (e.g., '577-P sec.2.1, 156-FZ art.17')
            human_review_required: Flag if this decision needs HiL review
        """
        # Implementation: generates UUID v7, HMAC-SHA256 signature, writes to DB + Kafka
        # Returns: confirmation with event_id
    return audit_log
```

**Output schema:** `{"event_id": str, "timestamp": str, "agent_id": str, "status": "recorded", "signature": str}`
**Used by:** All agents (AG-00 through AG-10)

### 2.6 `make_kep_sign_request_tool`

```python
def make_kep_sign_request_tool(agent_slug: str):
    """Factory: tool for requesting KEP (qualified electronic signature) from a human."""

    @tool
    async def kep_sign_request(
        document_type: str,
        document_id: str,
        signer_role: str,
        deadline: str,
        document_summary: str = "",
    ) -> str:
        """Request KEP (qualified electronic signature) from an authorized person.

        Creates a signing task in the HiL interface. The human reviews the prepared
        document package and signs via CryptoPro HSM integration.

        Args:
            document_type: 'xbrl_report', 'str_report', 'pdu_change', 'cbr_notification',
                          'accounting_statement', 'contract'
            document_id: Reference ID of the document to sign
            signer_role: Required signer: 'ceo', 'controller', 'chief_accountant'
            deadline: Signing deadline, ISO datetime
            document_summary: Brief description of what is being signed
        """
        # Implementation: creates hil_task with type='kep_sign', publishes to human.escalation Kafka topic
        # Returns: task_id for tracking
    return kep_sign_request
```

**Output schema:** `{"task_id": str, "status": "pending_signature", "signer_role": str, "deadline": str, "document_type": str}`
**Used by:** AG-06 (Reporting), AG-08 (Legal), AG-05 (Compliance)

### 2.7 `make_hil_task_create_tool`

```python
def make_hil_task_create_tool(agent_slug: str):
    """Factory: tool for creating human-in-the-loop approval tasks."""

    @tool
    async def hil_task_create(
        task_type: str,
        title: str,
        description: str,
        urgency: str = "normal",
        options_json: str = '["approve", "reject"]',
        context_json: str = "{}",
        deadline: str = "",
    ) -> str:
        """Create an approval task for a human operator in the HiL inbox.

        Used for decisions requiring human judgment: high-risk AML clients,
        emergency system actions, regulatory escalations.

        Args:
            task_type: 'aml_review', 'order_approval', 'emergency_action',
                      'regulatory_escalation', 'data_correction'
            title: Short task title for the inbox
            description: Detailed context for the human reviewer
            urgency: 'critical' (push+SMS), 'high' (push), 'normal' (inbox only)
            options_json: JSON array of available actions (default: approve/reject)
            context_json: JSON with supporting data for the review
            deadline: Response deadline, ISO datetime (optional)
        """
        # Implementation: inserts into hil_tasks PostgreSQL table,
        # publishes to Kafka human.escalation topic, sends push/SMS for critical
        # Returns: task_id, expected response channel (callback event)
    return hil_task_create
```

**Output schema:** `{"task_id": str, "status": "pending", "callback_event": "hil.decision.{task_id}", "urgency": str, "created_at": str}`
**Used by:** AG-00, AG-04, AG-05, AG-06, AG-07, AG-08, AG-09, AG-10

### 2.8 `make_xbrl_report_tool`

```python
def make_xbrl_report_tool(agent_slug: str):
    """Factory: tool for generating and validating XBRL instance documents for CBR."""

    @tool
    async def xbrl_report(
        form_code: str,
        reporting_date: str,
        action: str = "generate",
        data_json: str = "{}",
    ) -> str:
        """Generate, validate, or check status of a CBR XBRL report.

        Supports all 15 applicable XBRL forms per 6292-U using taxonomy v7.1.

        Args:
            form_code: CBR form code (e.g., '0420501', '0420502', '0420514')
            reporting_date: Reporting period end date, ISO format
            action: 'generate' (create XBRL), 'validate' (check control ratios),
                    'status' (submission status), 'list_deadlines' (upcoming deadlines)
            data_json: Override data for generation (optional, auto-collected if empty)
        """
        # Implementation: calls SYS-06 XBRL Reporting Engine
        # generate: collects data from SYS-04/SYS-05, builds XBRL XML per taxonomy v7.1
        # validate: runs 6292-U control ratios (Перечень_КС_УК_АИФ.XLSX)
        # Returns: file_id for the generated XBRL, validation results, or deadline list
    return xbrl_report
```

**Output schema:** For `generate`: `{"file_id": str, "form_code": str, "reporting_date": str, "status": "generated"|"validation_failed", "validation_errors": [str]}`. For `validate`: `{"form_code": str, "control_ratios_passed": int, "control_ratios_failed": int, "errors": [{"ratio_code": str, "expected": str, "actual": str}]}`.
**Used by:** AG-06 (Reporting), AG-05 (Compliance, for Form 0420511)

---

## 3. HiL Interface Pages

These are Next.js pages added to `amloom/ui/src/app/`. They use the existing CopilotKit pattern for data display and add domain-specific components.

### 3.1 `/inbox/` — Pending Approvals Queue

**Purpose:** Central queue for all human-required actions: KEP signing, AML decisions, order approvals, emergency escalations.

**Wireframe:**
```
+------------------------------------------------------------------+
| INBOX                                          [Filter v] [Search]|
|------------------------------------------------------------------|
| URGENCY | TYPE          | TITLE               | AGENT  | DEADLINE|
|---------|---------------|----------------------|--------|---------|
| !! CRIT | KEP Sign      | XBRL 0420501 Mar-26 | AG-06  | 2h left |
| ! HIGH  | AML Review    | PEP client #4521     | AG-05  | 24h     |
|   NORM  | Order Approve | Buy SBER 1000@285.5  | AG-01  | EOD     |
|   NORM  | Data Correct  | RBRU recon break #12 | AG-04  | —       |
|------------------------------------------------------------------|
| [Expand] Task detail panel:                                       |
|   Agent rationale / Supporting documents / Approve / Reject / Defer|
|   KEP Sign button (CryptoPro HSM integration)                    |
+------------------------------------------------------------------+
```

**API Endpoints:**
- `GET /api/hil/tasks?status=pending&urgency=critical,high,normal` — list tasks
- `GET /api/hil/tasks/{task_id}` — task detail with context
- `POST /api/hil/tasks/{task_id}/decide` — submit decision `{action: "approve"|"reject"|"defer", comment: str}`
- `POST /api/hil/tasks/{task_id}/sign` — trigger KEP signing via HSM

**Data Flow:** Agent calls `hil_task_create` or `kep_sign_request` -> inserts into `hil_tasks` table -> publishes to `human.escalation` Kafka topic -> UI polls/SSE for new tasks -> human decides -> decision published to `hil.decision.{task_id}` event -> agent receives callback via EventBus subscription.

### 3.2 `/dashboard/` — System Health & Operations

**Purpose:** Real-time overview of system state, NAV chart, compliance status, reporting deadlines.

**Wireframe:**
```
+------------------------------------------------------------------+
| DASHBOARD                                    Mode: [NORMAL] green |
|------------------------------------------------------------------|
| AGENT STATUS (11 cards)                                           |
| [AG-00 OK] [AG-01 OK] [AG-02 OK] ... [AG-10 OK]                |
|  Last heartbeat: 12s ago    Last heartbeat: 5s ago               |
|------------------------------------------------------------------|
| NAV CHART (30 days)          | COMPLIANCE STATUS                 |
| [Line chart: NAV history]    | Declaration limits: ALL OK        |
| Current: 10,125,000 RUB      | AML alerts: 0 pending            |
| Unit value: 1,012.50 RUB     | Own funds (MRSS): 7.2M / 5M min |
|-------------------------------|-----------------------------------|
| REPORTING DEADLINES           | RECENT AUDIT EVENTS               |
| 0420501 Mar: 7 days left     | 15:23 AG-03 TRADE_EXECUTED SBER  |
| 0420502 Mar: 7 days left     | 15:20 AG-02 PRE_TRADE APPROVED   |
| 0420514 Mar: 7 days left     | 15:19 AG-01 SIGNAL_GENERATED     |
+------------------------------------------------------------------+
```

**API Endpoints:**
- `GET /api/dashboard/agents` — all agent statuses with last heartbeat
- `GET /api/dashboard/nav?days=30` — NAV history for chart
- `GET /api/dashboard/compliance` — current compliance status summary
- `GET /api/dashboard/reporting-calendar` — upcoming deadlines
- `GET /api/dashboard/audit-events?limit=20` — recent audit log entries
- `GET /api/dashboard/system-mode` — current mode (NORMAL/ALERT/HALT/EMERGENCY)

**Data Flow:** Polling every 5s for agent heartbeats, 60s for NAV/compliance, SSE for audit events and mode changes.

### 3.3 `/emergency/` — Emergency Controls

**Purpose:** Emergency operations: HALT trading, agent override, direct message to AG-00 Supervisor.

**Wireframe:**
```
+------------------------------------------------------------------+
| EMERGENCY CONTROLS                        Current Mode: [NORMAL]  |
|------------------------------------------------------------------|
| [!!!  HALT ALL TRADING  !!!]  <-- big red button                 |
| Stops AG-03, blocks AG-01/AG-02 from new orders                  |
| Requires confirmation dialog + reason text                        |
|------------------------------------------------------------------|
| AGENT OVERRIDE                                                    |
| [AG-01 v] [Force Stop] [Force Restart] [Send Message]            |
| Message to AG-00: [___________________________] [Send]            |
|------------------------------------------------------------------|
| MODE CONTROL                                                      |
| ( ) NORMAL  ( ) ALERT  ( ) HALT  ( ) MAINTENANCE                |
| [Apply Mode Change] (requires reason + confirmation)              |
|------------------------------------------------------------------|
| EMERGENCY LOG (last 50 events)                                    |
| 2026-03-16 14:00 Mode changed to NORMAL by CEO                   |
| 2026-03-15 16:30 HALT triggered: MOEX connectivity lost          |
+------------------------------------------------------------------+
```

**API Endpoints:**
- `POST /api/emergency/halt` — HALT trading `{reason: str, initiated_by: str}`
- `POST /api/emergency/mode` — change system mode `{mode: str, reason: str}`
- `POST /api/emergency/agent/{slug}/stop` — force-stop an agent
- `POST /api/emergency/agent/{slug}/restart` — force-restart an agent
- `POST /api/emergency/agent/ag-00-supervisor/message` — direct message to AG-00
- `GET /api/emergency/log?limit=50` — emergency action log

**Data Flow:** All actions require a confirmation dialog with reason text. Each action writes to audit log and sends push notification to all registered HiL users. Mode changes propagate via `system.mode_change` Kafka topic to all agents.

### 3.4 `/approvals/` — Approval History & Audit Trail

**Purpose:** Complete history of all HiL decisions with audit trail for regulatory inspections.

**Wireframe:**
```
+------------------------------------------------------------------+
| APPROVAL HISTORY                    [Date Range] [Type v] [Export]|
|------------------------------------------------------------------|
| DATE       | TYPE       | TITLE              | DECISION | BY     |
|------------|------------|---------------------|----------|--------|
| 2026-03-16 | KEP Sign   | XBRL 0420501 Feb   | SIGNED   | CEO    |
| 2026-03-15 | AML Review | Client #4521 PEP    | APPROVED | Ctrl   |
| 2026-03-14 | Order Appr | Sell OFZ26238 500   | REJECTED | CEO    |
|------------------------------------------------------------------|
| [Expand] Full audit trail:                                        |
|   Agent request timestamp / Agent rationale / Human decision time |
|   Decision comment / KEP signature reference / Regulatory basis   |
+------------------------------------------------------------------+
```

**API Endpoints:**
- `GET /api/hil/history?from=&to=&type=&page=&limit=` — paginated history
- `GET /api/hil/history/{task_id}/audit-trail` — full audit trail for one decision
- `GET /api/hil/history/export?format=csv&from=&to=` — export for regulators
- `GET /api/hil/stats?period=month` — decision statistics (avg response time, by type)

**Data Flow:** Reads from `hil_tasks` table (completed tasks) joined with `audit_events`. Export generates CSV/PDF suitable for CBR inspection per 577-P sec.1.8 (5-year retention).

---

## 4. Kafka Integration Plan

### 4.1 EventBus vs Kafka Decision Matrix

| Event Category | Transport | Rationale |
|---|---|---|
| Agent-to-agent tool calls (ask_agent) | **Loom EventBus** | Internal, low-latency, session-scoped |
| Agent heartbeats | **Loom EventBus** | Internal monitoring, no persistence needed beyond 1 day |
| Proactive scenario triggers (cron wakeups) | **Loom EventBus** | Internal scheduling, handled by APScheduler |
| HiL task notifications | **Loom EventBus** (Phase 1) -> **Kafka** (Phase 2) | Start simple, add Kafka for reliability when multiple HiL users connect |
| Trade confirmations | **Kafka** | Regulatory audit trail, 365-day retention, multiple consumers (AG-04, AG-05, SYS-12) |
| Compliance blocks | **Kafka** | Must survive restarts, regulatory evidence, multiple consumers |
| NAV daily publications | **Kafka** | Critical data, consumed by AG-06, AG-09, AG-05 for reporting |
| Audit events | **Kafka** | Immutable log, infinite retention, HMAC-signed, regulatory requirement |
| Risk alerts | **Kafka** | Critical, must not be lost, 90-day retention |
| Client onboarding events | **Kafka** | Regulatory audit trail (115-FZ), multi-consumer |
| InfoSec alerts | **Kafka** | Incident evidence for 757-P, 90-day retention |
| Human escalation | **Kafka** | Must survive restarts, 365-day retention |
| Reporting triggers | **Kafka** | Deadline-critical, audit trail needed |

### 4.2 Topic Naming Convention

```
{domain}.{entity}.{action}

Examples:
  trade.orders.approved        — approved orders ready for execution
  trade.confirmations.created  — new deal tickets
  compliance.blocks.created    — new compliance blocks
  nav.daily.calculated         — daily NAV published
  reporting.triggers.fired     — reporting deadline trigger
  human.escalation.created     — new HiL task
  human.decision.completed     — HiL decision made
  audit.events.recorded        — immutable audit entry
  system.heartbeat.ping        — agent heartbeat
  system.mode.changed          — system mode transition
  infosec.alerts.created       — security alert
```

### 4.3 Migration Path

**Phase 1 (MVP):** Use Loom EventBus for all inter-agent communication. EventBus already supports pub/sub with persistent subscriptions (see `event_bus_manager.py`). Audit events are written directly to PostgreSQL `audit_events` table.

**Phase 2 (Production):** Add Apache Kafka 3.6 (KRaft mode). Introduce a `KafkaAdapter` that:
1. Subscribes to Loom EventBus events matching a whitelist (trade.*, compliance.*, nav.*, audit.*, human.*)
2. Forwards them to corresponding Kafka topics with Avro/JSON Schema via Schema Registry
3. Maintains the EventBus for internal/non-critical events
4. Adds DLQ topics (`dlq.{domain}`) for failed processing

**Phase 3 (Full Kafka):** All critical-path events flow through Kafka. EventBus remains for UI-related events and low-latency agent-to-agent delegation.

---

## 5. Memory Namespaces (Neo4j/Graphiti)

Loom's memory system uses Graphiti + Neo4j knowledge graph with namespace isolation via `group_id`. The naming convention is `[a-zA-Z0-9_-]` only (no colons).

### 5.1 Per-Agent Namespaces

| Namespace (group_id) | Agent(s) | Content |
|---|---|---|
| `agent-ag-00-supervisor` | AG-00 | System mode history, escalation decisions, conflict resolution log |
| `agent-ag-01-portfolio-mgr` | AG-01 | Investment theses, signal history, rebalancing rationale, market insights |
| `agent-ag-02-risk-mgr` | AG-02 | Limit breach history, VaR trends, stress test results, veto decisions |
| `agent-ag-03-trader` | AG-03 | Execution patterns, slippage analysis, order routing preferences |
| `agent-ag-04-back-office` | AG-04 | Reconciliation patterns, RBRU break resolution history, NAV anomalies |
| `agent-ag-05-compliance` | AG-05 | AML case history, sanctions screening results, regulatory interpretation |
| `agent-ag-06-reporting` | AG-06 | Form submission history, validation error patterns, deadline tracking |
| `agent-ag-07-client-mgr` | AG-07 | Client interaction history, KYC renewal patterns |
| `agent-ag-08-legal` | AG-08 | NPA change log, document versions, KEP signing history |
| `agent-ag-09-cfo` | AG-09 | Own funds trend, tax filing history, accounting pattern recognition |
| `agent-ag-10-infosec` | AG-10 | Incident history, vulnerability trends, access review findings |

### 5.2 Shared Namespaces

| Namespace (group_id) | Readers | Writers | Content |
|---|---|---|---|
| `shared-regulatory` | All agents | AG-05, AG-08 | Regulatory knowledge: key provisions of 156-FZ, 115-FZ, 577-P, 482-P, 757-P, 6292-U. Interpretive notes. CBR clarifications. |
| `shared-market` | AG-01, AG-02, AG-03, AG-04 | AG-01, AG-04 | Market knowledge: instrument characteristics, sector analysis, historical patterns, corporate actions history |
| `shared-clients` | AG-05, AG-07, AG-08 | AG-07 | Client knowledge: anonymized patterns, risk profiles, onboarding lessons |
| `shared-operations` | All agents | AG-00, AG-04 | Operational knowledge: process patterns, error resolution playbooks, inter-system integration notes |

### 5.3 Ingestion Strategy for Regulatory Documents

Source material in `downloads/` folder (NPA texts, CBR instructions) is ingested into `shared-regulatory` namespace:

1. **Documents to ingest:** Full texts of 156-FZ, 39-FZ, 115-FZ, 152-FZ, 402-FZ, 577-P, 481-P, 482-P, 757-P, 6292-U, 4373-U
2. **Method:** Use Loom's Knowledge Base (RAG) system (`kb_manager.py`) with ChromaDB for vector storage. Create KB slug `regulatory-npa` with hybrid search (BM25 + vector).
3. **Chunking:** Split by article/paragraph boundaries (not fixed-size chunks) to preserve legal context. Each chunk retains metadata: `{law_id, article, paragraph, effective_date}`.
4. **Updates:** AG-08 Legal Agent runs weekly `garant_search` to detect NPA changes. New/amended texts are re-ingested via `kb_manager.index_documents()`.
5. **Access pattern:** Agents call `kb_search(query)` and `kb_read(doc_id)` to retrieve regulatory context, combined with `memory_search(query)` for interpretive notes and past decisions.

---

## 6. Sequence Diagrams (Mermaid)

### 6.1 Trading Flow: AG-01 -> AG-02 -> AG-03 -> HiL Approval -> MOEX

```mermaid
sequenceDiagram
    participant MKT as MOEX ISS API
    participant PM as AG-01 Portfolio Mgr
    participant RM as AG-02 Risk Mgr
    participant CPL as AG-05 Compliance
    participant HiL as Human-in-the-Loop
    participant TR as AG-03 Trader
    participant BO as AG-04 Back-Office
    participant LOG as Audit Log

    MKT->>PM: moex_market_data(action=quote)
    PM->>PM: Analyze signals (BP-INV-01)
    PM->>LOG: audit_log(SIGNAL_GENERATED)
    PM->>RM: event_publish(investment.signals, order_draft)
    RM->>RM: compliance_check(pre_trade, order)
    RM->>CPL: event_publish(compliance.check_request)
    CPL-->>RM: AML/sanctions: CLEAR
    alt Hard limits OK
        RM->>LOG: audit_log(PRE_TRADE_APPROVED)
        RM->>PM: APPROVED (via event callback)
        alt Order size > X% NAV (HiL required)
            PM->>HiL: hil_task_create(order_approval)
            HiL-->>PM: Decision: APPROVED
        end
        PM->>TR: event_publish(trade.orders.approved)
        TR->>MKT: FIX 4.4 Order via broker
        MKT-->>TR: Fill confirmation
        TR->>LOG: audit_log(TRADE_EXECUTED, 577-P sec.2.1)
        TR->>BO: event_publish(trade.confirmations.created)
        TR->>CPL: event_publish(trade.price_check)
        CPL->>CPL: Check price deviation >=5%
        BO->>BO: nav_calculate() + ledger entry
        BO->>LOG: audit_log(LEDGER_ENTRY, 577-P sec.2.1)
    else Hard limit breached
        RM->>LOG: audit_log(PRE_TRADE_REJECTED)
        RM->>PM: REJECTED (reason: declaration limit breach)
    end
```

### 6.2 EOD Reporting: AG-04 -> NAV Calc -> AG-06 -> XBRL -> RBRU

```mermaid
sequenceDiagram
    participant SCH as APScheduler (cron 19:30)
    participant BO as AG-04 Back-Office
    participant MKT as MOEX ISS API
    participant RBRU as RBRU Specdep
    participant RPT as AG-06 Reporting
    participant CFO as AG-09 CFO
    participant HiL as Human-in-the-Loop
    participant CBR as CBR Portal
    participant LOG as Audit Log

    SCH->>BO: cron trigger (19:30 MSK daily)
    BO->>MKT: moex_market_data(action=eod)
    MKT-->>BO: EOD prices
    BO->>BO: nav_calculate(as_of_date=today)
    BO->>LOG: audit_log(NAV_CALCULATED)
    BO->>RBRU: SFTP: position file (XML)
    RBRU-->>BO: SFTP: countersigned NAV confirmation
    BO->>BO: Reconciliation check (BP-OPS-03)
    alt Reconciliation OK
        BO->>RPT: event_publish(nav.daily.calculated)
        BO->>CFO: event_publish(nav.daily.calculated)
    else Reconciliation breaks
        BO->>LOG: audit_log(RECON_BREAK)
        BO->>HiL: hil_task_create(data_correction, urgency=high)
    end

    Note over RPT: On reporting deadline trigger
    SCH->>RPT: cron trigger (deadline - 3 days)
    RPT->>RPT: xbrl_report(form_code=0420501, action=generate)
    RPT->>RPT: xbrl_report(form_code=0420501, action=validate)
    alt Validation passed
        RPT->>HiL: kep_sign_request(xbrl_report, signer=ceo)
        HiL-->>RPT: KEP signature applied
        RPT->>CBR: Submit XBRL via Personal Account API
        CBR-->>RPT: Acceptance receipt
        RPT->>LOG: audit_log(XBRL_SUBMITTED)
    else Validation failed
        RPT->>HiL: hil_task_create(regulatory_escalation, urgency=critical)
    end
```

### 6.3 HiL Approval Flow: Agent -> hil_tasks -> UI Inbox -> Human -> Agent Callback

```mermaid
sequenceDiagram
    participant AGT as Any Agent
    participant DB as PostgreSQL (hil_tasks)
    participant EB as Loom EventBus
    participant UI as /inbox/ Page (Next.js)
    participant PUSH as Push/SMS Service
    participant HMN as Human Operator
    participant HSM as CryptoPro HSM
    participant LOG as Audit Log

    AGT->>AGT: hil_task_create(type, title, urgency)
    AGT->>DB: INSERT hil_tasks (status=pending)
    AGT->>EB: event_publish(human.escalation.created)
    alt urgency = critical
        EB->>PUSH: Send push notification + SMS
    else urgency = high
        EB->>PUSH: Send push notification
    end
    EB->>UI: SSE event -> new task badge

    HMN->>UI: Open /inbox/, view task list
    UI->>DB: GET /api/hil/tasks?status=pending
    HMN->>UI: Click task, review agent rationale
    UI->>DB: GET /api/hil/tasks/{id} (full context)

    alt Task requires KEP signature
        HMN->>UI: Click "Sign with KEP"
        UI->>HSM: Sign document (PKCS#11)
        HSM-->>UI: Signature bytes
        UI->>DB: POST /api/hil/tasks/{id}/sign
    else Task requires approval decision
        HMN->>UI: Click Approve/Reject + comment
        UI->>DB: POST /api/hil/tasks/{id}/decide
    end

    DB->>DB: UPDATE hil_tasks SET status=completed
    DB->>LOG: audit_log(HIL_DECISION)
    DB->>EB: event_publish(hil.decision.{task_id})
    EB->>AGT: Callback event received
    AGT->>AGT: Process decision, continue workflow
```

---

*Document created: 2026-03-16 | Version: 1.0 | Task: T021 — AMLoom Adaptation Spec*
*Depends on: docs/architecture/ai_agents.md (T012), docs/architecture/systems_and_integrations.md (T013), docs/architecture/business_processes.md (T011)*
*Loom framework studied: amloom/src/runtime/agent_runtime.py, tools.py, managers/agent_manager.py, proactive/, events/*
