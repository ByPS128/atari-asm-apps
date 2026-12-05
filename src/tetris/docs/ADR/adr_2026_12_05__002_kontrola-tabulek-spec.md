# Kontrola shody datových tabulek SPEC s kódem

Datum: 5. 12. 2026

## Co

`SPEC.md` zůstává samostatné zadání, které se dá použít bez čtení assembleru,
a proto drží vlastní kopie dat ze zdroje. Aby se kopie nerozešly s kódem,
hlídá je nový test `tools/test_spec.py`.

## Jak (klíčová rozhodnutí)

- Tabulky ze SPEC se nemažou ani negenerují; zůstávají čitelné v zadání
  a test je porovnává s daty.
- Data se berou z přeloženého `tetris.xex` podle adres z `tetris.lab`, ne ze
  zdrojového textu, takže test porovnává to, co se opravdu sestavilo. Jen
  sloupce textů úvodu a menu čte z volání `PUTS` v `tetris.asm`.
- Kontrolované části: kapitola 3 (kódy KBCODE a jejich akce), kapitola 8
  (barvy dílků), kapitola 9 (32 barev duhy), kapitola 11 (AUDF/AUDC pípání),
  přílohy A (tvary), B (vzory a výplňové řady), C (rychlosti, sekundy, cíle,
  vzor a výplň pro každý level), D (kanály a trojice všech efektů včetně
  ukončení), E (řádek, sloupec a text obou stránek HELP) a F (texty a sloupce
  úvodu a menu).
- Nekontroluje rozvržení herní obrazovky (tabulka v kapitole 8), prózu
  zadání ani přejímací scénáře.

## Ověření

Test na současném stavu prochází. Ověřen 20 mutacemi, z nichž každá změnila
jednu tabulku: 15 ve SPEC (každá kontrolovaná část aspoň jednou) a 5 v kódu
(`SpeedTab`, `PieceCol`, `HelpTab`, sloupec `PUTS`, `SdMove`). Všech 20 test
odhalil.

## Odkazy

- `tools/test_spec.py`; pravidlo spouštění v `CLAUDE.md`, popis v `README.md`.
