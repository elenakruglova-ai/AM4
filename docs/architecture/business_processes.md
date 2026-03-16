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
| **Criticality** | 🟡 Medium |

### BP-OPS-05: Fee Accrual & Payment
| Field | Value |
|-------|-------|
| **Description** | Accrual of UK management fee, RBRU fee, registrar fee, auditor fee; payment from ZPIF assets per PDU limits |
| **Inputs** | PDU fee schedule; daily NAV; invoices from RBRU/registrar/auditor |
| **Outputs** | Fee accrual ledger; payment instructions; annual Form 0420505 (by Apr 1) |
| **Frequency** | Daily accrual; monthly/quarterly payment |
| **Regulations** | 156-FZ Art.41 (fee limits); 6292-U §6.5 (0420505 — 90 cal. days) |
| **IT System** | PMS fee module; accounting system |
| **Criticality** | 🟡 Medium |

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
| **Criticality** | 🟡 Medium |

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
| **Criticality** | 🟡 Medium |

---

## GROUP 5: CLIENT

### BP-CLT-01: Client Onboarding / KYC (Unit Holder)
| Field | Value |
|-------|-------|
| **Description** | Onboarding new ZPIF unit holders during formation: KYC/CDD, investment profile determination, document signing, AML screening, unit subscription |
| **Inputs** | Applicant documents (passport, INN); investment profile questionnaire |
| **Outputs** | KYC file; investment profile (signed ×2, per 482-P §1.9); AML clearance; unit subscription confirmation |
| **Frequency** | During ZPIF formation (max 6 months per 156-FZ Art.22); ad-hoc secondary transfers |
| **Regulations** | 482-P §1.4–1.6 (investment profile); 115-FZ Art.7 §1 (CDD); 156-FZ Art.22; 152-FZ Art.6 |
| **IT System** | Digital onboarding platform; KYC/AML screening; e-signature; CRM |
| **Criticality** | 🔴 High |

### BP-CLT-02a: Unit Subscription during ZPIF Formation
| Field | Value |
|-------|-------|
| **Description** | Processing unit subscription applications during ZPIF formation period: receiving funds to transit account, issuing units per PDU terms, registering unit holders in registry |
| **Inputs** | Investor subscription application; KYC clearance (from CLT-01); PDU terms (subscription price, min amount); transit account details; RBRU confirmation |
| **Outputs** | Unit issuance confirmation; updated unit holder registry; registrar notification; transit account receipt; data feed → Form 0420504 |
| **Frequency** | During ZPIF formation period (max 6 months per 156-FZ Art.13.2) |
| **Regulations** | 156-FZ Art.13.2 (formation ≤6 months); Art.21 (unit issuance); 482-P §1.9 (investment profile); PDU terms |
| **IT System** | SYS-09 CRM (unit requests); SYS-04 Back-Office (unit accounting); Registrar API; RBRU notification |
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

### BP-CLT-04: ZPIF Liquidation / Fund Termination
| Field | Value |
|-------|-------|
| **Description** | End-to-end management of ZPIF termination from trigger event through CBR deregistration. Seven sequential phases: (1) Trigger detection & trading halt — AG-00 switches system to LIQUIDATION mode; (2) Asset realization — orderly sale of all portfolio holdings; (3) Creditor settlement — identification and payment of all fund liabilities; (4) Liquidation NAV calculation — final СЧА per unit, countersigned by РБРУ; (5) Unit redemption — all unitholders paid at liquidation NAV; (6) Registry closure — registrar notified, unit registry closed; (7) CBR deregistration — final XBRL report + application to annul fund registration |
| **Inputs** | Trigger event: (a) PDU term expiry date [scheduled], (b) extraordinary unitholder meeting resolution (156-FZ Art.26) [event-driven], (c) CBR enforcement order (156-FZ Art.30 §6) [event-driven]; current portfolio holdings; unit holder registry; creditor claims register; РБРУ countersignature |
| **Outputs** | LIQUIDATION system mode command; trading halt (AG-01/AG-02/AG-03); asset liquidation orders; creditor settlement records; liquidation NAV per unit (РБРУ countersigned); unit redemption payment instructions; registry closure notification (НРД); final XBRL forms (0420501, 0420502, 0420503) to CBR; deregistration application (КЭП-signed) |
| **Frequency** | One-time event per fund lifecycle (at term expiry or extraordinary termination) |
| **Regulations** | 156-FZ Art.30 (grounds: term expiry, unitholder decision, CBR order); Art.31 (termination procedure, liquidation commission, duration ≤6 months); Art.37 (NAV methodology at termination); Art.26 (unitholder meeting procedure); 6292-U §6.3 (Form 0420503 — liquidation NAV); 482-P §3 (management rules during termination); PDU (fund term and termination conditions) |
| **IT System** | AG-00 (LIQUIDATION mode trigger); AG-01 (cease investments, generate liquidation sell orders); AG-04 (liquidation NAV calc, creditor accounting, final 577-P records); AG-06 (final XBRL forms 0420501/02/03, CBR deregistration filing); AG-07 (unit redemption, registry closure, unitholder notifications); AG-08 (liquidation legal docs, CBR deregistration application КЭП, creditor settlements) |
| **Criticality** | 🔴 High |

