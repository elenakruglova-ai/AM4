# ZPIF Operations Registry — Full Catalog of Transaction Types
## Asset Management Company (UK) | ZPIF for Securities | Specdep: RBRU
### Regulatory basis: 577-P, 156-FZ, 39-FZ, 482-P, 115-FZ, 6292-U

> **Cross-references:**
> - `docs/architecture/business_processes.md` — 23 business processes
> - `docs/architecture/systems_and_integrations.md` — system schemas, especially SYS-04 ledger_entries
> - `docs/architecture/ai_agents.md` — AG-04, AG-05, AG-09
> - `amloom/src/domain/models.py` — current SQLAlchemy models (enums, tables)

---

## 1. INVESTMENT OPERATIONS (INV-OPS)

---

### INV-01: Buy Equity on MOEX (Покупка акций на MOEX)

**Description:** Purchase of equity securities on Moscow Exchange through a licensed broker on behalf of the ZPIF.

**Trigger:** AG-01 (Portfolio Manager) generates signal -> AG-02 (Risk Manager) pre-trade check -> AG-03 (Trader) executes on MOEX via FIX.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Trade date (T+0) | 06 Вложения в ЦБ (Securities Investments) | 30 Расчёты с брокером (Broker Settlements) | quantity x price | [577-P: to verify] |
| Settlement (T+2) | 30 Расчёты с брокером | 01 ДС на счёте фонда (Fund Cash) | quantity x price + commission | [577-P: to verify] |
| Broker commission | 26 Расходы на управление (Management Expenses) | 30 Расчёты с брокером | commission amount | [577-P: to verify] |

**NAV impact:** +Securities value, -Cash (net of commission)

**XBRL forms:** 0420501 (portfolio composition, monthly), 0420529 (transactions, quarterly)

**Compliance checks:**
- Pre-trade: investment declaration limits (asset class weight, issuer concentration per 156-FZ Art.17)
- Pre-trade: cash sufficiency check
- Post-trade: off-market price deviation check (>5% -> form 0420511 per 6292-U)

**Data flow:** AG-01 -> AG-02 (risk check) -> AG-03 (execute via FIX) -> AG-04 (book in ledger) -> RBRU (notify)

---

### INV-02: Sell Equity on MOEX (Продажа акций на MOEX)

**Description:** Sale of equity securities on Moscow Exchange. Realized P&L recognized using FIFO or weighted average cost method.

**Trigger:** AG-01 signal -> AG-02 pre-trade check -> AG-03 execution.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Trade date (T+0) | 30 Расчёты с брокером | 06 Вложения в ЦБ | quantity x avg_cost | [577-P: to verify] |
| Realized gain | 30 Расчёты с брокером | 32 Доходы от реализации ЦБ (Realized Gains) | gain amount | [577-P: to verify] |
| Realized loss | 33 Расходы от реализации ЦБ (Realized Losses) | 30 Расчёты с брокером | loss amount | [577-P: to verify] |
| Settlement (T+2) | 01 ДС на счёте фонда | 30 Расчёты с брокером | proceeds - commission | [577-P: to verify] |
| Broker commission | 26 Расходы на управление | 30 Расчёты с брокером | commission amount | [577-P: to verify] |

**NAV impact:** -Securities value, +Cash, +/-Realized P&L

**XBRL forms:** 0420501, 0420529

**Compliance checks:**
- Pre-trade: minimum holding period (if defined in PDU)
- Post-trade: off-market price deviation (>5% -> 0420511)

**Data flow:** AG-01 -> AG-02 -> AG-03 -> AG-04 -> RBRU

---

### INV-03: Buy Bond on MOEX (Покупка облигаций на MOEX)

**Description:** Purchase of bond securities including accrued coupon interest (NKD). Separate accounting for clean price and NKD.

**Trigger:** AG-01 -> AG-02 -> AG-03.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Trade date — clean price | 06 Вложения в ЦБ | 30 Расчёты с брокером | quantity x clean price | [577-P: to verify] |
| Trade date — NKD paid | 07 НКД уплаченный (NKD Paid) | 30 Расчёты с брокером | NKD amount | [577-P: to verify] |
| Settlement (T+1) | 30 Расчёты с брокером | 01 ДС на счёте фонда | total (clean + NKD + commission) | [577-P: to verify] |
| Broker commission | 26 Расходы на управление | 30 Расчёты с брокером | commission | [577-P: to verify] |

**NAV impact:** +Securities value, +NKD receivable, -Cash

**XBRL forms:** 0420501, 0420529

**Compliance checks:** Same as INV-01 plus NKD accuracy verification.

**Data flow:** AG-01 -> AG-02 -> AG-03 -> AG-04 -> RBRU

---

### INV-04: Sell Bond on MOEX (Продажа облигаций на MOEX)

**Description:** Sale of bond securities. Realized P&L recognized; NKD received is recorded as income.

**Trigger:** AG-01 -> AG-02 -> AG-03.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Trade date — clean price | 30 Расчёты с брокером | 06 Вложения в ЦБ | quantity x avg_cost | [577-P: to verify] |
| Trade date — NKD received | 30 Расчёты с брокером | 34 Доходы по купонам (Coupon Income) | NKD amount received | [577-P: to verify] |
| Realized gain/loss | Same logic as INV-02 | | | [577-P: to verify] |
| Settlement (T+1) | 01 ДС на счёте фонда | 30 Расчёты с брокером | proceeds - commission | [577-P: to verify] |

**NAV impact:** -Securities value, -NKD receivable, +Cash, +/-Realized P&L, +NKD income

**XBRL forms:** 0420501, 0420529

**Compliance checks:** Same as INV-02.

**Data flow:** AG-01 -> AG-02 -> AG-03 -> AG-04 -> RBRU

---

