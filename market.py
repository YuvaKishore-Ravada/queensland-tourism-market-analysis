"""Rebuild the market brief and GitHub charts from published TEQ estimates."""
import csv
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
SOURCE = 'https://teq.queensland.com/content/dam/teq/corporate/corporate-searchable-assets/industry/research/dots-and-ivs-uploads/ye-dec-2025/DoTS%20Snaphot%20Year%20Ending%20Dec%202025.pdf'
with (ROOT/'tourism-market.csv').open() as f:
    rows = list(csv.DictReader(f))
rates = {}
shares = {}
for row in rows:
    total, holiday, business, vfr, visitors = [float(row[k]) for k in list(row)[1:]]
    assert 0 < holiday + business + vfr <= total and visitors > 0
    rates[row['region']] = holiday * 1e6 / visitors
    shares[row['region']] = 100 * holiday / total

def figure(filename, title, values, ceiling, fmt):
    pieces = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 205" role="img"><title>{title}</title><rect width="700" height="205" fill="#f5f5ee"/><g font-family="sans-serif" fill="#163e39"><text x="18" y="30" font-size="19">{title}</text>']
    for i,(region,value) in enumerate(values.items()):
        y = 57 + 48*i
        width = 420 * value / ceiling
        pieces.append(f'<text x="18" y="{y+17}">{escape(region)}</text><rect x="155" y="{y}" width="{width:.1f}" height="23" fill="#16716c"/><text x="{165+width:.1f}" y="{y+17}">{fmt(value)}</text>')
    (ROOT/'reports'/filename).write_text(''.join(pieces)+'</g></svg>')

figure('holiday-yield.svg','Holiday expenditure per overnight holiday visitor (AUD)',rates,1600,lambda v:f'${v:,.0f}')
figure('holiday-share.svg','Holiday share of all domestic overnight expenditure',shares,100,lambda v:f'{v:.1f}%')
premium = rates['Gold Coast']/rates['Brisbane']-1
brief = f"""# Where should a Queensland tour operator test a premium holiday offer?

**Pilot on the Gold Coast.** For the year ending December 2025, Brisbane attracted more domestic overnight holiday visitors (3.16 million versus 2.83 million), yet the Gold Coast recorded higher holiday expenditure ($4.22 billion versus $3.74 billion). A ranking by visitor volume alone would put the pilot in a different region.

![Holiday spend per visitor](reports/holiday-yield.svg)

Gold Coast expenditure averaged ${rates['Gold Coast']:,.0f} per holiday visitor, {premium:.0%} above Brisbane. This includes accommodation and other trip expenses. Longer stays or different accommodation costs could explain the gap.

![Holiday share of regional spend](reports/holiday-share.svg)

The Sunshine Coast also depends heavily on leisure travel, but its average spend per holiday visitor was ${rates['Sunshine Coast']:,.0f}. Brisbane has a broader mix, including $1.81 billion in business travel spending. A holiday-only comparison would understate its appeal for a business-events operator.

## Decision and validation

Test a premium itinerary in a small Gold Coast campaign. Compare booking conversion, acquisition cost and gross margin against a comparable Brisbane offer, matching travel dates and channel. Regional spending establishes the case for a test. Pricing, profit and incremental demand require booking-level evidence.

## Research and reproducibility

The IFN619 assignment supplied the regional tourism question. Its ten unique news headlines cannot measure market size. This AI-assisted extension uses Tourism and Events Queensland's Domestic Tourism Statistics Snapshot, year ending December 2025, tables on pages 7–8. The CSV transcribes published estimates in AUD millions and visitor counts. Divide holiday expenditure by holiday visitors for spend per visitor, and by all overnight expenditure for holiday share. Estimates are rounded and aggregate. Comparisons cover three regions and one annual period.

[Official source]({SOURCE}) · [Input data](tourism-market.csv) · [Analysis code](market.py)

Run `python3 market.py` to rebuild both charts and the brief. The earlier [headline-screening demo](review-desk.html) explores a separate editorial question.
"""
(ROOT/'README.md').write_text(brief)
import re
parts=[]
for paragraph in brief.strip().split('\n\n'):
    if paragraph.startswith('!['):
        alt,src=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',paragraph).groups()
        parts.append(f'<img src="{src}" alt="{alt}">')
        continue
    tag='h1' if paragraph.startswith('# ') else 'h2' if paragraph.startswith('## ') else 'p'
    content=escape(paragraph.lstrip('# ')).replace('**','').replace(chr(96),'')
    content=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',content)
    parts.append(f'<{tag}>{content}</{tag}>')
(ROOT/'index.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Queensland tourism market analysis</title><style>body{max-width:790px;margin:5vh auto;padding:0 24px;color:#183b37;font:18px/1.65 system-ui}h1{font:clamp(2.2rem,5vw,3.7rem)/1.1 Georgia}img{width:100%}a{color:#12625d}</style><main>'+''.join(parts)+'</main></html>')
