import json

with open('data/screened_data.json', encoding='utf-8') as f:
    d = json.load(f)

def row(s):
    m = s.get('margin') or {}
    chg = round(s.get('change_pct', 0) or 0, 2)
    fh = s.get('big_holder_change')
    fh_s = round(fh, 2) if isinstance(fh, (int, float)) else fh
    return (f"{s['stock_id']} {s['stock_name']} | close {s.get('close')} ({chg}%) | "
            f"foreign {s.get('foreign_net')} trust {s.get('trust_net')} | "
            f"big_holder {s.get('big_holder_pct')}% / {fh_s} | score {s.get('score')} | "
            f"margin {m.get('margin_change')} ({m.get('margin_change_pct')}) | "
            f"short {m.get('short_change')} ratio {m.get('ratio')}")

out = []
out.append(f"update_time: {d['update_time']}  total_screened: {d['total']}")
out.append('')
out.append('=== DUAL 00981A foreign+trust consec buy (%d) ===' % len(d['dual_certified']))
out += [row(s) for s in d['dual_certified']]
out.append('')
out.append('=== DUAL 00982A +big holder (%d) by score ===' % len(d['dual_certified_982a']))
out += [row(s) for s in sorted(d['dual_certified_982a'], key=lambda x: -x.get('score', 0))]
out.append('')
out.append('=== TRIPLE (%d) by score, top 15 ===' % len(d['triple_certified']))
out += [row(s) for s in sorted(d['triple_certified'], key=lambda x: -x.get('score', 0))[:15]]
out.append('')

# Anomaly scan: foreign net sell > 5,000,000 shares OR price change > 5%
screened = d.get('screened', [])
if screened and isinstance(screened[0], dict):
    pool = screened
else:
    pool = d.get('watchlist', [])

anom_foreign = [s for s in pool if (s.get('foreign_net') or 0) < -5_000_000]
anom_price = [s for s in pool if abs(s.get('change_pct') or 0) > 5]
out.append('=== ANOMALIES: foreign net sell > 5,000,000 shares ===')
out += [row(s) for s in sorted(anom_foreign, key=lambda x: x.get('foreign_net') or 0)]
out.append('')
out.append('=== ANOMALIES: price change > 5% ===')
out += [row(s) for s in sorted(anom_price, key=lambda x: -(x.get('change_pct') or 0))]
out.append('')

# Margin spike top
ms = d.get('margin_spike', [])
out.append('=== MARGIN SPIKE (%d) top 15 by margin_change_pct ===' % len(ms))
out += [row(s) for s in sorted(ms, key=lambda x: -((x.get('margin') or {}).get('margin_change_pct') or 0))[:15]]
out.append('')

# Top foreign buy / sell across screened pool
out.append('=== TOP foreign BUY (screened pool) ===')
out += [row(s) for s in sorted(pool, key=lambda x: -(x.get('foreign_net') or 0))[:10]]
out.append('')
out.append('=== TOP foreign SELL (screened pool) ===')
out += [row(s) for s in sorted(pool, key=lambda x: (x.get('foreign_net') or 0))[:10]]

with open('_daily_report_extract.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('written', len(pool), 'pool size')
