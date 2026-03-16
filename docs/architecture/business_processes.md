# Business Process Map — Asset Management Company (UK)
## ZPIF for Securities | OOO Form | Specdep: RBRU
### Source: 39-FZ, 156-FZ, 482-P, 577-P, 115-FZ, 6292-U, docs/uk_reporting_calendar.md

> 🔴 High = regulatory/fund breach risk | 🟡 Medium | 🟢 Low | **IT:** EMS=execution; OMS=order; PMS=portfolio; GRC=compliance

---
## GROUP 1: INVESTMENT PROCESSES

### BP-INV-01: Market Analysis & Signal Generation
| Field | Value |
|-------|-------|
| **Description** | Quantitative screening of securities universe; fundamental/technical analysis; generation of buy/sell signals for portfolio manager (AI agent) |
| **Inputs** | Market data feeds (prices, volumes, financials); investment declaration asset universe |
| **Outputs** | Ranked signal list; draft order list within declaration limits |
| **Frequency** | Intraday (continuous) |
| **Regulations** | 156-FZ Art.17 §1 sub.5–7 (investment declaration); 482-P Ch.3 (management rules) |
| **IT System** | PMS + quant analytics engine (Python/ML); market data feed (MOEX, NSD) |
| **Criticality** | 🟡 Medium |

### BP-INV-02: Investment Decision Making
| Field | Value |
|-------|-------|
| **Description** | Formal approval of trades: compliance check vs. investment declaration limits → authorized signature (AI + human sign-off where required) |
| **Inputs** | Signal list; current portfolio state; investment declaration limits; compliance pre-check result |
| **Outputs** | Approved investment order (приказ на сделку); trade rationale log |
| **Frequency** | Per trading session (daily on trading days) |
| **Regulations** | 482-P §3.1 (order allocation); 156-FZ Art.17 §1 sub.5–7 (declaration limits); 6292-U §6.11 (off-market threshold 5%) |
| **IT System** | OMS with compliance pre-check module; GRC for audit trail |
| **Criticality** | 🔴 High |

### BP-INV-03: Trade Execution
| Field | Value |
|-------|-------|
| **Description** | Routing approved orders to MOEX/OTC; broker interaction; order fill confirmation; post-trade allocation to ZPIF portfolio account |
| **Inputs** | Approved investment order; broker connection (FIX/API); portfolio cash balance |
| **Outputs** | Trade confirmation; deal ticket; internal accounting record (577-P) |
| **Frequency** | Per trading session |
| **Regulations** | 577-P §2.1–2.6 (trade recording); 482-P §3.1; 39-FZ Art.3 |
| **IT System** | EMS (execution management); FIX gateway to broker/MOEX; Internal ledger (577-P compliant) |
| **Criticality** | 🔴 High |

### BP-INV-04: Portfolio Rebalancing
| Field | Value |
|-------|-------|
| **Description** | Periodic review of portfolio drift vs. target allocation; generation and execution of rebalancing trades to restore declaration compliance |
| **Inputs** | Current holdings snapshot; target weights per investment declaration; NAV; market prices |
| **Outputs** | Rebalancing trade list; updated portfolio state; compliance confirmation |
| **Frequency** | Weekly (or triggered by drift threshold or declaration breach) |
| **Regulations** | 156-FZ Art.17 §1 sub.5–7; 6292-U §6.11 (off-market >5% trigger for 0420511) |
| **IT System** | PMS (rebalancing engine); OMS; internal accounting |
| **Criticality** | 🔴 High |

### BP-INV-05: Asset Universe Screening and Filtering
| Field | Value |
|-------|-------|
| **Description** | Continuous maintenance of the ZPIF investable universe: initial multi-criteria screening of all instruments, classification into Approved / Restricted lists, daily/weekly monitoring for disqualifying events (rating downgrade, delisting, sanctions), automatic exclusion with forced rebalancing trigger when a currently held asset fails screening |
| **Inputs** | Full instrument master (MOEX listing registry, NSD data); investment declaration (allowed asset classes, currencies, venues, rating floors, concentration limits); credit ratings feeds (Expert RA, ACRA, CBR list); MOEX listing status (delisting / suspension events); sanctions lists (Rosfinmonitoring, UN, OFAC); ADV data from SYS-10 Market Data Service |
| **Outputs** | Approved Universe list (instruments eligible for purchase by AG-01); Restricted/Excluded list (with exclusion reason and timestamp); daily diff report (newly added / removed); auto-exclusion alert → AG-01, AG-02; forced rebalancing trigger → BP-INV-04 (when excluded instrument is currently held) |
| **Frequency** | Initial screening: on instrument onboarding; Daily review: rating changes, delisting, sanctions additions; Weekly review: ADV recalculation, credit re-assessment |
| **Regulations** | 156-FZ Art.17 §1 sub.5–7 (investment declaration asset class and issuer restrictions); 156-FZ Art.17 §2 (prohibited investments for ZPIF); 482-P §3.1 (pre-trade compliance checks must use current approved list); 6292-U §6.11 (5% off-market threshold — universe controls prevent invalid trades) |
| **IT System** | SYS-01 PMS (`portfolio.universe` module — approved/restricted lists); SYS-03 Risk Engine (declaration limit rules); SYS-07 AML/KYC (sanctions feed for AG-05); SYS-10 Market Data (ADV, listing status, prices); Kafka topic: `universe.changes` (exclusion alerts) |
| **Criticality** | 🔴 High |

**Screening criteria matrix:**
| Criterion | Source | Check Frequency | Exclusion Trigger |
|-----------|--------|-----------------|-------------------|
| Asset class in declaration | Investment Declaration | On change | Not in allowed list |
| Currency allowed | Investment Declaration | On change | Not in allowed currencies |
| Exchange listing (MOEX/allowed venue) | MOEX Listing Registry | Daily | Delisting / trading suspension |
| Credit rating ≥ floor | Expert RA / ACRA / CBR | Daily | Downgrade below min rating |
| Liquidity: ADV ≥ threshold | MOEX market data | Weekly | ADV < minimum (days to exit >5) |
| Not in sanctioned entities | Rosfinmonitoring / OFAC / UN | Daily (real-time via AG-05) | Added to any sanctions list |
| Issuer concentration ≤ max % | Current portfolio + Declaration | Daily | Would breach issuer limit at full weight |

