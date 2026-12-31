"""Which word starts which event; the film itself is in ../termos-shared/termos_film.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "termos-shared"))
from termos_film import *
EV = {'noheat': ('hook', 2), 'tea': ('hook', 5), 'hours': ('hook', 6), 'no': ('wrong', 4), 'two': ('walls', 1), 'go': ('walls', 4), 'air': ('walls', 10), 'but': ('escape', 3), 'block': ('cold', 6), 'summer': ('cold', 9), 'ice': ('cold', 10), 'nottea': ('history', 5), 'sci': ('history', 6), 'frost': ('history', 9), 'mouth': ('leak', 6), 'out': ('leak', 7), 'lid': ('leak', 15), 'pour': ('test', 5), 'five': ('test', 8), 'touch': ('test', 11), 'hot': ('end', 0), 'airin': ('end', 4), 'bottle': ('end', 10), 'not': ('end', 6)}
CUT = setup(EV)
