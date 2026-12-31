"""Which word starts which event; the film itself is in ../termos-shared/termos_film.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "termos-shared"))
from termos_film import *
EV = {'noheat': ('hook', 1), 'tea': ('hook', 9), 'hours': ('hook', 12), 'no': ('wrong', 2), 'two': ('walls', 2), 'go': ('walls', 6), 'air': ('walls', 11), 'but': ('escape', 4), 'block': ('cold', 7), 'summer': ('cold', 11), 'ice': ('cold', 12), 'nottea': ('history', 6), 'sci': ('history', 8), 'frost': ('history', 14), 'mouth': ('leak', 7), 'out': ('leak', 8), 'lid': ('leak', 17), 'pour': ('test', 4), 'five': ('test', 8), 'touch': ('test', 12), 'hot': ('end', 2), 'airin': ('end', 4), 'bottle': ('end', 12), 'not': ('end', 7)}
CUT = setup(EV)
