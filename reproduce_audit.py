"""Repository-root entry point for the offline audit."""
from pathlib import Path
from runpy import run_path
import sys

if __name__ == '__main__':
    scripts = Path(__file__).resolve().parent / 'scripts'
    sys.path.insert(0, str(scripts))
    run_path(str(scripts / 'reproduce_audit.py'), run_name='__main__')
