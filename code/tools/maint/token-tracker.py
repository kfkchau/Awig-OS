#!/usr/bin/env python3
"""Token tracker: who burns what, measured from the seats' own transcripts.
Reads every assistant turn's usage block (the API's own accounting), including
subagent (sidechain) turns, groups by seat and hour, and prices by model family.
Usage: python3 tools/maint/token-tracker.py [--since ISO] [--until ISO] <name>:<transcript.jsonl> ...   (one usage per API message id)
Output: per seat totals, per hour, top 10 heaviest turns, main vs agents."""
import json, sys, collections

# $/MTok: (fresh_in, cache_write, cache_read, out) — family prices, close enough to rank culprits
PRICE = {
  'fable':  (5.0, 6.25, 0.50, 25.0),
  'opus':   (5.0, 6.25, 0.50, 25.0),
  'sonnet': (3.0, 3.75, 0.30, 15.0),
  'haiku':  (0.8, 1.00, 0.08, 4.0),
}
def fam(model):
    m = (model or '')
    for k in PRICE:
        if k in m: return k
    return 'opus'

def main():
    args = sys.argv[1:]
    since = '2026-01-01'
    if args and args[0] == '--since': since = args[1]; args = args[2:]
    until = '9999'
    if args and args[0] == '--until': until = args[1]; args = args[2:]          # 2026-12-11 mtr: a day window for a before-and-after measure (owner's 'go all')
    grand = []
    for spec in args:
        name, path = spec.split(':', 1)
        hours = collections.defaultdict(lambda: [0,0,0,0,0.0,0])
        side  = [0,0,0,0,0.0,0]; main_ = [0,0,0,0,0.0,0]
        turns = []
        seen_ids = set()          # 2026-12-11 mtr: a transcript repeats one API message's usage on each of its content blocks; count ONE usage per message id (it counted a turn two or three times)
        with open(path) as f:
            for line in f:
                if '"usage"' not in line or '"assistant"' not in line: continue
                try: d = json.loads(line)
                except Exception: continue
                if d.get('type') != 'assistant': continue
                ts = d.get('timestamp','')
                if ts < since or ts >= until: continue
                mid = (d.get('message') or {}).get('id')
                if mid:
                    if mid in seen_ids: continue
                    seen_ids.add(mid)
                u = (d.get('message') or {}).get('usage') or {}
                fi = u.get('input_tokens',0); cw = u.get('cache_creation_input_tokens',0)
                cr = u.get('cache_read_input_tokens',0); out = u.get('output_tokens',0)
                p = PRICE[fam((d.get('message') or {}).get('model'))]
                cost = (fi*p[0] + cw*p[1] + cr*p[2] + out*p[3]) / 1e6
                b = hours[ts[:13]]
                for i,v in enumerate((fi,cw,cr,out)): b[i]+=v
                b[4]+=cost; b[5]+=1
                t = side if d.get('isSidechain') else main_
                for i,v in enumerate((fi,cw,cr,out)): t[i]+=v
                t[4]+=cost; t[5]+=1
                turns.append((cost, ts, fi+cw, cr, out, bool(d.get('isSidechain'))))
        tot = [main_[i]+side[i] for i in range(5)]
        grand.append((name, tot, main_, side, hours, sorted(turns)[-8:]))
    print(f"{'seat':8} {'fresh-in':>10} {'cache-wr':>10} {'cache-rd':>12} {'out':>9} {'~$':>8}")
    for name, tot, m, s, hours, top in sorted(grand, key=lambda g:-g[1][4]):
        print(f"{name:8} {tot[0]:>10,} {tot[1]:>10,} {tot[2]:>12,} {tot[3]:>9,} {tot[4]:>8.2f}")
        print(f"  main   ${m[4]:.2f} in {m[5]} turns | agents ${s[4]:.2f} in {s[5]} turns")
        worst = sorted(hours.items(), key=lambda kv:-kv[1][4])[:3]
        for h,b in worst: print(f"  hour {h}  ${b[4]:.2f}  ({b[5]} turns, cache-wr {b[1]:,}, cache-rd {b[2]:,})")
    print("\nTOP SINGLE TURNS (cost, when, fresh-in, cache-read, out, agent?)")
    allt = sorted([t for g in grand for t in g[5]])[-10:]
    for c,ts,fin,cr,out,sc in reversed(allt):
        print(f"  ${c:5.2f}  {ts}  fresh {fin:>8,}  cread {cr:>9,}  out {out:>6,}  {'AGENT' if sc else 'seat'}")
if __name__ == '__main__': main()