**Auto-exclusion workflow:**
```
Event detected (rating downgrade / delisting / sanctions hit)
  → AG-05 (if sanctions) or AG-02 (if rating/listing) publishes to topic: universe.changes
  → SYS-01 PMS updates Restricted list (reason, timestamp, source)
  → If instrument currently held in portfolio:
      → Alert to AG-01: "EXCLUDED_INSTRUMENT_HELD: {isin}"
      → AG-02 blocks new purchases of excluded instrument (pre-trade filter updated)
      → AG-01 generates forced sell order → BP-INV-04 triggered
      → AG-05 logs exclusion event (audit trail, 577-P §1.7)
  → If not currently held: no rebalancing needed; blocked from future purchase
```

---
## GROUP 2: OPERATIONS

### BP-OPS-01: Internal Accounting (577-P)
| Field | Value |
|-------|-------|
| **Description** | Maintenance of internal accounts per 577-P: recording all transactions, operations with client assets (incl. corporate actions); client sub-ledgers; client statements |
| **Inputs** | Trade confirmations; cash movements; corporate actions; RBRU daily file |
| **Outputs** | Internal ledger records; daily position report; client statement (per 482-P Ch.4) |
| **Frequency** | Daily (records entered on trade date per 577-P §1.7) |
| **Regulations** | 577-P §1.1–1.9; §2.1 (trades); §3.1 (asset ops); §4.1–4.2 (reglament); 402-FZ Art.9 |
| **IT System** | Internal accounting system (577-P §4.1 Reglamant); must support ZPIF sub-ledger per unit |
| **Criticality** | 🔴 High |

### BP-OPS-02: NAV Calculation
| Field | Value |
|-------|-------|
| **Description** | Daily calculation of ZPIF net asset value: market value of assets minus liabilities; per CBR methodology; RBRU countersignature required |
| **Inputs** | End-of-day prices (MOEX/NSD valuation prices); full portfolio holdings; accrued fees; FX rates |
| **Outputs** | NAV figure (Стоимость чистых активов); unit value; RBRU-countersigned confirmation; feeds Forms 0420502, 0420503 |
| **Frequency** | Daily (156-FZ Art.37; CBR NAV methodology regulation) |
| **Regulations** | 156-FZ Art.37; 6292-U §6.2 (Form 0420502 — 10 bd after month end); RBRU specdep confirmation required |
| **IT System** | PMS/NAV engine; RBRU data exchange (SFTP/API); XBRL reporting tool |
| **Criticality** | 🔴 High |

### BP-OPS-03: RBRU Daily Reconciliation
| Field | Value |
|-------|-------|
| **Description** | Daily matching of UK internal records with RBRU (specdep) holdings records; resolving discrepancies same day |
| **Inputs** | UK end-of-day position file; RBRU daily holdings file |
| **Outputs** | Reconciliation report (matched / break items); break resolution log |
| **Frequency** | Daily (per 156-FZ Art.40 specdep control obligations) |
| **Regulations** | 156-FZ Art.40; 577-P §1.5; 482-P §3.1 |
| **IT System** | Reconciliation engine (compare UK ledger vs RBRU file); automated break alerting |
| **Criticality** | 🔴 High |

### BP-OPS-04: Unit Holder Registry Maintenance
| Field | Value |
|-------|-------|
| **Description** | Maintaining the register of ZPIF unit holders (пайщиков): recording unit issuance/transfer/pledge; liaising with registrar |
| **Inputs** | Unit subscription/redemption requests; registrar data feed; transfer requests |
| **Outputs** | Updated unit holder registry; unit holder statements; Form 0420504 data feed |
| **Frequency** | Per event + monthly reconciliation with registrar |
| **Regulations** | 156-FZ Art.44 (registrar); 156-FZ Art.17 §1 (PDU rules on unit issuance); 6292-U §6.4 (Form 0420504 — 20 bd) |
| **IT System** | Registry management module; API to registrar (Computershare / НРД / other) |
| **Criticality** | 🔴 High |

### BP-OPS-05: Fee Accrual & Payment
| Field | Value |
|-------|-------|
| **Description** | Accrual of UK management fee, RBRU fee, registrar fee, auditor fee; payment from ZPIF assets per PDU limits |
| **Inputs** | PDU fee schedule; daily NAV; invoices from RBRU/registrar/auditor |
| **Outputs** | Fee accrual ledger; payment instructions; annual Form 0420505 (by Apr 1) |
| **Frequency** | Daily accrual; monthly/quarterly payment |
| **Regulations** | 156-FZ Art.41 (fee limits); 6292-U §6.5 (0420505 — 90 cal. days) |
| **IT System** | PMS fee module; accounting system |
| **Criticality** | 🔴 High |

### BP-OPS-06: Corporate Actions Processing
| Field | Value |
|-------|-------|
| **Description** | End-to-end processing of all corporate actions affecting ZPIF portfolio assets: cash events (dividends, coupon payments, amortizations) and security events (splits, consolidations, bonus shares, rights issues, conversions). Process covers NSD notification receipt through final 577-P accounting entry, NAV recalculation, and tax implication recording |
| **Inputs** | NSD Corporate Actions Feed (SWIFT MT564 / NSD API notifications); ex-date and record-date calendar; portfolio holdings snapshot; ISIN master data; tax withholding rates (НК РФ); RBRU confirmation file |
| **Outputs** | Cash credit / security position update in internal ledger (577-P §3.1); NAV adjustment (recalculated after settlement); tax accrual record (НДФЛ / налог на прибыль where applicable); reconciled position vs RBRU; disclosure to AG-06 for XBRL Forms 0420501, 0420502; investor notification (via AG-07) |
| **Frequency** | Per event (driven by NSD notification; concentrated around coupon/dividend calendars); same-day processing required for settlement-date events |
| **Regulations** | 577-P §3.1 (recording of operations with assets — корпоративные действия); 577-P §1.7 (entry on operation date); 156-FZ Art.37 (NAV recalculation after material events); НК РФ Ch.23 (НДФЛ on dividends); НК РФ Ch.25 Art.280 (securities income taxation); 156-FZ Art.40 (RBRU reconciliation obligation) |
| **IT System** | SYS-01 PMS (`portfolio.corporate_actions` module); NSD Corporate Actions Feed API (SWIFT/REST); AG-04 Back-Office (ledger entries, NAV recalc); AG-09 CFO (tax accrual); SYS-04 Internal Accounting (577-P records); Kafka topic: `corporate.actions` |
| **Criticality** | 🔴 High |

