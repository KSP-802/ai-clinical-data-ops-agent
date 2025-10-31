from dataclasses import dataclass
from typing import List

@dataclass
class Plan:
    steps: List[str]

class PlannerAgent:
    def plan_checks(self, present_domains):
        steps = ["Load DM, AE, LB, VS",
                 "Run: USUBJID_NOT_NULL across all domains",
                 "Run: AGE_RANGE and SEX_ALLOWED on DM",
                 "Run: AE_DATES on AE",
                 "Run: LB_ABNORMAL_VALUE_PRESENT on LB",
                 "Aggregate and write quality_report.csv",
                 "Write human-readable findings.md"]
        return Plan(steps=steps)
