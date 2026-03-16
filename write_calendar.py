import os, sys
sys.stdout.reconfigure(encoding='utf-8')

content = r"""# UK (Asset Management Company) Reporting Calendar
## ZPIF for Securities -- OOO Form
### Regulatory basis: Instruction CBR No. 6292-U dated 05.10.2022 (as amended 31.03.2025 No. 7024-U); Regulation No. 482-P; 115-FZ; 152-FZ; Instruction 6496-U; Instruction 4373-U

---

## PART 1: CBR XBRL Reporting Forms for ZPIF UK

Forms submitted via XBRL portal. Taxonomy version 2025-12-30.
Source: para. 6.1-6.25, Instruction CBR No. 6292-U of 05.10.2022 (ed. 31.03.2025 N 7024-U).

| Form | Full Russian Name (transliterated) | Frequency | Deadline | Entry Point File | ZPIF Relevant |
|------|------------------------------------|-----------|----------|-----------------|---------------|
| 0420501 | Obshchie svedeniya ob upravlyayushchey kompanii (General info about UK) | Monthly | 10 bd after month end | ep_nso_uk_m_10rd.xsd | YES |
| 0420502 | Spravka o stoimosti chistykh aktivov AIF/PIF (NAV statement) | Monthly (ZPIF/non-QI); Quarterly (QI-only) | 10 bd after period end | ep_nso_uk_m_10rd.xsd; ep_nso_aif_m_q_y_10rd_0420502.xsd; ep_nso_aif_uk_m_10rd_specdep.xsd | YES -- requires specdep confirmation |
| 0420503 | Otchet o priroste/umenshenii stoimosti imushchestva PIF (fund value change) | Monthly | 10 bd after month end | ep_nso_uk_m_10rd.xsd; ep_nso_aif_m_q_y_10rd_0420503.xsd; ep_nso_aif_uk_m_10rd_specdep.xsd | YES -- requires specdep confirmation |
| 0420504 | Otchet o vladeltsakh investitsionnykh paev PIF (unit holder report) | Monthly | 20 bd after month end | ep_nso_aif_uk_m_q_y_20rd.xsd | YES |
| 0420505 | Otchet o voznagrazhdeniyakh i raskhodakh po DU PIF (fund management fees and expenses) | Annual | 90 cal. days after year end (by Apr 1) | ep_nso_aif_uk_y_90d.xsd | YES |
| 0420511 | Otchet o sdelkakh s otkloneniyem ot rynochnykh tsen >=5% (off-market transactions) | Ad-hoc | 1 bd after triggering transaction | ep_nso_uk_nr_1rd.xsd | YES (if applicable) |
| 0420514 | Raschet sobstvennykh sredstv UK (own funds calculation) | Monthly | 10 bd after month end | ep_nso_uk_m_10rd.xsd | YES |
| 0420520 | Otchet o soblyudenii kodeksa professionalnoy etiki UK (ethics code compliance) | Annual | 30 cal. days after year end | ep_nso_aif_uk_y_30d.xsd (nfo_4) | YES |
| 0420521 | Oborotnaya vedomost po schetam bukhucheta UK (trial balance) | Quarterly; Annual SPOD adjustment | 30 cal. days after quarter; 90 cal. days after year (SPOD) | ep_nso_aif_uk_q_y_30d.xsd; ep_nso_aif_uk_y_90d_spod.xsd | YES |
| 0420522 | Otchet o dokhodakh i raskhodakh AIF/UK (income and expense report) | Quarterly cumulative; Annual SPOD | 30 cal. days after quarter; 90 cal. days | ep_nso_aif_uk_q_y_30d.xsd; ep_nso_aif_uk_y_90d_spod.xsd | YES |
| 0420523 | Svedeniya o pokazatelyakh operatsionnoy nadezhnosti UK (IT/operational reliability) | Quarterly | Q1-Q3: 15 bd after quarter; Q4: Jan 31 | ep_nso_uk_q_15rd.xsd (nfo_2); ep_nso_uk_y_31d.xsd | YES |
| 0420527 | Rasshifrovki pokazateley otcheta o dokhodakh i raskhodakh (breakdown of income/expense) | Quarterly cumulative; Annual SPOD | 30 cal. days after quarter; 90 cal. days (SPOD) | ep_nso_aif_uk_q_y_30d.xsd; ep_nso_aif_uk_y_90d_spod.xsd | YES |
| 0420528 | Svedeniya o spetsializirovannom depozitarii (info on special depositary RBRU) | Ad-hoc | 1 bd after contract event | ep_nso_uk_nr_1rd_0420528.xsd | YES -- notify CBR when RBRU agreement signed |
| 0420529 | Svedeniya ob affilirovannykh litsakh UK (affiliated persons) | Quarterly | Q1-Q3: 30 cal. days; Q4: 45 cal. days | ep_nso_uk_q_30d_0420529.xsd; ep_nso_uk_y_45d_0420529.xsd | YES |
| 0420510 (nfo_3) | Informatsiya o litsakh, kotorym poruchena identifikatsiya (AML delegation info) | Ad-hoc | 5 bd after delegation contract event | ep_nso_aif_uk_nr_5rd.xsd | YES (if AML delegated) |

**Forms NOT applicable to ZPIF for securities:** 0420506, 0420507, 0420508, 0420509, 0420512, 0420513 (pension fund/military housing), 0420525, 0420526 (mortgage coverage/pension returns).

**Special depositary (specdep) requirement:** Forms 0420502 and 0420503 require RBRU countersignature before XBRL submission each month/quarter/year. Entry points: ep_nso_aif_uk_m_10rd_specdep.xsd, ep_nso_aif_uk_q_10rd_specdep.xsd, ep_nso_aif_uk_y_10rd_specdep.xsd.

---

## PART 2: 2026 Annual Calendar -- Core ZPIF UK Forms

Russian public holidays 2026: Jan 1-8, Feb 23, Mar 9, May 1, May 11 (May 9 is Sat), Jun 12, Nov 4, Dec 31.
All dates below are calendar year 2026 unless stated.

| Deadline Date | Period | Forms Due | Basis (6292-U para.) |
|--------------|--------|-----------|----------------------|
| Jan 20, 2026 | Dec 2025 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Jan 31, 2026 | Q4 2025 (IT) | 0420523 | 6.20 |
| Feb 10, 2026 | Dec 2025 (unitholders) | 0420504 | 6.4 (20 bd after Dec 31) |
| Feb 13, 2026 | Jan 2026 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Feb 26, 2026 | Jan 2026 (unitholders) | 0420504 | 6.4 (20 bd after Jan 31) |
| Mar 12, 2026 | Feb 2026 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Mar 26, 2026 | Feb 2026 (unitholders) | 0420504 | 6.4 (20 bd after Feb 28) |
| Apr 1, 2026 | Year 2025 (annual) | 0420505 (fund expenses) | 6.5 (90 cal. days after Dec 31) |
| Apr 14, 2026 | Mar 2026 (monthly + Q1) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Apr 16, 2026 | Mar 2026 (unitholders) | 0420504 | 6.4 (20 bd after Mar 31) |
| Apr 21, 2026 | Q1 2026 (IT) | 0420523 | 6.20 (15 bd after Mar 31) |
| Apr 30, 2026 | Q1 2026 | 0420521, 0420522, 0420527, 0420529 | 6.18, 6.19, 6.23, 6.25 (30 cal.) |
| May 14, 2026 | Apr 2026 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| May 28, 2026 | Apr 2026 (unitholders) | 0420504 | 6.4 |
| Jun 15, 2026 | May 2026 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Jun 26, 2026 | May 2026 (unitholders) | 0420504 | 6.4 |
| Jul 14, 2026 | Jun 2026 (monthly + Q2) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Jul 21, 2026 | Q2 2026 (IT) | 0420523 | 6.20 (15 bd after Jun 30) |
| Jul 28, 2026 | Jun 2026 (unitholders) | 0420504 | 6.4 |
| Jul 30, 2026 | Q2 2026 | 0420521, 0420522, 0420527, 0420529 | 6.18, 6.19, 6.23, 6.25 |
| Aug 13, 2026 | Jul 2026 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Aug 27, 2026 | Jul 2026 (unitholders) | 0420504 | 6.4 |
| Sep 14, 2026 | Aug 2026 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Sep 28, 2026 | Aug 2026 (unitholders) | 0420504 | 6.4 |
| Oct 14, 2026 | Sep 2026 (monthly + Q3) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Oct 21, 2026 | Q3 2026 (IT) | 0420523 | 6.20 (15 bd after Sep 30) |
| Oct 22, 2026 | Sep 2026 (unitholders) | 0420504 | 6.4 |
| Oct 30, 2026 | Q3 2026 | 0420521, 0420522, 0420527, 0420529 | 6.18, 6.19, 6.23, 6.25 |
| Nov 13, 2026 | Oct 2026 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Nov 27, 2026 | Oct 2026 (unitholders) | 0420504 | 6.4 |
| Dec 14, 2026 | Nov 2026 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Dec 25, 2026 | Nov 2026 (unitholders) | 0420504 | 6.4 |
| Jan 20, 2027 | Dec 2026 (monthly) | 0420501, 0420502, 0420503, 0420514 | 6.1, 6.2, 6.3, 6.14 |
| Jan 30, 2027 | Year 2026 (ethics) | 0420520 | 6.17 (30 cal. days after Dec 31) |
| Jan 31, 2027 | Q4 2026 (IT) | 0420523 | 6.20 |
| Feb 14, 2027 | Year 2026 (affiliates Q4) | 0420529 | 6.25 (45 cal. days after Dec 31) |
| Mar 31, 2027 | Year 2026 (SPOD) | 0420521 SPOD, 0420522 SPOD, 0420527 SPOD | 6.18, 6.19, 6.23 (90 cal. days) |
| Apr 1, 2027 | Year 2026 (expenses) | 0420505 | 6.5 (90 cal. days) |

Ad-hoc (file any time within deadline):
- Form 0420511: 1 business day after any off-market transaction (>=5% deviation); per para. 6.11, 6292-U
- Form 0420528: 1 business day after RBRU contract signed or terminated
- Form 0420510 (nfo_3): 5 business days after AML delegation contract; per para. 6.10, 6292-U

---

## PART 3: Non-XBRL Reporting Obligations

### 3.1 AML/KYC -- Rosfinmonitoring
Per Federal Law No. 115-FZ of 07.08.2001 "On Combating Money Laundering" (Art. 7, as amended through 20.02.2026):

| Obligation | Regulatory Basis | Deadline |
|-----------|-----------------|----------|
| Mandatory control transaction reports (CTR) for operations >=600,000 RUB of specified types | Art. 6, Art. 7 para. 2, 115-FZ | 3 business days after identification |
| Suspicious transaction reports (STR) | Art. 7 para. 3, 115-FZ | 3 business days after suspicion arises |
| Develop and register internal AML Rules ("Pravila vnutrennego kontrolya") | Art. 7 para. 2, 115-FZ | Before start of operations; update within 30 days |
| Client KYC records storage | Art. 7 para. 1.1, 115-FZ | Minimum 5 years after end of relationship |

### 3.2 Personal Data -- Roskomnadzor
Per Federal Law No. 152-FZ of 27.07.2006 "On Personal Data" (Art. 22, as amended through 24.06.2025):

| Obligation | Regulatory Basis | Deadline |
|-----------|-----------------|----------|
| Notification of intent to process personal data | Art. 22 para. 1, 152-FZ | Before commencing any personal data processing |
| Security incident notification | Art. 21 para. 3.1, 152-FZ | 24h preliminary / 72h full report to Roskomnadzor |

### 3.3 Public Information Disclosure
Per Instruction CBR No. 6496-U of 02.08.2023 (as amended 07.11.2024), para. 1:
- UK must maintain an official website disclosing: company registration and license details, fee schedule, complaint procedures.
- Updates within 10 business days of any change.

### 3.4 Client Reporting (Trust Management / IDU clients)
Per Regulation CBR No. 482-P of 03.08.2015, Chapter 4 (paras. 4.1-4.5):
- Report on portfolio management activity provided to each IDU (individual trust management) client.
- Must contain: monthly portfolio return dynamics (full management period incl. last 12 months), month-end portfolio values, complete expense and fee breakdown with calculation, custodian and settlement details.
- Note: Para. 1.12 of 482-P states that 482-P does NOT apply to ZPIF trust management. ZPIF investor reporting is governed by PDU terms under Federal Law 156-FZ.

### 3.5 Own Funds (Capital Adequacy)
Per Instruction CBR No. 4373-U of 11.05.2017 (as amended 27.09.2024), paras. 2-3:
- Minimum own funds (MRSS) formula: MRSS = X x DK, where X = 2,000,000 RUB; DK = 2.5 for managers ("upravlyayushchie")
- Result: minimum own funds = **5,000,000 RUB**
- Reported monthly via Form 0420514, within 10 business days of month end (per para. 6.14, 6292-U).
"""

with open('C:/Agents/AM4/docs/uk_reporting_calendar.md', 'w', encoding='utf-8') as f:
    f.write(content)

lines = content.count('\n')
print(f"Written successfully. Lines: {lines}")