**Corporate action types and processing logic:**
| Event Type | Trigger | Settlement | Accounting Entry | NAV Impact |
|-----------|---------|-----------|-----------------|-----------|
| Dividend (cash) | Ex-date from NSD | T+2 from payment date | Dr: Cash, Cr: Dividend Income (577-P §3.1) | +cash, neutral (market price drops on ex-date) |
| Coupon payment | Coupon date from NSD | On payment date | Dr: Cash, Cr: Accrued Interest Income | +cash, reduces accrued interest |
| Bond amortization | Amortization date | On payment date | Dr: Cash, Cr: Principal Reduction; reduce par value | Reduces bond book value |
| Stock split / consolidation | Ex-date from NSD | On effective date | Adjust quantity; recalculate avg cost per share | Per-unit price adjusts, total value neutral |
| Bonus shares (доп. акции) | Record date from NSD | On delivery date | Dr: Securities at zero cost, Cr: Securities (quantity adj) | Neutral (cost basis distributed) |
| Rights issue | Subscription period | On exercise/lapse | If exercised: Dr: Securities, Cr: Cash; if lapsed: expense | Varies |
| Conversion (mandatory/voluntary) | NSD notification (mandatory: effective date; voluntary: election period) | On effective/settlement date | Dr: New Securities (at fair value), Cr: Old Securities (at book value); recognize gain/loss if FV ≠ BV (577-P §3.1) | Neutral if mandatory at market terms; may change if conversion ratio implies premium/discount |

**Processing workflow:**
```
1. NSD API notification received (AG-04 polls NSD Corporate Actions Feed daily)
2. AG-04 matches notification to current holdings (by ISIN)
   → If ISIN not held: log and discard
   → If ISIN held: proceed to processing
3. Ex-date / record-date tracking:
   → AG-04 creates pending corporate action record
   → Monitors ex-date (position snapshot on record date for entitlement)
4. Entitlement calculation:
   → Quantity × rate (dividend per share / coupon rate / split ratio)
   → AG-09 calculates applicable tax withholding
5. Settlement (on payment/effective date):
   → AG-04 posts accounting entry to internal ledger (577-P §3.1)
   → AG-04 updates portfolio position (quantity / market value)
6. NAV recalculation:
   → AG-04 triggers intraday NAV update; notifies AG-06
   → RBRU reconciliation: position diff expected — AG-04 flags as CA-event (no break)
7. Tax accrual (AG-09):
   → НДФЛ on dividends from Russian issuers
   → Records tax liability; issues tax payment instruction if applicable
```

---

## GROUP 3: COMPLIANCE

### BP-CPL-01: Investment Declaration Limit Monitoring
| Field | Value |
|-------|-------|
| **Description** | Real-time monitoring of portfolio against investment declaration constraints (asset class limits, issuer concentration, liquidity ratios); pre-trade and post-trade checks |
| **Inputs** | Current portfolio positions; investment declaration limits; market prices |
| **Outputs** | Limit utilization dashboard; breach alerts; compliance pre-check result for each order |
| **Frequency** | Continuous (pre-trade) + end-of-day post-trade check |
| **Regulations** | 156-FZ Art.17 §1 sub.5–7 (investment declaration); 6292-U §6.11 (5% off-market trigger → Form 0420511) |
| **IT System** | GRC/compliance engine with limit rules engine; OMS integration |
| **Criticality** | 🔴 High |

### BP-CPL-02: AML / KYC Monitoring
| Field | Value |
|-------|-------|
| **Description** | Ongoing CDD/KYC on unit holders; transaction monitoring for AML red flags; STR filing to Rosfinmonitoring; sanctions screening |
| **Inputs** | Unit holder profiles; transaction data; Rosfinmonitoring watchlists; UN/OFAC sanctions lists |
| **Outputs** | KYC records; monitoring logs; STR (Form в Росфинмониторинг); sanctions screening result |
| **Frequency** | Continuous transaction monitoring; KYC refresh annually or on trigger |
| **Regulations** | 115-FZ Art.6 (mandatory control list); Art.7 (obligations); Art.7.5 (STR filing) |
| **IT System** | AML screening system; Rosfinmonitoring EGAIS gateway; GRC |
| **Criticality** | 🔴 High |

### BP-CPL-03: Information Disclosure
| Field | Value |
|-------|-------|
| **Description** | Publishing required disclosures on UK website: NAV updates, PDU, investment declaration, reports, material events; per 6496-U and 156-FZ |
| **Inputs** | Calculated NAV; regulatory reports; material event notifications |
| **Outputs** | Website content updates; disclosure log with timestamps |
| **Frequency** | Daily (NAV publication); per event (material events); monthly (reports) |
| **Regulations** | 6496-U §3–5; 156-FZ Art.24 (PIF information disclosure); 482-P |
| **IT System** | CMS (content management system) with automated publish from PMS; audit log |
| **Criticality** | 🔴 High |

### BP-CPL-04: Off-Market Transaction Reporting
| Field | Value |
|-------|-------|
| **Description** | Detection of transactions executed at prices deviating ≥5% from market price; filing Form 0420511 with CBR within 1 business day |
| **Inputs** | Trade prices; MOEX reference prices at execution time; 5% threshold check |
| **Outputs** | Form 0420511 (XBRL); filing confirmation |
| **Frequency** | Per trigger event; 1 bd deadline |
| **Regulations** | 6292-U §6.11 (Form 0420511 — 1 rd after event); 482-P §3.1 |
| **IT System** | EMS with post-trade price deviation monitor; XBRL submission system |
| **Criticality** | 🔴 High |

---

## GROUP 4: REPORTING

