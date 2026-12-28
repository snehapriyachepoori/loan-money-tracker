"""Works out the monthly AWS cost without AI, then adds the AI cost from ai_cost.py.
Prices: AWS's own public price list for Mumbai (files dated 10 to 18 December 2026), before tax. Sizes are OUR GUESS, not tested.
Left out: tax, staff, support plan, log storage, security services, data leaving AWS, test copy of the system and building."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import ai_cost
P = {'db.t4g.micro one': 0.021, 'db.t4g.medium two': 0.167, 'db.m7g.large two': 0.479,      # database, dollars an hour. "two" = a live second copy
     'disk one': 0.131, 'disk two': 0.262, 'backup': 0.095,                                  # dollars for 1 GB in a month
     'cpu': 0.02383, 'memory': 0.00261, 'balancer': 0.0266, 'balancer unit': 0.008, 'private door': 0.013, 'key': 1.0}   # hour, hour, hour, hour, hour, month
H = 730
# database, hours on, disk GB, extra backup GB, app copies (1 cpu, 2 GB), private doors, keys
SIZES = {'Practice, on 10 hours': ('db.t4g.micro one', 10, 20, 0, 0, 0, 0, None), 'Practice, left on all month': ('db.t4g.micro one', H, 20, 0, 0, 0, 0, None),
         'First version': ('db.t4g.medium two', H, 50, 50, 2, 10, 2, 'First version'), 'Full bank': ('db.m7g.large two', H, 200, 200, 4, 10, 4, 'Full bank')}

def work():
    ai, out = ai_cost.work(), {}
    for name, (db, on, disk, backup, apps, doors, keys, size) in SIZES.items():
        d = {'database': P[db] * on, 'disk and backup': disk * P['disk ' + db.split()[1]] + backup * P['backup'], 'app': apps * (P['cpu'] + 2 * P['memory']) * H,
             'network': ((P['balancer'] + P['balancer unit']) * H if apps else 0) + doors * P['private door'] * H, 'keys': keys * P['key']}
        rs = {k: round(v * ai_cost.RUPEES) for k, v in d.items()}; cloud = sum(rs.values()); a = ai[size]['own_rs_month'] if size else 0
        out[name] = {**rs, 'cloud_rs_month': cloud, 'ai_rs_month': a, 'total_rs_month': cloud + a, 'total_rs_borrower_year': round((cloud + a) * 12 / ai[size]['borrowers']) if size else None}
    return out

if __name__ == '__main__':
    r = work(); (pathlib.Path(__file__).resolve().parent / 'cloud_cost_results.json').write_text(json.dumps(r, indent=1), encoding='utf-8', newline='\n')
    for k, v in r.items(): print(k, v)
