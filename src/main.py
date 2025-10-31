import argparse, os
from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.reporter import ReporterAgent
from crew import assemble_crew

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=str, default='./data')
    parser.add_argument('--use-llm', type=str, default=os.getenv('USE_LLM','false'))
    parser.add_argument('--apply-fixes', action='store_true')
    parser.add_argument('--no-write-fixed', action='store_true', help='Do not write fixed datasets even if applying fixes')
    args = parser.parse_args()

    use_llm = str(args.use_llm).lower() in ('1','true','yes')
    crew = assemble_crew() if use_llm else None

    planner = PlannerAgent()
    plan = planner.plan_checks(present_domains=['DM','AE','LB','VS'])

    executor = ExecutorAgent()
    results, meta = executor.run(
        args.data, plan,
        apply_fixes=args.apply_fixes,
        write_fixed=(not args.no_write_fixed)
    )

    reporter = ReporterAgent()
    report_csv, findings_md = reporter.write_reports(results, out_dir='outputs')

    print('✅ Completed. Reports:')
    print(' -', report_csv)
    print(' -', findings_md)
    print('🔎 Audit DB:', meta['db'])
    print('🆔 Run ID :', meta['run_id'])
    if meta['fixes']:
        print('🛠  Fixes  :', meta['fixes'])

if __name__ == '__main__':
    main()
