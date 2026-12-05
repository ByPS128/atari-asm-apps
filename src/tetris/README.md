# Tetris pro Atari XL/XE (MADS)

Klasický Tetris v 6502 assembleru pro Atari 800XL/XE, inspirovaný amigáckým
*Tetris Pro* (Logic Systems, 1993): každý level má cíl v řádcích a rychlost,
ve vyšších obtížnostech začíná se startovními strukturami cihel ve studně.

Další dokumenty:

- [HANDOFF.md](HANDOFF.md): technický popis implementace (paměť, obrazovka,
  PMG, herní jádro, AI, zvuk, přerušení a vazba na OS).
- [SPEC.md](SPEC.md): zadání odvozené ze současného zdroje pro vytvoření
  funkčně a vzhledově podobné hry: pravidla, rozvržení, časování, kompletní
  tabulky dílků, levelů, struktur a zvuků i přejímací scénáře.
- [docs/ADR](docs/ADR): rozhodnutí a opravy, jeden soubor na přírůstek.
- [CLAUDE.md](CLAUDE.md): pravidla práce v projektu.

## Build

Vyžaduje MADS v `PATH`. Z adresáře `src/tetris` v PowerShellu:

```powershell
./make.bat
./design/make.bat   # samostatne ctyri prototypy
# Pouze hra (včetně labelů pro harness):
mads tetris.asm -o:tetris.xex -t:tetris.lab
```

`make.bat` sestavuje `tetris.xex` a `tetris.lab`; dosavadní argument `game`
funguje stejně. Prototypy i jejich výstupy patří do `design/`. Oba skripty
pracují ve svém adresáři a po první chybě končí s nenulovým návratovým kódem.
Po změně větve vždy znovu sestav hru — Git ignorované XEX a labely neobnovuje.

Výsledek `tetris.xex` je určen pro Atari XL/XE s OS ROM, načtený XEX loaderem
na skutečném stroji nebo v emulátoru; BASIC nevyužívá. Časování je navrženo
pro PAL (50 Hz), detekci PAL/NTSC hra nemá. Co hra z OS používá, popisuje
HANDOFF (sekce Přerušení, zvuk a vazba na OS).

## Ovládání

| Akce                 | Joystick        | Klávesnice            |
|----------------------|-----------------|-----------------------|
| pohyb vlevo/vpravo   | vlevo / vpravo  | šipky vlevo / vpravo  |
| rotace               | FIRE / nahoru   | šipka nahoru, Z, X    |
| soft drop            | dolů            | šipka dolů            |
| hard drop            | –               | MEZERNÍK              |
| pauza                | –               | P, START              |
| opustit hru (menu)   | –               | ESC                   |
| menu: level / skill  | vlevo / vpravo  | SELECT / OPTION       |

V menu se nahoru/dolů vybírá položka, vlevo/vpravo mění její hodnota a FIRE
ji aktivuje (u LEVEL/SKILL zvýší hodnotu, u DEMO spustí demo). START spustí hru z libovolné položky;
SELECT zvýší level a OPTION přepne obtížnost. Klávesy Z a RETURN odpovídají
FIRE, X odpovídá směru nahoru. Názvy šipek označují vstupy Atari;
jejich mapování na klávesnici počítače záleží na emulátoru.

## Obrazovky a mechaniky

- **Úvodní obrazovka** – velký titulek s animovanou duhou, podtitul, nápověda.
- **Menu** – START GAME, LEVEL (1–15), SKILL (EASY / ADVANCED / EXPERT), HELP, DEMO.
  EASY = prázdná studna a náhled NEXT, ADVANCED = startovní struktury cihel v každém
  levelu, EXPERT = struktury a bez náhledu NEXT.
- **HELP** – dvě stránky: obtížnosti, levely a ovládání; poté bodování.
  Namapovaný herní vstup nebo START/SELECT/OPTION přejde dál, ze druhé stránky
  do menu. ESC vrací do menu z kterékoli stránky.
