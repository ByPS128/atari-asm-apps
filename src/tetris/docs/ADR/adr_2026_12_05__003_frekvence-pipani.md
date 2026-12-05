# Oprava uváděné frekvence pípání napočtu

Datum: 5. 12. 2026

## Co

Komentář u `BEEP_F` v `tetris.asm`, README, HANDOFF a SPEC uváděly pro pípání
napočtu levelového bonusu (AUDF `$21`, AUDC `$A8`) frekvenci „~960 Hz“.
Skutečná je asi 931 Hz na PAL.

## Jak (klíčová rozhodnutí)

`AUDCTL` hra nastavuje jen jednou na 0, kanál tedy běží z hodin 64 kHz
(na PAL 1 773 447 / 28 ≈ 63 337 Hz). Čistý tón osmibitového kanálu má
frekvenci hodiny / (2 × (AUDF + 1)) = 63 337 / 68 ≈ 931 Hz (na NTSC asi
940 Hz). Údaj je opravený na „~930 Hz na PAL“; hodnoty registrů ani zvuk
se nemění.

## Ověření

Přeložený `tetris.xex` je po opravě komentáře bajtově shodný s předchozím.

## Odkazy

- Původní údaj vznikl v commitu `853126f`.