### BP-RPT-01: CBR XBRL Regulatory Reporting
| Field | Value |
|-------|-------|
| **Description** | Preparation, validation, submission of all CBR XBRL forms per 6292-U; 15 applicable forms for ZPIF securities UK (see uk_reporting_calendar.md) |
| **Inputs** | NAV; portfolio data; accounting data; RBRU countersignatures (for 0420502, 0420503) |
| **Outputs** | Validated XBRL instance documents; CBR submission confirmations |
| **Frequency** | Monthly (10 bd: 0420501–03, 0420514; 20 bd: 0420504); Quarterly (30d: 0420521/22/27, 0420529); Annual (90d: 0420505; 30d: 0420520); Ad-hoc (1rd: 0420511, 0420528) |
| **Regulations** | 6292-U §6.1–6.25; XBRL taxonomy 2025-12-30 |
| **IT System** | XBRL authoring/validation tool (CBR-certified); RBRU exchange for countersignature |
| **Criticality** | 🔴 High |

### BP-RPT-02: Accounting & Tax Reporting
| Field | Value |
|-------|-------|
| **Description** | Preparation of statutory financial statements (БУХГАЛТЕРСКАЯ ОТЧЁТНОСТЬ) per 402-FZ; tax returns (НДС, налог на прибыль, НДФЛ) |
| **Inputs** | General ledger; payroll data; tax base data |
| **Outputs** | Balance sheet, P&L (Forms 0420521, 0420522 also feed CBR); Tax returns (FTS); statutory financial statements |
| **Frequency** | Quarterly P&L/balance; Annual financial statements by Mar 31; Tax returns per Tax Code deadlines |
| **Regulations** | 402-FZ Art.8–9, 13 (financial statements); Tax Code Ch.25 (profit tax); PBU standards |
| **IT System** | Accounting system (1С or equivalent); tax reporting module |
| **Criticality** | 🔴 High |

### BP-RPT-03: Investor Reporting
| Field | Value |
|-------|-------|
| **Description** | Providing unit holders with periodic reports on ZPIF performance; NAV per unit; fund composition; compliance with investment declaration |
| **Inputs** | NAV history; portfolio composition; income/expense data |
| **Outputs** | Investor report (PDF/portal); unit value history; portfolio disclosure |
| **Frequency** | Quarterly (mandatory); annual; per unit holder request |
| **Regulations** | 156-FZ Art.24 (PIF investor info rights); PDU terms; 482-P §1.12 (ZPIF management exempt from 482-P reporting — governed by PDU) |
| **IT System** | Investor portal / automated report generator; document delivery system |
| **Criticality** | 🔴 High |

---

## GROUP 5: CLIENT

### BP-CLT-01: Client Onboarding / KYC (Unit Holder)
| Field | Value |
|-------|-------|
| **Description** | Onboarding new ZPIF unit holders during formation: KYC/CDD, investment profile determination, document signing, AML screening, unit subscription. **Conditional:** IF PDU designates ZPIF as restricted to qualified investors only (per 156-FZ Art.14.1) THEN additional verification step is mandatory: AG-07 must confirm applicant holds qualified investor status (per 39-FZ Art.51.2 and Bank of Russia requirements) BEFORE admitting to subscription queue; non-qualified applicants are rejected with explanation |
| **Inputs** | Applicant documents (passport, INN); investment profile questionnaire; **qualified investor status documents (IF ZPIF for QI only: broker/depository certification of QI status per 39-FZ Art.51.2 §2)** |
| **Outputs** | KYC file; investment profile (signed ×2, per 482-P §1.9); AML clearance; **qualified_investor_flag (TRUE/FALSE — stored in CRM, consumed by CLT-02a)**; unit subscription confirmation |
| **Frequency** | During ZPIF formation (max 6 months per 156-FZ Art.22); ad-hoc secondary transfers |
| **Regulations** | 482-P §1.4–1.6 (investment profile); 115-FZ Art.7 §1 (CDD); 156-FZ Art.22; 152-FZ Art.6; **156-FZ Art.14.1 (ZPIF for qualified investors only — additional admission requirements)** |
| **IT System** | Digital onboarding platform; KYC/AML screening; e-signature; CRM |
| **Notes** | ⚠️ **Qualified investor gate (conditional):** applicability depends on PDU configuration. If PDU marks fund as "для квалифицированных инвесторов", AG-07 enforces a hard gate: (1) request QI certification document from applicant; (2) verify certification against issuer (broker/depository API or manual check); (3) set `qualified_investor_flag=TRUE` in CRM record; (4) pass flag to CLT-02a. If certification absent or invalid → reject onboarding, log reason, notify applicant. Regulatory basis: 156-FZ Art.14.1; 39-FZ Art.51.2. |
| **Criticality** | 🔴 High |

### BP-CLT-02a: Unit Subscription during ZPIF Formation
| Field | Value |
|-------|-------|
| **Description** | Processing unit subscription applications during ZPIF formation period: receiving funds to transit account, issuing units per PDU terms, registering unit holders in registry. **Conditional guard:** IF ZPIF restricted to qualified investors only (per PDU) THEN AG-07 verifies `qualified_investor_flag=TRUE` (set in CLT-01) BEFORE accepting subscription application; if flag is FALSE or absent → subscription rejected, funds not accepted |
| **Inputs** | Investor subscription application; KYC clearance (from CLT-01); **qualified_investor_flag (from CLT-01 CRM record — required pre-check if ZPIF for QI only)**; PDU terms (subscription price, min amount); transit account details; RBRU confirmation |
| **Outputs** | Unit issuance confirmation; updated unit holder registry; registrar notification; transit account receipt; data feed → Form 0420504 |
| **Frequency** | During ZPIF formation period (max 6 months per 156-FZ Art.13.2) |
| **Regulations** | 156-FZ Art.13.2 (formation ≤6 months); Art.21 (unit issuance); Art.22 (formation procedure); **Art.14.1 (QI-only ZPIF — subscription restricted to qualified investors)**; 482-P §1.9 (investment profile); PDU terms |
| **IT System** | SYS-09 CRM (unit requests, qualified_investor_flag lookup); SYS-04 Back-Office (unit accounting); Registrar API; RBRU notification |
| **Notes** | ⚠️ **Qualified investor pre-check (conditional):** before processing subscription, AG-07 reads `qualified_investor_flag` from CRM. If PDU.qualified_investors_only=TRUE and flag≠TRUE → subscription blocked, application logged as REJECTED_QI_STATUS, investor notified with legal explanation (156-FZ Art.14.1). This is a hard gate: funds must not be accepted to transit account from non-qualified applicants. |
| **Criticality** | 🔴 High |

