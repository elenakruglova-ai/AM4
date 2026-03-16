# -*- coding: utf-8 -*-
"""
Final comparison script: LawList.md vs downloaded files.
Uses 'cmd /c dir /b' to get proper UTF-8 filenames on Windows.
Improved matching for codexes, base standards, and other edge cases.
"""
import os
import sys
import io
import re
import subprocess
from collections import OrderedDict
import unicodedata

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

lawlist_path = r'C:\Agents\AM4\downloads\LawList.md'
downloads_dir = r'C:\Agents\AM4\downloads\downloads'
report_path = r'C:\Agents\AM4\downloads\comparison_report.md'

###############################################################################
# STEP 1: Get actual filenames via cmd /c dir (UTF-8)
###############################################################################

result = subprocess.run(
    ['cmd', '/c', 'dir', '/b', os.path.join(downloads_dir, '*.txt')],
    capture_output=True
)
raw_filenames = result.stdout.decode('utf-8', errors='replace').strip().split('\r\n')
files = sorted([f.strip() for f in raw_filenames if f.strip()])

print(f"Found {len(files)} .txt files in downloads folder")

###############################################################################
# STEP 2: Parse LawList.md
###############################################################################

with open(lawlist_path, 'r', encoding='utf-8') as f:
    raw = f.read()

all_lines = raw.split('\n')

entries = []
current_section = ""
buf = []

for line in all_lines:
    stripped = line.strip()

    if stripped.startswith('**') and stripped.endswith('**'):
        if buf:
            entries.append((current_section, ' '.join(buf).strip()))
            buf = []
        current_section = stripped.strip('* ').strip()
        continue

    if stripped == '':
        if buf:
            entries.append((current_section, ' '.join(buf).strip()))
            buf = []
    else:
        buf.append(stripped)

if buf:
    entries.append((current_section, ' '.join(buf).strip()))

# Post-process
documents = []
for section, text in entries:
    # Skip the classification reference and subsequent classification codes
    if 'классификатор' in text.lower():
        continue
    # Skip pure classification lines like "1.9. Президент...", "8.12.8. Ответственность..."
    if re.match(r'^\d+\.[\d.]*\s', text) and len(text) < 120:
        # But don't skip if it's clearly a legal document
        if not any(kw in text.lower() for kw in ['закон', 'кодекс', 'указ', 'положение',
                                                    'указание', 'постановление', 'распоряжение',
                                                    'стандарт', 'инструкция', 'приказ',
                                                    'федеральный']):
            continue
    # Skip escaped markdown numbers like "3\. Гражданское право"
    if re.match(r'^\d+\\\.', text):
        continue

    # Handle merged КоАП + АПК
    if 'N 195-ФЗ' in text and 'N 95-ФЗ' in text:
        m = re.search(r'["\u201c]Арбитражный', text)
        if not m:
            m = re.search(r'Арбитражный', text)
        if m:
            documents.append((section, text[:m.start()].strip()))
            documents.append((section, text[m.start():].strip()))
        else:
            documents.append((section, text))
        continue

    # Handle merged 39-ФЗ line
    if 'N 39-ФЗ' in text and 'N 325-ФЗ' in text and text.count('Федеральный закон') >= 2:
        idx = text.find('Федеральный закон', text.find('Федеральный закон') + 1)
        if idx > 0:
            documents.append((section, text[:idx].strip()))
            # 325-ФЗ exists as separate entry; skip duplicate
        else:
            documents.append((section, text))
        continue

    documents.append((section, text))

# Dedup
seen = set()
deduped = []
for sec, text in documents:
    nums = tuple(sorted(re.findall(r'N\s+\d+(?:-\d+)?(?:-ФЗ)?', text)))
    dates = re.findall(r'\d{2}\.\d{2}\.\d{4}', text)
    primary_date = dates[0] if dates else ''
    key = (nums, primary_date)
    if key != ((), '') and key in seen:
        continue
    if key != ((), ''):
        seen.add(key)
    deduped.append((sec, text))

