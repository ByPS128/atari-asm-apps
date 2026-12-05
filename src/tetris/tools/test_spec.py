#!/usr/bin/env python3
"""Test: datove tabulky v SPEC.md odpovidaji prelozene hre.

SPEC.md je samostatne zadani a drzi kopie dat ze zdroje: prilohy A-F, klavesy
(kapitola 3), barvy dilku (kapitola 8), duhu titulku (kapitola 9) a pipani
napoctu (kapitola 11). Test je porovna s daty v tetris.xex (adresy z tetris.lab),
sloupce textu uvodu a menu s volanimi PUTS v tetris.asm. Rozvrzeni herni
obrazovky (tabulka v kapitole 8) ani prejimaci scenare nekontroluje.
Spusteni: python test_spec.py   (v src/tetris/tools, po prekladu tetris.xex + tetris.lab)
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from emu import Machine

SPEC = open(os.path.join(HERE, '..', 'SPEC.md'), encoding='utf-8').read()
ASM = open(os.path.join(HERE, '..', 'tetris.asm'), encoding='utf-8').read()
m = Machine(); m.load_labels()


def check(c, msg, detail=''):
    if not c: raise SystemExit('FAIL: ' + msg + ('\n      ' + detail if detail else ''))
    print('ok  ', msg)


def lab(name): return m.label(name)
def mem(name, i=0): return m.mem[lab(name) + i]


def diff(spec, code):
    return 'SPEC %s\n      kod  %s' % (ascii(spec), ascii(code))


def section(start, end=None):
    """Text SPEC od nadpisu start po nadpis end (bez nej)."""
    i = SPEC.index(start)
    return SPEC[i:SPEC.index(end, i)] if end else SPEC[i:]


def table_rows(text):
    """Radky markdown tabulek (bez hlavicky a oddelovace) jako seznamy bunek."""
    lines = text.split('\n')
    rows = []
    for i, line in enumerate(lines):
        if not line.startswith('|') or re.fullmatch(r'\|[-|: ]+\|', line):
            continue
        if i + 1 < len(lines) and re.fullmatch(r'\|[-|: ]+\|', lines[i + 1]):
            continue                                  # hlavicka tabulky
        rows.append([c.strip() for c in line.strip('|').split('|')])
    return rows


def code_text(addr):
    """Retezec v internich kodech (dta d'...') ukonceny $FF -> (text, adresa za $FF)."""
    out = ''
    while m.mem[addr] != 0xFF:
        v = m.mem[addr]
        if v >= 0x40:
            raise AssertionError('neocekavany interni kod %02X na %04X' % (v, addr))
        out += chr(v + 32)
        addr += 1
    return out, addr + 1


# --- kapitola 3: klavesy ----------------------------------------------------
ACTION = {'Vlevo': 'IN_LEFT', 'Vpravo': 'IN_RIGHT', 'Rotace, vstup nahoru': 'IN_UP',
          'Rotace, vstup FIRE': 'IN_FIRE', 'Soft drop': 'IN_DOWN', 'Hard drop': 'IN_HARD',
          'Pauza': 'IN_PAUSE', 'Návrat do menu': 'IN_ESC',
          'Další level, pouze DEV': 'KEY_N', 'Game over, pouze DEV': 'KEY_G'}
rows = table_rows(section('## 3. Vstupy', '## 4.'))
check(sorted(r[0] for r in rows) == sorted(ACTION), 'kap. 3: tabulka klaves ma vsechny akce',
      diff(sorted(r[0] for r in rows), sorted(ACTION)))
pairs = [(mem('KeyMapCode', i), mem('KeyMapBit', i)) for i in range(lab('KEYMAPLEN'))]
bad = []
for r in rows:
    spec = sorted(int(c, 16) for c in re.findall(r'\$([0-9A-F]{2})', r[3]))
    const = ACTION[r[0]]
    code = [lab(const)] if const.startswith('KEY_') else sorted(c for c, b in pairs if b == lab(const))
    if spec != code:
        bad.append((r[0], spec, code))
check(not bad, 'kap. 3: kody KBCODE a jejich akce = KeyMapCode/KeyMapBit, KEY_N, KEY_G', ascii(bad))

# --- kapitola 8: barvy dilku -------------------------------------------------
rows = [r for r in table_rows(section('## 8. Vzhled', '## 9.'))
        if len(r) == 3 and re.fullmatch(r'`\$[0-9A-F]{2}`', r[2])]
spec = [(r[0], int(r[2][2:4], 16)) for r in rows]
code = [(t, mem('PieceCol', i)) for i, t in enumerate('IOTSZJL')]
check(spec == code, 'kap. 8: barvy dilku I,O,T,S,Z,J,L = PieceCol', diff(spec, code))

# --- kapitola 9: duha titulku ------------------------------------------------
hexes = re.findall(r'`((?:[0-9A-F]{2},)+[0-9A-F]{2},?)`', section('## 9.', '## 10.'))
spec = [int(h, 16) for h in ''.join(hexes).split(',') if h]
code = list(m.mem[lab('Rainbow'):lab('Rainbow') + 32])
check(len(spec) == 32 and spec == code, 'kap. 9: 32 barev duhy = Rainbow', diff(spec, code))

# --- kapitola 11: pipani napoctu --------------------------------------------
beep = re.search(r'AUDF=`\$([0-9A-F]{2})`,\s*AUDC=`\$([0-9A-F]{2})`', SPEC)
spec = beep and (int(beep[1], 16), int(beep[2], 16))
code = (lab('BEEP_F'), lab('BEEP_C'))
check(spec == code, 'kap. 11: AUDF/AUDC pipani = BEEP_F/BEEP_C', diff(spec, code))

# --- priloha A: tvary dilku --------------------------------------------------
rows = table_rows(section('## Příloha A', '## Příloha B'))
check([r[0] for r in rows] == list('IOTSZJL'), 'priloha A: poradi typu I,O,T,S,Z,J,L', ascii([r[0] for r in rows]))
bad = []
for t, r in enumerate(rows):
    for rot in range(4):
        spec = [(int(x), int(y)) for x, y in re.findall(r'\((\d+),(\d+)\)', r[1 + rot])]
        base = lab('PieceTab') + t * 16 + rot * 4
        code = [(b & 15, b >> 4) for b in m.mem[base:base + 4]]
        if spec != code:
            bad.append((r[0], rot, spec, code))
check(not bad, 'priloha A: 7 dilku x 4 rotace = PieceTab', ascii(bad))

# --- priloha B: startovni struktury ------------------------------------------
sec = section('## Příloha B', '## Příloha C')
blocks = re.findall(r'### Vzor (\d+) \((\d+) řádků\)\s*```text\n(.*?)```', sec, re.S)
count = len([k for k in m.labels if re.fullmatch(r'PAT\d+', k)])
check([int(b[0]) for b in blocks] == list(range(1, count + 1)), 'priloha B: vzory 1..%d v poradi' % count,
      ascii([b[0] for b in blocks]))
bad = []
for n, k, body in blocks:
    spec = body.split()
    a = lab('Pat' + n)
    code = [bytes(m.mem[a + 1 + 10 * i:a + 11 + 10 * i]).decode('ascii') for i in range(m.mem[a])]
    if not (spec == code and int(k) == len(spec)):
        bad.append((n, k, spec, code))
check(not bad, 'priloha B: radky a pocty radku vsech vzoru = Pat1..Pat%d' % count, ascii(bad))
for name, found in (('FillerA', re.search(r'levely 13–20:\s*```text\n([.#]{10})\n```', sec)),
                    ('FillerB', re.search(r'FillerB = ([.#]{10})', sec))):
    code = bytes(m.mem[lab(name):lab(name) + 10]).decode('ascii')
    check(found and found[1] == code, 'priloha B: vyplnova rada %s' % name, diff(found and found[1], code))

# --- priloha C: rychlosti a cile ---------------------------------------------
rows = table_rows(section('## Příloha C', '## Příloha D'))
check([int(r[0]) for r in rows] == list(range(1, lab('MAXLEVEL') + 1)), 'priloha C: levely 1..MAXLEVEL',
      ascii([r[0] for r in rows]))
bad = []
for r in rows:
    level = int(r[0]); speed = mem('SpeedTab', level)
    pattern = level
    while pattern >= 13:                      # FillPattern: nad 12 cyklus vzoru 7..12
        pattern -= 6
    code = [str(level), str(speed), ('%.2f' % (speed / 50)).replace('.', ','),
            str(mem('TargetTab', level)), str(pattern), str(min((level - 1) // 12, 6))]
    if r != code:
        bad.append((r, code))
check(not bad, 'priloha C: snimky, sekundy, cil, vzor a vyplnove rady = SpeedTab/TargetTab', ascii(bad))

# --- priloha D: zvukove sekvence ---------------------------------------------
rows = table_rows(section('## Příloha D', '## Příloha E'))
sfx = {k[4:]: v for k, v in m.labels.items() if k.startswith('SFX_')}
check(sorted(r[0] for r in rows) == sorted(sfx), 'priloha D: vsech %d efektu SFX_*' % len(sfx),
      diff(sorted(r[0] for r in rows), sorted(sfx)))
bad = []
for name, chan, seq in rows:
    i = sfx[name]
    p = mem('SfxLo', i) | (mem('SfxHi', i) << 8)
    triples = []
    while m.mem[p + 2]:
        triples.append('$%02X/$%02X/%d' % tuple(m.mem[p:p + 3]))
        p += 3
    code = (mem('SfxChan', i), ', '.join(triples), bytes(m.mem[p:p + 3]))
    spec = (int(chan), seq.strip('`'), bytes(3))
    if spec != code:
        bad.append((name, spec, code))
check(not bad, 'priloha D: kanaly a trojice AUDF/AUDC/delka = SfxChan a Sd*', ascii(bad))

# --- priloha E: texty HELP ---------------------------------------------------
pages = re.split(r'### Strana \d', section('## Příloha E', '## Příloha F'))[1:]
check(len(pages) == 2, 'priloha E: dve stranky HELP')
for page, (name, label) in zip(pages, (('strana 1', 'HelpTab'), ('strana 2', 'HelpTab2'))):
    spec = [(int(r[0]), int(r[1]), r[2].strip('`')) for r in table_rows(page)]
    code, a = [], lab(label)
    while m.mem[a] != 0xFF:
        row, col = m.mem[a], m.mem[a + 1]
        text, a = code_text(a + 2)
        code.append((row, col, text))
    bad = [(s, c) for s, c in zip(spec, code) if s != c]
    check(spec == code, 'priloha E: %s, radek/sloupec/text = %s' % (name, label),
          ascii(bad) if bad else 'pocet radku SPEC %d, kod %d' % (len(spec), len(code)))

# --- priloha F: texty uvodu a menu -------------------------------------------
sec = section('## Příloha F')
labels = ['TxtW0', 'TxtW1', 'TxtW2', 'TxtW3', 'TxtH0', 'TxtH1', 'TxtH2']
spec = re.findall(r'^- `(.*)`$', sec, re.M)
code = [code_text(lab(l))[0] for l in labels]
check(spec == code, 'priloha F: texty uvodu a menu = TxtW0..3, TxtH0..2', diff(spec, code))
cr = re.search(r'^`(\(C\).*)`\.$', sec, re.M)
code = code_text(lab('TxtCr'))[0]
check(cr and cr[1] == code, 'priloha F: zaverecny radek = TxtCr', diff(cr and cr[1], code))
puts = {}
for col, label in re.findall(r'PUTS MENU_(?:H\d|CR)\+(\d+), (Txt\w+)', ASM):
    puts.setdefault(label, set()).add(int(col))


def one(cols):
    """Jediny sloupec, nebo seznam vsech, kdyz se text kresli na vic mist."""
    return min(cols) if len(cols) == 1 else sorted(cols)


cols = re.search(r'počáteční sloupce (\d+), (\d+), (\d+) a (\d+)', sec)
menu_col = re.search(r'tři spodní řádky od sloupce (\d+)', sec)
cr_col = re.search(r'je od sloupce (\d+):', sec)
spec = ([int(c) for c in cols.groups()] if cols else None, int(menu_col[1]) if menu_col else None,
        int(cr_col[1]) if cr_col else None)
code = ([one(puts[l]) for l in labels[:4]], one(set().union(*(puts[l] for l in labels[4:]))),
        one(puts['TxtCr']))
check(spec == code, 'priloha F: sloupce textu uvodu, menu a zaverecneho radku = PUTS v tetris.asm', diff(spec, code))
print('ALL OK')
