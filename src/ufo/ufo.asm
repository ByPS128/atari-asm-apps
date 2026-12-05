; =====================================================================
;  UFO - "Video stop" (Atari 800XL / 6502, MADS)
;  v1: textove "nebe" s rozhazenymi hvezdami (tecky), padaji dolu.
;      Ferova draha: 1 volny sloupec drift +-1/tik -> vzdy resitelne.
;      UFO = PMG sprite (cervene telo P0 + modra kabina P1).
;      Pohyb: sipky / joystick 0 (vlevo/vpravo), nahoru/dolu = rychlost.
;      Jeden tik = hvezdy o radek + UFO o 1 sloupec (nebo stat).
;  Build:  mads ufo.asm -o:ufo.xex
; =====================================================================

; ---- Nulta stranka (ZP) ----
        org $0080
src     .byte 0,0
dst     .byte 0,0
row     .byte 0,0

; ---- Systemove adresy ----
SAVMSC   = $58
ATRACT   = $4D
SKSTAT   = $D20F
KBCODE   = $D209
STICK0   = $D300
TRIG0    = $D010
RANDOM   = $D20A
COLOR1   = $02C5
COLOR2   = $02C6
COLOR4   = $02C8
CRSINH   = $02F0

; PMG
SDMCTL   = $022F           ; shadow DMACTL
GRACTL   = $D01D
PMBASE   = $D407
HPOSP0   = $D000
HPOSP1   = $D001
HPOSP2   = $D002
PCOLR0   = $02C0
PCOLR1   = $02C1
PCOLR2   = $02C2
PMBASE_PG = $80            ; PMG oblast $8000 (2KB, single-line)
PM_P0    = $8400           ; player 0  (single-line)
PM_P1    = $8500           ; player 1
PM_P2    = $8600           ; player 2
UFO_PMY  = 168             ; <<< vertikalni pozice spritu (1 = 1 scanline). Lad podle obrazu!

; ---- Konstanty ----
SCR_W    = 40
SCR_H    = 24
UFO_ROW  = SCR_H-5         ; 19 - radek UFO (o 3 vyse nez drive)
HUD_ROW  = SCR_H-1         ; 23 - skore

STAR_CH  = $0E             ; '.'
SPACE    = $00

KEY_LEFT  = $06
KEY_RIGHT = $07
KEY_UP    = $0E
KEY_DOWN  = $0F

; ---- Promenne ----
        org $2000

alive    .byte 0
ufoCol   .byte 0
safeCol  .byte 0
fallCtr  .byte 0
fallSpd  .byte 0
starDens .byte 0
stepCnt  .byte 0
scoreLo  .byte 0
scoreHi  .byte 0
saferow  .byte 0
cnt      .byte 0
wLo      .byte 0
wHi      .byte 0
digit    .byte 0
scol     .byte 0

DriftTab .byte $FF,$00,$01,$00

; =====================================================================
start
        jsr InitScreen
        jsr InitPMG

NewGame
        lda #1
        sta alive
        lda #20
        sta ufoCol
        sta safeCol
        lda #1
        sta fallCtr
        lda #14                 ; tempo (vetsi = pomalejsi) - na start klidnejsi
        sta fallSpd
        lda #2                  ; hustota hvezd (2/32)
        sta starDens
        lda #0
        sta scoreLo
        sta scoreHi
        sta stepCnt
        jsr FillStars           ; hvezdy po cele obrazovce
        jsr ClearSafeBox        ; ...ale kolem UFO bezpecny prostor
        jsr SetUfoX
        jsr DrawHud

GameLoop
        lda #0
        sta ATRACT
        jsr Delay
        dec fallCtr
        bne GameLoop            ; jeste neni tik
        ; --- TIK ---
        lda fallSpd
        sta fallCtr
        jsr ReadInput           ; UFO max o 1 sloupec
        jsr StepFall            ; hvezdy o radek dolu
        lda alive
        bne GameLoop

        jsr GameOver
        jmp NewGame

; =====================================================================
;  OBRAZOVKA + PMG INIT
; =====================================================================
InitScreen
        lda #1
        sta CRSINH
        lda #0
        sta COLOR2
        sta COLOR4
        lda #$0E
        sta COLOR1
        rts

InitPMG
        ; vynuluj PMG oblast $8000-$87FF (2KB, single-line)
        lda #0
        ldy #0
IPMclr
        sta $8000,y
        sta $8100,y
        sta $8200,y
        sta $8300,y
        sta $8400,y
        sta $8500,y
        sta $8600,y
        sta $8700,y
        iny
        bne IPMclr
        ; nahraj bitmapu UFO (8 radku) do P0/P1/P2 na vertikalni pozici
        ldx #0