documents = deduped
print(f"Parsed {len(documents)} unique documents from LawList.md")

###############################################################################
# STEP 3: Normalize text for comparison
###############################################################################

def norm(s):
    """Normalize Unicode text: NFC, decompose й -> и+breve, lowercase."""
    s = unicodedata.normalize('NFC', s)
    return s.lower()

def extract_numbers(text):
    """Extract N-numbers: e.g., '39-ФЗ', '481-П', '2300-1'."""
    return re.findall(r'N\s+(\d+(?:-\d+)?(?:-(?:ФЗ|П|У|И|р|пз-н))?)', text)

def extract_dates(text):
    return re.findall(r'(\d{2}\.\d{2}\.\d{4})', text)

def get_keywords(text, min_len=4):
    """Extract meaningful Cyrillic words."""
    ntext = norm(text)
    words = set(re.findall(r'[а-яёА-ЯЁ]{' + str(min_len) + r',}', ntext))
    stop = {'российской', 'федерации', 'банка', 'россии', 'ценных', 'бумаг',
            'рынке', 'рынка', 'деятельности', 'порядке', 'требованиях',
            'отдельных', 'некоторых', 'изменений', 'внесении', 'закон',
            'федеральный', 'указание', 'положение', 'указ', 'постановление'}
    return words - stop

###############################################################################
# STEP 4: Match documents to files
###############################################################################

def score_match(doc_text, filename):
    """Score how well doc_text matches filename. Higher = better."""
    score = 0

    doc_nums = set(extract_numbers(doc_text))
    file_nums = set(extract_numbers(filename))
    doc_dates = extract_dates(doc_text)
    file_dates = extract_dates(filename)

    # --- Number matching ---
    common_nums = doc_nums & file_nums
    if common_nums:
        score += 50
        # Also check primary date match
        if doc_dates and file_dates and doc_dates[0] == file_dates[0]:
            score += 40
        elif set(doc_dates) & set(file_dates):
            score += 20
    else:
        # No exact number match - check if the number appears in the filename differently
        # For truncated filenames, try matching just the numeric part
        for dn in doc_nums:
            num_part = re.match(r'(\d+)', dn)
            if num_part:
                num_val = num_part.group(1)
                if f'N {num_val}' in filename or f'N {num_val}-' in filename:
                    score += 45
                    if doc_dates and file_dates and doc_dates[0] == file_dates[0]:
                        score += 35
                    break

    # --- Keyword matching for entries without standard numbers ---
    if not doc_nums or score < 60:
        doc_kw = get_keywords(doc_text, 5)
        file_kw = get_keywords(filename, 5)
        common = doc_kw & file_kw
        if len(common) >= 5:
            kw_score = 40 + len(common) * 3
            score = max(score, kw_score)

    return score


# --- Special codex matcher ---
def match_codex(doc_text, filename):
    """Special matcher for codex entries that don't have N-numbers in filenames."""
    dt = norm(doc_text)
    fn = norm(filename)

    codex_types = [
        ('гражданский кодекс', 'часть первая'),
        ('гражданский кодекс', 'часть вторая'),
        ('гражданский кодекс', 'часть третья'),
        ('гражданский кодекс', 'часть четвертая'),
        ('налоговый кодекс', 'часть первая'),
        ('налоговый кодекс', 'часть вторая'),
        ('кодекс российской федерации об административных правонарушениях', ''),
        ('арбитражный процессуальный кодекс', ''),
        ('уголовный кодекс', ''),
        ('семейный кодекс', ''),
        ('трудовой кодекс', ''),
        ('гражданский процессуальный кодекс', ''),
    ]

    for codex_name, part in codex_types:
        if codex_name in dt:
            # Check if filename contains the same codex name (possibly truncated)
            # Use first significant word
            codex_key = codex_name.split()[0]  # "гражданский", "налоговый", etc.
            if codex_key in fn:
                # For multi-part codexes, verify the part matches
                if part:
                    if part in dt and part in fn:
                        return 90
                    elif part in dt and part not in fn:
                        # Filename might be truncated. Check for specific part keywords
                        # e.g., "часть первая" -> "первая" or "первая" in fn
                        part_word = part.split()[-1]  # "первая", "вторая", etc.
                        if part_word in fn:
                            return 90
                        continue  # Part mismatch
                else:
                    # No part requirement (single codex)
                    # But need to distinguish "гражданский кодекс" from "гражданский процессуальный кодекс"
                    if 'процессуальный' in codex_name and 'процессуальный' not in fn:
                        continue
                    if 'процессуальный' not in codex_name and 'процессуальный' in fn:
                        continue
                    return 90
    return 0