### INV-05: OTC Purchase (Внебиржевая покупка)

**Description:** Over-the-counter purchase of securities (outside MOEX exchange). Typically for illiquid instruments or block trades.

**Trigger:** AG-01 -> AG-02 (enhanced check for off-market) -> AG-03 (OTC execution).

**Accounting entries:** Same structure as INV-01/INV-03 depending on instrument type (equity/bond). Additional: off-market price justification record.

**NAV impact:** +Securities value, -Cash

**XBRL forms:** 0420501, 0420529, **0420511** (mandatory if price deviates >=5% from market, filed within 1 business day per 6292-U)

**Compliance checks:**
- Pre-trade: off-market price deviation check (6292-U, 482-P)
- Pre-trade: declaration limits
- Post-trade: 0420511 filing if >=5% deviation

**Data flow:** AG-01 -> AG-02 -> AG-03 -> AG-05 (price deviation check) -> AG-04 -> AG-06 (0420511 if triggered) -> RBRU

---

### INV-06: OTC Sale (Внебиржевая продажа)

**Description:** Over-the-counter sale of securities. Same compliance requirements as INV-05.

**Trigger:** AG-01 -> AG-02 -> AG-03.

**Accounting entries:** Same structure as INV-02/INV-04 with off-market price justification.

**NAV impact:** -Securities value, +Cash, +/-Realized P&L

**XBRL forms:** 0420501, 0420529, 0420511 (if >=5% price deviation)

**Compliance checks:** Same as INV-05.

**Data flow:** Same as INV-05.

---

### INV-07: Repo Open (Открытие сделки РЕПО)

**Description:** Opening leg of a repurchase agreement — temporary transfer of securities with obligation to repurchase. ZPIF sells securities with commitment to buy back.

**Trigger:** AG-01 -> AG-02 -> AG-03.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Repo open (sell leg) | 01 ДС на счёте фонда | 35 Обязательства по РЕПО (Repo Liabilities) | repo price x quantity | [577-P: to verify] |
| Securities remain on balance | No debit/credit — securities stay in account 06 | | (off-balance note) | [577-P: to verify] |

**NAV impact:** +Cash, +Liabilities (repo obligation). Net NAV impact: minimal (securities still belong to ZPIF).

**XBRL forms:** 0420501, 0420529

**Compliance checks:** Declaration limit on repo exposure; counterparty risk check.

**Data flow:** AG-01 -> AG-02 -> AG-03 -> AG-04 -> RBRU

---

### INV-08: Repo Close (Закрытие сделки РЕПО)

**Description:** Closing leg of repo — ZPIF repurchases securities, paying repo rate.

**Trigger:** Automatic on repo maturity date; AG-04 monitors.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Repo close (buy leg) | 35 Обязательства по РЕПО | 01 ДС на счёте фонда | repo price x quantity | [577-P: to verify] |
| Repo interest expense | 26 Расходы на управление | 01 ДС на счёте фонда | interest amount | [577-P: to verify] |

**NAV impact:** -Cash, -Liabilities, -Expense (repo interest)

**XBRL forms:** 0420501, 0420529

**Compliance checks:** Cash sufficiency for repo close.

**Data flow:** AG-04 (trigger on maturity) -> AG-03 (execute) -> AG-04 (book)

---

### INV-09: Bond Redemption at Maturity (Погашение облигации при наступлении срока)

**Description:** Automatic redemption of bond at par (nominal) value on maturity date. NSD processes; cash received.

**Trigger:** External event from NSD (maturity date reached); AG-04 processes.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Nominal received | 01 ДС на счёте фонда | 06 Вложения в ЦБ | quantity x nominal | [577-P: to verify] |
| Realized gain/loss | 32/33 Realized Gains/Losses | 06 Вложения в ЦБ | difference from avg cost | [577-P: to verify] |
| Final coupon (if any) | 01 ДС на счёте фонда | 34 Доходы по купонам | last coupon amount | [577-P: to verify] |

**NAV impact:** -Securities value, +Cash, +/-Realized P&L

**XBRL forms:** 0420501, 0420529

**Compliance checks:** Verify NSD settlement confirmation; reconcile with RBRU.

**Data flow:** NSD (maturity notification) -> AG-04 (book) -> RBRU (reconcile)

---

## 2. CORPORATE ACTIONS (CORP-ACT)

---

### CORP-01: Dividend Received — Equity (Получение дивидендов по акциям)

**Description:** Cash dividend received from equity holding. Tax (NDFL) may be withheld at source.

**Trigger:** External event from NSD Corporate Actions feed; AG-04 processes.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Dividend accrual (record date) | 08 Дебиторская задолженность (Receivables) | 31 Доходы по дивидендам (Dividend Income) | gross dividend | [577-P: to verify] |
| Cash receipt (payment date) | 01 ДС на счёте фонда | 08 Дебиторская задолженность | net dividend (after tax) | [577-P: to verify] |
| Tax withheld | 09 Расчёты по налогам (Tax Payable) | 08 Дебиторская задолженность | tax amount | [577-P: to verify] |

**Tax implications:** NDFL withheld at source by issuer's tax agent. ZPIF itself is not a taxpayer (pass-through); tax arises at unit holder level on unit redemption.

**NAV impact:** +Income, +Cash (net); tax withheld reduces cash received but recognized separately.

**XBRL forms:** 0420501, 0420503 (NAV detail), 0420505 (annual fees/income)

**Data flow:** NSD (CA feed) -> SYS-10 (Market Data) -> AG-04 (book) -> RBRU

---

### CORP-02: Coupon Received — Bond (Получение купона по облигациям)

**Description:** Periodic coupon payment received from bond holding. NKD accounting: offset previously accrued NKD.