IPMcopy
        lda UfoP0,x
        sta PM_P0+UFO_PMY,x
        lda UfoP1,x
        sta PM_P1+UFO_PMY,x
        lda UfoP2,x
        sta PM_P2+UFO_PMY,x
        inx
        cpx #8
        bne IPMcopy
        ; barvy
        lda #$32                ; cervena (ruda)
        sta PCOLR0
        lda #$86                ; modra kopule
        sta PCOLR1
        lda #$1E                ; zluta svetla
        sta PCOLR2
        ; normalni sirka playeru (2 znaky)
        lda #0
        sta $D008
        sta $D009
        sta $D00A
        ; PMBASE + DMA (single-line) + GRACTL
        lda #PMBASE_PG
        sta PMBASE
        lda #$3E                ; normal pf + DL + missile + player DMA, single-line
        sta SDMCTL
        lda #$03
        sta GRACTL
        rts

; bitmapy UFO 8x8 (sirka = 8 bitu = 2 znaky):
;   P0 cervene telo, P1 modra kopule, P2 zluta svetla
UfoP0 .byte $00,$00,$FF,$AB,$7E,$18,$00,$00
UfoP1 .byte $3C,$7E,$00,$00,$00,$00,$00,$00
UfoP2 .byte $00,$00,$00,$54,$00,$00,$00,$00

; SetUfoX: nastav HPOS obou playeru podle ufoCol
SetUfoX
        lda ufoCol
        asl
        asl                     ; ufoCol*4 (1 znak = 4 color clocks)
        clc
        adc #$30                ; levy okraj playfield (lad podle obrazu)
        sta HPOSP0
        sta HPOSP1
        sta HPOSP2
        rts

; =====================================================================
;  POLE
; =====================================================================
FillStars
        ldx #0
FSrow
        txa
        jsr RowPtr
        ldy #0
FScol
        lda RANDOM
        and #$1F
        cmp starDens
        bcc FSstar
        lda #SPACE
        jmp FSput
FSstar
        lda #STAR_CH
FSput
        sta (row),y
        iny
        cpy #SCR_W
        bne FScol
        inx
        cpx #(UFO_ROW+1)
        bne FSrow
        rts

; ClearSafeBox: vycisti okoli UFO (radky UFO_ROW-4..UFO_ROW, sloupce ufoCol-3..+3)
ClearSafeBox
        lda #(UFO_ROW-4)
        sta saferow
CSBrow
        lda saferow
        jsr RowPtr
        lda ufoCol
        sec
        sbc #3
        tay                     ; pocatecni sloupec
        lda #7
        sta cnt
        lda #SPACE
CSBcol
        sta (row),y
        iny
        dec cnt
        bne CSBcol
        inc saferow
        lda saferow
        cmp #(UFO_ROW+1)
        bne CSBrow
        rts

; RowPtr: A = radek -> row = SAVMSC + 40*A
RowPtr
        tay
        clc
        lda SAVMSC
        adc Off_L,y
        sta row
        lda SAVMSC+1
        adc Off_H,y
        sta row+1
        rts

Off_L .byte <0,<40,<80,<120,<160,<200,<240,<280,<320,<360,<400,<440
      .byte <480,<520,<560,<600,<640,<680,<720,<760,<800,<840,<880,<920
Off_H .byte >0,>40,>80,>120,>160,>200,>240,>280,>320,>360,>400,>440
      .byte >480,>520,>560,>600,>640,>680,>720,>760,>800,>840,>880,>920

; =====================================================================
;  KROK PADU
; =====================================================================
StepFall
        jsr ScrollDown
        jsr DriftSafe
        jsr GenTopRow
        jsr CheckCol            ; kolize na bunce UFO

        inc scoreLo
        bne SFnoHi
        inc scoreHi
SFnoHi
        jsr DrawHud

        inc stepCnt
        lda stepCnt
        cmp #64
        bne SFdone
        lda #0
        sta stepCnt
        lda fallSpd
        cmp #6
        bcc SFden
        dec fallSpd
SFden
        lda starDens
        cmp #6
        bcs SFdone
        inc starDens
SFdone
        rts

ScrollDown
        ldx #UFO_ROW
SDrow
        txa
        sec
        sbc #1
        jsr RowPtr
        lda row
        sta src
        lda row+1
        sta src+1
        clc
        lda src
        adc #SCR_W
        sta dst
        lda src+1
        adc #0
        sta dst+1
        ldy #0
