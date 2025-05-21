main
MOV r12,r13
MOV R0, #0
ADR R2, VAR2
STR R0, [R2]
ADR R0, LIST0
LDR R0, [R0]
MOV R0, #0
LDR R2, =LIST0LEN
LDR R2, [R2]
for_loop_0
CMP R0, R2
BGE for_end_0
ADR R3, LIST0
LDR R3, [R3, R0, LSL #2]
ADR R5, VAR3
STR R3, [R5]
ADR R5, VAR2
LDR R5, [R5]
MOV R6, #5
ADR R7, VAR1 ; (paramètre)
SUB R13, R13, #4
LDR R8, [R7]
STR R8, [R13]
STR R6, [R7] ; (paramètre)
SUB r13,r13,#4 ; laisse une place pour le résultat
BL fibo ; envoie vers le code de la fonction
LDR R6, [r13] ; récupère la valeur résultat dans un registre libre
ADD R13, R13, #4 ; dépile le résultat
ADR R7, VAR1 ; (paramètre)
LDR R9, [R13] ; (paramètre)
ADD R13, R13, #4 ; (paramètre)
STR R9, [R7] ; (paramètre)
ADD R7, R5, R6
ADR R5, VAR2
STR R7, [R5]
ADD R0, R0, #1
B for_loop_0
for_end_0
MOV R0, #2
MOV R2, #3
MOV R6, R0
MOV R5, #0
CMP R6, #0
RSBLT R6, R6, #0
EORLT R5, R5, #1
CMP R2, #0
RSBLT R2, R2, #0
EORLT R5, R5, #1
MOV R3, #0
mult_loop_1
TST R2, #1
ADDNE R3, R3, R6
LSL R6, R6, #1
LSR R2, R2, #1
CMP R2, #0
BNE mult_loop_1
CMP R5, #0
RSBNE R3, R3, #0
ADR R0, VAR6
STR R3, [R0]
MOV R0, #10
MOV R2, #2
MOV R3, #0
MOV R5, #0
CMP R0, #0
RSBLT R0, R0, #0
EORLT R5, R5, #1
CMP R2, #0
RSBLT R2, R2, #0
EORLT R5, R5, #1
MOV R6, R2
MOV R7, #1
div_max_2
MOV R9, R6, LSL #1
CMP R9, R0
BGT div_max_done_2
MOV R6, R9
MOV R7, R7, LSL #1
B div_max_2
div_max_done_2
div_loop_2
CMP R0, R6
BLT div_next_2
SUB R0, R0, R6
ADD R3, R3, R7
div_next_2
MOV R6, R6, LSR #1
MOV R7, R7, LSR #1
CMP R6, #0
BNE div_loop_2
CMP R5, #0
RSBNE R3, R3, #0
ADR R0, VAR7
STR R3, [R0]
MOV R0, #9
MOV R2, #4
MOV R3, R0
MOV R6, R2
MOV R7, R3
MOV R5, #0
CMP R7, #0
RSBLT R7, R7, #0
MOVLT R5, #1
CMP R6, #0
RSBLT R6, R6, #0
mod_loop_3
CMP R7, R6
BLT mod_end_3
SUB R7, R7, R6
B mod_loop_3
mod_end_3
CMP R5, #0
RSBNE R7, R7, #0
ADR R0, VAR8
STR R7, [R0]
MOV R0, #3
MOV R2, #2
CMP R0, R2
MOVGT R3, #1
ADR R0, VAR9
STR R3, [R0]
MOV R0, #3
MOV R2, #2
CMP R0, R2
MOVGE R3, #1
ADR R0, VAR3
STR R3, [R0]
MOV R0, #1
MOV R2, #2
CMP R0, R2
MOVLT R3, #1
ADR R0, VAR10
STR R3, [R0]
MOV R0, #1
MOV R2, #2
CMP R0, R2
MOVLE R3, #1
ADR R0, VAR11
STR R3, [R0]
MOV R0, #2
MOV R2, #3
CMP R0, R2
MOVNQ R3, #1
ADR R0, VAR12
STR R3, [R0]
MOV R2, #1
ADR R0, LIST1
STR R2, [R0]
MOV R2, #2
STR R2, [R0, #4]
MOV R2, #2
ADR R0, LIST2
STR R2, [R0]
MOV R2, #3
STR R2, [R0, #4]
MOV R2, #2
MOV R3, #2
CMP R2, R3
BLT lesser_than_1
LDR R5, =LIST1
LDR R6, =LIST2
MOV R7, #0
compare_loop_1
CMP R7, R2
BEQ equal_1
LDRB R9, [R5, R7]
LDRB R10, [R6, R7]
CMP R9, R10
BGT greater_than_1
BLT lesser_than_1
ADD R7, R7, #1
B compare_loop_1
greater_than_1
MOV R0, #0
B end_compare_loop_1
lesser_than_1
MOV R0, #1
B end_compare_loop_1
equal_1
MOV R0, #1
B end_compare_loop_1
end_compare_loop_1 ADR R2, STRING0
ADR R3, STRING2
MOV R5, #0
MOV R6, #0
COPY_STRING0_TO_2_4
LDRB R9, [R2, R5]
CMP R9, #0
BEQ COPY_STRING1_TO_2_5
STRB R9, [R3, R6]
ADD R5, R5, #1
ADD R6, R6, #1
B COPY_STRING0_TO_2_4
COPY_STRING1_TO_2_5
MOV R5, #0
ADR R2, STRING1
COPY_STRING1_TO_2_5_LOOP
LDRB R9, [R2, R5]
CMP R9, #0
BEQ END_COPY_STRING1_TO_2_5
STRB R9, [R3, R6]
ADD R5, R5, #1
ADD R6, R6, #1
B COPY_STRING1_TO_2_5_LOOP
END_COPY_STRING1_TO_2_5
ADR R2, STRING2LEN
LDR R3, =STRING0LEN
LDR R3, [R3]
LDR R5, =STRING1LEN
LDR R5, [R5]
ADD R3, R3, R5
STR R3, [R2]
END

VAR1 DCD 0
VAR2 DCD 0
LIST0 DCD 0, 1, 2, 3, 4
LIST0LEN DCD 5, 0, 0, 0, 0, 0
VAR3 DCD 0
VAR6 DCD 0
VAR7 DCD 0
VAR8 DCD 0
VAR9 DCD 0
VAR10 DCD 0
VAR11 DCD 0
VAR12 DCD 0
LIST1 DCD 0, 0
LIST1LEN DCD 2, 0, 0
LIST1INIT DCD LIST1, LIST1LEN
LIST2 DCD 0, 0
LIST2LEN DCD 2, 0, 0
LIST2INIT DCD LIST2, LIST2LEN
STRING0 DCD 0x00636261
STRING0LEN DCD 3
STRING1 DCD 0x00666564
STRING1LEN DCD 3
STRING2 DCD 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
STRING2LEN DCD 0
VAR13 EQU STRING2
VAR13LEN EQU STRING2LEN

fibo
STMFD r13!, {R0-R11,R12,LR} ; sauvegarde des registres
MOV R12, R13 ; met à jour la base
ADR R0, VAR1
LDR R0, [R0]
MOV R1, #1
CMP R0, R1
MOVLE R2, #1
CMP R2, #1
BNE else_1
if ADR R0, VAR1
LDR R0, [R0]
STR R0, [R12,#4*14] ; met la valeur de retour à sa place
MOV R13,R12 ; permet de sortir de la fonction (return)
LDMFD R13!, {R0-R11,R12,PC} ; permet de sortir de la fonction (return)
B end_if_1
else_1  ADR R0, VAR1
LDR R0, [R0]
MOV R1, #1
SUB R3, R0, R1
ADR R0, VAR1 ; (paramètre)
SUB R13, R13, #4
LDR R1, [R0]
STR R1, [R13]
STR R3, [R0] ; (paramètre)
SUB r13,r13,#4 ; laisse une place pour le résultat
BL fibo ; envoie vers le code de la fonction
LDR R0, [r13] ; récupère la valeur résultat dans un registre libre
ADD R13, R13, #4 ; dépile le résultat
ADR R3, VAR1 ; (paramètre)
LDR R4, [R13] ; (paramètre)
ADD R13, R13, #4 ; (paramètre)
STR R4, [R3] ; (paramètre)
ADR R3, VAR1
LDR R3, [R3]
MOV R4, #2
SUB R5, R3, R4
ADR R3, VAR1 ; (paramètre)
SUB R13, R13, #4
LDR R4, [R3]
STR R4, [R13]
STR R5, [R3] ; (paramètre)
SUB r13,r13,#4 ; laisse une place pour le résultat
BL fibo ; envoie vers le code de la fonction
LDR R3, [r13] ; récupère la valeur résultat dans un registre libre
ADD R13, R13, #4 ; dépile le résultat
ADR R5, VAR1 ; (paramètre)
LDR R6, [R13] ; (paramètre)
ADD R13, R13, #4 ; (paramètre)
STR R6, [R5] ; (paramètre)
ADD R5, R0, R3
STR R5, [R12,#4*14] ; met la valeur de retour à sa place
MOV R13,R12 ; permet de sortir de la fonction (return)
LDMFD R13!, {R0-R11,R12,PC} ; permet de sortir de la fonction (return)
end_if_1 MOV R13,R12 ; sort de la fonction (inutile s'il y avait un return)
LDMFD R13!, {R0-R11,R12,PC} ; sort de la fonction (inutile s'il y avait un return)