**Trigger:** External event from NSD; coupon payment date.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Coupon accrual | 07 НКД начисленный (NKD Accrued) | 34 Доходы по купонам | coupon amount | [577-P: to verify] |
| Cash receipt | 01 ДС на счёте фонда | 07 НКД начисленный | coupon amount (net of tax) | [577-P: to verify] |
| Tax withheld (if applicable) | 09 Расчёты по налогам | 07 НКД начисленный | tax on coupon | [577-P: to verify] |

**Tax implications:** Similar to CORP-01. Some bonds (OFZ government bonds) may be tax-exempt.

**NAV impact:** +Cash, reversal of NKD accrual (net impact: +Income already recognized via daily NKD accrual).

**XBRL forms:** 0420501, 0420503, 0420505

**Data flow:** NSD -> AG-04 -> RBRU

---

### CORP-03: Bond Amortization Payment (Частичное погашение облигации)

**Description:** Partial repayment of bond nominal (amortization schedule). Reduces position nominal.

**Trigger:** NSD Corporate Actions feed; amortization date.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Amortization received | 01 ДС на счёте фонда | 06 Вложения в ЦБ | amortization amount per unit x quantity | [577-P: to verify] |

**NAV impact:** -Securities value (reduced nominal), +Cash. Net NAV neutral.

**XBRL forms:** 0420501, 0420529

**Data flow:** NSD -> AG-04 -> RBRU

---

### CORP-04: Stock Split / Reverse Split (Дробление / консолидация акций)

**Description:** Change in number of shares without change in total value. Adjusts quantity and avg_cost per share.

**Trigger:** NSD Corporate Actions feed; effective date.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Quantity adjustment | No monetary entry — adjustment to quantity and avg_cost in positions register | | 0 | [577-P: to verify] |

**NAV impact:** None (quantity * price per share = same total value).

**XBRL forms:** 0420501 (updated quantity)

**Data flow:** NSD -> AG-04 (adjust positions) -> RBRU (reconcile updated quantities)

---

### CORP-05: Conversion / Exchange Offer (Конвертация ЦБ)

**Description:** Conversion of one security into another (e.g., convertible bond into equity).

**Trigger:** NSD Corporate Actions feed; AG-04 processes with AG-01 advisory.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Derecognize old security | 06 Вложения в ЦБ (new) | 06 Вложения в ЦБ (old) | book value of old security | [577-P: to verify] |

**NAV impact:** Depends on conversion ratio and market prices. May generate unrealized gain/loss.

**XBRL forms:** 0420501, 0420529

**Data flow:** NSD -> AG-04 (derecognize old, recognize new) -> RBRU

---

### CORP-06: Buyback Offer (Оферта на выкуп)

**Description:** Issuer offers to repurchase shares. ZPIF may participate at AG-01 discretion.

**Trigger:** NSD Corporate Actions feed; AG-01 decides whether to tender.

**Accounting entries:** Same as INV-02 (Sell Equity) if ZPIF tenders shares.

**NAV impact:** Same as equity sale.

**XBRL forms:** 0420501, 0420529

**Data flow:** NSD -> AG-01 (decision) -> AG-02 -> AG-03 (tender) -> AG-04 (book as sale)

---

## 3. UNIT OPERATIONS (UNIT-OPS)

> **IMPORTANT per 156-FZ:** ZPIF units are NOT redeemable during fund life. Unit operations occur ONLY during formation and at fund termination.

---

### UNIT-01: ZPIF Formation — Cash Contribution (Формирование ЗПИФ — денежный вклад)

**Description:** Initial cash contribution by unit holders during ZPIF formation period (max 6 months per 156-FZ Art.22).

**Trigger:** AG-07 (Client Manager) processes subscription; AG-08 (Legal) prepares documents.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Cash receipt | 01 ДС на счёте фонда | 10 Расчёты с пайщиками (Settlements with Unit Holders) | subscription amount | [577-P: to verify] |
| Unit issuance | 10 Расчёты с пайщиками | 11 Паевой капитал (Unit Capital / NAV Equity) | subscription amount | [577-P: to verify] |

**NAV impact:** +Cash, +Equity (units outstanding increase). Initial NAV = total contributions.

**XBRL forms:** 0420504 (unit holder registry, monthly), 0420502 (NAV)

**Compliance checks:** KYC/AML (115-FZ) completed before acceptance; investment profile (482-P).

**Data flow:** Investor -> AG-07 (onboard) -> AG-05 (AML check) -> AG-08 (documents) -> AG-04 (book) -> Registrar (unit issuance) -> RBRU

---

### UNIT-02: ZPIF Formation — Securities Contribution (Формирование ЗПИФ — вклад ценными бумагами)

**Description:** Initial contribution of securities (in-kind) by unit holders during formation.

**Trigger:** AG-07 -> AG-01 (valuation) -> AG-04 (booking).

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Securities receipt | 06 Вложения в ЦБ | 10 Расчёты с пайщиками | market value at contribution date | [577-P: to verify] |
| Unit issuance | 10 Расчёты с пайщиками | 11 Паевой капитал | market value | [577-P: to verify] |

**NAV impact:** +Securities value, +Equity.

**XBRL forms:** 0420501, 0420504, 0420502

**Compliance checks:** Securities must be within investment declaration; independent valuation may be required.

**Data flow:** Investor -> AG-07 -> AG-01 (valuation) -> AG-05 (AML) -> AG-04 -> Registrar -> RBRU

---

### UNIT-03: Unit Redemption at Fund Termination (Погашение паёв при прекращении фонда)

**Description:** Mandatory redemption of all units when ZPIF terminates (end of trust period or by resolution per 156-FZ Art.25-26).

