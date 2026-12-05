import json, os, sys

base = r"C:\Users\user\.kimi_openclaw\workspace\plot_stock\data"

for fn in ["raw_data.json", "etf_data.json", "screened_data.json", "weekly_ranking.json"]:
    p = os.path.join(base, fn)
    if not os.path.exists(p):
        print(f"{fn}: MISSING")
        continue
    mtime = os.path.getmtime(p)
    import datetime
    mt = datetime.datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(p, "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            keys = list(d.keys())[:8]
            n = len(d)
            print(f"{fn}: {mt} | {n} keys | first: {keys}")
        elif isinstance(d, list):
            print(f"{fn}: {mt} | list of {len(d)}")
    except Exception as e:
        print(f"{fn}: {mt} | ERROR: {e}")
