# Skrytí kostky a NEXT minulé hry při startu nové hry

Datum: 5. 12. 2026

## Co

Po ESC uprostřed pádu nebo po přerušeném demu byla při startu nové hry, dokud
hráč držel START nebo FIRE, nad prázdnou obrazovkou vidět aktivní kostka i NEXT
minulé hry. V EXPERT se ukázal i NEXT, který tam být nemá (bez rámečku).

## Jak (klíčová rozhodnutí)

`SetGameScreen` zapíná PMG, ale první `RenderGame` přichází až po `WaitRelease`.
Do té doby VBI zobrazoval to, co zůstalo v `PcRow`/`PcBuf` a `NxHpos`/`NxBuf`.
Oprava v `SetGameScreen` nastaví `PcRow=$FF` a `NxHpos=0` dřív, než zapne PMG:
VBI pak smaže staré řádky P2 a oba hráče posune mimo obraz. Oprava je
v `SetGameScreen`, protože tam se PMG zapíná.

## Ověření

Regresní scénář v `tools/test_piece_pm.py`: ESC uprostřed pádu, přepnutí
na EXPERT, START držený přes začátek hry. Na původním kódu selhal ve všech
10 sledovaných snímcích, s opravou prochází. Když se vrátí kterákoli ze dvou
částí opravy, test spadne. Ostatní testy, audit a `test_build.py` prošly.

## Odkazy

- Commit `d3eb139`.
