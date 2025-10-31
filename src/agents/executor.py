import pandas as pd
import sqlite3, uuid, datetime
from pathlib import Path
from .tools import validators
from .tools.autofix import fix_age_range, fix_ae_dates, fix_lb_abnormal_missing

class ExecutorAgent:
    def run(self, data_dir: str, plan, apply_fixes: bool = False, write_fixed: bool = True, out_dir: str = 'outputs'):
        data_dir = Path(data_dir)
        out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
        fixed_dir = out / 'fixed'
        if apply_fixes and write_fixed:
            fixed_dir.mkdir(parents=True, exist_ok=True)

        dm = pd.read_csv(data_dir/'dm.csv')
        ae = pd.read_csv(data_dir/'ae.csv')
        lb = pd.read_csv(data_dir/'lb.csv')
        vs = pd.read_csv(data_dir/'vs.csv')

        # Run validations
        results = validators.run_all(dm, ae, lb, vs)

        # Autofix (opt-in)
        fixes = []
        if apply_fixes:
            dm2, c1 = fix_age_range(dm)
            ae2, c2 = fix_ae_dates(ae)
            lb2, c3 = fix_lb_abnormal_missing(lb)
            fixes = [
                ('DM','FIX_AGE_RANGE', c1),
                ('AE','FIX_AE_DATES', c2),
                ('LB','FIX_LB_ABN', c3),
            ]
            if write_fixed:
                dm2.to_csv(fixed_dir/'dm.csv', index=False)
                ae2.to_csv(fixed_dir/'ae.csv', index=False)
                lb2.to_csv(fixed_dir/'lb.csv', index=False)
                vs.to_csv(fixed_dir/'vs.csv', index=False)  # unchanged
        else:
            dm2, ae2, lb2 = dm, ae, lb

        # SQLite logging
        dbpath = out / 'audit.db'
        con = sqlite3.connect(dbpath)
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS runs (
                run_id TEXT PRIMARY KEY,
                ts TEXT,
                apply_fixes INTEGER
            )""")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS findings (
                run_id TEXT,
                domain TEXT,
                check_name TEXT,
                status TEXT,
                detail TEXT,
                count INTEGER
            )""")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS fixes (
                run_id TEXT,
                domain TEXT,
                fix_name TEXT,
                count INTEGER
            )""")
        run_id = str(uuid.uuid4())
        cur.execute("INSERT INTO runs(run_id, ts, apply_fixes) VALUES (?, ?, ?)", (run_id, datetime.datetime.utcnow().isoformat(), int(apply_fixes)))
        for r in results:
            cur.execute("INSERT INTO findings(run_id, domain, check_name, status, detail, count) VALUES (?,?,?,?,?,?)",
                        (run_id, r['Domain'], r['Check'], r['Status'], r['Detail'], int(r['Count'])))
        for d, name, cnt in fixes:
            cur.execute("INSERT INTO fixes(run_id, domain, fix_name, count) VALUES (?,?,?,?)", (run_id, d, name, int(cnt)))
        con.commit(); con.close()

        return results, {'run_id': run_id, 'db': str(dbpath), 'fixes': fixes}