- **Demo** – po 750 snímcích (~15 s na PAL) nečinnosti na titulní obrazovce
  nebo v menu, případně volbou DEMO v menu, se spustí demo: AI (heuristika výška /
  díry / nerovnost / smazané řady + náhodný šum) hraje jako průměrný hráč
  lidským tempem. Blikající nápis DEMO nad nápovědou a hláška dole. Jakýkoliv
  namapovaný herní vstup nebo START/SELECT/OPTION demo ukončí; ostatní klávesy ne.
  Během hledání tahu se čtou vstupy a běží čas; kus začne padat po dokončení
  hledání.
- **Herní obrazovka** – 40×26 znaků systémového písma: studna 10×24 z tenkých
  čar uprostřed, kostky = plný blok, vpravo NEXT (6×6 rámeček, dílek 1:1
  ve spawn rotaci), LEVEL, SCORE, LINES, ROWS x/y, TIME; vlevo nápověda
  ovládání a obtížnost (EASY / ADV. / EXPERT). Nápověda leží na zeleném pruhu,
  panel na teplém; zkratka ADV. se do zeleného pruhu vejde, menu a HELP
  uvádějí ADVANCED. Aktivní kostka a NEXT mají barvu podle typu: I tyrkysová,
  O žlutá, T fialová, S zelená, Z červená, J modrá, L oranžová. Usazené
  kostky jsou šedé.
- **Level** – rychlost pádu 40 → 2 snímků na řádek a cíl v řádcích
  5, 7, 9, 11, 12 … 20 (úplná tabulka je v SPEC, příloha C). Po splnění
  fanfára, bonus 1000 × level, studna se vyčistí a další level. V ADVANCED/
  EXPERT začíná každý level jednou z 12 struktur cihel (nad level 12 se vzory
  opakují v cyklu 7–12; v levelech 13–20 je dole jedna výplňová řada).
  Hra postupuje nejvýše do levelu 20; po jeho splnění se level 20 opakuje.
- **Mazání řad** – plné řady 3× bliknou a zmizí se zvukem, vše nad nimi sesedne.
- **Skóre** – 40 / 100 / 300 / 1200 × level za 1–4 řady, +1 za buňku soft dropu,
  +2 za buňku hard dropu. Bonus za řady naskakuje postupně a rovnoměrně během
  blikání (24 snímků), na konci sedí přesně. Stejně naskakuje bonus za
  dokončený level (1000 × level, 48 snímků), ten navíc pípá: každý třetí
  snímek jeden snímek tónu ~930 Hz, jako napočet v Ghostbusters.
- **Game over** – když nový kus nemá kam spawnout: sestupný zvuk, studna se
  odspodu zaplní, čeká se na FIRE, nahoru, mezerník nebo START (platí i
  klávesové ekvivalenty). ESC vrací do menu; demo se vrátí samo.
- **Zvuky** – efekty POKEY na čtyřech kanálech: pohyb, rotace i odmítnutá
  rotace, soft drop, dopad kusu, mazání řad (zvlášť tetris), fanfára,
  game over, menu a pauza (úplný seznam je v SPEC, příloha D).
- **Pauza** – P/START zastaví běžnou hru, odpočet i přičítání bonusu dokončení
  levelu. PAUSED bliká po 32 snímcích (DEMO po 16).
  Game over pauzu nepřijímá; přijímá potvrzení a ESC.

## Vývojářský režim

Drž **OPTION** při spuštění `tetris.xex`. V menu pak jde vybrat level 1–20 a na herní
obrazovce vlevo dole svítí `DEV`. Klávesy ve hře: **N** = okamžitě další level (studna se
vyčistí a načte se struktura levelu), **G** = vynutit game over. Bez OPTION při startu
klávesy nic nedělají.

## Testovací harness (`tools/`)

