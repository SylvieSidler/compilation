.data
test_var: .word 42

.text
.global main

main:
MOV r14,r15
BL test

test:
STMFD r13!,{r11,LR}
MOV r11,r13
STMFD SP!,{r4-r7}
LDMFD SP!,{r4-r7}
MOV r13,r11
LDMFD r13!,r11
LDMFD r13!,{PC}