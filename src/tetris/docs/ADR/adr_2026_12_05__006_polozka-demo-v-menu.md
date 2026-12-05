# Položka DEMO v menu

Datum: 5. 12. 2026

## Co

Menu má na konci pátou položku `DEMO`. FIRE na ní spustí demo se zvoleným
levelem a obtížností, stejně jako po 750 snímcích nečinnosti.

## Jak (klíčová rozhodnutí)

- Volba DEMO jde stejnou cestou jako nečinnost: `MenuScreen` vrátí A=1
  a `MainLoop` spustí `RunGame` s `Demo=1`. Navíc jen zazní `SFX_SELECT`,
  stejně jako při potvrzení START GAME nebo HELP.
- Chování zbytku menu se nemění: START spouští hru z kterékoli položky (i z
  DEMO), nahoru/dolů cyklí přes všech pět položek, po návratu z dema je
  vybrané START GAME jako po hře. Potvrzovací stisk demo neukončí, protože
  `RunGame` nejdřív čeká na uvolnění vstupů.
- Řádek `MENU_IT4` leží v paměti menu na `$6AC0`, `MenuDL` přidal 16 scanlinů
  (prázdná linka + mode 6) a má 200 řádků. Titulní obrazovka používá stejný
  display list, nápověda se na ní posune o 16 scanlinů níž.

## Ověření

- `test_ui.py`: DEMO je poslední položka, nahoru ze START GAME vybere DEMO,
  dolů z DEMO vrátí START GAME, FIRE spustí demo, demo běží i po 300 snímcích
  a mezerník ho ukončí s výběrem na START GAME. Na původní hře test selhal.
- Kontrola snímků menu a titulní obrazovky z harnessu; všechny testy
  (`run_tests.py`) prošly. Obraz v Altirře ověřuje uživatel.

## Odkazy

- `tetris.asm` (`MenuScreen`, `DrawMenuItems`, `MenuDL`), `tools/test_ui.py`;
  SPEC kapitoly 2, 9, 10 a scénáře A01, A28.
