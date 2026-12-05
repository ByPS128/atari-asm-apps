# Společný spouštěč testů a oprava test_build a slabé kontroly

Datum: 5. 12. 2026

## Co

- Testy se spouštěly sedmi samostatnými příkazy, každý skript končí u první
  chyby a nic nehlídalo, že testy běží nad čerstvým buildem.
- `test_build.py` spoléhal na to, že `cmd` najde atrapu `mads.cmd`
  v aktuálním adresáři. S proměnnou `NoDefaultCurrentDirectoryInExePath`
  (nastavuje ji například Claude Code) ji nenašel a selhal s 9 chybami.
- Kontrola „po hard dropu nový kus = bývalý NEXT“ v `test_piece_pm.py` prošla
  vždy, když kus zrovna nepadal, takže nemusela nic ověřit.

## Jak (klíčová rozhodnutí)

- Nový `tools/run_tests.py` spustí testy, audit i `test_build.py` souběžně
  jako samostatné procesy a vypíše souhrn. Úspěch je návratový kód 0 spolu se
  značkou úspěchu ve výstupu; prázdný výstup je chyba. Build neprovádí
  (konvence repa), ale odmítne běžet, když jsou `tetris.xex` nebo `tetris.lab`
  starší než `tetris.asm`.
- `test_build.py` dává adresář s atrapou na začátek `PATH`, takže ji `cmd`
  najde bez ohledu na hledání v aktuálním adresáři.
- Kontrola v `test_piece_pm.py` vyžaduje padající kus (`State == 1`) a typ
  z NEXT.
- Počítání cyklů v harnessu (přetečení snímku) do testů zatím nepatří:
  `emu.py` sdílí Snake a změna nebyla zadaná.

## Ověření

- `run_tests.py` na současném stavu: všech 7 položek prošlo. Selže na
  zastaralém XEX, na rozbitém kódu (nový kus nebere typ z NEXT: selhaly
  `test_piece_pm.py` a `test_ui.py`) a značky úspěchu nepustí prázdný výstup,
  nálezy auditu ani `FAILED` unittestu.
- `test_build.py` prochází s proměnnou `NoDefaultCurrentDirectoryInExePath`
  i bez ní.
- Zpřísněnou kontrolu v `test_piece_pm.py` odhalila mutace, kdy `StSpawn`
  nebere typ z NEXT.

## Odkazy

- `tools/run_tests.py`, `tools/test_build.py`, `tools/test_piece_pm.py`;
  pravidlo spouštění v `CLAUDE.md`, popis v `README.md`.
