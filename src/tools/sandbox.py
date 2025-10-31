import builtins, os

ALLOWED_BUILTINS = {'abs','all','any','bool','dict','enumerate','float','int','len','list','max','min','range','sum','zip'}

def safe_globals():
    g = {'__builtins__': {}}
    for name in ALLOWED_BUILTINS:
        g['__builtins__'][name] = getattr(builtins, name)
    return g

def run_user_code(code: str, g=None, l=None):
    g = safe_globals() if g is None else g
    l = {} if l is None else l
    import pandas as pd
    import numpy as np
    g['pd'] = pd; g['np'] = np
    g['DATA_DIR'] = './data'; g['OUTPUTS_DIR'] = './outputs'
    os.makedirs('outputs', exist_ok=True)
    exec(code, g, l)
    return g, l
