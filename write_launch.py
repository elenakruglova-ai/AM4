import os, sys
sys.stdout.reconfigure(encoding='utf-8')

content = r"""# UK (Asset Management Company) Launch Schedule
## Greenfield OOO-Form UK for ZPIF Securities Management
### Special Depositary: RBRU (already selected) | Full functionality from Day 1

---

## PART 1: Pre-License Phase (Company Incorporation to CBR Application)

### Step 1: OOO (LLC) Registration
**Regulatory basis:** Federal Law No. 14-FZ of 08.02.1998 "On LLC"; Federal Law No. 129-FZ of 08.08.2001 "On State Registration of Legal Entities"
- Decision by founders on company creation (Art. 11, 14-FZ); draft and notarize the charter ("ustav")
- File application form P11001, charter, decision on formation, and state duty of 4,000 RUB with FTS (Nalogavaya) or MFC
- Review period: 3 working days per Art. 8, 129-FZ
- Receive OGRN, INN, KPP from FTS; open corporate bank account
- Charter must specify permitted activities: investment fund management (OKVED 66.30)
- **Duration: ~2 weeks including bank account opening**

### Step 2: Capital Formation -- Minimum Own Funds
**Regulatory basis:** Instruction CBR No. 4373-U of 11.05.2017 (as amended 27.09.2024), paras. 2-3; Art. 60.1 para. 3 sub. 3, Federal Law No. 156-FZ
- Minimum own funds (MRSS) for asset managers = 2,000,000 RUB x 2.5 = **5,000,000 RUB**
- Must be met at date of CBR license application and maintained continuously thereafter
- Confirmed via Form 0420514 from first month of operations
- Founders must fund the authorized capital to at least 5,000,000 RUB (or higher if charter requires)
- **Duration: concurrent with Step 1; ensure capital is deposited before filing with CBR**

### Step 3: Key Personnel Appointment
**Regulatory basis:** Art. 481-P paras. 2.1.2, 2.1.3; Art. 60.1 para. 3 sub. 4-5, 156-FZ
- **CEO ("Edinolichnyi ispolnitelny organ"):** Must be designated before CBR application (para. 2.1.2, 481-P); must work from the registered address from day 30 after license issued (para. 2.1.5, 481-P)
- **Compliance Officer / Internal Control Function ("Kontroler"):** Must be present at applicant stage (para. 2.1.3, 481-P); must meet CBR qualification requirements per CBR regulation
- **Chief Accountant:** Appointment required per Art. 7, Federal Law 402-FZ (accounting)
- **Risk Officer:** Required per internal control system requirements under Art. 60.1 para. 3 sub. 5, 156-FZ
- Personnel questionnaires ("ankety") submitted as part of license package per Art. 60.1 para. 5 sub. 7, 156-FZ
- **Duration: 4-8 weeks (recruitment + qualification verification)**

### Step 4: Internal Documents Development
**Regulatory basis:** Para. 2.1.9, 481-P; Chapter 4 of 482-P; Art. 60.1 para. 3 sub. 5, 156-FZ
Required internal documents (to be adopted before CBR application):
1. Investment management rules ("Pravila osushchestvleniya deyatelnosti po upravleniyu tsennymi bumagami") per 482-P
2. Internal control rules ("Pravila vnutrennego kontrolya") per 481-P para. 2.1.3
3. Conflict of interest policy ("Politika v oblasti konflikta interesov") per para. 2.1.9, 481-P
4. Internal accounting rules per Regulation CBR No. 577-P of 31.01.2017
5. AML/KYC internal rules per Art. 7 para. 2, Federal Law 115-FZ
6. Personal data processing policy per Art. 18.1, Federal Law 152-FZ
7. Investment profile determination procedure per para. 1.6, 482-P
8. Business plan for 3 years per para. 2.1.8, 481-P
- **Duration: 4-6 weeks**

### Step 5: IT Infrastructure
**Regulatory basis:** Para. 2.1.7, 481-P (IT systems required for professional activity)
- XBRL reporting software (CBR-certified for taxonomy version 2025-12-30)
- Client accounting system (internal records per 577-P)
- Information security systems per Regulation CBR No. 757-P (see Step 7)
- **Duration: 4-8 weeks (procurement + configuration + testing)**

### Step 6: AML/KYC System Setup
**Regulatory basis:** Art. 7 para. 2, Federal Law No. 115-FZ of 07.08.2001 (as amended 20.02.2026)
- Develop and adopt internal AML control rules ("Pravila vnutrennego kontrolya po PML")
- Designate AML compliance officer ("Spetsialny dolzhnostnoye litso")
- Configure transaction monitoring software
- Register AML rules with Rosfinmonitoring within 10 days of adoption
- **Duration: 3-5 weeks (concurrent with Step 4)**

### Step 7: Information Security
**Regulatory basis:** Regulation CBR No. 757-P of 20.04.2021 "On Information Security Requirements" (Chapter 1, para. 1.1)
- Implement protection of electronic financial transaction data, client authentication information, and cryptographic keys
- Appoint information security officer
- Develop information security policy
- Conduct initial security assessment
- **Duration: 4-6 weeks**

### Step 8: SRO Membership
**Regulatory basis:** Federal Law No. 223-FZ of 13.07.2015 "On SRO in Financial Markets", Art. 3
- UK must join an SRO (Self-Regulatory Organization) in the investment management sector: NAUFOR or NFA (NASD)
- Application filed before CBR license application (SRO membership confirmation included in license package)
- **Duration: 4-6 weeks (SRO review of application)**

### Step 9: Special Depositary Agreement with RBRU
**Regulatory basis:** Art. 40 para. 1, Federal Law No. 156-FZ; para. 6292-U requires specdep confirmation on XBRL forms
- RBRU (already selected) -- execute the special depositary services agreement
- The agreement is required for ZPIF registration (Art. 19, 156-FZ requires specdep to countersign PDU)
- Notify CBR via Form 0420528 within 1 business day of signing (ep_nso_uk_nr_1rd_0420528.xsd)
- **Duration: 1-2 weeks (contract negotiation with RBRU)**

### Step 10: Registrar Agreement
**Regulatory basis:** Art. 17 para. 1 sub. 5, Federal Law 156-FZ (PDU must specify registrar name); Art. 44, Federal Law 156-FZ (registrar requirements)
- Select and execute agreement with a licensed registrar ("reestrodezhatel") for unit holder register
- Registrar name must be stated in the PDU (fund rules) before registration
- **Duration: 1-2 weeks**

### Step 11: Auditor Selection
**Regulatory basis:** Art. 17 para. 1 sub. 6, Federal Law 156-FZ (if PDU stipulates audit contract); Art. 37 para. 1, 156-FZ (audit of fund assets)
- Select qualified audit firm (must be independent of the UK and RBRU per Art. 17, 156-FZ)
- Execute audit services agreement; include auditor name in PDU if audit is provided for
- Report auditor contract via Form 0420516 within 5 business days of signing (per para. 6.16, 6292-U)
- **Duration: 2-3 weeks**

### Step 12: Appraiser Selection (if required by investment declaration)
**Regulatory basis:** Art. 37 para. 2, Federal Law 156-FZ (appraisal of real estate/specified assets)
- For a ZPIF for securities -- independent appraiser typically not required unless PDU includes non-standard assets
- If needed: appraiser must be independent of the UK, RBRU, and registrar per Art. 37 para. 3, 156-FZ
- **Duration: 1-2 weeks if applicable**

---

## PART 2: Licensing Phase

### Required Documents (per 798-P, Chapter 1, para. 1.7; Art. 60.1 para. 5, 156-FZ)

| # | Document | Regulatory Basis |
|---|----------|-----------------|
| 1 | Application for UK license (form per Annex 1, 798-P) | Para. 1.4, 798-P |
| 2 | Charter ("ustav") of the OOO in current edition | Para. 1.7.1, 798-P |
| 3 | Information (questionnaires/ankety) on shareholders/participants owning >10% | Para. 1.7.2, 798-P; Art. 38.1 para. 1, 156-FZ |
| 4 | Questionnaires for CEO, deputy CEO, compliance officer ("kontroler"), board members, chief accountant | Para. 1.7, 798-P; Art. 60.1 para. 5 sub. 7, 156-FZ |
| 5 | Own funds calculation (Form 0420514 equivalent) | Para. 1.7, 798-P; Art. 60.1 para. 5 sub. 8, 156-FZ |
| 6 | State duty payment confirmation (75,000 RUB for UK license per Tax Code Art. 333.33) | Para. 3.1, 798-P |
| 7 | SRO membership confirmation | Para. 1.7, 798-P |
| 8 | Internal documents: investment management rules, conflict of interest policy, internal control rules | Para. 1.7.12, 798-P; Para. 2.1.9, 481-P |
| 9 | Business plan for 3 years | Para. 1.7, 798-P; Para. 2.1.8, 481-P |
| 10 | IT systems description and confirmation | Para. 1.7, 798-P; Para. 2.1.7, 481-P |
| 11 | Documents confirming compliance with AML requirements | Para. 1.7, 798-P; Art. 7, 115-FZ |

### Submission Procedure (per 798-P, Chapter 2)
- Submit electronically via CBR Personal Account ("Lichny kabinet") with enhanced electronic signature (para. 2.1.2, 798-P)
- Alternatively by registered post if no personal cabinet access (para. 2.1.1, 798-P)
- Documents in foreign language must have notarized Russian translation (para. 2.2, 798-P)

### Review Timeline (per 798-P, para. 3.10; Art. 60.1 para. 12, 156-FZ)
- CBR reviews the application and decides within **2 months** from receipt of all required documents (Art. 60.1 para. 12, 156-FZ)
- If CBR identifies defects in the documents, it sends a request for corrections within the review period; applicant has up to **30 business days** to respond (para. 3.2, 798-P)
- CBR conducts on-site or documentary verification of applicant (para. 3.3, 798-P)
- **Total licensing phase: 2-4 months**

---

## PART 3: Post-License / Fund Registration Phase

### Stage 3.1: ZPIF Registration (PDU Registration)
**Regulatory basis:** Art. 19, Federal Law 156-FZ; Art. 17 (PDU content requirements)
- UK develops draft PDU ("Pravila doveritelnogo upravleniya") per Art. 17, 156-FZ including:
  - Fund name, type ("zakryty"), category ("tsennykh bumag")
  - Investment declaration (permissible assets, investment policy)
  - Names of RBRU (specdep), registrar, auditor
  - Unit issue and redemption procedures (for ZPIF: issue only during formation)
  - Fees and expense limits
- RBRU countersigns the PDU draft (Art. 19 para. 1, 156-FZ)
- Submit PDU to CBR for registration (Art. 19, 156-FZ)
- CBR registers the PDU and assigns a fund registration number
- **Duration: 1-2 months for CBR PDU review**

### Stage 3.2: Fund Formation ("Formirovaniye fonda")
**Regulatory basis:** Art. 22-27, Federal Law 156-FZ
- Upon PDU registration, UK opens a transit account ("tranzitny schet") for collecting investor subscriptions
- Formation period cannot exceed **6 months** from PDU registration (Art. 22 para. 1, 156-FZ)
- Minimum fund size must be reached within formation period (as specified in PDU)
- Funds received on transit account during formation
- Upon formation completion: UK files with CBR to confirm fund formation ("otchet o zavershenii formirovaniya")
- RBRU inspects contributed assets and confirms compliance with investment declaration

### Stage 3.3: First NAV Calculation
**Regulatory basis:** Art. 37, 156-FZ; 6292-U para. 6.2
- First NAV ("Stoimost chistykh aktivov" -- SChA) calculation after formation completion
- First Form 0420502 due 10 business days after first reporting period end (month or quarter of formation)
- First Form 0420503 (asset value change) due same deadline

### Stage 3.4: First Regulatory Reports
- Form 0420528: filed within 1 bd of executing RBRU agreement
- Form 0420501: first monthly report due 10 bd after end of first month
- Form 0420514: own funds calculation starts from first month after license receipt
- XBRL reporting system must be operational from day of first reporting obligation

---

## PART 4: Project Timeline (Gantt Chart)

```
PHASE / ACTIVITY                     | Wk1-4  | Wk5-8  | Wk9-12 | Wk13-16| Wk17-20| Wk21-24| Wk25+
-------------------------------------|--------|--------|--------|--------|--------|--------|-------
PRE-LICENSE PHASE                    |        |        |        |        |        |        |
  OOO Registration (Step 1)          |[====]  |        |        |        |        |        |
  Capital Formation (Step 2)         |[====]  |        |        |        |        |        |
  Key Personnel (Step 3)             |[======]|[==]    |        |        |        |        |
  Internal Documents (Step 4)        |   [====|====]   |        |        |        |        |
  IT Infrastructure (Step 5)         |    [===|========]|       |        |        |        |
  AML/KYC System (Step 6)            |   [====|====]   |        |        |        |        |
  Information Security (Step 7)      |    [===|====]   |        |        |        |        |
  SRO Membership (Step 8)            |  [=====|==]     |        |        |        |        |
  RBRU Agreement (Step 9)            |     [==|==]     |        |        |        |        |
  Registrar Agreement (Step 10)      |     [==|==]     |        |        |        |        |
  Auditor Selection (Step 11)        |      [=|====]   |        |        |        |        |
LICENSING PHASE                      |        |        |        |        |        |        |
  Prepare License Package            |        |[=======|==]     |        |        |        |
  Submit to CBR                      |        |        |  [SUB] |        |        |        |
  CBR Review (up to 2 months)        |        |        |  [=====|=======]|        |        |
  Receive License                    |        |        |        |        |[LIC]   |        |
POST-LICENSE / FUND REGISTRATION     |        |        |        |        |        |        |
  Develop and Register PDU           |        |        |   [====|=======]|[==]    |        |
  Fund Formation (up to 6 months)    |        |        |        |        |   [====|========]
  First NAV + Initial Reports        |        |        |        |        |        |        |[===]
OPERATIONS (from ~Month 7-10)        |        |        |        |        |        |        |[===]
```

**Key Milestones:**
- **Month 1:** OOO registered, capital funded (5,000,000 RUB minimum)
- **Month 2-3:** All personnel in place, internal documents complete, IT ready
- **Month 3-4:** SRO membership, RBRU agreement, registrar/auditor engaged -- license package submitted to CBR
- **Month 5-6:** CBR review (2-month window per Art. 60.1 para. 12, 156-FZ)
- **Month 6-7:** License received -- Form 0420528 filed within 1 bd
- **Month 7-9:** PDU developed and registered with CBR (RBRU countersignature required per Art. 19, 156-FZ)
- **Month 9-15:** Fund formation period (max 6 months per Art. 22 para. 1, 156-FZ)
- **Month 15+:** Full ZPIF operations; all monthly XBRL forms active

**Total estimated time from inception to operational ZPIF: 12-18 months**
"""

with open('C:/Agents/AM4/docs/uk_launch_schedule.md', 'w', encoding='utf-8') as f:
    f.write(content)

lines = content.count('\n')
print(f"Written successfully. Lines: {lines}")
