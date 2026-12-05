# Tetris pro Atari XL/XE – technická předávka

Technický popis současné implementace v `tetris.asm`. Zdrojový kód je autorita;
při rozporu platí kód a tento dokument se opraví. Hru, ovládání, build a testy
popisuje [README.md](README.md), pravidla práce [CLAUDE.md](CLAUDE.md),
rozhodnutí a opravy [docs/ADR](docs/ADR). [SPEC.md](SPEC.md) převádí
implementaci do zadání pro obdobnou novou hru a obsahuje úplné tabulky dílků,
struktur, rychlostí, cílů a zvuků.

## Soubory

Hra je celá v `tetris.asm` (6502, MADS): proměnné a tabulky, titulní obrazovka,
menu, HELP, `RunGame`/`FrameStep`, stavy `StSpawn`/`StPlan`/`StFall`/`StClear`,
kolize a rotace, skóre, tři obtížnosti, levely s cílem řádků, AI demo, pauza,
vykreslování, vstupy, zvuky POKEY a přerušení.

V `design/` (vlastní `make.bat`) jsou čtyři samostatné statické prototypy
(mockupy): `design.asm` (GTIA 10, chunky písmo `font35.inc`), `design2.asm`
(ANTIC mode 4 + PMG, `charset4.inc`), `design3.asm` (Graphics 0, vzor
rozvržení) a `design4.asm` (barevná aktivní kostka a NEXT). `design.asm`
a `design2.asm` jsou dřívější prototypy. Rozvržení hry vychází
z design3, barevné kostky z design4; přesné pozice a barvy určuje
`tetris.asm`. Hra používá font z ROM, žádný z obou include souborů nenačítá.

V `tools/` je headless harness a testy; popisuje je README.

## Paměť

| Oblast          | Adresa              | Obsah                                       |
|-----------------|---------------------|---------------------------------------------|
| ZP              | $80–$92             | ukazatele, dočasné proměnné, čítač snímků   |
| kód + data      | od $2000, pod $5000 | program, tabulky, `Board`/`Comp`/`PrevComp` |
| PMG             | $5000–$57FF         | single-line, hráči P0–P3 na $5400–$5700     |
| herní obrazovka | $6000–$640F         | 26 řádků × 40 (mode 2), i HELP              |
| text menu       | $6A00–$6BFF         | řádky titulní obrazovky a menu              |
| display listy   | $7000, $7100        | hra (`GameDL`), menu (`MenuDL`)             |
| znaková sada    | $E000–$E3FF         | font z ROM                                  |

`Board`, `Comp` a `PrevComp` mají každý 240 bajtů (10×24). `ClearGameScr`
maže celých pět stránek `$6000–$64FF`, tedy víc než viditelných 1040 bajtů
do `$640F`; tento přesah proto nesmí nic jiného používat. Hranici kódu a dat
pod PMG hlídá aserce MADS. Aktuální adresy rutin a proměnných jsou v čerstvě
přeloženém `tetris.lab`.

## Herní obrazovka

- `GAMESCR=$6000`, 26 řádků × 40 znaků v ANTIC mode 2 (Graphics 0). `GameDL`
  na `$7000` obsahuje osm prázdných linek, LMS prvního textového řádku,
  25 dalších řádků a skok na začátek. Nemá DLI bity.
- ROM znaková sada (`CHBASE=$E0`), usazená kostka = inverzní mezera `$80`,
  prázdno i aktivní buňky v textu = 0; aktivní kostku vykresluje PMG.
  Studna má 10×24 viditelných buněk ve sloupcích 15–24, řádcích 0–23.
  Stěny jsou ve sloupcích 14 a 25, dno na řádku 24.
- NEXT: nápis řádek 0/sloupec 32; rám sloupce 31–36, řádky 1–6, vnitřek
  4×4. Dílek je vycentrovaný ve spawn rotaci 0, ve stejném měřítku jako ve
  studni. EXPERT skrývá nápis, rám i dílek.
- Panel: popisky i hodnoty ve sloupci 30; LEVEL řádky 9/10, SCORE 12/13,
  LINES 15/16, ROWS 18/19, TIME 21/22.
- Nápověda: akce ve sloupci 2, ovládání ve sloupci 3; MOVE/STICK řádky 2/3,
  ROTATE/FIRE 5/6, DROP/DOWN 8/9, HARD/SPACE 11/12, PAUSE/P 14/15,
  MENU/ESC 17/18. Obtížnost je na řádku 22, DEV na řádku 24.
  Herní panel používá EASY / ADV. / EXPERT, aby se text s odsazením vešel
  do osmiznakového pruhu P0. Menu a HELP zachovávají celý název ADVANCED.
  Demo bliká na řádku 0 nad nápovědou, zprávy jsou na řádku 25.
