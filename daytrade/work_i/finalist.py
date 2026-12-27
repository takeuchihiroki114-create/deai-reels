"""MAIN rule, FROZEN 2026-12-27. Same entries as work_d variant 1 (Nikkei futures last session < -1.5%, 5 deepest opening gaps between -5% and -15%), sell limit +4%, else official close. Never held overnight.
Exit chosen on 2010-2019 only; objective = long-run growth, not win rate."""
import os,importlib.util as iu
_p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'work_d','finalist.py')
def trades(variant=1):
    s=iu.spec_from_file_location('base_d_tp4',_p);m=iu.module_from_spec(s);s.loader.exec_module(m);m.TP=.04
    return m.trades(1)
