# Kontrola Tetrisu a sloučení oprav s barevnou hrou

Datum: 11. 9. 2026

## Co

Kontrola zdroje Tetrisu, oprava jejích nálezů a sloučení oprav s poslední
barevnou hrou. Práce vznikla ve větvi `feature/tetris-current-review-fixes`,
která slučuje `origin/main` na `199b92c` s dosavadními opravami z `ebe0654`
(sloučení `a782352`), a do `main` se dostala sloučením `711a9fe`. Barevná hra,
novější HELP a animované skóre zůstaly zachované. Hra už tehdy měla přenesené
rozvržení Graphics 0 a nový model levelů. README, HANDOFF, CLAUDE.md a SPEC
byly k tomuto dni ověřené proti `tetris.asm` a popisovaly spojený stav.

### Proč oprava nejdřív vrátila starý vzhled

Předchozí opravy začaly z lokální `main` na `92c29b3`, bez ověření jejího
vztahu ke vzdálené větvi. Po `git fetch origin` byla tato lokální větev
2 commity napřed (opravy Snake) a 17 commitů pozadu za `origin/main`.
Základem revize tedy byla stará šedá hra. Nešlo o ztrátu barev při merge:
strom Tetrisu v `199b92c` odpovídal poslední barevné větvi na `5bb129b`.
Předchozí audit navíc nesprávně prezentoval pád HELP jako nový nález aktuální
hry, přestože novější historie tuto chybu už opravila. Od té doby pokyny
v CLAUDE.md vyžadují kontrolu větví a upstreamu před zahájením oprav.

| Funkce zachovaná v historii | Původní commit |
|---|---|
| Oprava pádu HELP: samostatná pracovní ZP pro zvuk ve VBI | `418507b` |
| Barevný aktivní dílek a NEXT přes P2/P3 | `bd223f2` |
| Přenos dat P2/P3 do PMG RAM až během VBI | `043652f` |
| PAUSED bliká po 32 snímcích | `ab1fdac` |
| Syté barvy: prázdné textové buňky + plný jas PMG | `6b83d21` |
| Dvě stránky HELP, druhá s bodováním | `19a33e3` |
| Postupný nápočet bodů za řady | `a8b3c2b` |
| Postupný nápočet levelového bonusu | `fba79b7` |
| Levelové pípání 1 snímek tónu + 2 ticho | `853126f` |
| Samostatné prototypy a build v design/ | `5bb129b` |

Paleta `tools/DefaultPAL.pal` zůstala beze změny. `PieceCol` používá původní
hodnoty `$9A,$EE,$48,$B8,$34,$76,$1A`.

## Jak (klíčová rozhodnutí)

| Oblast | Výsledné řešení | Ověření |
|---|---|---|
| VBI a pracovní paměť | Jediný soukromý ukazatel `SndRead`, kanál na zásobníku; odstraněna duplicita obou nezávislých oprav | Text během VBI, registry/ZP, 13 zvukových sekvencí, test_irq |
| Dlouhé plánování AI | `AiPlanStep` vyhodnotí nejvýše jednoho kandidáta, mezi kroky se čtou vstupy | Krátký ESC, nejvýše 48 kandidátů, obnova Board |
| Pauza dokončení levelu | Stojí odpočet i animovaný bonus, nepípá; game over pauzu ignoruje | 160 snímků pauzy a následné dokončení levelu |
| Optimalizace obrazu | `BoardDirty`/`ValuesDirty`, cache zpráv a banneru | Nezměněný RenderGame: 22 instrukcí, 0 zápisů do textové obrazovky |
| Barevné kostky + cache | Při změně plochy se obnoví také PcBuf; P2 viditelný ve ST_FALL i ST_PLAN | Všech 28 rotací, 7 barev, NEXT, lock a EXPERT |
| Blikání pauzy + cache | Klíč zprávy obsahuje bit `$20` pro PAUSED, `$10` pro DEMO/level | Přepínání PAUSED po 32 snímcích |
| Animované skóre + cache | ScoreTick běží každý aktivní krok blikání, ScoreLines invaliduje panel | Body rostou v přesných intervalech, správné počítadlo řad a konečná suma |
| Build | Hra přes make.bat, čtyři prototypy přes design/make.bat; oba končí po chybě | 5 testů, chyby každého z 5 překladů a cesty s mezerami |
| Přesah názvu obtížnosti z P0 | Jen herní panel používá ADV.; menu a HELP zachovávají ADVANCED | Screenshot ADVANCED: celý text uvnitř zeleného pruhu |

Zůstalo sjednocené mazání položek menu, odstranění mrtvých dat a aserce
rozměrů a hranice paměti. Hledání AI na prázdné ploše mělo nejdelší krok
5 697 instrukcí; celkový objem hledání se podstatně nezmenšil. XEX po úpravě
názvu obtížnosti měl 10 683 bajtů. Počty instrukcí nejsou měřením cyklů
na Atari; VBI dál obsluhuje PMG i při nezměněném textovém obrazu.

## Ověření

- Sestavení hry a všech čtyř prototypů MADS.
- `test_game.py`: menu, obě stránky HELP, tři obtížnosti, řady, level,
  pauza, ESC, game over a demo; stavy i soulad textové studny s Board.
- `test_piece_pm.py`: P2/P3 data a registry, všech 7 barev a 28 rotací,
  centrování NEXT, pohyb, rotace, pád, lock, ST_PLAN a skrytí P3 v EXPERT.
- `test_ui.py`: 32snímkové blikání PAUSED, HELP a bodování, 24snímkový
  nápočet řad, 48snímkový bonus levelu a pípání každé tři snímky.
- `test_irq.py`: časté VBI při kreslení HELP, zachovaný text a návrat.
- `audit_tetris.py`: 10 976 hraničních kolizí, 120 mazání řad proti referenci,
  60 kombinací struktur/obtížností/levelů, 100 převodů a 80 animovaných
  bodových odměn včetně platnosti BCD po každém snímku; dále zvuky/VBI,
  paměť, AI, DEV a pauza. Výsledek `detected_issues: []`, kód 0.
- `test_build.py`: oba build skripty, úspěchy i selhání.
- Kontrola screenshotů hry a všech sedmi barev s původní DefaultPAL paletou,
  `git diff --check` a kontrola změn proti tehdejšímu `origin/main`.

Harness je částečný model CPU/grafiky, zvuk ověřuje zápisy POKEY. Kontrola
nezahrnovala poslech a časování na skutečném Atari ani v Altirře.

## Odkazy

- Commity: `61b7820` (popis výchozího stavu a reprodukce nálezů), `ebe0654`
  (opravy a regresní kontroly), `a782352` (sloučení s barevnou hrou),
  `cf9e88e` (zkratka ADV.), `d9907b8` (ignorované výstupy a postup návratu),
  `711a9fe` (sloučení do `main`).
- Záloha před spojením: větev `feature/tetris-review-fixes` na `ebe0654`.
  Obsahuje starou šedou hru s opravami, nikoli poslední barevnou verzi.
- Poslední barevná hra před revizí: `199b92c` (také ve stromu `5bb129b`).
  Samostatný návrat k ní (nejdřív ulož rozpracované změny):
  `git switch -c feature/tetris-colored-baseline 199b92c`, pak `./make.bat`.
- Původní stav lokální `main`: `92c29b3`.
