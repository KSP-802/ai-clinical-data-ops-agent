import os

def test_repo_layout():
    for d in ('data','src','outputs'):
        assert os.path.isdir(d)
