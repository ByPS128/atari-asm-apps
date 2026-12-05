#!/usr/bin/env python3
"""Spusti vsechny testy Tetrisu soubezne a vypise souhrn.

Testy, audit i test_build.py bezi jako samostatne procesy. Uspech = navratovy
kod 0 a zaroven znacka uspechu ve vystupu (ALL OK, prazdny seznam nalezu auditu,
OK unittestu); prazdny vystup je chyba. Build neprovadi: kdyz je tetris.xex nebo
tetris.lab starsi nez tetris.asm, skonci chybou a pozada o preklad.
Spusteni: python tools/run_tests.py   (z src/tetris nebo odkudkoli)
Navratovy kod: 0 = vse proslo, 1 = nektery test selhal nebo chybi cerstvy build.
"""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)


def ok_all_ok(out, err): return 'ALL OK' in out
def ok_build(out, err): return err.rstrip().endswith('OK')


def ok_audit(out, err):
    try:
        return json.loads(out)['detected_issues'] == []
    except (ValueError, KeyError):
        return False


# (nazev, argumenty skriptu, pracovni adresar, kontrola znacky uspechu)
TESTS = [
    ('test_game.py', ['test_game.py'], TOOLS, ok_all_ok),
    ('test_piece_pm.py', ['test_piece_pm.py'], TOOLS, ok_all_ok),
    ('test_ui.py', ['test_ui.py'], TOOLS, ok_all_ok),
    ('test_irq.py', ['test_irq.py'], TOOLS, ok_all_ok),
    ('test_spec.py', ['test_spec.py'], TOOLS, ok_all_ok),
    ('audit_tetris.py', [os.path.join('tools', 'audit_tetris.py')], ROOT, ok_audit),
    ('test_build.py', [os.path.join('tools', 'test_build.py')], ROOT, ok_build),
]


def run(test):
    name, args, cwd, ok = test
    start = time.time()
    p = subprocess.run([sys.executable] + args, cwd=cwd, capture_output=True,
                       text=True, encoding='utf-8', errors='replace')
    out, err = p.stdout or '', p.stderr or ''
    passed = p.returncode == 0 and bool(out or err) and ok(out, err)
    return name, passed, time.time() - start, out, err


def main():
    asm = os.path.join(ROOT, 'tetris.asm')
    stale = [f for f in ('tetris.xex', 'tetris.lab')
             if not os.path.exists(os.path.join(ROOT, f))
             or os.path.getmtime(os.path.join(ROOT, f)) < os.path.getmtime(asm)]
    if stale:
        print('FAIL: %s chybi nebo je starsi nez tetris.asm; nejdriv preloz:' % ', '.join(stale))
        print('      mads tetris.asm -o:tetris.xex -t:tetris.lab')
        return 1
    with ThreadPoolExecutor(max_workers=len(TESTS)) as pool:
        results = list(pool.map(run, TESTS))
    failed = 0
    for name, passed, secs, out, err in results:
        print('%-4s %-18s %5.1f s' % ('ok' if passed else 'FAIL', name, secs))
        if not passed:
            failed += 1
            tail = (out + err).strip().splitlines()[-15:]
            print('\n'.join('      ' + line for line in tail) or '      (prazdny vystup)')
    print('ALL OK' if not failed else 'SELHALO %d z %d' % (failed, len(results)))
    return 1 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main())