SDcol
        lda (src),y
        sta (dst),y
        iny
        cpy #SCR_W
        bne SDcol
        dex
        bne SDrow
        rts

DriftSafe
        lda RANDOM
        and #3
        tax
        lda DriftTab,x
        clc
        adc safeCol
        sta safeCol
        cmp #1
        bcs DSup
        lda #1
        sta safeCol
DSup
        lda safeCol
        cmp #(SCR_W-1)
        bcc DSok
        lda #(SCR_W-2)
        sta safeCol
DSok
        rts

GenTopRow
        lda #0
        jsr RowPtr
        ldy #0
GTcol
        cpy safeCol
        beq GTspace
        lda RANDOM
        and #$1F
        cmp starDens
        bcc GTstar
GTspace
        lda #SPACE
        jmp GTput
GTstar
        lda #STAR_CH
GTput
        sta (row),y
        iny
        cpy #SCR_W
        bne GTcol
        rts

; kolize: hvezda pod UFO? (UFO je 2 znaky siroke -> ufoCol i ufoCol+1)
CheckCol
        lda #UFO_ROW
        jsr RowPtr
        ldy ufoCol
        lda (row),y
        cmp #STAR_CH
        beq CChit
        iny
        lda (row),y
        cmp #STAR_CH
        bne CCok
CChit
        lda #0
        sta alive
CCok
        rts

; =====================================================================
;  VSTUP
; =====================================================================
ReadInput
        lda SKSTAT
        and #$04
        bne RIjoy
        lda KBCODE
        and #$3F
        cmp #KEY_LEFT
        beq DoLeft
        cmp #KEY_RIGHT
        beq DoRight
        cmp #KEY_UP
        beq DoFast
        cmp #KEY_DOWN
        beq DoSlow
RIjoy
        lda STICK0
        and #$0F
        cmp #$0B
        beq DoLeft
        cmp #$07
        beq DoRight
        cmp #$0E
        beq DoFast
        cmp #$0D
        beq DoSlow
        rts

DoLeft
        lda ufoCol
        cmp #1
        bcc DIend
        dec ufoCol
        jsr SetUfoX
        jsr CheckCol
DIend
        rts
DoRight
        lda ufoCol
        cmp #(SCR_W-2)          ; UFO je 2 znaky siroke
        bcs DIend
        inc ufoCol
        jsr SetUfoX
        jsr CheckCol
        rts
DoFast
        lda fallSpd
        cmp #4
        bcc DIend
        dec fallSpd
        rts
DoSlow
        lda fallSpd
        cmp #24
        bcs DIend
        inc fallSpd
        rts

Delay
        ldx #$10
DLx
        ldy #$FF
DLy
        dey
        bne DLy
        dex
        bne DLx
        rts

; =====================================================================
;  SKORE
; =====================================================================
DrawHud
        lda #HUD_ROW
        jsr RowPtr
        ldy #0
DHlbl
        lda HudLbl,y
        cmp #$FF
        beq DHnum
        sta (row),y
        iny
        jmp DHlbl
DHnum
        jsr PrintScore
        rts

HudLbl .byte $33,$23,$2F,$32,$25,$00,$FF     ; "SCORE "

PrintScore
        lda #HUD_ROW
        jsr RowPtr
        lda scoreLo
        sta wLo
        lda scoreHi
        sta wHi
        lda #6
        sta scol
        ldx #0
PSplace
        lda #0
        sta digit
PStry
        lda wHi
        cmp Pow_H,x
        bcc PSnext
        bne PSsub
        lda wLo
        cmp Pow_L,x
        bcc PSnext
PSsub
        lda wLo
        sec
        sbc Pow_L,x
        sta wLo
        lda wHi
        sbc Pow_H,x
        sta wHi
        inc digit
        jmp PStry
PSnext
        ldy scol
        lda digit
        clc
        adc #$10
        sta (row),y
        inc scol
        inx
        cpx #5
        bne PSplace
        rts

Pow_L .byte <10000,<1000,<100,<10,<1
Pow_H .byte >10000,>1000,>100,>10,>1

; =====================================================================
;  GAME OVER
; =====================================================================
GameOver
        lda #11
        jsr RowPtr
        ldy #15
        ldx #0
GOlbl
        lda GoTxt,x
        cmp #$FF
        beq GOwait
        sta (row),y
        iny
        inx
        jmp GOlbl
GOwait
        lda TRIG0
        beq GOgo
        lda SKSTAT
        and #$04
        bne GOwait
GOgo
        rts

GoTxt .byte $27,$21,$2D,$25,$00,$2F,$36,$25,$32,$FF   ; "GAME OVER"

        run start
