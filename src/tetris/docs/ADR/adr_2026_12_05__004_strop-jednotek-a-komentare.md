# Strop přírůstku skóre a oprava komentářů ve hře i prototypech

Datum: 5. 12. 2026

## Co

- `AddUnits` počítá s nejvýše 99 jednotkami po 10 bodech (desítky jdou do BCD
  jako jedna číslice), ale `ScoreTick` mu při tetrisu v levelu 20 předával
  100 (2400 jednotek za 24 snímků). Do BCD se pak přičítal bajt `$0A`; výsledek
  vycházel správně jen díky chování dekadického režimu NMOS 6502 s vynulovaným
  carry.
- Zastaralé nebo nepravdivé komentáře v `tetris.asm` (max 1800 místo 2400,
  `FLASH_LEN` místo `ScoreLen`, délka tónu sekvenceru, příkaz buildu bez
  labelů) a v prototypech `design/` (DLI, které neexistuje, dno na řádku 21
  místo 24, rozsahy řádků hráčů, barva nápovědy, popis znaku `$42`, neexistující
  generátor `charset4.inc`, účel dřívějších prototypů).

## Jak (klíčová rozhodnutí)

- `ScoreTick` přírůstek 100 a víc rozdělí: nejdřív `AddUnits` s 99, pak se
  zbytkem. `AddUnits` registr X nemění, takže zbytek se počítá z X. Rozdělení
  je v `ScoreTick`, protože jen tam může přírůstek přesáhnout 99; `ScoreFlush`
  už posílá nejvýše 99.
- Prototypy zůstávají zmrazené: opravené jsou jen komentáře, kód ani data ne.
  Popis grafického znaku `$42` je ověřený vykreslením z ROM fontu (svislá čára
  u pravého okraje, ne polovina bloku).

## Ověření

- `audit_tetris.py` nově hlídá, že `AddUnits` nedostane 100 a víc jednotek,
  pro bonusy za řady ve všech levelech a pro bonus za level 1–20 (platné BCD
  po každém snímku, přesný součet). Na původním kódu selhal na levelu 20
  s tetrisem (100 jednotek), s opravou prochází. Mutace stropu (`cmp #101`,
  první díl 98) audit odhalil.
- Prototypy se po opravě komentářů sestaví bajtově stejně jako předtím.

## Odkazy

- `tetris.asm` (`ScoreTick`), `tools/audit_tetris.py`, `design/*.asm`,
  `design/charset4.inc`.