### BP-CLT-02b: Unit Redemption at Fund Termination
| Field | Value |
|-------|-------|
| **Description** | Mandatory redemption (погашение) of all ZPIF units upon fund termination: calculation of redemption value per unit from final NAV, distribution of fund assets to unit holders, deregistration |
| **Inputs** | Fund termination trigger (156-FZ Art.30); final NAV calculation; unit holder registry; fund cash balance post asset liquidation |
| **Outputs** | Redemption price per unit; payment orders to unit holders; zeroed unit holder registry; registrar deregistration; data feed → Form 0420504 |
| **Frequency** | At fund termination event (expiry of PDU term or extraordinary decision per 156-FZ Art.30) |
| **Regulations** | 156-FZ Art.25 (redemption compensation); Art.30 (termination grounds); Art.31 (termination procedure); PDU terms |
| **IT System** | SYS-04 Back-Office (NAV, ledger); SYS-09 CRM (unit holder comms); Registrar API; Bank API (payments) |
| **Notes** | ⚠️ Sub-process of BP-CLT-04: this process is invoked as Phase 5 of fund liquidation workflow. When triggered by CLT-04, the liquidation NAV per unit (computed in CLT-04 Phase 4 and countersigned by РБРУ) replaces the normal redemption price. See BP-CLT-04 Phase 5. |
| **Criticality** | 🔴 High |

### BP-CLT-02c: Unit Pledging (Залог паёв)
| Field | Value |
|-------|-------|
| **Description** | Registration and deregistration of pledge (залог) on ZPIF investment units: processing pledge agreements, recording encumbrance in unit holder registry, releasing pledge upon fulfilment |
| **Inputs** | Pledge agreement (договор залога); pledger and pledgee identification; unit holder confirmation; registrar pledge request |
| **Outputs** | Pledge registration in unit holder registry; pledge notification to pledgee; deregistration confirmation upon release; pledge record in DMS |
| **Frequency** | Per event (pledge creation / release) |
| **Regulations** | GK RF Art.358.16 (pledge of book-entry securities); 156-FZ Art.14 (unit holder rights); registrar rules; PDU terms |
| **IT System** | SYS-09 CRM (pledge workflow); Registrar API; SYS-08 DMS (pledge agreements); RBRU notification |
| **Criticality** | 🔴 High |

### BP-CLT-03: Income Distribution to Unit Holders + NDFL
| Field | Value |
|-------|-------|
| **Description** | End-to-end income distribution from ZPIF to unit holders under **special PIF tax regime** (Tax Code Art.214.1 — lex specialis): (1) calculate distributable income (dividends, coupons received into fund); (2) **cash adequacy check** — AG-04 verifies fund cash balance ≥ total distribution amount; if insufficient, AG-04 alerts AG-01 to generate sell orders for cash generation before distribution date; distribution proceeds only when cash balance confirmed sufficient; (3) distribution decision per PDU schedule; (4) per-unit amount calculation; (5) tax base determination per Art.214.1 §§4–7 (PIF income = доходы от ДУ имуществом ПИФ; deductible expenses include надбавка/скидка per §10); (6) NDFL withholding by UK as tax agent per Art.226.1 (rates per Art.224: 13% resident / 15% >5M RUB / 30% non-resident); (7) net payment to unit holders; (8) 6-NDFL quarterly filing to FNS |
| **Inputs** | Fund income ledger (dividends, coupons per 577-P); **fund cash balance (real-time from SYS-04 — required for cash adequacy check step 2)**; PDU distribution schedule and rules; unit holder registry (units held, tax residency status, INN); NDFL rates per Art.224; unit acquisition cost records (надбавка per Art.214.1 §10 — for tax base reduction) |
| **Outputs** | Distribution calculation sheet (gross per-unit amount); NDFL withholding record per holder; net payment orders to unit holders via Bank API; 6-NDFL quarterly report → FNS; ledger entries (577-P); investor notification (≥3 bd before payment per 156-FZ Art.24 sub.8.5) |
| **Frequency** | Per PDU schedule (quarterly / semi-annually / annually); 6-NDFL filed quarterly to FNS |
| **Regulations** | 156-FZ Art.17 §1 sub.15.1 (PDU income distribution rules); **Tax Code Art.214.1 (lex specialis — PIF income tax base: §7 income from ДУ имуществом ПИФ; §§4–6 tax base calculation; §10 deductible expenses: надбавка/скидка; §13 PIF unit valuation)**; Tax Code Art.226.1 (UK = tax agent, withholding procedure); Tax Code Art.224 (NDFL rates: 13%/15%/30%); Tax Code Art.230 (6-NDFL reporting); 577-P §2–3 (internal accounting); 156-FZ Art.24 sub.8.5 (disclosure ≥3 bd) |
| **IT System** | SYS-04 Back-Office (income calc, distribution ledger, cash balance monitor); SYS-05 Accounting (NDFL withholding, 6-NDFL); SYS-09 CRM (investor notifications); Bank API (payments to unit holders) |
| **Notes** | ⚠️ **Cash gate (step 2)**: income from securities may be unrealized (mark-to-market gains) — fund cash balance must be checked BEFORE distribution decision. If cash < required distribution: AG-04 → AG-01 event `distribution.cash.shortfall` → AG-01 generates sell orders for liquid holdings → distribution date deferred until proceeds settled. This prevents overdraft of fund bank account and ensures 156-FZ Art.17 §1 sub.15.1 distribution obligations are met only when cash is physically available. |
| **Criticality** | 🔴 High |

