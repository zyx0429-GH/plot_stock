# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('data/raw_data.json','r',encoding='utf-8') as f:
    raw = json.load(f)
with open('data/screened_data.json','r',encoding='utf-8') as f:
    scr = json.load(f)

def info(sid):
    s = raw.get(sid, {})
    i = s.get('info', {})
    margin = s.get('margin', {})
    mc = margin.get('margin_change',0) if isinstance(margin, dict) else 0
    mb = margin.get('margin_balance',0) if isinstance(margin, dict) else 0
    return dict(name=i.get('stock_name',''), close=i.get('close',0),
                chg=round(i.get('change_pct',0) or 0,2),
                vol=i.get('volume',0),
                foreign=i.get('foreign_net',0) or 0,
                trust=i.get('trust_net',0) or 0,
                mb=mb, mc=mc)

print('update_time:', scr.get('update_time'))
print()
for label, key in [('00981A dual','dual_certified'), ('00982A dual','dual_certified_982a'), ('TRIPLE','triple_certified')]:
    print('===', label, '===')
    for sid in scr.get(key, []):
        d = info(sid)
        print(f"{sid} {d['name']} close={d['close']} chg={d['chg']:+.2f}% foreign={d['foreign']:+,.0f} trust={d['trust']:+,.0f} margin_bal={d['mb']:,} margin_chg={d['mc']:+,.0f}")
    print()

# Abnormal scan: foreign net sell > 5,000,000 shares? or >500萬 NTD? use >500萬 shares AND chg >5%
print('=== ABNORMAL: chg > +5% or < -5% (all watchlist) ===')
for sid in list(raw.keys()):
    d = info(sid)
    if abs(d['chg']) > 5 and d['close'] > 0:
        flag = []
        if d['foreign'] < -5000000: flag.append('FOREIGN_SELL>5M')
        print(f"{sid} {d['name']} chg={d['chg']:+.2f}% foreign={d['foreign']:+,.0f} {' '.join(flag)}")

print()
print('=== ABNORMAL: foreign net sell > 5,000,000 shares ===')
cnt = 0
for sid in list(raw.keys()):
    d = info(sid)
    if d['foreign'] < -5000000:
        cnt += 1
        print(f"{sid} {d['name']} chg={d['chg']:+.2f}% foreign={d['foreign']:+,.0f} trust={d['trust']:+,.0f}")
if cnt == 0: print('(none)')

print()
print('=== margin spike list ===')
for sid in scr.get('margin_spike', [])[:20]:
    d = info(sid)
    print(f"{sid} {d['name']} margin_chg={d['mc']:+,.0f} bal={d['mb']:,} chg={d['chg']:+.2f}%")