**Liquidation process flow (7 phases):**
```
Phase 1 — TRIGGER DETECTION (AG-00 + AG-08)
  → Term expiry: Airflow scheduler detects PDU end date → AG-00 activates LIQUIDATION mode
  → Extraordinary meeting: AG-07 processes meeting resolution (156-FZ Art.26)
  → CBR order: AG-08 receives enforcement order → immediate LIQUIDATION mode
  → AG-00 publishes to topic: fund.liquidation.events (phase=HALT_TRADING)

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

Phase 5 — UNIT REDEMPTION (AG-07 + AG-04 + AG-09)
  → AG-07 processes mandatory redemption for 100% of outstanding units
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
| Liquidation NAV РБРУ countersignature | Coordination of electronic countersignature | 156-FZ Art.40 |
| Final XBRL submission to CBR | КЭП signature on final XBRL report package | 63-FZ Art.6 + 6292-U |
| CBR fund deregistration application | КЭП signature on deregistration document | 156-FZ Art.31 |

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
| **Criticality** | 🟡 Medium |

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
| OPS-04 | Unit Registry | Per event + monthly | 🟡 | Registry + registrar API |
| OPS-05 | Fee Accrual | Daily/monthly | 🟡 | PMS fee module |
| CPL-01 | Declaration Limits | Continuous | 🔴 | GRC/compliance engine |
| CPL-02 | AML Monitoring | Continuous | 🔴 | AML system + EGAIS |
| CPL-03 | Information Disclosure | Daily/per event | 🟡 | CMS |
| CPL-04 | Off-Market Tx Report | Per trigger (1 rd) | 🔴 | EMS + XBRL |
| RPT-01 | CBR XBRL Reporting | Monthly/quarterly/annual | 🔴 | XBRL tool |
| RPT-02 | Accounting & Tax | Quarterly/annual | 🔴 | 1С/accounting |
| RPT-03 | Investor Reporting | Quarterly/annual | 🟡 | Investor portal |
| CLT-01 | Client Onboarding | Formation period | 🔴 | Digital onboarding |
| CLT-02a | Unit Subscription | Formation period (≤6 months) | 🔴 | SYS-09 CRM + Registrar |
| CLT-02b | Unit Redemption | Fund termination | 🔴 | SYS-04 + SYS-09 + Bank |
| CLT-02c | Unit Pledging | Per event | 🔴 | SYS-09 CRM + Registrar + DMS |
| CLT-04 | ZPIF Liquidation / Termination | One-time (fund lifecycle end) | 🔴 | AG-00/01/04/06/07/08 |
| ADM-01 | Own Funds Monitoring | Monthly (10 bd) | 🔴 | Accounting + XBRL |
| ADM-02 | Info Security Mgmt | Continuous | 🟡 | SIEM + IAM |
| ADM-03 | Document Management | Continuous | 🟡 | DMS |
| ADM-04 | Personnel Compliance | Ongoing | 🔴 | HR + CBR notifications |

**Total: 27 processes (all with detail cards; INV-05 now fully specified)** | 🔴 High: 18 | 🟡 Medium: 9