**Trigger:** Fund termination event; AG-04 + AG-08 process.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Liquidation of portfolio | 01 ДС на счёте фонда | 06 Вложения в ЦБ | liquidation proceeds | [577-P: to verify] |
| Payment to unit holders | 11 Паевой капитал | 01 ДС на счёте фонда | NAV per unit x units held | [577-P: to verify] |

**NAV impact:** Entire NAV distributed to unit holders. NAV -> 0.

**XBRL forms:** 0420504, 0420502, 0420528 (PDU change — fund termination)

**Compliance checks:** All liabilities settled before distribution; RBRU confirmation; registrar notification.

**Data flow:** AG-08 (termination docs) -> AG-04 (liquidation) -> AG-09 (tax) -> Registrar -> Unit Holders

---

### UNIT-04: Unit Transfer Between Holders (Передача паёв между пайщиками)

**Description:** Secondary transfer of ZPIF units between holders (via OTC or bilateral agreement). Does not affect fund NAV.

**Trigger:** AG-07 processes transfer request.

**Accounting entries:** No fund-level accounting entry (transfer is between unit holders, not fund operation). Registrar updates holder records.

**NAV impact:** None.

**XBRL forms:** 0420504 (updated registry)

**Data flow:** AG-07 -> AG-05 (AML check on transferee) -> Registrar (update) -> RBRU (notify)

---

## 4. FUND EXPENSES (EXP-OPS)

> Per 156-FZ Art.41: total fund expenses (excluding broker/exchange fees) shall not exceed limits set in PDU.

---

### EXP-01: UK Management Fee Accrual (Начисление вознаграждения УК)

**Description:** Daily accrual of management company fee as percentage of NAV (per PDU terms).

**Accrual method:** Daily (NAV x annual_rate / days_in_year). Payment: monthly or quarterly.

**Max % per PDU:** Typically 1-3% of NAV per annum (set in PDU).

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Daily accrual | 26 Расходы на управление (UK Fee) | 20 Задолженность по вознаграждению УК (UK Fee Payable) | daily_NAV x rate / 365 | [577-P: to verify] |
| Monthly/quarterly payment | 20 Задолженность по вознаграждению УК | 01 ДС на счёте фонда | accrued amount | [577-P: to verify] |

**NAV impact:** Reduces NAV daily (accrued liability increases).

**XBRL forms:** 0420505 (annual fee report), 0420503 (NAV detail)

**Data flow:** AG-04 (daily accrual) -> AG-09 (payment instruction) -> Bank -> RBRU

---

### EXP-02: Specdep (RBRU) Fee (Вознаграждение спецдепозитария)

**Description:** Fee paid to RBRU for depository control functions per 156-FZ Art.40.

**Accrual method:** Monthly, fixed amount or % of NAV.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Monthly accrual | 26 Расходы на управление (Specdep Fee) | 21 Задолженность РБРУ (RBRU Payable) | monthly fee | [577-P: to verify] |
| Payment | 21 Задолженность РБРУ | 01 ДС на счёте фонда | accrued amount | [577-P: to verify] |

**NAV impact:** Reduces NAV.

**XBRL forms:** 0420505

**Data flow:** RBRU (invoice) -> AG-04 (accrue) -> AG-09 (pay)

---

### EXP-03: Registrar Fee (Вознаграждение регистратора)

**Description:** Fee for maintaining unit holder registry (156-FZ Art.44).

**Accrual method:** Monthly, fixed or per-holder fee.

**Accounting entries:** Same structure as EXP-02 (different payable account).

**NAV impact:** Reduces NAV.

**XBRL forms:** 0420505

---

### EXP-04: Auditor Fee (Вознаграждение аудитора)

**Description:** Annual audit fee per 156-FZ Art.50.

**Accrual method:** Annual, may be accrued monthly (1/12 of annual fee).

**Accounting entries:** Same structure as EXP-02 (account 23 — Auditor Payable).

**NAV impact:** Reduces NAV.

**XBRL forms:** 0420505

---

### EXP-05: Broker Commission (Комиссия брокера)

**Description:** Per-trade commission charged by broker for executing trades on MOEX/OTC.

**Accrual method:** Per trade, immediately on execution.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Commission on trade | 26 Расходы на управление (Broker Commission) | 30 Расчёты с брокером | commission amount | [577-P: to verify] |

**NAV impact:** Reduces NAV (increases expenses).

**XBRL forms:** 0420505, 0420529

---

### EXP-06: Exchange Fee (Биржевой сбор)

**Description:** MOEX exchange fee per trade.

**Accrual method:** Per trade, immediately on execution.

**Accounting entries:** Same structure as EXP-05 (separate sub-account under 26).

**NAV impact:** Reduces NAV.

**XBRL forms:** 0420505, 0420529

---

### EXP-07: NSD Depository Fee (Комиссия НРД)

**Description:** Fee for depository services at NSD (custody, settlement).

**Accrual method:** Monthly.

**Accounting entries:** Same structure as EXP-02.

**NAV impact:** Reduces NAV.

**XBRL forms:** 0420505

---

### EXP-08: Appraiser Fee (Вознаграждение оценщика)

**Description:** Fee for independent appraiser services (if applicable for non-public securities).

**Accrual method:** Per event or annual.

**Accounting entries:** Same structure as EXP-04.

**NAV impact:** Reduces NAV.

**XBRL forms:** 0420505

---

## 5. CASH OPERATIONS (CASH-OPS)

---

### CASH-01: Cash Receipt to Fund Account (Поступление ДС на счёт фонда)

**Description:** Any cash inflow to the ZPIF bank account (settlement proceeds, contributions, dividends, coupons).

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Cash receipt | 01 ДС на счёте фонда | (depends on source: 30, 08, 10, etc.) | received amount | [577-P: to verify] |

**NAV impact:** +Cash.

**XBRL forms:** 0420503

---

