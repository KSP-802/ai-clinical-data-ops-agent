import pandas as pd
from typing import List, Dict

def check_usubjid_not_null(df: pd.DataFrame, domain: str) -> Dict:
    fails = df['USUBJID'].isna().sum()
    return {'Domain': domain, 'Check': 'USUBJID_NOT_NULL', 'Status': 'FAIL' if fails else 'PASS',
            'Detail': f'Null USUBJID rows: {fails}', 'Count': int(fails)}

def check_age_range(dm: pd.DataFrame) -> Dict:
    if 'AGE' not in dm.columns:
        return {'Domain': 'DM', 'Check': 'AGE_RANGE', 'Status': 'NA', 'Detail': 'AGE missing', 'Count': 0}
    out_of = ((dm['AGE'] < 18) | (dm['AGE'] > 90)).sum()
    return {'Domain': 'DM', 'Check': 'AGE_RANGE', 'Status': 'FAIL' if out_of else 'PASS',
            'Detail': f'AGE out of [18,90]: {int(out_of)}', 'Count': int(out_of)}

def check_sex_allowed(dm: pd.DataFrame) -> Dict:
    if 'SEX' not in dm.columns:
        return {'Domain': 'DM', 'Check': 'SEX_ALLOWED', 'Status': 'NA', 'Detail': 'SEX missing', 'Count': 0}
    allowed = {'M','F'}
    bad = (~dm['SEX'].isin(allowed)).sum()
    return {'Domain': 'DM', 'Check': 'SEX_ALLOWED', 'Status': 'FAIL' if bad else 'PASS',
            'Detail': f'Invalid SEX values: {int(bad)}', 'Count': int(bad)}

def check_ae_dates(ae: pd.DataFrame) -> Dict:
    if not set(['AESTDT','AEENDT']).issubset(ae.columns):
        return {'Domain': 'AE', 'Check': 'AE_DATES', 'Status': 'NA', 'Detail': 'AESTDT/AEENDT missing', 'Count': 0}
    ae = ae.copy()
    ae['AESTDT'] = pd.to_datetime(ae['AESTDT'])
    ae['AEENDT'] = pd.to_datetime(ae['AEENDT'])
    bad = (ae['AEENDT'] < ae['AESTDT']).sum()
    return {'Domain': 'AE', 'Check': 'AE_DATES', 'Status': 'FAIL' if bad else 'PASS',
            'Detail': f'AEENDT < AESTDT rows: {int(bad)}', 'Count': int(bad)}

def check_lb_abnormal_value_present(lb: pd.DataFrame) -> Dict:
    if not set(['LBSTAT','LBORRES']).issubset(lb.columns):
        return {'Domain': 'LB', 'Check': 'LB_ABNORMAL_VALUE_PRESENT', 'Status': 'NA', 'Detail': 'LBSTAT/LBORRES missing', 'Count': 0}
    bad = ((lb['LBSTAT']=='ABNORMAL') & (lb['LBORRES'].isna() | (lb['LBORRES'].astype(str)=='') )).sum()
    return {'Domain': 'LB', 'Check': 'LB_ABNORMAL_VALUE_PRESENT', 'Status': 'FAIL' if bad else 'PASS',
            'Detail': f'Abnormal with missing value: {int(bad)}', 'Count': int(bad)}

def run_all(dm: pd.DataFrame, ae: pd.DataFrame, lb: pd.DataFrame, vs: pd.DataFrame) -> List[Dict]:
    results = []
    for domain_name, df in [('DM', dm), ('AE', ae), ('LB', lb), ('VS', vs)]:
        if 'USUBJID' in df.columns:
            results.append(check_usubjid_not_null(df, domain_name))
    results.append(check_age_range(dm))
    results.append(check_sex_allowed(dm))
    results.append(check_ae_dates(ae))
    results.append(check_lb_abnormal_value_present(lb))
    return results
