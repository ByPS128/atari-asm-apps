# Snake – pokyny pro práci v tomto adresáři

Tyto pokyny platí pro `src/snake` a jeho podadresáře.
Kontext a mechaniky hry jsou v `README.md`; architektura kódu v hlavičce
`snake.asm`. Při rozporu popisu se současným kódem ověř skutečné chování
a oprav dotčenou dokumentaci.

## Build a ověření

- Příkazy spouštěj z `src/snake`. Build vyžaduje MADS v `PATH`:
  v PowerShellu `./make.bat`, případně přímo
  `mads snake.asm -o:snake.xex -t:snake.lab`.
- Po změně assembleru nebo generovaných glyfů nejprve úspěšně sestav aktuální
  `snake.xex` a `snake.lab`, teprve potom spusť `python test_snake.py`.
  Test sám build neprovádí; staré výstupy neověřují nový zdrojový kód.
- Po změně herního kódu, generátoru, buildu nebo testů spusť
  `python test_snake.py`. Úspěšný běh vypíše `ALL OK` (za ním počet snímků)
  a skončí s návratovým kódem 0. Nové mechaniky a opravy chování pokryj testem.
  U čistě dokumentačních změn stačí kontrola obsahu a diffu.
- Automatické ověření používá headless harness `../tetris/tools/emu.py`.
  Potřebuje Python, závislosti harnessu a přeložené `snake.xex` a `snake.lab`.
  Harness nenahrazuje úplné ověření na Atari nebo v plném emulátoru;
  plný emulátor (Altirra) a postup jeho spuštění popisuje kořenový `CLAUDE.md`.
- `*.xex`, `*.lab` ani výstupy testů necommituj. `*.xex` ignoruje kořenový
  `.gitignore`, `*.lab` a výstupy `out*.png`/`out*.wav` místní `.gitignore`.

## Generované glyfy

- `snake_font.inc` needituj ručně. Uprav příslušný základní vzor nebo
  transformační logiku v `gen_font.py` a spusť `python gen_font.py`.
  Generátor obsahuje více základních vzorů (tělo, roh, hlava, ocas, jablko);
  směrové varianty odvozuje rotací a zrcadlením, mrknutí úpravou očí.
- Změnu generátoru i odpovídajícího `snake_font.inc` udržuj společně.
  Po regeneraci následuje build a test podle předchozí sekce.

## Hardware a vazba na OS

- Hra přímo řídí display list, grafiku a zvuk a čte vstupy z hardwaru
  (`PORTA`, `TRIG0`, `CONSOL`, `SKSTAT`/`KBCODE`, `RANDOM`).
  Nepoužívej OS shadow registry (`STICK0`, `CH`, `SAVMSC`, `RTCLOK`);
  harness jejich aktualizaci neemuluje.
- Hra má vazbu na OS: instaluje `Vbi` přes `VVBLKI`, vrací se přes
  `XITVBV` a kopíruje font z ROM (`ROMFONT = $E000`). Zachovej tento
  kontrakt; harness potřebné části nahrazuje vlastní implementací.
  Neoznačuj hru za zcela nezávislou na OS.

## Texty a konvence assembleru

- Obrazovkové texty zapisuj jako `.byte "...",$FF`: dvojité uvozovky
  v tomto zápisu MADS vytvářejí interní kódy pro přímý zápis do videopaměti.
  Apostrofy (`'...'`) dávají ATASCII; prefix `c` u dvojitých uvozovek
  konverzi ruší. Pro tyto obrazovkové texty je nepoužívej.
  Interní kód číslice 0 je `$10`; literál `'0'` není náhradou za `$10`.
- Dodržuj styl `snake.asm` a `../tetris/tetris.asm`: mnemoniky malými
  písmeny, labely bez dvojtečky, lokální názvy ve tvaru `Prefix_x`,
  konstanty velkými písmeny, komentáře v kódu bez diakritiky (ASCII),
  dokumentace s diakritikou.
- Parametry rutin předávej přes ZP (`TmpX`, `TmpY`, `TxtPtr`) a registry,
  nikdy inline daty za `JSR`. Zachovej návratové adresy na zásobníku;
  původní `BOOT ERROR` souvisel s jejich chybným odebráním tiskovou rutinou.