### CASH-02: Cash Payment from Fund Account (Выплата ДС со счёта фонда)

**Description:** Any cash outflow from ZPIF (fee payments, settlement payments, redemptions).

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Cash payment | (depends on purpose: 20, 21, 30, etc.) | 01 ДС на счёте фонда | payment amount | [577-P: to verify] |

**NAV impact:** -Cash.

**XBRL forms:** 0420503

**Compliance checks:** 115-FZ mandatory control if cash transaction >600,000 RUB.

---

### CASH-03: FX Conversion (Конвертация валюты)

**Description:** Foreign exchange conversion if ZPIF holds multi-currency assets.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| FX conversion | 01 ДС на счёте фонда (target currency) | 01 ДС на счёте фонда (source currency) | converted amount at CBR rate | [577-P: to verify] |
| FX gain/loss | 36 Курсовые разницы (positive) / 37 Курсовые расходы (negative) | 01 ДС / (reverse) | FX difference | [577-P: to verify] |

**NAV impact:** +/-FX revaluation component.

**XBRL forms:** 0420503

---

### CASH-04: Bank Interest Income (Проценты по банковскому счёту)

**Description:** Interest earned on ZPIF's bank account balances.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Interest accrual | 08 Дебиторская задолженность | 38 Прочие доходы (Other Income) | accrued interest | [577-P: to verify] |
| Cash receipt | 01 ДС на счёте фонда | 08 Дебиторская задолженность | interest amount | [577-P: to verify] |

**NAV impact:** +Income, +Cash.

**XBRL forms:** 0420503

---

### CASH-05: Bank Fees (Банковские комиссии)

**Description:** Bank service charges on ZPIF account.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Bank fee charged | 26 Расходы на управление (Bank Fees) | 01 ДС на счёте фонда | fee amount | [577-P: to verify] |

**NAV impact:** Reduces NAV (-Cash, +Expense).

**XBRL forms:** 0420505

---

## 6. VALUATION OPERATIONS (VAL-OPS)

---

### VAL-01: Daily Mark-to-Market Revaluation (Ежедневная переоценка по рыночным ценам)

**Description:** End-of-day revaluation of all securities positions using MOEX/NSD valuation prices. Creates unrealized gain/loss entries.

**Trigger:** AG-04 (Back-Office) runs daily after market close (19:30 MSK).

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Unrealized gain (price increase) | 06 Вложения в ЦБ | 39 Переоценка ЦБ (Unrealized Revaluation Gains) | market_value_today - market_value_yesterday | [577-P: to verify] |
| Unrealized loss (price decrease) | 40 Отрицательная переоценка (Unrealized Revaluation Losses) | 06 Вложения в ЦБ | negative difference | [577-P: to verify] |

**NAV impact:** Directly changes securities market value component of NAV.

**XBRL forms:** 0420501, 0420502, 0420503

**Data flow:** SYS-10 (EOD prices) -> AG-04 (revalue) -> RBRU (reconcile positions_eod)

---

### VAL-02: NKD Accrual for Bonds (Начисление НКД по облигациям)

**Description:** Daily accrual of coupon income (NKD) for all bond positions. NKD increases daily until coupon payment date.

**Trigger:** AG-04 daily process.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| Daily NKD accrual | 07 НКД начисленный | 34 Доходы по купонам | daily NKD increment per bond x quantity | [577-P: to verify] |

**NAV impact:** +NKD receivable (included in gross assets).

**XBRL forms:** 0420501, 0420503

---

### VAL-03: Realized P&L on Sale (Признание реализованной прибыли/убытка)

**Description:** Calculation and recognition of realized profit or loss when securities are sold. Cost basis determined by FIFO or weighted average method (must be consistent and documented in accounting policy).

**Trigger:** On trade execution (INV-02, INV-04, INV-06).

**Accounting entries:** See INV-02 / INV-04 / INV-06 entries.

**NAV impact:** Converts unrealized P&L to realized; total NAV unchanged at moment of sale (market value already reflected).

**XBRL forms:** 0420529

---

### VAL-04: NAV Calculation (Расчёт стоимости чистых активов)

**Description:** Daily calculation of Net Asset Value per CBR methodology.

**Formula:**
```
NAV = Market Value of Securities (account 06)
    + Accrued NKD (account 07)
    + Cash (account 01)
    + Receivables (account 08)
    - Liabilities (accounts 20, 21, 22, 23, 24, 35)
    - Accrued Expenses (account 26 accrued)
```

**Unit Value = NAV / Units Outstanding**

**Trigger:** AG-04, daily after all revaluations complete.

**Accounting entries:** No separate entry — NAV is a calculated figure from all account balances.

**NAV impact:** This IS the NAV calculation.

**XBRL forms:** 0420502 (NAV, monthly, requires RBRU countersignature), 0420503 (NAV detail)

**Data flow:** AG-04 (calculate) -> RBRU (countersign via SFTP) -> AG-06 (XBRL forms) -> CMS (publish)

---

### VAL-05: FX Revaluation (Валютная переоценка)

**Description:** Revaluation of foreign currency positions and balances at CBR exchange rate.

**Trigger:** AG-04, daily or on FX rate change.

**Accounting entries:**

| Step | Debit | Credit | Amount | 577-P ref |
|------|-------|--------|--------|-----------|
| FX gain | 01 or 06 (foreign currency) | 36 Курсовые разницы (FX Gains) | positive FX difference | [577-P: to verify] |
| FX loss | 37 Курсовые расходы (FX Losses) | 01 or 06 (foreign currency) | negative FX difference | [577-P: to verify] |

**NAV impact:** +/- FX revaluation.

**XBRL forms:** 0420503

---

## 7. REGULATORY EVENTS (REG-EVT)

---

