# Tetris – pokyny pro práci v tomto adresáři

Tyto pokyny platí pro `src/tetris` a jeho podadresáře. Zdrojový kód je
autorita; při rozporu ověř jeho chování a oprav dokumentaci.

## Dokumentace

| Soubor | Co do něj patří |
|---|---|
| `README.md` | hra z pohledu hráče, ovládání, build, testy a harness |
| `HANDOFF.md` | technický popis implementace: paměť, obrazovka, PMG, herní jádro, AI, zvuk, přerušení a vazba na OS |
| `SPEC.md` | samostatné zadání pro vytvoření obdobné hry odvozené z implementace, včetně datových tabulek a přejímacích scénářů |
| `docs/ADR/` | rozhodnutí a opravy, jeden soubor na přírůstek |
| `CLAUDE.md` | pravidla práce a pasti |

- Každý fakt piš na úrovni souboru podle tabulky: hru z pohledu hráče do README,
  technické detaily (rutiny, registry, adresy) do HANDOFF, do CLAUDE.md jen
  pravidla. Technické detaily nekopíruj do README a popis hry do CLAUDE.md,
  odkaž na ně. `SPEC.md` je samostatný a své texty i tabulky drží sám; shodu
  jeho datových tabulek s kódem hlídá `tools/test_spec.py`.
- Změna chování se proto obvykle týká README i HANDOFF. Při změně chování,
  ovládání, vzhledu, herních tabulek nebo buildu najdi v rámci stejné práce
  hledáním všechna místa, kde je měněný fakt popsaný (README, HANDOFF,
  CLAUDE.md, SPEC.md), a aktualizuj je všechna.
- Každou opravu a novou funkci zapiš ve stejném commitu jako ADR
  `docs/ADR/adr_YYYY_MM_DD__NNN_<slug>.md` (den dodání, pořadí v daném dni,
  slug 2 až 5 slov). Obsah: `# Název`, datum, **Co**, **Jak (klíčová
  rozhodnutí)**, **Ověření** a **Odkazy** (související commity a soubory).
  ADR se zpětně nepřepisuje; změna znamená nový soubor.
- Změny pracovních postupů patří sem. Dokumentace má popisovat implementované
  chování; záměry do budoucna nesměšuj se současným stavem. Přejímací scénáře
  v `SPEC.md` jsou požadavky na ověření, nikoli tvrzení o existujícím pokrytí testy.

## Git a výchozí verze

Před založením opravné větve ověř `git status`, `git branch -avv`, aktualizuj
reference pomocí `git fetch origin` a porovnej lokální větev s `origin/main`.
Otevřená lokální `main` nemusí obsahovat nejnovější hru. Ověř také poslední
commity pro `src/tetris`, zejména při rozporu se vzhledem popsaným uživatelem.
Nezahazuj místní commity ani rozpracované změny. Po přepnutí či sloučení větví
znovu sestav XEX a labely; ignorované výstupy Git při checkoutu neaktualizuje.

## Build a ověření

Příkazy buildu a testů, co který test kontroluje a model harnessu popisuje
`README.md`. Pravidla:

- Pracuj z `src/tetris`, MADS musí být v `PATH`.
- Před ověřováním změny assembleru úspěšně sestav aktuální XEX i labely
  (`mads tetris.asm -o:tetris.xex -t:tetris.lab` nebo `./make.bat`).
  Harness sám nepřekládá a staré výstupy neověřují nový kód.
- Po každé změně kódu (hra, build i harness) spusť z `tools` `test_game.py`.
  Po změně hry spusť také `test_piece_pm.py`, `test_ui.py`, `test_irq.py`
  a `test_spec.py` a z `src/tetris` audit `python tools/audit_tetris.py` (včetně DEV
  a zvukového sekvenceru). Po změně vzhledu zkontroluj také relevantní obrázky
  `out_n_*.png`. Audit není náhradou za všechny přejímací scénáře.
- Opravu nálezu zapiš do ADR a zachovej odpovídající regresní ověření.
- Po změně buildu spusť `python tools/test_build.py`, po změně `SPEC.md`
  z `tools` `python test_spec.py`.
- Harness nenahrazuje kontrolu obrazu, zvuku a časování na Atari nebo
  v plném emulátoru (postup je v kořenovém `CLAUDE.md`). Hra počítá s PAL 50 Hz.
- `tools/emu.py` a `tools/cpu6502.py` využívá i `../snake/test_snake.py`.
  Při změně sdíleného harnessu ověř i Snake po sestavení jeho aktuálního
  XEX a labelů; změny testované pouze Tetrisem za ověřené pro Snake nevydávej.
