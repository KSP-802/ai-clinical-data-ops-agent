import pandas as pd

def fix_age_range(dm: pd.DataFrame, low=18, high=90):
    dm = dm.copy()
    if 'AGE' not in dm.columns:
        return dm, 0
    mask_low = dm['AGE'] < low
    mask_high = dm['AGE'] > high
    cnt = int(mask_low.sum() + mask_high.sum())
    if cnt:
        dm.loc[mask_low, 'AGE'] = low
        dm.loc[mask_high, 'AGE'] = high
        dm['FIX_AGE_RANGE'] = 0
        dm.loc[mask_low | mask_high, 'FIX_AGE_RANGE'] = 1
    return dm, cnt

def fix_ae_dates(ae: pd.DataFrame):
    ae = ae.copy()
    if not set(['AESTDT','AEENDT']).issubset(ae.columns):
        return ae, 0
    ae['AESTDT'] = pd.to_datetime(ae['AESTDT'])
    ae['AEENDT'] = pd.to_datetime(ae['AEENDT'])
    mask = ae['AEENDT'] < ae['AESTDT']
    cnt = int(mask.sum())
    if cnt:
        # swap start/end for these rows (conservative autofix)
        tmp = ae.loc[mask, 'AESTDT'].copy()
        ae.loc[mask, 'AESTDT'] = ae.loc[mask, 'AEENDT']
        ae.loc[mask, 'AEENDT'] = tmp
        ae['FIX_AE_DATES'] = 0
        ae.loc[mask, 'FIX_AE_DATES'] = 1
    return ae, cnt

def fix_lb_abnormal_missing(lb: pd.DataFrame, placeholder='TO_CONFIRM'):
    lb = lb.copy()
    if not set(['LBSTAT','LBORRES']).issubset(lb.columns):
        return lb, 0
    mask = (lb['LBSTAT'] == 'ABNORMAL') & (lb['LBORRES'].isna() | (lb['LBORRES'].astype(str) == ''))
    cnt = int(mask.sum())
    if cnt:
        lb.loc[mask, 'LBORRES'] = placeholder
        lb['FIX_LB_ABN'] = 0
        lb.loc[mask, 'FIX_LB_ABN'] = 1
    return lb, cnt