- Rozvržení řídí konstanty `WELL_COL`, `NEXT_COL`, `PAN_COL`, `HINT_COL`
  a `MSG_ROW`.

## PMG a barvy

- P0 quad podbarvuje nápovědu, P1 quad panel; P2 double kreslí aktivní kostku
  v `ST_FALL` i `ST_PLAN`, P3 double NEXT. `Vbi` nastavuje `DMACTL=$3E`,
  `GRACTL=3`, `PRIOR=1`.
- Nápověda má `$B0`, panel `$20`, text/usazené buňky `$0C`, pozadí `$00`.
  Svítící pixel textu nad hráčem dostane odstín hráče a jas textu, takže
  nápověda je zelená a panel teplý. Usazené buňky jsou šedé.
- `PieceCol` = `$9A,$EE,$48,$B8,$34,$76,$1A` pro I/O/T/S/Z/J/L (tyrkysová,
  žlutá, fialová, zelená, červená, modrá, oranžová). Aktivní buňky jsou ve
  videopaměti prázdné, takže hráč dodává sytou barvu i jas.
- `UpdatePiecePM` při `BoardDirty` připraví 32 bajtů `PcBuf`, `PcRow`, HPOS
  a barvu. `DrawNext` při `NextDirty` připraví `NxBuf`, HPOS a barvu.
  VBI teprve smaže staré řádky P2 a zkopíruje oba buffery do PMG RAM.
  Kopírování až ve VBI má důvod: zápis v hlavní smyčce dříve trhal barvu.
  `SetGameScreen` před zapnutím PMG skryje P2/P3 z minulé hry, protože první
  vykreslení nové hry přijde až po uvolnění vstupů.

## Titulní obrazovka, menu a HELP

Titulní obrazovka a menu mají samostatný `MenuDL` na `$7100` a texty od
`$6A00`. Titulek používá mode 7, podtitul a položky mode 6, nápověda mode 2.
Menu má pět položek (`MENU_IT0`–`MENU_IT4`: START GAME, LEVEL, SKILL, HELP,
DEMO); `MenuSel` je index vybrané položky.
DLI vykresluje duhu titulku. HELP má dvě
stránky (ovládání a bodování), používá herní textovou obrazovku bez PMG.
ESC z obou vrací přímo do menu.

## Herní jádro

- EASY má prázdnou plochu a NEXT, ADVANCED struktury a NEXT, EXPERT struktury
  bez NEXT. Ve všech obtížnostech rozhoduje o dokončení počet smazaných řádků.
- Menu dovoluje začátek v levelu 1–15, hra postupuje do 20. OPTION držený při
  spuštění zapíná `DevMode`: výběr 1–20, N připraví další level bez bonusu,
  G zaplní horní dva řádky a vynutí nový spawn, který vyvolá game over.
- `SpeedTab` určuje snímky na řádek pádu, `TargetTab` cíl řádků.
  Po splnění cíle `LevelDoneSeq` přičte 1000 × level (napočet během 48 snímků),
  přehraje fanfáru, počká 150 snímků a připraví plochu či strukturu dalšího
  levelu. Na maximu opakuje level 20.
  `StartLevel` nastaví rychlost, cíl, vynuluje `RowsInLevel` a načte strukturu.
- `FillPattern` používá `Pat1`–`Pat12`, nad levelem 12 cyklicky vzory 7–12.
  Dole přidává `(Level-1)/12` výplňových řad (celočíselně, interně nejvýše 6);
  v dosažitelných levelech 13–20 je to jedna řada `FillerA`.
  Formát vzoru: počet řádků a řádky shora dolů po 10 znacích, `#` = cihla.
  Žádný vzor nemá plnou řadu, některé řádky nejsou zrcadlově symetrické.
- `Board` = usazené buňky, `Comp` = obraz včetně padajícího kusu a blikání,
  `PrevComp` = poslední vykreslený stav (velikost v sekci Paměť).
  Délky polí a smyček používají `BOARD_SIZE`; aserce MADS hlídají rozměry
  10×24 a osmibitový index, pevné tabulky a rozvržení s nimi počítají.
  `BuildComp` přidává padající kus nebo blikající řady, `DrawBoard` kreslí
  jen změněné řádky. Typy kusů jsou 0–6; `EMPTY=8`, `WHITE=7` (značka skryté
  blikající řady) i buňky aktivního kusu v `Comp`, které mají bit `ACTIVE=$10`,
  se vykreslují jako prázdno.
  `BoardDirty`/`ValuesDirty` zabraňují zbytečnému sestavování obrazu a zápisu
  panelu; `SetGameScreen` oba příznaky vynucuje a `RenderGame` stabilní části
  přeskakuje. Zpráva a banner mají cache obsahu/fáze blikání.
