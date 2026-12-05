# UFO („Video stop“) – Atari 800XL, MADS

Remake hry, kterou si autor pamatuje: hvězdy padají shora dolů, joystickem (nebo šipkami) uhýbáš s UFO, srážka je
konec hry, čím dál doletíš, tím víc bodů. Originál byl v textovém režimu (černé pozadí, bílé písmo), hvězdy nejdřív
tečky, později vlastní font tvarů hvězd, UFO z několika PMG spritů (červené tělo, modrá kabina). Vlevo a vpravo je
pohyb, nahoru a dolů rychlost.

Build: `mads ufo.asm -o:ufo.xex` (`make.bat`). `*.xex` a `*.lst` se necommitují (kořenový `.gitignore`).

## Pravidla návrhu (dohodnutá s autorem)

- **Vždy existuje férová úniková cesta.** Generátor drží neviditelný volný sloupec (`safeCol`), který se za krok
  pádu posune nejvýš o ±1; UFO se za krok posune o 1, takže cesta je vždy průjezdná. Ostatní hvězdy jsou
  rozházené náhodně s hustotou `starDens`, která roste s obtížností.
- **Pohyb je vázaný na tik pádu** (autorův nápad): za tik spadnou hvězdy o řádek a UFO se posune nejvýš o sloupec,
  nebo stojí. Nahoru a dolů mění tempo tiků, po 64 krocích se hra sama zrychlí.
- Na startu je kolem UFO volný prostor (7 sloupců × 5 řádků, `ClearSafeBox`), aby hra nezačala srážkou.
- Ovládání: joystick 0 i klávesnice (šipky Atari, `KBCODE` `$06`/`$07`/`$0E`/`$0F`); konec hry potvrdí fire nebo
  klávesa.
- UFO je PMG sprite 8×8 ve třech barvách (P0 tělo, P1 kabina, P2 světla), široký dva znaky; kolize kontroluje obě
  buňky pod ním. Tělo má být sytě rudé, ne do růžova.

## Co ověřit v emulátoru po změně

Assembler obraz neukáže: svislou polohu spritu (`UFO_PMY`), vodorovný posun (`SetUfoX`), barvy `PCOLR0–2` a kódy
kláves (`KEY_*`) ověř spuštěním v emulátoru (postup v kořenovém `CLAUDE.md`).