# --- Special base standard matcher ---
def match_base_standard(doc_text, filename):
    """Match base standards by keyword overlap since they lack N-numbers."""
    dt = norm(doc_text)
    fn = norm(filename)

    if 'базовый стандарт' not in dt and 'базовый стандарт' not in fn:
        return 0
    if 'базовый стандарт' not in dt or 'базовый стандарт' not in fn:
        return 0

    # Match by key activity type
    activities = [
        'брокер',
        'управляющ',
        'депозитар',
        'защит',  # "защиты прав"
    ]

    for act in activities:
        if act in dt and act in fn:
            return 85

    return 0


# --- Special Постановление Пленума matcher ---
def match_plenum(doc_text, filename):
    """Match Пленум decisions which may have unusual N-number formats."""
    dt = norm(doc_text)
    fn = norm(filename)

    if 'постановление пленума' not in dt or 'постановление пленума' not in fn:
        return 0

    # Try to match by Пленум number (N XX)
    doc_plenums = re.findall(r'n\s+(\d+)', dt)
    file_plenums = re.findall(r'n\s+(\d+)', fn)

    if doc_plenums and file_plenums:
        common = set(doc_plenums) & set(file_plenums)
        if common:
            # Also verify date if possible
            doc_dates = extract_dates(doc_text)
            file_dates = extract_dates(filename)
            if doc_dates and file_dates:
                if doc_dates[0] == file_dates[0]:
                    return 95
                elif set(doc_dates) & set(file_dates):
                    return 85
            return 75

    return 0


# --- Perform matching ---
THRESHOLD = 60

found = []
missing = []
matched_file_set = set()

for sec, doc_text in documents:
    best_score = 0
    best_file = None

    for fname in files:
        if fname in matched_file_set:
            continue

        # Standard score
        s = score_match(doc_text, fname)

        # Special matchers
        s = max(s, match_codex(doc_text, fname))
        s = max(s, match_base_standard(doc_text, fname))
        s = max(s, match_plenum(doc_text, fname))

        if s > best_score:
            best_score = s
            best_file = fname

    if best_score >= THRESHOLD and best_file:
        found.append({
            'section': sec,
            'text': doc_text,
            'filename': best_file,
            'score': best_score,
        })
        matched_file_set.add(best_file)
    else:
        missing.append({
            'section': sec,
            'text': doc_text,
            'best_score': best_score,
            'best_file': best_file,
        })

extra_files = [f for f in files if f not in matched_file_set]

###############################################################################
# STEP 5: Generate report
###############################################################################

# Pre-compute real_missing (filter out classification codes that are not actual documents)
real_missing = []
for doc in missing:
    t = doc['text']
    if re.match(r'^\d+[\\.][\d.]*\s', t) and len(t) < 120:
        continue
    if t.startswith('**') and t.endswith('**'):
        continue
    real_missing.append(doc)