- U čistě dokumentačních změn stačí kontrola proti zdrojům a diffu.
  Generované XEX, listingy, labely, screenshoty ani místní referenční ADF
  nepřidávej do commitu.

## Co v kódu zachovat

Jak hra funguje, popisuje `HANDOFF.md`; tady jsou jen pravidla.

- Zachovej Graphics 0 (ANTIC mode 2), 26×40 znaků, 24 viditelných řádků
  studny, tenké stěny, plný blok `$80` a NEXT ve spawn rotaci 0 v měřítku 1:1.
- Při změně rozměrů studny uprav i pevné tabulky a rozvržení; aserce MADS
  hlídají rozměry 10×24 a osmibitový index.
- Ve vzorech startovních struktur zachovej nepřítomnost plných řad.
- `AiSearchX/Rot` musí přežít vykreslování, které přepisuje `Test*`; při
  návratu z `AiPlanStep` musí být hypotetický dílek odstraněný z `Board`.
- `BoardDirty` a `ValuesDirty` nastavuj při změně zobrazovaných dat.
- Data P2/P3 do PMG RAM kopíruje až VBI; zachovej tuto opravu vykreslování.
  `SetGameScreen` před zapnutím PMG skryje P2/P3 (`PcRow=$FF`, `NxHpos=0`):
  první vykreslení přijde až po `WaitRelease`, do té doby by byla vidět
  kostka a NEXT minulé hry.
- Hra není nezávislá na OS. Zachovej kontrakt přerušení: `Vbi` se vrací přes
  `XITVBV`, `Dli` obnovuje A/X/Y a končí `RTI`.
- Vstupy čti přes `PORTA`, `TRIG0`, `CONSOL`, `SKSTAT`/`KBCODE` a náhodu přes
  `RANDOM`; harness neaktualizuje OS shadow registry vstupů.
- Program a data musí zůstat pod PMG oblastí `$5000`, přesah mazání herní
  obrazovky do `$64FF` musí zůstat volný. Aktuální adresy rutin a proměnných
  ber z čerstvého `tetris.lab`.

## Vzhled a vizuální návrh

- Schválené rozvržení (vzor `design/design3.asm`, barevné kostky
  `design/design4.asm`) nevracej ke chunky písmu, texturovaným kostkám nebo
  zvětšenému NEXT bez požadavku uživatele.
- Vizuální návrh (rozvržení, barvy, písmo) dělej jako samostatný prototyp
  v `design/` (`.asm` → `.xex`), který si uživatel pustí ve svém emulátoru;
  PNG z harnessu slouží jen tvé kontrole, uživateli je neposílej. Uživatel chce
  čistý textový režim, plné bloky a střídmost; odmítl (9. 9. 2026) i GTIA
  bitmapu, font módu 4 a obří číslo levelu.

## Konvence a pasti assembleru

- Zachovej styl zdroje: mnemoniky malými písmeny, labely bez dvojteček,
  konstanty velkými písmeny, komentáře v kódu ASCII, dokumentace česky
  s diakritikou. MADS nerozlišuje velikost písmen v labelech.
- Adresové výrazy závorkuj: `<(label+7)` a `>(label+7)`.
  `:n` opakuje instrukci/direktivu, `:1` atd. jsou parametry maker.
- Pro obrazovkové řetězce používej stávající `dta d'...',$FF` a makro `PUTS`
  (`ptr` = zdroj, `ptr2` = cíl, `TxtOr` = maska). Vzory struktur používají
  `dta c'...'` pro porovnání s literálem `'#'`; nezaměňuj oba formáty.
- `Score`, `Lines`, `TimeSec` a `TimeMin` jsou BCD; `Level`, `RowsInLevel`
  a `RowsTarget` jsou binární. `SED` omez na BCD výpočty a zakonči `CLD`.
  Obě přerušení musí začínat výpočty s vyčištěným decimal flagem.
- `RenderGame` a další rutiny přepisují `tmp*`, ukazatele a `celly`.
  Dlouhé sekvence přes tato volání drží čítače v `SeqCnt`/`SeqRow`.
  Zvuk ve VBI používá výhradně vlastní ZP ukazatel `SndRead` a původní kanál
  ukládá na zásobník. Nikdy v něm nepoužívej pracovní `ptr/ptr2/tmp*` hlavního
  programu bez jejich úplného uchování; `SEI` před NMI nechrání.
