class ARMGenerator:
    def __init__(self, ast, symbol_table, lexique):
        self.ast = ast
        self.symbol_table = symbol_table
        self.lexique = lexique
        self.text_section = [] #a voir
        self.data_section = [] #a voir
        self.current_function = "main"
        self.label_counter = 0
        self.code_section={"main":[]}
        
        # Registres ARM
        self.general_registers = ['r4', 'r5', 'r6', 'r7', 'r8', 'r9', 'r10']  # Registres à usage général
        self.parameter_registers = ['r0', 'r1', 'r2', 'r3']  # Registres pour passage de paramètres
        # Registres spéciaux:
        # r11 (fp): Frame pointer (pointeur de base de la pile)
        # r12 (ip): Registre temporaire intra-procédure
        # r13 (sp): Stack pointer (pointeur de pile)
        # r14 (lr): Link register (adresse de retour)
        # r15 (pc): Program counter (compteur ordinal)
        
        self.used_registers = set()

    def generate(self):
        """Point d'entrée principal pour la génération de code"""
        # Test content - just to verify pipeline
        self.data_section.append("test_var: .word 42")
        self.text_section.extend([
            ".global main"
        ])
        self.visit_Root(self.ast)
        # le code sera écrit dans self.code_section (qui est un dico avec pour clés les différents labels et pour valeurs les lsites d'insstructions du label)
        self._write_to_file('output.s')
        
    def _write_to_file(self, filename):
        """Écrire l'assembleur généré dans un fichier"""
        with open(filename, 'w') as f:
            f.write('.data\n')
            f.write('\n'.join(self.data_section))
            f.write('\n\n.text\n')
            f.write('\n'.join(self.text_section))
            for func in self.code_section:
                f.write(f'\n\n{func}:\n')
                f.write('\n'.join(self.code_section[func]))
    
    def visit_Root(self,node):
        for n in node.children:
            if n.value=="functions":
                for child in n.children :
                    self.visit_def(child)
            elif n.value=="Statements":
                for child in n.children:
                    self.visit_statement(child)
                    if child.value=="Call": # que pour tester call le temps que visit_stat soit faite
                        print("testtest")
                        self.visit_Call(child)
        return
    
    def visit_statement(self,node):
        """doit envoyer sur la bonne fonction pour chaque statement"""
        pass

    # ====== Divya : OPÉRATIONS ARITHMÉTIQUES ======    def visit_Add(self, node):
    def visit_Add(self, node):
        """Générer le code pour l'addition"""
        print(f"DEBUG - Processing Add node:")
        print(f"Left operand: {node.children[0].value}")
        print(f"Right operand: {node.children[1].value}")
        
        # Process left operand
        if node.children[0].value == "Integer":
            value = int(node.children[0].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r4, #{value}",
                "    str r4, [sp]"
            ])
        else:
            self.visit(node.children[0])
            self.code_section[self.current_function].append("    ldr r4, [sp]")
            
        # Process right operand
        if node.children[1].value == "Integer":
            value = int(node.children[1].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r5, #{value}"
            ])
        else:
            self.visit(node.children[1])
            self.code_section[self.current_function].append("    ldr r5, [sp]")
        
        # Perform addition
        self.code_section[self.current_function].extend([
            "    add r0, r4, r5          @ Addition",
            "    str r0, [sp]            @ Store result"
        ])

    def visit_Sub(self, node):
        """Générer le code pour la soustraction"""
        print(f"DEBUG - Processing Sub node:")
        print(f"Left operand: {node.children[0].value}")
        print(f"Right operand: {node.children[1].value}")
        
        # Process left operand
        if node.children[0].value == "Integer":
            value = int(node.children[0].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r4, #{value}",
                "    str r4, [sp]"
            ])
        else:
            self.visit(node.children[0])
            self.code_section[self.current_function].append("    ldr r4, [sp]")
            
        # Process right operand
        if node.children[1].value == "Integer":
            value = int(node.children[1].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r5, #{value}"
            ])
        else:
            self.visit(node.children[1])
            self.code_section[self.current_function].append("    ldr r5, [sp]")
        
        # Perform subtraction
        self.code_section[self.current_function].extend([
            "    sub r0, r4, r5          @ Soustraction",
            "    str r0, [sp]            @ Store result"
        ])

    def visit_Mult(self, node):
        """Générer le code pour la multiplication"""
        print(f"DEBUG - Processing Mult node:")
        print(f"Left operand: {node.children[0].value}")
        print(f"Right operand: {node.children[1].value}")
        
        # Process left operand
        if node.children[0].value == "Integer":
            value = int(node.children[0].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r4, #{value}",
                "    str r4, [sp]"
            ])
        else:
            self.visit(node.children[0])
            self.code_section[self.current_function].append("    ldr r4, [sp]")
            
        # Process right operand
        if node.children[1].value == "Integer":
            value = int(node.children[1].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r5, #{value}"
            ])
        else:
            self.visit(node.children[1])
            self.code_section[self.current_function].append("    ldr r5, [sp]")
        
        # Perform multiplication
        self.code_section[self.current_function].extend([
            "    mul r0, r4, r5          @ Multiplication",
            "    str r0, [sp]            @ Store result"
        ])

    def visit_Div(self, node):
        """Générer le code pour la division"""
        print(f"DEBUG - Processing Div node:")
        print(f"Left operand: {node.children[0].value}")
        print(f"Right operand: {node.children[1].value}")
        
        # Process left operand
        if node.children[0].value == "Integer":
            value = int(node.children[0].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r4, #{value}",
                "    str r4, [sp]"
            ])
        else:
            self.visit(node.children[0])
            self.code_section[self.current_function].append("    ldr r4, [sp]")
            
        # Process right operand
        if node.children[1].value == "Integer":
            value = int(node.children[1].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r5, #{value}"
            ])
        else:
            self.visit(node.children[1])
            self.code_section[self.current_function].append("    ldr r5, [sp]")
        
        # Check for division by zero
        label = f"div_error_{self.label_counter}"
        self.label_counter += 1
        self.code_section[self.current_function].extend([
            "    cmp r5, #0              @ Vérifier division par zéro",
            f"    beq {label}",
            "    sdiv r0, r4, r5         @ Division",
            "    str r0, [sp]            @ Store result",
            f"    b {label}_end",
            f"{label}:",
            "    ldr r0, =div_error_msg  @ Message d'erreur",
            "    bl println",
            "    mov r7, #1              @ Exit code",
            "    mov r0, #1",
            "    svc #0",
            f"{label}_end:"
        ])
        
        # Add error message to data section
        if 'div_error_msg' not in [line.split(':')[0] for line in self.data_section]:
            self.data_section.append('div_error_msg: .asciz "Erreur: Division par zéro\\n"')

    def visit_Modulo(self, node):
        """Générer le code pour le modulo"""
        print(f"DEBUG - Processing Modulo node:")
        print(f"Left operand: {node.children[0].value}")
        print(f"Right operand: {node.children[1].value}")
        
        # Process left operand
        if node.children[0].value == "Integer":
            value = int(node.children[0].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r4, #{value}",
                "    str r4, [sp]"
            ])
        else:
            self.visit(node.children[0])
            self.code_section[self.current_function].append("    ldr r4, [sp]")
            
        # Process right operand
        if node.children[1].value == "Integer":
            value = int(node.children[1].children[0].value.split(": ")[1])
            self.code_section[self.current_function].extend([
                f"    mov r5, #{value}"
            ])
        else:
            self.visit(node.children[1])
            self.code_section[self.current_function].append("    ldr r5, [sp]")
        
        # Check for modulo by zero
        label = f"mod_error_{self.label_counter}"
        self.label_counter += 1
        self.code_section[self.current_function].extend([
            "    cmp r5, #0              @ Vérifier modulo par zéro",
            f"    beq {label}",
            "    sdiv r0, r4, r5         @ Division entière",
            "    mul r3, r0, r5          @ Multiplier quotient par diviseur",
            "    sub r0, r4, r3          @ Soustraire pour obtenir le reste",
            "    str r0, [sp]            @ Store result",
            f"    b {label}_end",
            f"{label}:",
            "    ldr r0, =mod_error_msg  @ Message d'erreur",
            "    bl println",
            "    mov r7, #1              @ Exit code",
            "    mov r0, #1",
            "    svc #0",
            f"{label}_end:"
        ])
        
        # Add error message to data section
        if 'mod_error_msg' not in [line.split(':')[0] for line in self.data_section]:
            self.data_section.append('mod_error_msg: .asciz "Erreur: Modulo par zéro\\n"')

    # ====== Lise : CONTRÔLE DE FLUX & COMPARAISONS ======
    def visit_If(self, node):
        """Générer le code pour les conditions if"""
        pass

    def visit_Equal(self, node):
        """Générer le code pour la comparaison d'égalité"""
        pass

    def visit_Not_Equal(self, node):
        """Générer le code pour la comparaison d'inégalité"""
        pass

    def visit_GT(self, node):
        """Générer le code pour la comparaison 'plus grand que'"""
        pass

    def visit_LT(self, node):
        """Générer le code pour la comparaison 'plus petit que'"""
        pass

    # ====== Sylvie : BOUCLES & OPÉRATIONS BOOLÉENNES ======
    def visit_For(self, node):
        """Générer le code pour les boucles for"""
        pass

    def visit_And(self, node):
        """Générer le code pour l'opération AND logique"""
        pass

    def visit_Or(self, node):
        """Générer le code pour l'opération OR logique"""
        pass

    def visit_Not(self, node):
        """Générer le code pour l'opération NOT logique"""
        pass

    # ====== Chloé : GESTION DES FONCTIONS & PARAMÈTRES ======

    # en fait c'est pas l'arm 32 bits qu'on a utilisé l'année dernière du coup c'est pas tout à fait pareil :
    # le .section .data et le .section .text servent à garder les données et les commentaires ?
    # on doit écrire les lignes d'assembleur dans "_start:"
    # ressemble à ça :
    #    .section .data
    # ma_variable:   .word 0         @ Réserve 4 octets (32 bits), initialisé à 0
    # 
        # .section .text
        # .global _start
    # 
    # _start:
        # ldr r0, =42                @ Charger 42 dans R0
        # ldr r1, =ma_variable       @ Charger l’adresse de ma_variable dans R1
        # str r0, [r1]               @ Stocker le contenu de R0 à l’adresse pointée par R1
    # 
        # @ Appel système pour quitter (exit)
        # mov r7, #1                 @ syscall number 1 = exit
        # mov r0, #0                 @ code retour 0
        # svc #0                     @ appel système
    # assembler avec as et linker avec ld : 
        # as -o prog.o prog.s
        # ld -o prog prog.o
    # exécutes avec ./prog
    # l'avantage c'est que ça devrait permettre de faire un print

    # Rappels :
    # CO=PC=r15
    # LR=r14 contient l'@ retour
    # sommet pile = r13
    # "frame pointer" = reg de base = r11
    # branch à une étiquette : BL F1
    # pile "Full descendante" : SP pointe sur le dernier octet occupé
    # (fin fct) LDMFD r13!,{PC} -> dépile l'@ retour et la met dans PC, attention il faut que r13 soit au bon endroit
    # (début fct) STMFD r13!,{r14} -> empile l'@ retour (r14=LD)
    # MOV r0,r1 <-
    # STR r0,r1 ->
    # "MOV r0,r11 ADD r0,r0,#d-4" est le code qui permet de retrouver l'adresse d'une variable locale et qui la range dans r0
    # var non locale voir p4 cours

    def visit_def(self, node):
        """Générer le code pour les définitions de fonction"""
        # il faut créer un label avec le nom de la fonction et la suite du code s'écrit là (une fois les paramètres passés)
        # on réécrit dans la zone où on était quand on sort de la fonction (return mais attention gérer si plusieurs return)
        # si on ajoute les lignes d'asm dans une seule liste il faut retenir l'endroit où chaque partie s'arrête : on pourrait faire une liste de listes avec une liste d'istructions par parties du code
        
        # dans def on sauvegarde l'ancienne base, met à jour la pile... tout à partir de juste après avoir mis les paramètres et c'est call qui les dépilera
        save_current_function=self.current_function
        self.current_function=self.lexique[int(node.children[0].value.split(": ")[1])]
        print(self.current_function)
        self.code_section[self.current_function]=[]
        # empiler @ retour (qui est dans LR) et ch DYN
            # STMFD r13!,{r11,LR}
        self.code_section[self.current_function].append("STMFD r13!,{r11,LR}")
        # maj base
            # MOV r11,r13
        self.code_section[self.current_function].append("MOV r11,r13")
        # empiler ch.STAT (recalculé ds r0)
            # STMFD SP!,r0 ou STR r0,[SP,#4]
        # réserver place pr les variables locales
            # SUB r13,r13,#taille_locales
        # sauvegarder les registres de travail (r4 à r7 par ex)
            # STMFD SP!,{r4-r7}
        self.code_section[self.current_function].append("STMFD SP!,{r4-r7}")
        # appeler les instructions de la fonction
        #restaurer les registres sauvegardés
            # LDMFD SP!, {r4-r7}
        self.code_section[self.current_function].append("LDMFD SP!,{r4-r7}")
        # dépiler var locales et ch STAT
            # MOV r13,r11
        self.code_section[self.current_function].append("MOV r13,r11")
        # restaurer ancienne base
            # LDMFD r13!,r11 ou STR r11,[SP,#4]
        self.code_section[self.current_function].append("LDMFD r13!,r11")
        #retour à l'appelant
            # LDMFD r13!,{PC}
        self.code_section[self.current_function].append("LDMFD r13!,{PC}")
        self.current_function=save_current_function
        return

    def visit_Call(self, node):
        """Générer le code pour les appels de fonction"""
        # il faut ajouter les paramètres à la pile, sauvegarder les registres, sauvegarder où on en est puis aller à la partie de code correspondante (BL nom fct)
        # param, @retour, chainage dyn, chainage stat, var locales (sauv registres)
        # pas d'imbrication : pas besoin de chainage statique ?
        # chaînage dyn : sauv de la base de l'appelant
        # var + dpl, param - dpl
        # celui qui empile dépile (c'est pour ça que params est à la frontière, c'est l'appelant qui empile)
        
        #faire d'abord le cas sans param puis on ajoute un param, puis des params, puis un res

        # empile les param
            # cas par valeur : 
            # LDR r3,[r11,#depl-4] ("passer" le ch STAT)
            # STR r3,[r13,#-4]
        # calcule du chainage statique (voir p5 cours) -> boucle assembleur qui parcourt Nx-Ny+1 ch STAT depuis PP et met l'@ de cet envir de décl ds un registre r0
        # met dans LR l'@ de la prochaine instruction (celle du PC)
        self.code_section[self.current_function].append("MOV r14,r15")
        # Branchement au code de l'appelé
            # BL code fct
        real_name_func=self.lexique[int(node.children[0].value.split(": ")[1])]
        self.code_section[self.current_function].append(f"BL {real_name_func}")
        # dépile les params
            # ADD r13,r13,#taille_param (pour dépiler suffit de déplacer le sommet de la pile)

        return

    def visit_return(self, node):
        """Générer le code pour les instructions return"""
        pass

    def visit_Parameters(self, node):
        """Gérer les paramètres de fonction"""
        pass

    # ====== Victor Hugo : VARIABLES & GESTION MÉMOIRE ======
    def visit_set(self, node):
        """Générer le code pour l'affectation de variables"""
        pass

    def visit_List(self, node):
        """Générer le code pour les opérations sur les listes"""
        pass

    def visit_String(self, node):
        """Gérer les constantes string"""
        pass

    def visit_Integer(self, node):
        """Gérer les constantes entières"""
        pass

    # ====== FONCTIONS UTILITAIRES (PARTAGÉES) ======
    def get_new_label(self):
        """Générer une nouvelle étiquette unique"""
        self.label_counter += 1
        return f'.L{self.label_counter}'

    def allocate_register(self):
        """Obtenir un registre libre"""
        for reg in self.general_registers:
            if reg not in self.used_registers:
                self.used_registers.add(reg)
                return reg
        raise Exception("Plus de registres disponibles")

    def free_register(self, reg):
        """Libérer un registre"""
        if reg in self.used_registers:
            self.used_registers.remove(reg)

    def visit(self, node):
        """Pattern visiteur pour parcourir l'AST"""
        method_name = f'visit_{node.value}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        """Méthode générique pour les nœuds sans visiteur spécifique"""
        pass
