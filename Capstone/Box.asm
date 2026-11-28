// Box.asm  -  K = 84
// Start row = 84, height = 20 rows, width = 16*((84 mod 4)+1) = 16 px = 1 word
// Start address = SCREEN + 32*84 = 16384 + 2688 = 19072
// Key pressed -> black box, key released -> box cleared

(LOOP)
    @KBD
    D=M
    @WHITE
    D;JEQ           // no key -> white

(BLACK)
    @color
    M=-1            // all 16 bits set
    @DRAW
    0;JMP

(WHITE)
    @color
    M=0

(DRAW)
    @19072
    D=A
    @addr
    M=D             // addr = first word of row 84
    @20
    D=A
    @count
    M=D             // 20 rows

(ROW)
    @color
    D=M
    @addr
    A=M
    M=D             // the one word (16 pixels) of this row
    @32
    D=A
    @addr
    M=D+M           // next row = addr + 32
    @count
    M=M-1
    D=M
    @ROW
    D;JGT
    @LOOP
    0;JMP
