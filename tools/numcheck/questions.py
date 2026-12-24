#!/usr/bin/env python3
"""Checks the numbers of the opening questions. In course/questions/*.txt a line ":c <expression>" after an answer must be true."""
import os, re, sys
import numpy as np, scipy, scipy.stats as st, scipy.linalg as la, scipy.special as sp, scipy.integrate as integ, math
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
n = bad = q = 0
for f in sorted(os.listdir(os.path.join(R, 'course', 'questions'))):
    sec = ''
    for ln in open(os.path.join(R, 'course', 'questions', f), encoding='utf-8'):
        if ln.startswith('=== '):
            sec = ln[4:].strip(); q += 1
        elif ln.startswith(':c '):
            n += 1
            try:
                ok = bool(eval(ln[3:], {'np': np, 'scipy': scipy, 'st': st, 'la': la, 'sp': sp, 'integ': integ, 'math': math}))
            except Exception as e:
                ok = False; print('  ', sec, repr(e)[:160])
            if not ok:
                bad += 1; print('FAIL', f, sec, ln[3:].strip()[:140])
print('questions: %d, with %d numerical checks, %s' % (q, n, 'ALL OK' if not bad else '%d FAIL' % bad))
sys.exit(1 if bad else 0)