rpt = []
rpt.append("# Comparison Report: LawList.md vs Downloaded Files")
rpt.append("")
rpt.append("**Date:** 2026-03-10")
rpt.append("")
rpt.append("## Summary")
rpt.append("")
rpt.append("| Metric | Count |")
rpt.append("|--------|-------|")
rpt.append(f"| Documents in LawList.md (actual legal documents) | {len(found) + len(real_missing)} |")
rpt.append(f"| .txt files in downloads folder | {len(files)} |")
rpt.append(f"| **FOUND (matched)** | **{len(found)}** |")
rpt.append(f"| **MISSING (not downloaded)** | **{len(real_missing)}** |")
rpt.append(f"| **EXTRA (downloaded but not in list)** | **{len(extra_files)}** |")
rpt.append("")

# --- FOUND ---
rpt.append("---")
rpt.append("")
rpt.append("## FOUND: Documents from LawList.md with matching downloaded files")
rpt.append("")

found_by_section = OrderedDict()
for item in found:
    sec = item['section']
    if sec not in found_by_section:
        found_by_section[sec] = []
    found_by_section[sec].append(item)

num = 0
for sec, items in found_by_section.items():
    rpt.append(f"### {sec}")
    rpt.append("")
    for item in items:
        num += 1
        dt = item['text']
        if len(dt) > 300:
            dt = dt[:300] + "..."
        rpt.append(f"{num}. **LawList:** {dt}")
        rpt.append(f"   - **File:** `{item['filename']}`")
        rpt.append(f"   - Match confidence: {item['score']}")
        rpt.append("")

# --- MISSING ---
rpt.append("---")
rpt.append("")
rpt.append("## MISSING: Documents from LawList.md WITHOUT a matching downloaded file")
rpt.append("")

if real_missing:
    missing_by_section = OrderedDict()
    for doc in real_missing:
        sec = doc['section']
        if sec not in missing_by_section:
            missing_by_section[sec] = []
        missing_by_section[sec].append(doc)

    num = 0
    for sec, docs in missing_by_section.items():
        rpt.append(f"### {sec}")
        rpt.append("")
        for doc in docs:
            num += 1
            dt = doc['text']
            if len(dt) > 400:
                dt = dt[:400] + "..."
            best_info = ""
            if doc.get('best_file') and doc.get('best_score', 0) > 0:
                best_info = f" (closest file: `{doc['best_file']}`, score: {doc['best_score']})"
            rpt.append(f"{num}. {dt}{best_info}")
            rpt.append("")
else:
    rpt.append("*None -- all documents have been downloaded!*")
    rpt.append("")

# --- EXTRA ---
rpt.append("---")
rpt.append("")
rpt.append("## EXTRA: Downloaded files NOT matching any entry in LawList.md")
rpt.append("")

if extra_files:
    for i, fname in enumerate(extra_files, 1):
        rpt.append(f"{i}. `{fname}`")
    rpt.append("")
else:
    rpt.append("*None -- all downloaded files match an entry!*")
    rpt.append("")

report_text = '\n'.join(rpt)

with open(report_path, 'w', encoding='utf-8') as f:
    f.write(report_text)

# Console summary
print(f"\nReport saved to: {report_path}")
print(f"\n{'='*60}")
print(f"SUMMARY")
print(f"{'='*60}")
print(f"Documents in LawList.md:         {len(documents)}")
print(f"Downloaded .txt files:           {len(files)}")
print(f"FOUND (matched):                 {len(found)}")
print(f"MISSING (not downloaded):        {len(real_missing)}")
print(f"EXTRA (not in LawList.md):       {len(extra_files)}")
print(f"Non-document lines filtered:     {len(missing) - len(real_missing)}")

if real_missing:
    print(f"\n{'='*60}")
    print(f"MISSING DOCUMENTS")
    print(f"{'='*60}")
    for doc in real_missing:
        text = doc['text']
        if len(text) > 140:
            text = text[:140] + "..."
        print(f"  - [{doc['section'][:50]}] {text}")

if extra_files:
    print(f"\n{'='*60}")
    print(f"EXTRA FILES (not in LawList.md)")
    print(f"{'='*60}")
    for fname in extra_files:
        print(f"  - {fname}")
