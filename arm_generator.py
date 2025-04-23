class ARMGenerator:
    def __init__(self, ast, symbol_table, lexique):
        self.ast = ast
        self.symbol_table = symbol_table
        self.lexique = lexique
        self.text_section = [] #a voir
        self.data_section = [] #a voir
        self.current_function = None
        self.label_counter = 0
        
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
            ".global _start",
            "_start:",
            "    mov r0, #42",
            "    @ This is a test output",
            "    @ Real code generation will be implemented later"
        ])
        self._write_to_file('output.s')
        
    def _write_to_file(self, filename):
        """Écrire l'assembleur généré dans un fichier"""
        with open(filename, 'w') as f:
            f.write('.data\n')
            f.write('\n'.join(self.data_section))
            f.write('\n\n.text\n')
            f.write('\n'.join(self.text_section))

    # ====== Divya : OPÉRATIONS ARITHMÉTIQUES ======
    def visit_Add(self, node):
        """Générer le code pour l'addition"""
        pass

    def visit_Sub(self, node):
        """Générer le code pour la soustraction"""
        pass

    def visit_Mult(self, node):
        """Générer le code pour la multiplication"""
        pass

    def visit_Div(self, node):
        """Générer le code pour la division"""
        pass

    def visit_Modulo(self, node):
        """Générer le code pour le modulo"""
        pass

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
    def visit_def(self, node):
        """Générer le code pour les définitions de fonction"""
        pass

    def visit_Call(self, node):
        """Générer le code pour les appels de fonction"""
        pass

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
