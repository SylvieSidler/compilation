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
MOV R6, #15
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
END

VAR1 DCD 0
VAR2 DCD 0
LIST0 DCD 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14
LIST0LEN DCD 15, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
VAR3 DCD 0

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

