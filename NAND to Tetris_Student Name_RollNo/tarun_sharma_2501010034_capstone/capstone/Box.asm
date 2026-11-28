// Box.asm for K = 34 (Roll No. 2501010034)
// Draws a black box of height 20 rows (rows 34..53) and width 48 pixels
// (3 words per row from the left edge) while any key is pressed (KBD != 0).
// When no key is pressed (KBD == 0), clears the box back to white (0).

(LOOP)
    @KBD
    D=M
    @CLEAR
    D;JEQ          // If KBD == 0, clear the box

    // --- DRAW BOX (fill = -1) ---
    @17472
    D=A
    @rowAddr
    M=D            // rowAddr = 16384 + 32*34 = 17472

(DRAW_ROW)
    @rowAddr
    D=M
    @18112
    D=D-A
    @LOOP
    D;JEQ          // Done after row 53 (next row is 16384 + 32*54 = 18112)

    // Word 0: RAM[rowAddr] = -1
    @rowAddr
    A=M
    M=-1

    // Word 1: RAM[rowAddr + 1] = -1
    @rowAddr
    D=M
    @1
    D=D+A
    A=D
    M=-1

    // Word 2: RAM[rowAddr + 2] = -1
    @rowAddr
    D=M
    @2
    D=D+A
    A=D
    M=-1

    // Next row: rowAddr = D + M (32 + rowAddr)
    @32
    D=A
    @rowAddr
    M=D+M
    @DRAW_ROW
    0;JMP

(CLEAR)
    // --- CLEAR BOX (fill = 0) ---
    @17472
    D=A
    @rowAddr
    M=D            // rowAddr = 17472

(CLEAR_ROW)
    @rowAddr
    D=M
    @18112
    D=D-A
    @LOOP
    D;JEQ          // Done after row 53 (next row is 18112)

    // Word 0: RAM[rowAddr] = 0
    @rowAddr
    A=M
    M=0

    // Word 1: RAM[rowAddr + 1] = 0
    @rowAddr
    D=M
    @1
    D=D+A
    A=D
    M=0

    // Word 2: RAM[rowAddr + 2] = 0
    @rowAddr
    D=M
    @2
    D=D+A
    A=D
    M=0

    // Next row: rowAddr = D + M (32 + rowAddr)
    @32
    D=A
    @rowAddr
    M=D+M
    @CLEAR_ROW
    0;JMP
