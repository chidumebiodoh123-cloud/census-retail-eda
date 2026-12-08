"""
Tidy the Census MRTS workbook (35 yearly sheets, wide layout) into one long table.
Usage: python tidy_mrts.py <input.xlsx> <output_dir>
Output: mrts_tidy.csv (one row = month x block x kind of business) and mrts_qa.json
Rules: header row 5; 'NOT ADJUSTED' and 'ADJUSTED(2)' blocks; footnote rows skipped;
'(S)' -> suppressed, '(NA)' -> not available (both kept as missing with a status, never zero);
'(p)' in month header -> preliminary. TOTAL / CY CUM / PY CUM columns are used for QA only.
"""
import sys, re, json
import numpy as np, pandas as pd
from openpyxl import load_workbook

SRC = sys.argv[1]; OUT = sys.argv[2]
wb = load_workbook(SRC, read_only=True, data_only=True)
MONTH_RE = re.compile(r'^([A-Z][a-z]{2})\.? (\d{4})(\((\w)\))?$')
MON = {m: i for i, m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], 1)}

recs, tot_recs = [], []
for sh in wb.sheetnames:
    rows = list(wb[sh].iter_rows(values_only=True))
    hdr = rows[4]; block = None
    for xl, r in enumerate(rows[5:], start=6):
        a, b = r[0], r[1]
        if isinstance(b, str) and b.strip().upper().startswith('NOT ADJUSTED'): block = 'Not adjusted'; continue
        if isinstance(b, str) and b.strip().upper().startswith('ADJUSTED'): block = 'Adjusted'; continue
        if block is None or not isinstance(b, str) or not b.strip(): continue
        if isinstance(a, str) and a.startswith('('): continue
        if b.startswith(('(', 'Note', 'Estimates', 'Source', 'For surveyed', 'Information')): continue
        naics = '' if a in (None, '') else str(a).strip()
        kind = b.strip()
        for j, h in enumerate(hdr):
            if j < 2 or h in (None, ''): continue
            m = MONTH_RE.match(str(h))
            if m:
                recs.append((sh, xl, block, naics, kind, pd.Timestamp(int(m.group(2)), MON[m.group(1)], 1), m.group(4) == 'p', r[j]))
            elif str(h) == 'TOTAL':
                tot_recs.append((sh, block, naics, kind, r[j]))

df = pd.DataFrame(recs, columns=['source_sheet', 'source_row', 'series_type', 'naics', 'kind', 'month', 'is_preliminary', 'raw'])
df['value_musd'] = pd.to_numeric(df['raw'], errors='coerce')
df['status'] = np.where(df.value_musd.notna(), 'OK',
               np.where(df.raw.astype(str).str.strip() == '(S)', 'Suppressed (S)',
               np.where(df.raw.astype(str).str.strip() == '(NA)', 'Not available (NA)', 'Other')))
def level(n):
    if n == '': return 'Aggregate'
    if ',' in n: return 'Combined'
    return {3: 'Subsector', 4: 'Industry group'}.get(len(n), 'Industry')
df['level'] = df.naics.map(level)
df.loc[df.naics.eq('722'), 'level'] = 'Subsector'
df['year'] = df.month.dt.year; df['mon'] = df.month.dt.month
df = df.drop(columns='raw')

# ---- QA ----
qa = {}
qa['rows'] = len(df); qa['sheets'] = len(wb.sheetnames)
qa['month_min'] = str(df.month.min().date()); qa['month_max'] = str(df.month.max().date())
qa['status_counts'] = df.status.value_counts().to_dict()
qa['other_status'] = int((df.status == 'Other').sum())
qa['dup_keys'] = int(df.duplicated(['series_type', 'naics', 'kind', 'month']).sum())
full = df.groupby('month').size()
qa['months'] = int(df.month.nunique())
exp = pd.date_range(df.month.min(), df.month.max(), freq='MS')
qa['missing_calendar_months'] = [str(d.date()) for d in exp if d not in set(df.month)]
tot = pd.DataFrame(tot_recs, columns=['year', 'series_type', 'naics', 'kind', 'reported_total'])
tot['year'] = tot.year.astype(int); tot['reported_total'] = pd.to_numeric(tot.reported_total, errors='coerce')
tot = tot[tot.series_type == 'Not adjusted']
s = df[(df.series_type == 'Not adjusted') & (df.status == 'OK')].groupby(['year', 'naics', 'kind']).agg(sum_months=('value_musd', 'sum'), n=('value_musd', 'size')).reset_index()
c = tot.merge(s, on=['year', 'naics', 'kind'], how='inner'); c = c[(c.n == 12) & c.reported_total.notna()]
c['diff'] = (c.sum_months - c.reported_total).abs()
qa['total_check_pairs'] = len(c); qa['total_check_max_abs_diff'] = float(c['diff'].max())
qa['total_check_pairs_diff_gt_1'] = int((c['diff'] > 1).sum())
qa['prelim_months'] = sorted(df[df.is_preliminary].month.dt.strftime('%Y-%m').unique().tolist())
df.to_csv(f'{OUT}/mrts_tidy.csv', index=False, date_format='%Y-%m-%d')
json.dump(qa, open(f'{OUT}/mrts_qa.json', 'w'), indent=2)
print(json.dumps(qa, indent=2)); print(df.head(3).to_string())