### BP-CLT-04: ZPIF Liquidation / Fund Termination
| Field | Value |
|-------|-------|
| **Description** | End-to-end management of ZPIF termination from trigger event through CBR deregistration. Seven sequential phases: (1) Trigger detection, trading halt, РБРУ & CBR notification — AG-00 switches system to LIQUIDATION mode, AG-04 notifies РБРУ (156-FZ Art.40), AG-08 notifies CBR (156-FZ Art.30); (2) Asset realization — orderly sale of all portfolio holdings; (3) Creditor settlement — identification and payment of all fund liabilities; (4) Liquidation NAV calculation — final СЧА per unit, countersigned by РБРУ; (5) Unit redemption — all unitholders paid at liquidation NAV; (6) Registry closure — registrar notified, unit registry closed; (7) CBR deregistration — final XBRL report + application to annul fund registration |
| **Inputs** | Trigger event: (a) PDU term expiry date [scheduled], (b) extraordinary unitholder meeting resolution (156-FZ Art.26) [event-driven], (c) CBR enforcement order (156-FZ Art.30 §6) [event-driven]; current portfolio holdings; unit holder registry; creditor claims register; РБРУ countersignature |
| **Outputs** | LIQUIDATION system mode command; trading halt (AG-01/AG-02/AG-03); **РБРУ formal liquidation notification (Phase 1, 156-FZ Art.40)**; **CBR notification about start of termination (Phase 1, 156-FZ Art.30, КЭП-signed)**; asset liquidation orders; creditor settlement records; liquidation NAV per unit (РБРУ countersigned); unit redemption payment instructions; registry closure notification (НРД); final XBRL forms (0420501, 0420502, 0420503) to CBR; deregistration application (КЭП-signed) |
| **Frequency** | One-time event per fund lifecycle (at term expiry or extraordinary termination) |
| **Regulations** | 156-FZ Art.30 (grounds: term expiry, unitholder decision, CBR order); Art.31 (termination procedure, liquidation commission, duration ≤6 months); **Art.40 (specdep control obligation — РБРУ notification required at Phase 1)**; Art.37 (NAV methodology at termination); Art.26 (unitholder meeting procedure); 6292-U §6.3 (Form 0420503 — liquidation NAV); 482-P §3 (management rules during termination); PDU (fund term and termination conditions) |
| **IT System** | AG-00 (LIQUIDATION mode trigger); AG-01 (cease investments, generate liquidation sell orders); AG-04 (liquidation NAV calc, creditor accounting, final 577-P records); AG-06 (final XBRL forms 0420501/02/03, CBR deregistration filing); AG-07 (unit redemption, registry closure, unitholder notifications); AG-08 (liquidation legal docs, CBR deregistration application КЭП, creditor settlements) |
| **Criticality** | 🔴 High |

**Liquidation process flow (7 phases):**
```
Phase 1 — TRIGGER DETECTION (AG-00 + AG-08)
  → Term expiry: Airflow scheduler detects PDU end date → AG-00 activates LIQUIDATION mode
  → Extraordinary meeting: AG-07 processes meeting resolution (156-FZ Art.26)
  → CBR order: AG-08 receives enforcement order → immediate LIQUIDATION mode
  → AG-00 publishes to topic: fund.liquidation.events (phase=HALT_TRADING)
  → AG-04 sends formal liquidation notification to РБРУ via SFTP/API
    (156-FZ Art.40 — specdep control over fund termination; required before Phases 2–7)
  → РБРУ acknowledgement recorded in SYS-04 ledger (577-P §1.7)
  → AG-08 prepares formal CBR notification about start of fund termination
    (156-FZ Art.30 — UK must notify CBR about beginning of liquidation process)
  → HiL signs CBR notification with КЭП → submitted via CBR Personal Account API
  → CBR submission receipt archived in SYS-08 DMS

Phase 2 — ASSET REALIZATION (AG-01 + AG-02 + AG-03 + AG-04)
  → AG-01 generates sell orders for all holdings (orderly, within market capacity)
  → AG-02 approves liquidation orders (compliance rules still active)
  → AG-03 executes sales on MOEX/OTC (up to 6 months per 156-FZ Art.31 §3)
  → AG-04 records cash proceeds (577-P); publishes to fund.liquidation.events (phase=ASSET_REALIZED)

Phase 3 — CREDITOR SETTLEMENT (AG-04 + AG-09 + AG-08)
  → AG-04 identifies all fund liabilities (management fees, taxes, counterparty claims)
  → AG-09 calculates and executes payments (Civil Code priority order)
  → AG-08 prepares legal settlement records; publishes phase=CREDITORS_SETTLED

Phase 4 — LIQUIDATION NAV CALCULATION (AG-04 + РБРУ + AG-06)
  → AG-04 calculates final СЧА = remaining cash after all creditor settlements
  → Liquidation NAV per unit = СЧА / total outstanding units
  → РБРУ countersigns via electronic workflow (HiL coordination required)
  → AG-06 prepares Form 0420503 with liquidation NAV data

Phase 5 — UNIT REDEMPTION (AG-07 + AG-04 + AG-09) [invokes BP-CLT-02b as sub-process]
  → AG-07 processes mandatory redemption for 100% of outstanding units (per BP-CLT-02b workflow)
  → Redemption price = liquidation NAV per unit (from Phase 4, РБРУ-countersigned), not standard redemption price
  → Payment = liquidation NAV per unit × units held per unitholder
  → AG-09 executes bank payment instructions
  → AG-04 records all redemptions (577-P); publishes phase=UNITS_REDEEMED

Phase 6 — REGISTRY CLOSURE (AG-07 + НРД registrar)
  → AG-07 sends termination notification to НРД registrar API
  → Registrar closes unit registry (all balances zeroed)
  → AG-07 confirms closure; AG-04 records in internal ledger; publishes phase=REGISTRY_CLOSED

Phase 7 — CBR DEREGISTRATION (AG-06 + AG-08 + HiL)
  → AG-06 submits final XBRL forms: 0420501, 0420502, 0420503 (liquidation NAV)
  → AG-08 prepares deregistration application to CBR (156-FZ Art.31)
  → HiL signs application with КЭП (mandatory — regulated document)
  → CBR deregisters fund; AG-08 stores certificate (5-yr retention per 402-FZ Art.29)
  → AG-00 transitions system to TERMINATED mode (all agents gracefully shut down)
```