### REG-01: Investment Declaration Breach Detected (Обнаружение нарушения инвестиционной декларации)

**Description:** Post-trade detection that portfolio breaches investment declaration limits (asset class, issuer concentration, liquidity).

**Trigger:** AG-02 (Risk Manager) post-trade check or market movement.

**Action sequence:**
1. AG-02 generates risk.alert
2. AG-05 (Compliance) confirms breach
3. AG-01 generates correction trade plan within prescribed timeframe
4. If passive breach (due to price movement) — document and cure within PDU timeframe
5. If active breach (trade caused it) — immediate escalation to AG-00 and Human-in-the-Loop

**NAV impact:** None directly; may trigger forced trades.

**XBRL forms:** No specific form for breaches, but may affect 0420501 commentary.

**Regulatory basis:** 156-FZ Art.17

---

### REG-02: AML Suspicious Transaction (Подозрительная операция ПОД/ФТ)

**Description:** Transaction monitoring flags potential money laundering or terrorist financing.

**Trigger:** AG-05 (Compliance) AML monitoring engine.

**Action sequence:**
1. AG-05 generates alert
2. If confirmed suspicious — generate STR (ССО) for Rosfinmonitoring
3. Human-in-the-Loop signs ССО with qualified electronic signature
4. File via EGAIS within 3 business days (115-FZ Art.7.5)

**NAV impact:** None directly.

**XBRL forms:** None (reported to Rosfinmonitoring, not CBR).

**Regulatory basis:** 115-FZ Art.7.5

---

### REG-03: Mandatory Control Operation (Операция обязательного контроля)

**Description:** Operations that require mandatory notification to Rosfinmonitoring per 115-FZ Art.6:
- Cash transactions >= 600,000 RUB
- Real estate transactions >= 3,000,000 RUB
- Other operations per Art.6 list

**Trigger:** AG-05 (automatic threshold monitoring).

**Action sequence:**
1. AG-05 detects threshold breach
2. Generate SPVO (сообщение о подлежащей обязательному контролю операции)
3. File via EGAIS within 3 business days

**NAV impact:** None.

**Regulatory basis:** 115-FZ Art.6

---

### REG-04: CBR Notification Requirement (Уведомление ЦБ)

**Description:** Various events requiring notification to CBR:
- Change of CEO/Controller/Chief Accountant (798-P, 3 business days)
- Changes to PDU or Investment Declaration
- Extraordinary events (fund termination, etc.)

**Trigger:** AG-08 (Legal) monitors events.

**XBRL forms:** 0420528 (PDU changes, 1 business day)

**Regulatory basis:** 798-P, 156-FZ Art.17

---

### REG-05: Off-Market Transaction Price Deviation Report (Отчёт об отклонении цены внебиржевой сделки)

**Description:** When a trade is executed at a price deviating >=5% from market reference price, form 0420511 must be filed with CBR within 1 business day.

**Trigger:** AG-03 (price monitor) or AG-05 (post-trade check).

**Action sequence:**
1. AG-03/AG-05 detects >=5% deviation
2. AG-06 generates XBRL form 0420511
3. Human-in-the-Loop signs
4. Submit to CBR within 1 business day

**XBRL forms:** 0420511 (ad-hoc, 1 business day)

**Regulatory basis:** 6292-U, 482-P

---

## APPENDIX A: Chart of Accounts Extract for ZPIF (per 577-P)

| Account Code | Account Name (RUS) | Account Name (EN) | Type |
|-------------|-------------------|-------------------|------|
| 01 | Денежные средства на счёте фонда | Fund Cash Account | Asset |
| 02 | Денежные средства на транзитном счёте | Transit Cash Account | Asset |
| 06 | Вложения в ценные бумаги | Securities Investments | Asset |
| 07 | НКД начисленный (купонный доход) | Accrued Coupon Income (NKD) | Asset |
| 08 | Дебиторская задолженность | Receivables | Asset |
| 09 | Расчёты по налогам | Tax Settlements | Asset/Liability |
| 10 | Расчёты с пайщиками | Settlements with Unit Holders | Liability |
| 11 | Паевой капитал (СЧА) | Unit Capital (NAV Equity) | Equity |
| 20 | Задолженность по вознаграждению УК | UK Management Fee Payable | Liability |
| 21 | Задолженность по вознаграждению спецдепозитария | Specdep Fee Payable | Liability |
| 22 | Задолженность по вознаграждению регистратора | Registrar Fee Payable | Liability |
| 23 | Задолженность по вознаграждению аудитора | Auditor Fee Payable | Liability |
| 24 | Прочая кредиторская задолженность | Other Payables | Liability |
| 26 | Расходы на управление (общие) | Management Expenses (General) | Expense |
| 30 | Расчёты с брокером | Broker Settlements | Asset/Liability |
| 31 | Доходы по дивидендам | Dividend Income | Income |
| 32 | Доходы от реализации ЦБ | Realized Gains on Securities | Income |
| 33 | Расходы от реализации ЦБ (убытки) | Realized Losses on Securities | Expense |
| 34 | Доходы по купонам | Coupon Income | Income |
| 35 | Обязательства по РЕПО | Repo Liabilities | Liability |
| 36 | Положительные курсовые разницы | FX Gains | Income |
| 37 | Отрицательные курсовые разницы | FX Losses | Expense |
| 38 | Прочие доходы | Other Income | Income |
| 39 | Переоценка ЦБ (положительная) | Unrealized Revaluation Gains | Income |
| 40 | Переоценка ЦБ (отрицательная) | Unrealized Revaluation Losses | Expense |

> **Note:** Account codes above are illustrative internal codes aligned with 577-P principles. Exact 577-P account numbers should be verified against the full 577-P regulation text. The numbering follows a logical grouping for ZPIF operations.

---

