import pandas as pd
from pathlib import Path

class ReporterAgent:
    def write_reports(self, results, out_dir='outputs'):
        out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame(results, columns=['Domain','Check','Status','Detail','Count'])
        df.to_csv(out/'quality_report.csv', index=False)
        fails = df[df['Status']=='FAIL']; ok = df[df['Status']=='PASS']
        lines = ["# Quality Findings\n"]
        lines.append(f"✅ Pass: {len(ok)} checks  |  ❌ Fail: {len(fails)} checks\n")
        if not fails.empty:
            lines.append("## Failing Checks\n")
            for _, r in fails.iterrows():
                lines.append(f"- **{r['Domain']} – {r['Check']}**: {r['Detail']}")
        with open(out/'findings.md','w') as f:
            f.write("\n".join(lines))
        return str(out/'quality_report.csv'), str(out/'findings.md')