**Human-in-the-Loop checkpoints in BP-CLT-04:**
| Step | HiL Action Required | Legal Basis |
|------|---------------------|------------|
| Extraordinary meeting convocation | КЭП signature on meeting notice and protocol | 156-FZ Art.26 |
| CBR notification about start of termination | КЭП signature on CBR notification via Personal Account | 156-FZ Art.30 |
| Liquidation NAV РБРУ countersignature | Coordination of electronic countersignature | 156-FZ Art.40 |
| Final XBRL submission to CBR | КЭП signature on final XBRL report package | 63-FZ Art.6 + 6292-U |
| CBR fund deregistration application | КЭП signature on deregistration document | 156-FZ Art.31 |

### BP-CLT-05: Unit Holder General Meeting (Общее собрание владельцев паёв)
| Field | Value |
|-------|-------|
| **Description** | End-to-end management of ZPIF unit holder general meeting (очное заседание или заочное голосование): (1) convocation decision (UK initiative or written request from ≥10% unit holders); (2) notification to all registered unit holders (≥30 calendar days before meeting); (3) agenda preparation and distribution with CBR-required materials; (4) voting (in-person session, remote participation, or absentee ballot — заочное голосование); (5) protocol signing (КЭП); (6) voting results report to unit holders; (7) protocol copy to specdep RBRU (≤3 bd); (8) if PDU amendments approved — filing to CBR (≤15 bd) |
| **Inputs** | Convocation trigger: (a) UK management decision [initiative], (b) written request from ≥10% unit holders with proposed agenda (156-FZ Art.18 §2, §7); unit holder registry (list for notification); proposed agenda items per Art.18 §9 (PDU changes, UK transfer, early termination/**fund term extension**); PDU terms (incl. current expiry date and voting threshold — typically ≥75% supermajority for extension); RBRU specdep contact |
| **Outputs** | Meeting notice to all registered unit holders (≥30 days before); agenda package with CBR-required materials; voting ballots (бюллетени); signed meeting protocol with КЭП; voting results report (отчёт об итогах голосования, Art.18 §11.1); protocol copy → RBRU (≤3 bd, Art.18 §12); PDU amendment filing → CBR (≤15 bd, Art.18 §12.1, if applicable); ledger entry (577-P) |
| **Frequency** | Per event (UK initiative or unit holder request); typically 0–2 per year |
| **Regulations** | 156-FZ Art.18 (general meeting procedure for ZPIF); §2 (convocation by UK or ≥10% unit holders); §7 (request must contain agenda); §8 (notification ≥30 days, CBR-required materials); §9 (competence: PDU changes, UK transfer, termination/extension); §10 (in-person or absentee voting); §11 (majority vote of total outstanding units); §11.1 (voting results report); §12 (protocol to specdep ≤3 bd); §12.1 (PDU amendments to CBR ≤15 bd) |
| **IT System** | SYS-09 CRM (unit holder notifications, voting platform, ballot tracking); SYS-08 DMS (agenda documents, protocol КЭП-signing, archival 5 years); Registrar API (unit holder list snapshot for notification); SYS-04 Back-Office (fund data for agenda materials) |
| **Criticality** | 🟡 Medium |

**General meeting process flow:**
```
1. CONVOCATION (AG-07 + AG-08)
   → Trigger: UK initiative OR written request from ≥10% unit holders
   → Common agenda scenarios:
     (a) Fund term extension (продление срока ДУ ЗПИФ) — most common for ZPIF;
         typically requires ≥75% supermajority if PDU specifies (Art.18 §11);
         must be convened BEFORE PDU expiry to avoid automatic termination (Art.30 §5)
     (b) PDU amendments (investment declaration, fee changes, etc.)
     (c) Transfer of management to another UK
     (d) Early termination of the fund
   → AG-07 validates request (Art.18 §7: must contain agenda)
   → AG-08 prepares meeting convocation decision (КЭП-signed)
   → AG-07 fixes record date → requests unit holder list from Registrar

2. NOTIFICATION (AG-07, ≥30 calendar days before meeting)
   → AG-07 sends notice to all registered unit holders (Art.18 §8)
   → Notice includes: date, venue/remote access, agenda, ballot forms
   → Materials published in investor portal (SYS-09) + registered mail
   → Nominal holders notified per Art.18 §8 special procedure

3. VOTING (AG-07 + HiL)
   → In-person session / remote participation / absentee ballot (Art.18 §10)
   → AG-07 processes received ballots; tallies votes
   → Quorum check: majority of total outstanding unit votes (Art.18 §11)

4. PROTOCOL (AG-08 + HiL)
   → AG-08 prepares meeting protocol with voting results
   → HiL signs protocol with КЭП (legally mandatory)
   → AG-07 sends voting results report to unit holders (Art.18 §11.1)

5. POST-MEETING (AG-07 + AG-08)
   → Protocol copy → RBRU specdep (≤3 bd, Art.18 §12)
   → If PDU amendments approved:
       → AG-08 prepares PDU amendment package
       → Filing to CBR (≤15 bd, Art.18 §12.1)
       → HiL signs CBR filing with КЭП
   → AG-08 archives all meeting documents in DMS (5-year retention)
```

**Human-in-the-Loop checkpoints in BP-CLT-05:**
| Step | HiL Action Required | Legal Basis |
|------|---------------------|------------|
| Convocation decision | КЭП signature on convocation order | 156-FZ Art.18 §1 |
| Meeting protocol | КЭП signature on protocol | 156-FZ Art.18 §12 |
| PDU amendment CBR filing | КЭП signature on CBR submission | 156-FZ Art.18 §12.1, 63-FZ |

---

## GROUP 6: ADMINISTRATIVE

### BP-ADM-01: Own Funds Monitoring
| Field | Value |
|-------|-------|
| **Description** | Monthly calculation of UK own funds per 4373-U (МРСС = 2,000,000 × 2.5 = **5,000,000 RUB** for securities managers); filing Form 0420514 |
| **Inputs** | Balance sheet data; deduction items per 5099-U; liabilities |
| **Outputs** | Form 0420514 (XBRL, 10 bd after month end); own funds adequacy confirmation |
| **Frequency** | Monthly (10 bd deadline) |
| **Regulations** | 4373-U §2–3 (МРСС formula); 5099-U (calculation method); 6292-U §6.14 (Form 0420514) |
| **IT System** | Accounting system + XBRL form generator; automated adequacy alert if approaching minimum |
| **Criticality** | 🔴 High |

### BP-ADM-02: Information Security Management
| Field | Value |
|-------|-------|
| **Description** | Protecting UK information systems: access control, SKZI (cryptographic keys), incident detection/response, vulnerability monitoring, CBR incident notifications |
| **Inputs** | Security logs; SIEM alerts; vulnerability scanner results; CBR security requirements |
| **Outputs** | Incident reports; CBR notifications (757-P); audit logs; access reviews |
| **Frequency** | Continuous monitoring; monthly access review; annual policy review; incidents — within 24h |
| **Regulations** | 757-P §1.1 (НФО security obligations); 152-FZ Art.21 §3.1 (breach → Roskomnadzor 24h) |
| **IT System** | SIEM; IAM (identity/access management); endpoint protection; SKZI vault |
| **Criticality** | 🔴 High |

### BP-ADM-03: Document Management & Retention
| Field | Value |
|-------|-------|
| **Description** | Lifecycle management of regulatory documents: version control, approvals, archiving; 5-year retention for internal accounting and AML records |
| **Inputs** | Policy documents, client files, trade records, regulatory correspondence |
| **Outputs** | Versioned document repository; retention schedule; destruction certificates |
| **Frequency** | Continuous; annual retention review |
| **Regulations** | 577-P §1.8 (5-yr internal accounting); 402-FZ Art.29 (5-yr accounting); 115-FZ Art.7 §4 (5-yr AML) |
| **IT System** | DMS with access control and audit trail |
| **Criticality** | 🟡 Medium |

### BP-ADM-04: Qualification & Personnel Compliance
| Field | Value |
|-------|-------|
| **Description** | Ensuring all required roles are staffed and certified: CEO, Compliance Officer (Kontroler), AML officer; CBR qualification checks; SRO membership maintenance |
| **Inputs** | CBR qualification requirements (481-P §2.1.2–2.1.4); SRO membership status; staff qualification certificates |
| **Outputs** | Qualification compliance confirmation; SRO membership certificate; CBR notification on personnel changes |
| **Frequency** | Ongoing; CBR notification within 3 bd of any manager change (798-P §3.10) |
| **Regulations** | 481-P §2.1.2–2.1.4 (personnel requirements); 798-P §3.10 (notification of changes); 223-FZ Art.3 (SRO) |
| **IT System** | HR system; CBR notifications workflow |
| **Criticality** | 🔴 High |

---

## SUMMARY: Process Inventory
| Code | Process | Frequency | Criticality | IT System |
|------|---------|-----------|-------------|-----------|
| INV-01 | Market Analysis | Intraday | 🟡 | PMS + quant engine |
| INV-02 | Investment Decision | Daily | 🔴 | OMS + GRC |
| INV-03 | Trade Execution | Daily | 🔴 | EMS + internal ledger |
| INV-04 | Portfolio Rebalancing | Weekly/trigger | 🔴 | PMS + OMS |
| INV-05 | Asset Universe Screening | Daily/Weekly/On-event | 🔴 | SYS-01 PMS + SYS-10 Market Data + SYS-07 AML |
| OPS-01 | Internal Accounting | Daily | 🔴 | Accounting (577-P) |
| OPS-02 | NAV Calculation | Daily | 🔴 | PMS/NAV + RBRU |
| OPS-03 | RBRU Reconciliation | Daily | 🔴 | Recon engine |
| OPS-04 | Unit Registry | Per event + monthly | 🔴 | Registry + registrar API |
| OPS-05 | Fee Accrual | Daily/monthly | 🔴 | PMS fee module |
| OPS-06 | Corporate Actions Processing | Per event (same-day settlement) | 🔴 | SYS-01 PMS + NSD API + AG-04 + AG-09 |
| CPL-01 | Declaration Limits | Continuous | 🔴 | GRC/compliance engine |
| CPL-02 | AML Monitoring | Continuous | 🔴 | AML system + EGAIS |
| CPL-03 | Information Disclosure | Daily/per event | 🔴 | CMS |
| CPL-04 | Off-Market Tx Report | Per trigger (1 rd) | 🔴 | EMS + XBRL |
| RPT-01 | CBR XBRL Reporting | Monthly/quarterly/annual | 🔴 | XBRL tool |
| RPT-02 | Accounting & Tax | Quarterly/annual | 🔴 | 1С/accounting |
| RPT-03 | Investor Reporting | Quarterly/annual | 🔴 | Investor portal |
| CLT-01 | Client Onboarding | Formation period | 🔴 | Digital onboarding |
| CLT-02a | Unit Subscription | Formation period (≤6 months) | 🔴 | SYS-09 CRM + Registrar |
| CLT-02b | Unit Redemption | Fund termination | 🔴 | SYS-04 + SYS-09 + Bank |
| CLT-02c | Unit Pledging | Per event | 🔴 | SYS-09 CRM + Registrar + DMS |
| CLT-03 | Income Distribution + NDFL | Per PDU schedule + quarterly 6-NDFL | 🔴 | SYS-04 + SYS-05 + SYS-09 + Bank |
| CLT-04 | ZPIF Liquidation / Termination | One-time (fund lifecycle end) | 🔴 | AG-00/01/04/06/07/08 |
| CLT-05 | Unit Holder General Meeting | Per event (0–2/year) | 🟡 | SYS-09 CRM + SYS-08 DMS + Registrar |
| ADM-01 | Own Funds Monitoring | Monthly (10 bd) | 🔴 | Accounting + XBRL |
| ADM-02 | Info Security Mgmt | Continuous | 🔴 | SIEM + IAM |
| ADM-03 | Document Management | Continuous | 🟡 | DMS |
| ADM-04 | Personnel Compliance | Ongoing | 🔴 | HR + CBR notifications |

**Total: 29 processes (all with detail cards)** | 🔴 High: 26 | 🟡 Medium: 3 (INV-01 Market Analysis; ADM-03 Document Management; CLT-05 Unit Holder General Meeting)