`tools/emu.py` s `tools/cpu6502.py` je headless mini-emulátor v Pythonu
(6502 + ANTIC/GTIA/POKEY v rozsahu, který hra používá). Umí skriptovat vstupy
a renderovat obrazovku do PNG včetně DLI/WSYNC a PMG efektů. Potřebuje
Python 3 a Pillow (`python -m pip install Pillow`). Zápisy do registrů POKEY
ukládá do `Machine.pokey_log`; zvuk nesyntetizuje a neemuluje celý OS
ani přesné časování hardwaru, nejde o plný ani cyklově přesný emulátor.
Potřebné chování přerušení OS nahrazuje sám. Vizuální výstup, zvuk
a kompatibilitu s reálným hardwarem, s různými konfiguracemi emulátorů či
s NTSC je nutné ověřovat mimo tento harness.

Nejprve úspěšně přelož aktuální `tetris.xex` a `tetris.lab` výše uvedeným
příkazem. Skripty build neprovádějí. Všechno najednou pak spustí:

```powershell
python tools/run_tests.py
```

`run_tests.py` pustí všechny testy níže, audit i `test_build.py` souběžně
a vypíše souhrn. Za úspěch bere jen návratový kód 0 spolu se značkou úspěchu
ve výstupu (`ALL OK`, prázdný seznam nálezů auditu, `OK` unittestu). Při chybě
ukáže konec výstupu a vrátí 1. Když je `tetris.xex` nebo `tetris.lab` starší
než `tetris.asm`, odmítne běžet. Jednotlivě z `src/tetris`:

```powershell
python tools/audit_tetris.py     # cilene kontroly, dukazy v JSON
python tools/test_build.py       # rizeni obou build skriptu
cd tools
python emu.py 120 out.png        # 120 snímků a screenshot
python test_game.py              # herni stavy a obrazovky
python test_piece_pm.py          # barvy a tvary P2/P3, NEXT, AI, start nove hry
python test_ui.py                # HELP, blikani pauzy, animace skore
python test_irq.py               # preruseni pri kresleni HELP
python test_spec.py              # datove tabulky v SPEC.md = data ve hre
```

- `test_game.py` prochází menu, HELP, EASY, dokončení levelu, ADVANCED,
  EXPERT, pauzu, ESC, game over a demo. Kontroluje herní stavy, soulad studny
  s obrazovkou a návraty z obrazovek. Ukládá `out_n_*.png` včetně přehledu
  `out_n_sheet.png` do pracovního adresáře; obrázky doplňují kontroly.
- `test_spec.py` porovná datové tabulky v `SPEC.md` (přílohy A–F, klávesy,
  barvy dílků, duha titulku, pípání napočtu) s daty v přeloženém `tetris.xex`
  a sloupce textů úvodu a menu se zdrojem. Rozvržení herní obrazovky
  ani přejímací scénáře nekontroluje.
- Herní testy (`test_game.py`, `test_piece_pm.py`, `test_ui.py`, `test_irq.py`)
  a `test_spec.py` při úspěchu vypíšou `ALL OK` a vrátí 0, při nesplněné
  podmínce skončí chybou.
- `audit_tetris.py` provádí cílené kontroly kolizí, mazání řad, bodových
  odměn za řady i level ve všech levelech (platné BCD, přesný součet), struktur,
  ochrany paměti při VBI, úplných zvukových sekvencí, omezených kroků AI,
  pauzy, vývojářského režimu a různých fází přerušení. Vypíše důkazy v JSON
  a při zjištěných problémech vrátí kód 1.
- `test_build.py` (unittest, při úspěchu vypíše `OK`) ověří oba build skripty
  v dočasném adresáři, bez změny skutečných výstupů hry: zastavení po chybě
  každého překladu hry i prototypů a argument `game`.

Vlastní scénáře se píšou nad třídou `Machine` v `tools/emu.py`: `load_labels()`,
`label()`, `run()`, `tap()`, `set_key()`, `set_stick()`, `set_consol()`
a `screenshot()`. Vývojářský režim zapneš přes `m.set_consol(option=True)`
ještě před prvním `m.run(...)` a pak OPTION uvolni.

Generované `*.xex`, `*.lst`, `*.lab` a výstupy testů `out*.png` a `out*.wav` jsou ignorované Gitem.
Harness používá také sousední Snake (`../snake/test_snake.py`); při změně
sdíleného emulátoru zohledni i jeho testy.