## APPENDIX B: Enum Values for DB Schema

### B.1 `LedgerEntryType` enum (for ledger_entries.entry_type)

Currently `entry_type` is `String(50)` in models.py. Recommended: convert to `Enum`.

```python
class LedgerEntryType(str, enum.Enum):
    # Investment operations
    BUY_EQUITY = "BUY_EQUITY"
    SELL_EQUITY = "SELL_EQUITY"
    BUY_BOND = "BUY_BOND"
    SELL_BOND = "SELL_BOND"
    OTC_BUY = "OTC_BUY"
    OTC_SELL = "OTC_SELL"
    REPO_OPEN = "REPO_OPEN"
    REPO_CLOSE = "REPO_CLOSE"
    BOND_REDEMPTION = "BOND_REDEMPTION"
    # Corporate actions
    DIVIDEND_RECEIVED = "DIVIDEND_RECEIVED"
    COUPON_RECEIVED = "COUPON_RECEIVED"
    BOND_AMORTIZATION = "BOND_AMORTIZATION"
    STOCK_SPLIT = "STOCK_SPLIT"
    CONVERSION = "CONVERSION"
    # Unit operations
    UNIT_SUBSCRIPTION_CASH = "UNIT_SUBSCRIPTION_CASH"
    UNIT_SUBSCRIPTION_SECURITIES = "UNIT_SUBSCRIPTION_SECURITIES"
    UNIT_REDEMPTION = "UNIT_REDEMPTION"
    # Expenses
    FEE_ACCRUAL_UK = "FEE_ACCRUAL_UK"
    FEE_ACCRUAL_SPECDEP = "FEE_ACCRUAL_SPECDEP"
    FEE_ACCRUAL_REGISTRAR = "FEE_ACCRUAL_REGISTRAR"
    FEE_ACCRUAL_AUDITOR = "FEE_ACCRUAL_AUDITOR"
    FEE_PAYMENT = "FEE_PAYMENT"
    BROKER_COMMISSION = "BROKER_COMMISSION"
    EXCHANGE_FEE = "EXCHANGE_FEE"
    DEPOSITORY_FEE = "DEPOSITORY_FEE"
    # Cash operations
    CASH_RECEIPT = "CASH_RECEIPT"
    CASH_PAYMENT = "CASH_PAYMENT"
    FX_CONVERSION = "FX_CONVERSION"
    BANK_INTEREST = "BANK_INTEREST"
    BANK_FEE = "BANK_FEE"
    # Valuation
    MARK_TO_MARKET = "MARK_TO_MARKET"
    NKD_ACCRUAL = "NKD_ACCRUAL"
    FX_REVALUATION = "FX_REVALUATION"
    REALIZED_PNL = "REALIZED_PNL"
```

### B.2 `OrderType` enum (extend current)

Current values: `MARKET`, `LIMIT`. Recommended additions:

```python
class OrderType(str, enum.Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    # New values
    OTC = "OTC"           # Over-the-counter trade
    REPO = "REPO"         # Repurchase agreement
    REPO_CLOSE = "REPO_CLOSE"  # Repo closing leg
    BUYBACK = "BUYBACK"   # Buyback offer participation
```

### B.3 `OrderSide` enum (extend current)

Current values: `BUY`, `SELL`. Recommended additions:

```python
class OrderSide(str, enum.Enum):
    BUY = "BUY"
    SELL = "SELL"
    # New values
    REPO_SELL = "REPO_SELL"     # Repo opening (sell with buyback)
    REPO_BUY = "REPO_BUY"      # Repo closing (buyback)
    SUBSCRIBE = "SUBSCRIBE"     # Unit subscription (formation)
    REDEEM = "REDEEM"           # Unit redemption (termination)
```

### B.4 `CorporateActionType` enum (NEW)

```python
class CorporateActionType(str, enum.Enum):
    DIVIDEND_CASH = "DIVIDEND_CASH"
    DIVIDEND_STOCK = "DIVIDEND_STOCK"
    COUPON = "COUPON"
    BOND_MATURITY = "BOND_MATURITY"
    BOND_AMORTIZATION = "BOND_AMORTIZATION"
    STOCK_SPLIT = "STOCK_SPLIT"
    REVERSE_SPLIT = "REVERSE_SPLIT"
    CONVERSION = "CONVERSION"
    BUYBACK_OFFER = "BUYBACK_OFFER"
    MERGER = "MERGER"
    DELISTING = "DELISTING"
```

### B.5 `ExpenseType` enum (NEW)

```python
class ExpenseType(str, enum.Enum):
    UK_MANAGEMENT_FEE = "UK_MANAGEMENT_FEE"
    SPECDEP_FEE = "SPECDEP_FEE"
    REGISTRAR_FEE = "REGISTRAR_FEE"
    AUDITOR_FEE = "AUDITOR_FEE"
    BROKER_COMMISSION = "BROKER_COMMISSION"
    EXCHANGE_FEE = "EXCHANGE_FEE"
    NSD_DEPOSITORY_FEE = "NSD_DEPOSITORY_FEE"
    APPRAISER_FEE = "APPRAISER_FEE"
    BANK_FEE = "BANK_FEE"
    OTHER_EXPENSE = "OTHER_EXPENSE"
```

### B.6 `ValuationType` enum (NEW)

```python
class ValuationType(str, enum.Enum):
    MARK_TO_MARKET = "MARK_TO_MARKET"
    NKD_ACCRUAL = "NKD_ACCRUAL"
    FX_REVALUATION = "FX_REVALUATION"
    REALIZED_PNL_CALC = "REALIZED_PNL_CALC"
    NAV_CALCULATION = "NAV_CALCULATION"
```

---

## APPENDIX C: DB Schema Change Recommendations

Based on analysis of `amloom/src/domain/models.py`:

### C.1 Missing Tables

| Table | Purpose | Priority |
|-------|---------|----------|
| `corporate_actions` | Track CA events (dividends, coupons, splits, maturities) from NSD feed | HIGH |
| `expense_accruals` | Track daily fee accruals (UK, RBRU, registrar, auditor) with payment status | HIGH |
| `reconciliation_reports` | Store daily RBRU reconciliation results (match/break items) | HIGH |
| `fund_accounts` | Chart of accounts for ZPIF per 577-P (account code, name, type) | MEDIUM |
| `positions_eod` | End-of-day position snapshots with market prices (currently only `positions` exists without EOD separation) | HIGH |
| `fx_rates` | CBR exchange rates history for FX revaluation | LOW |
| `compliance_events` | Track compliance alerts, breaches, and regulatory filings | MEDIUM |
| `unit_transactions` | Track unit issuance/redemption/transfer events | MEDIUM |

### C.2 Missing Columns

| Table | Column | Type | Purpose |
|-------|--------|------|---------|
| `ledger_entries` | `value_date` | Date | Settlement date (distinct from entry_date = trade date) per 577-P |
| `ledger_entries` | `trade_reference` | String(100) | Link to originating order or corporate action |
| `ledger_entries` | `fund_id` | String(50) | Fund identifier (currently missing — required for multi-fund) |
| `orders` | `fix_order_id` | String(100) | FIX protocol order ID from broker |
| `orders` | `filled_at` | DateTime | Timestamp when order fully filled |
| `orders` | `execution_venue` | String(20) | MOEX / OTC / REPO |
| `nav_history` | `rbru_signature_ref` | String(255) | RBRU electronic signature reference |
| `positions` | `unrealized_pnl` | Numeric(20,2) | Unrealized profit/loss for the position |
| `positions` | `currency` | String(3) | Position currency |
| `unit_holders` | `kyc_status` | String(20) | KYC completion status |
| `unit_holders` | `aml_risk_level` | String(10) | AML risk scoring (LOW/MEDIUM/HIGH/PEP) |

### C.3 Missing Enums (convert from String)

| Current Field | Current Type | Recommended Type | Reason |
|--------------|-------------|------------------|--------|
| `ledger_entries.entry_type` | `String(50)` | `Enum(LedgerEntryType)` | Enforces valid operation types; prevents typos; enables type-safe queries |

### C.4 New Enum Definitions Needed

All enum definitions from Appendix B.4-B.6 should be added to `models.py`:
- `CorporateActionType` — for the new `corporate_actions` table
- `ExpenseType` — for the new `expense_accruals` table
- `ValuationType` — for valuation tracking

### C.5 Proposed New Table Schemas

```python
class CorporateAction(Base):
    __tablename__ = "corporate_actions"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    security_id: Mapped[int] = mapped_column(ForeignKey("securities.id"), nullable=False)
    action_type: Mapped[CorporateActionType] = mapped_column(
        Enum(CorporateActionType), nullable=False)
    record_date: Mapped[date] = mapped_column(Date, nullable=False)
    payment_date: Mapped[Optional[date]] = mapped_column(Date)
    amount_per_unit: Mapped[Optional[Decimal]] = mapped_column(Numeric(20, 6))
    ratio: Mapped[Optional[str]] = mapped_column(String(20))  # for splits: "2:1"
    source: Mapped[str] = mapped_column(String(50), default="NSD")
    processed: Mapped[bool] = mapped_column(Boolean, default=False)
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ExpenseAccrual(Base):
    __tablename__ = "expense_accruals"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    fund_id: Mapped[str] = mapped_column(String(50), nullable=False)
    expense_type: Mapped[ExpenseType] = mapped_column(
        Enum(ExpenseType), nullable=False)
    accrual_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(20, 2), nullable=False)
    nav_basis: Mapped[Decimal] = mapped_column(Numeric(20, 2), nullable=False)
    rate_bps: Mapped[Optional[int]] = mapped_column(Integer)  # rate in basis points
    paid: Mapped[bool] = mapped_column(Boolean, default=False)
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class ReconciliationReport(Base):
    __tablename__ = "reconciliation_reports"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    report_date: Mapped[date] = mapped_column(Date, nullable=False)
    fund_id: Mapped[str] = mapped_column(String(50), nullable=False)
    total_positions_uk: Mapped[int] = mapped_column(Integer, nullable=False)
    total_positions_rbru: Mapped[int] = mapped_column(Integer, nullable=False)
    matched: Mapped[int] = mapped_column(Integer, nullable=False)
    breaks: Mapped[int] = mapped_column(Integer, nullable=False)
    break_details: Mapped[Optional[dict]] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(String(20), nullable=False)  # MATCHED / BREAKS / PENDING
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
```

---

## SUMMARY: Operations Count

| Category | Code | Count | Operation IDs |
|----------|------|-------|---------------|
| Investment Operations | INV-OPS | 9 | INV-01 through INV-09 |
| Corporate Actions | CORP-ACT | 6 | CORP-01 through CORP-06 |
| Unit Operations | UNIT-OPS | 4 | UNIT-01 through UNIT-04 |
| Fund Expenses | EXP-OPS | 8 | EXP-01 through EXP-08 |
| Cash Operations | CASH-OPS | 5 | CASH-01 through CASH-05 |
| Valuation Operations | VAL-OPS | 5 | VAL-01 through VAL-05 |
| Regulatory Events | REG-EVT | 5 | REG-01 through REG-05 |
| **TOTAL** | | **42** | |

---

*Document created: 2026-03-16 | Version: 1.0 | Task: T028*
*Depends on: business_processes.md (T011), systems_and_integrations.md (T013), ai_agents.md (T012)*
*Input: amloom/src/domain/models.py (current schema)*