- `StSpawn` připraví kus v rotaci 0 na X=3/Y=0 a kontroluje kolizi;
  `StFall` zpracuje pohyb a pád; `StClear` nechá řady třikrát bliknout během
  24 snímků, průběžně přičítá skóre, odstraní je a vyhodnotí cíl levelu.
  Demo mezi spawnem a pádem používá `StPlan` (sekce Vstupy a demo).
- Rotace postupuje o jednu variantu s vodorovnými kicky `0,-1,+1,-2,+2`.
  Pohyb má DAS 12/4 snímky. Soft drop má interval 2 snímků a po spawnu
  vyžaduje uvolnění směru dolů před opětovným zrychlením.
- Skóre: 40/100/300/1200 × level za 1–4 řady, +1 za buňku soft dropu,
  +2 za buňku hard dropu. `Score` má 3 BCD bajty, `Lines` 2 BCD bajty,
  `TimeSec` a `TimeMin` jsou BCD; `Level`, `RowsInLevel` a `RowsTarget` jsou
  binární. Čas v `FrameStep` počítá 50 snímků
  na sekundu a stojí při pauze/game over; hra neprovádí detekci PAL/NTSC.
- `StartClearScore`/`StartScoreAnim` připraví bonus v jednotkách 10 bodů.
  `ScoreTick` jej rozloží rovnoměrně do 24 snímků u řad a 48 u levelu, bez
  dělení, pomocí akumulátoru (Bresenham po jednotkách 10 bodů); na konci sedí
  přesně.
  `ScoreLines` po odstranění řad aktualizuje jen počítadla řad a `ValuesDirty`;
  `AddScore` příznak nastavuje při každém přírůstku. `ScoreFlush` doplatí zbytek.
  `AddUnits` přičte nejvýše 99 jednotek na volání (desítky jdou do BCD jako
  jedna číslice); větší přírůstek za snímek (100 u tetrisu v levelu 20)
  `ScoreTick` rozdělí na dvě volání.
  Jen levelový bonus pípá: `ScoreTick` zapisuje `$21/$A8` na kanál 0,
  jeden snímek tónu každé tři snímky, na konci jej umlčí. Při `AUDCTL=0`
  (hodiny 64 kHz) je to čistý tón 63 337 / (2 × 34) ≈ 931 Hz na PAL.
- `GameOverSeq` zaplní studnu odspodu a čeká na FIRE, nahoru, hard drop nebo
  START; ESC hru opustí. Demo po zaplnění čeká 150 snímků a vrátí se samo.
  Game over nepřepíná pauzu; dokončení levelu při pauze drží odpočet i stav
  přičítání bonusu a umlčí jeho pípání. Zpráva PAUSED bliká po 32 snímcích
  a její cache sleduje bit `$20` čítače, ostatní blikající zprávy bit `$10`.

## Vstupy a demo

- `ReadInputs` čte přímo `PORTA`, `TRIG0`, `CONSOL` a `SKSTAT`/`KBCODE`
  a vytváří držené a nově stisknuté vstupy; náhodu hra bere z `RANDOM`.
- Demo začíná po 750 snímcích nečinnosti na titulní obrazovce nebo v menu
  nebo volbou DEMO v menu (`MenuScreen` v obou případech vrátí A=1), používá
  zvolený level a obtížnost. `AiPlan` zahájí hledání,
  `AiPlanStep`/`Evaluate` hodnotí výšky, díry, nerovnost a plné řady
  s náhodným šumem, `AiStep` simuluje vstupy. `StPlan` vyhodnotí nejvýše
  jednoho kandidáta za krok; `AiSearchX/Rot` přežijí vykreslování, které
  přepisuje `Test*`, a při návratu z `AiPlanStep` je hypotetický dílek
  odstraněný z `Board`. Čas a vstupy během hledání běží, aktivní dílek zůstává
  ve spawn poloze a gravitace začne až ve `StFall`.
- Návrat do menu vyvolají namapované herní vstupy nebo START/SELECT/OPTION;
  libovolná nenamapovaná klávesa demo neukončí.

## Přerušení, zvuk a vazba na OS

Hra přímo řídí grafiku, zvuk a vstupy, ale závisí na OS: instaluje přerušení
přes `VVBLKI`/`VDSLST`, VBI se vrací přes `XITVBV` a font bere z ROM; není
tedy nezávislá na OS. BASIC nevyužívá. `Vbi` aktualizuje display list, režim
DLI, barvy, PMG a čtyřkanálový zvukový sekvencer `SoundTick`. DLI při herním
režimu jen obnoví registry a vrátí se. Obě přerušení před výpočty provádějí
`CLD`. Zvuk používá soukromý ukazatel `SndRead` a kanál ukládá na zásobník;
pracovní ukazatele ani `tmp*` hlavní smyčky nepřepisuje.
