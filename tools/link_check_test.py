#!/usr/bin/env python3
"""Proves link_check.py catches mistakes: links every listing to each OTHER printing of its card number and counts the misses.
Usage: link_check_test.py DIR"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import link_check as l, audit
d = sys.argv[1]; st, _, _ = audit.audit_site('github', d, None, None)
vis = set(st['_visible']); L = l.load(d); tried = 0; missed = []
for c in st['items']:
    good = L['ids'].get(c['id']); g = L['prod'].get(good)
    if c['id'] not in vis or not g or not g['num']: continue
    for pid, p in L['prod'].items():
        if pid == good or p['num'] != g['num']: continue
        L['ids'][c['id']] = pid; tried += 1
        if l.check_one(c, L)[0] == 'ok': missed.append((c['id'], c.get('ver'), '->', p['name'], p['set']))
    L['ids'][c['id']] = good
print('wrong printings tried', tried, 'caught', tried - len(missed))
for m in missed: print('missed', *m)
