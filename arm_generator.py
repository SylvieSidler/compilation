class ARMGenerator:
    def __init__(self, ast, symbol_table, lexique):
        # Les variables qu'on file au constructeur
        self.ast = ast
        self.symbol_table = symbol_table
        self.lexique = lexique
        
        # Le code qu'il va falloit écrire dans le fichier
        self.code_res = [["main", ""], ["vars", ""]]
        # Je pense le mieux c des tuples avec le nom de la fonction et le code
        # Le code faut penser aux \n et normalement pas besoin de tabulations mais à vérifier
        # Pour vars on met les instantiations de variables, avec VAR0 pour la variable 0 du lexique, VAR1 pour la 1, etc.
        # Faut penser à laisser main en premier et vars en dernier (ou pas ?)
        
        # La fonction actuelle
        self.current_function = "main"
        # Faut que ça correspond à la valeur dans self.code_res
        
        # Registres ARM
        self.registers = [False for i in range(12)]
        # False quand le registre est libre, True quand il est utilisé
        # index 0 pour r0, 1 pour r1, etc.
        # /!\ UTILISER LES FONCTIONS ALLOUER ET LIBÉRER REGISTRE TOUT EN BAS DE CE FICHIER
        
        # Registres spéciaux:
        # r12 : Frame pointer (base de la fonction en cours)
        # r13 (sp): Stack pointer (pointeur de pile)
        # r14 (lr): Link register (adresse de retour)
        # r15 (pc): Program counter (compteur ordinal)
        
        # Conserve le type attribué à chaque variable
        self.var_types = {x: None for x in self.lexique}
        # self.var_types = {var_name: var_type} pour chaque variable
        # None : pas encore de type
        # "" : int (ou bool c pareil)
        # "LISTx" ou "STRINGx" : liste ou string, avec x le numéro de la liste ou de la string dont c l'alias
        
        # Compteurs en tout genre, si vous vous servez de l'un d'eux, incrémentez-le après l'avoir utilisé
        self.list_counter = 0
        self.string_counter = 0
        self.loop_counter = 0
        self.if_counter = 0
        self.else_counter = 0
        self.compare_loop_counter = 0
        self.than_counter = 0

    def generate(self):
        """Point d'entrée principal pour la génération de code"""
        self.visit_Root(self.ast)
        self._write_to_file('output.s')
        
    def _write_to_file(self, filename):
        """Écrire l'assembleur généré dans un fichier"""
        print(f"Registers (faut tout à False sinon c'est une fuite) : {self.registers}")
        print(self.var_types)
        with open(filename, 'w') as f:
            for func, code in self.code_res:
                if func != "vars":
                    f.write(f"{func}\n")
                f.write(code)
                f.write("\n")
    
    def visit_Root(self,node):
        self.code_res[0][1]+="MOV r12,r13\n"
        for n in node.children:
            if n.value=="functions":
                for child in n.children :
                    self.visit_def(child)
            elif n.value=="Statements":
                for child in n.children:
                    self.visit_statement(child)
        self.code_res[0][1]+="END\n"
        return
    
    def visit_statement(self, node):
        """doit envoyer sur la bonne fonction pour chaque statement"""
        fun = self.node_value_to_fun(node.value)
        fun(node)

    # ====== Divya : OPÉRATIONS ARITHMÉTIQUES ======
    def visit_Add(self, node):
        """Générer le code pour l'addition"""
        # On appelle visit récursivement pour évaluer les opérandes
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)
        
        # On récupère les registres contenant les valeurs des opérandes
        left = left_fun(node.children[0])
        right = right_fun(node.children[1])
        
        if type(left) == str and "LIST" in left: # BLOC POUR LES LISTS
            # On récupère les registres 
            left = int(left.split(" ")[1])
            right = int(right.split(" ")[1])
            
            # On s'alloue des registres libres
            reg_list_to_copy = self.allocate_register()
            reg_list_to_copy_len = self.allocate_register()
            reg_result = self.allocate_register()
            reg_counter = self.allocate_register()
            reg_counter_bis = self.allocate_register()
            reg_temp = self.allocate_register()
            
            # On prend des valeurs de boucle pour éviter les conflits
            first_loop = self.loop_counter
            self.loop_counter += 1
            second_loop = self.loop_counter
            self.loop_counter += 1
            
            num_result = self.list_counter # On prend un nouveau numéro de liste
            self.list_counter += 1
            
            for i, (fun, code) in enumerate(self.code_res):   
                if fun == "vars":
                    code += f"LIST{num_result} DCD " + "0, "*19 + "0\n" # Initialiser la liste résultat
                    code += f"LIST{num_result}LEN DCD 0, " + "0, "*19 + "0\n" # Initialiser la longueur de la liste résultat
                    code += f"LIST{num_result}INIT DCD LIST{num_result}, LIST{num_result}LEN\n"
                    self.code_res[i][1] = code
                                     
                if fun == self.current_function:
                    # ON COMMENCE PAR COPIER LE CONTENU DES DEUX LISTES
                    code += f"LDR R{reg_list_to_copy}, [R{left}]\n" # Charger l'adresse de la liste gauche
                    code += f"LDR R{reg_list_to_copy_len}, [R{left}, #4]\n"
                    code += f"LDR R{reg_list_to_copy_len}, [R{reg_list_to_copy_len}]\n" # Charger la longueur de la liste gauche
                    
                    code += f"LDR R{reg_result}, =LIST{num_result}\n" # Charger l'adresse de la liste résultat
                    code += f"MOV R{reg_counter}, #0\n" # Initialiser le compteur à 0
                    
                    code += f"COPY_{num_result}_{first_loop}\n" # Début de la boucle pour copier la liste gauche
                    code += f"CMP R{reg_counter}, R{reg_list_to_copy_len}\n" # Comparer le compteur à la longueur de la liste gauche
                    code += f"BEQ COPY_{num_result}_{second_loop}\n" # Si le compteur == longueur, sortir de la boucle
                    code += f"LDR R{reg_temp}, [R{reg_list_to_copy}, R{reg_counter}, LSL #2]\n" # Charger la valeur de la liste gauche dans un registre temporaire
                    code += f"STR R{reg_temp}, [R{reg_result}, R{reg_counter}, LSL #2]\n" # Stocker la valeur dans la liste résultat
                    code += f"ADD R{reg_counter}, R{reg_counter}, #1\n" # Incrémenter le compteur
                    code += f"B COPY_{num_result}_{first_loop}\n" # Retourner au début de la boucle
                    
                    code += f"COPY_{num_result}_{second_loop}\n" # Initialisation de la boucle pour copier la liste droite
                    code += f"LDR R{reg_list_to_copy}, [R{right}]\n" # Charger l'adresse de la liste droite
                    code += f"LDR R{reg_list_to_copy_len}, [R{right}, #4]\n"
                    code += f"LDR R{reg_list_to_copy_len}, [R{reg_list_to_copy_len}]\n" # Charger la longueur de la liste droite
                    code += f"MOV R{reg_counter_bis}, #0\n" # Initialiser le compteur bis à 0
                    
                    code += f"COPY_{num_result}_LOOP_{second_loop}\n" # Début de la boucle pour copier la liste droite
                    code += f"CMP R{reg_counter_bis}, R{reg_list_to_copy_len}\n" # Comparer le compteur à la longueur de la liste droite
                    code += f"BEQ END_COPY_{num_result}_{second_loop}\n" # Si le compteur == longueur, sortir de la boucle
                    code += f"LDR R{reg_temp}, [R{reg_list_to_copy}, R{reg_counter_bis}, LSL #2]\n" # Charger la valeur de la liste droite dans un registre temporaire
                    code += f"STR R{reg_temp}, [R{reg_result}, R{reg_counter}, LSL #2]\n" # Stocker la valeur dans la liste résultat
                    code += f"ADD R{reg_counter}, R{reg_counter}, #1\n" # Incrémenter le compteur
                    code += f"ADD R{reg_counter_bis}, R{reg_counter_bis}, #1\n" # Incrémenter le compteur bis
                    code += f"B COPY_{num_result}_LOOP_{second_loop}\n" # Retourner au début de la boucle
                    
                    code += f"END_COPY_{num_result}_{second_loop}\n" # Fin de la boucle
                    
                    # ENSUITE IL FAUT COPIER LES LONGUEURS DES LISTES
                    code += f"LDR R{reg_list_to_copy}, [R{left}, #4]\n" # Charger l'adresse de la liste gauche
                    code += f"LDR R{reg_list_to_copy_len}, [R{reg_list_to_copy}]\n" # Charger la longueur de la liste gauche
                    code += f"ADD R{reg_list_to_copy_len}, R{reg_list_to_copy_len}, #1\n" # Incrémenter la longueur de 1
                    
                    code += f"LDR R{reg_result}, =LIST{num_result}LEN\n" # Charger l'adresse de la liste résultat
                    code += f"MOV R{reg_counter}, #1\n" # Initialiser le compteur à 1
                    
                    code += f"COPY_LEN_{num_result}_{first_loop}\n" # Début de la boucle pour copier la liste gauche
                    code += f"CMP R{reg_counter}, R{reg_list_to_copy_len}\n" # Comparer le compteur à la longueur de la liste gauche
                    code += f"BEQ COPY_LEN_{num_result}_{second_loop}\n" # Si le compteur == longueur, sortir de la boucle
                    code += f"LDR R{reg_temp}, [R{reg_list_to_copy}, R{reg_counter}, LSL #2]\n" # Charger la valeur de la liste gauche dans un registre temporaire
                    code += f"STR R{reg_temp}, [R{reg_result}, R{reg_counter}, LSL #2]\n" # Stocker la valeur dans la liste résultat
                    code += f"ADD R{reg_counter}, R{reg_counter}, #1\n" # Incrémenter le compteur
                    code += f"B COPY_LEN_{num_result}_{first_loop}\n" # Retourner au début de la boucle
                    
                    code += f"COPY_LEN_{num_result}_{second_loop}\n" # Initialisation de la boucle pour copier la liste droite
                    code += f"LDR R{reg_list_to_copy}, [R{right}, #4]\n" # Charger l'adresse de la liste gauche
                    code += f"LDR R{reg_list_to_copy_len}, [R{reg_list_to_copy}]\n" # Charger la longueur de la liste gauche
                    code += f"ADD R{reg_list_to_copy_len}, R{reg_list_to_copy_len}, #1\n" # Incrémenter la longueur de 1
                    code += f"MOV R{reg_counter_bis}, #1\n" # Initialiser le compteur bis à 1
                    
                    code += f"COPY_LEN_{num_result}_LOOP_{second_loop}\n" # Début de la boucle pour copier la liste droite
                    code += f"CMP R{reg_counter_bis}, R{reg_list_to_copy_len}\n" # Comparer le compteur à la longueur de la liste droite
                    code += f"BEQ END_COPY_LEN_{num_result}_{second_loop}\n" # Si le compteur == longueur, sortir de la boucle
                    code += f"LDR R{reg_temp}, [R{reg_list_to_copy}, R{reg_counter_bis}, LSL #2]\n" # Charger la valeur de la liste droite dans un registre temporaire
                    code += f"STR R{reg_temp}, [R{reg_result}, R{reg_counter}, LSL #2]\n" # Stocker la valeur dans la liste résultat
                    code += f"ADD R{reg_counter}, R{reg_counter}, #1\n" # Incrémenter le compteur
                    code += f"ADD R{reg_counter_bis}, R{reg_counter_bis}, #1\n" # Incrémenter le compteur bis
                    code += f"B COPY_LEN_{num_result}_LOOP_{second_loop}\n" # Retourner au début de la boucle
                    
                    code += f"END_COPY_LEN_{num_result}_{second_loop}\n" # Fin de la boucle
                    
                    
                    # Faut la longueur de la nouvelle liste
                    code += f"LDR R{reg_list_to_copy}, [R{left}, #4]\n"
                    code += f"LDR R{reg_list_to_copy}, [R{reg_list_to_copy}]\n" # Charger la longueur de la liste gauche
                    code += f"LDR R{reg_list_to_copy_len}, [R{right}, #4]\n"
                    code += f"LDR R{reg_list_to_copy_len}, [R{reg_list_to_copy_len}]\n" # Charger la longueur de la liste droite
                    code += f"ADD R{reg_counter}, R{reg_list_to_copy_len}, R{reg_list_to_copy}\n" # Additionner les longueurs
                    code += f"LDR R{reg_result}, =LIST{num_result}LEN\n" # Charger l'adresse de la liste résultat
                    code += f"STR R{reg_counter}, [R{reg_result}]\n" # Stocker la nouvelle longueur dans la liste résultat
                    
                    
                    self.code_res[i][1] = code
                    
            # On libère les registres utilisés
            self.free_register(reg_list_to_copy)
            self.free_register(reg_list_to_copy_len)
            self.free_register(reg_result)
            self.free_register(reg_counter)
            self.free_register(reg_counter_bis)
            self.free_register(reg_temp)
            
            # return f"LIST{num_result}" # On renvoie la liste résultat
            
            # On veut renvoyer un registre
            reg_return = self.allocate_register()
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    code += f"LDR R{reg_return}, =LIST{num_result}INIT\n"
                    self.code_res[i][1] = code
            return f"LIST {reg_return}"
        
        elif type(left) == str: # BLOC POUR LES STRINGS
            # On récupère les registres 
            left = int(left.split(" ")[1])
            right = int(right.split(" ")[1])
            
            # On s'alloue des registres libres
            reg_string_src = self.allocate_register()
            reg_string_dest = self.allocate_register()
            reg_offset_src = self.allocate_register()
            reg_offset_dest = self.allocate_register()
            reg_temp = self.allocate_register()
            
            # On prend des valeurs de boucle pour éviter les conflits
            first_loop = self.loop_counter
            self.loop_counter += 1
            second_loop = self.loop_counter
            self.loop_counter += 1
            
            num_result = self.string_counter # On prend un nouveau numéro de string
            self.string_counter += 1
            
            for i, (fun, code) in enumerate(self.code_res):
                if fun == "vars":
                    code += f"STRING{num_result} DCD " + "0, "*99 +  "0\n" # ça devrait suffir pour la taille de la string mais c relou de pas avoir de taille dynamique
                    code += f"STRING{num_result}LEN DCD 0\n" # Initialiser la longueur de la string résultat
                    code += f"STRING{num_result}INIT DCD STRING{num_result}, STRING{num_result}LEN\n"
                    self.code_res[i][1] = code
                
                if fun == self.current_function:
                    # Je suis parti du principe que les strings sont null-terminated
                    # Alors qu'au final j'ai sauvegardé la longueur de la string dans une variable
                    # Donc on pourrait le refaire en prenant en compte la longueur
                    # Mais bon, ça marche comme ça aussi donc flemme
                    code += f"LDR R{reg_string_src}, [R{left}]\n" # Charger l'adresse de la string source (gauche pour commencer)
                    code += f"LDR R{reg_string_dest}, =STRING{num_result}\n" # Charger l'adresse de la nouvelle string
                    code += f"MOV R{reg_offset_src}, #0\n" # Initialiser l'offset source à 0
                    code += f"MOV R{reg_offset_dest}, #0\n" # Initialiser l'offset destination à 0
                    
                    code += f"COPY_TO_{num_result}_{first_loop}\n" # Début de la boucle pour copier la string source
                    code += f"LDRB R{reg_temp}, [R{reg_string_src}, R{reg_offset_src}]\n" # Charger le caractère de la string source dans un registre temporaire
                    code += f"CMP R{reg_temp}, #0\n" # Comparer le caractère à 0 (null-terminator)
                    code += f"BEQ COPY_TO_{num_result}_{second_loop}\n" # Si le caractère == 0, sortir de la boucle
                    code += f"STRB R{reg_temp}, [R{reg_string_dest}, R{reg_offset_dest}]\n" # Stocker le caractère dans la string destination
                    code += f"ADD R{reg_offset_src}, R{reg_offset_src}, #1\n" # Incrémenter l'offset source
                    code += f"ADD R{reg_offset_dest}, R{reg_offset_dest}, #1\n" # Incrémenter l'offset destination
                    code += f"B COPY_TO_{num_result}_{first_loop}\n" # Retourner au début de la boucle
                    
                    code += f"COPY_TO_{num_result}_{second_loop}\n" # Début de l'initialisation de la boucle pour copier la string droite
                    code += f"MOV R{reg_offset_src}, #0\n" # Réinitialiser l'offset source
                    code += f"LDR R{reg_string_src}, [R{right}]\n" # Charger l'adresse de la string source (droite pour continuer)
                    
                    code += f"COPY_TO_{num_result}_{second_loop}_LOOP\n" # Début de la boucle pour copier la string droite
                    code += f"LDRB R{reg_temp}, [R{reg_string_src}, R{reg_offset_src}]\n" # Charger le caractère de la string source dans un registre temporaire
                    code += f"CMP R{reg_temp}, #0\n" # Comparer le caractère à 0 (null-terminator)
                    code += f"BEQ END_COPY_TO_{num_result}_{second_loop}\n" # Si le caractère == 0, sortir de la boucle
                    code += f"STRB R{reg_temp}, [R{reg_string_dest}, R{reg_offset_dest}]\n" # Stocker le caractère dans la string destination
                    code += f"ADD R{reg_offset_src}, R{reg_offset_src}, #1\n" # Incrémenter l'offset source
                    code += f"ADD R{reg_offset_dest}, R{reg_offset_dest}, #1\n" # Incrémenter l'offset destination
                    code += f"B COPY_TO_{num_result}_{second_loop}_LOOP\n" # Retourner au début de la boucle
                    
                    code += f"END_COPY_TO_{num_result}_{second_loop}\n" # Fin de la boucle
                    
                    # ENSUITE IL FAUT METTRE A JOUR LA LONGUEUR DE LA STRING
                    code += f"LDR R{reg_string_src}, =STRING{num_result}LEN\n" # Charger l'adresse de la string résultat
                    code += f"LDR R{reg_string_dest}, [R{left}, #4]\n"
                    code += f"LDR R{reg_string_dest}, [R{reg_string_dest}]\n" # Charger la longueur de la string source
                    code += f"LDR R{reg_offset_src}, [R{right}, #4]\n"
                    code += f"LDR R{reg_offset_src}, [R{reg_offset_src}]\n" # Charger la longueur de la string source
                    code += f"ADD R{reg_string_dest}, R{reg_string_dest}, R{reg_offset_src}\n" # Additionner les longueurs
                    code += f"STR R{reg_string_dest}, [R{reg_string_src}]\n" # Stocker la nouvelle longueur dans la string résultat
                    
                    # Enfin, on charge en mémoire la string résultat
                    code += f"LDR R{reg_string_src}, =STRING{num_result}INIT\n" # Charger l'adresse de la string résultat
                    
                    self.code_res[i][1] = code
            
            # Libérer les registres utilisés
            self.free_register(reg_string_dest)
            self.free_register(reg_offset_src)
            self.free_register(reg_offset_dest)
            self.free_register(reg_temp) 
            self.free_register(left)
            self.free_register(right)
                    
            return f"STRING {reg_string_src}" # On renvoie la string résultat
            
        else: # BLOC POUR LES INTS
            # On s'alloue un registre libre
            reg_result = self.allocate_register()
            
            # On génère le code d'addition
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    # On génère le code d'addition
                    code += f"ADD R{reg_result}, R{left}, R{right}\n"
                    self.code_res[i][1] = code
                    
            # On libère les registres utilisés
            self.free_register(left)
            self.free_register(right)
            
            return reg_result

    def visit_Sub(self, node):
        """Générer le code pour la soustraction"""
        # On appelle visit récursivement pour évaluer les opérandes
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)
        
        # On récupère les registres contenant les valeurs des opérandes
        left = left_fun(node.children[0])
        right = right_fun(node.children[1])
        
        # On s'alloue un registre libre pour le résultat
        reg_result = self.allocate_register()
        
        # On génère le code de soustraction
        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                # ARM gère automatiquement les nombres négatifs grâce au complément à deux
                code += f"SUB R{reg_result}, R{left}, R{right}\n"
                self.code_res[i][1] = code
        
        # On libère les registres des opérandes qui ne sont plus nécessaires
        self.free_register(left)
        self.free_register(right)
        
        # On renvoie le registre contenant le résultat
        return reg_result

    def visit_Mult(self, node):
        """Générer le code pour la multiplication"""
        # On appelle visit récursivement pour évaluer les opérandes
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)
        
        # On récupère les registres contenant les valeurs des opérandes
        left = left_fun(node.children[0])
        right = right_fun(node.children[1])
        
        # On s'alloue les registres nécessaires
        reg_result = self.allocate_register()
        reg_sign = self.allocate_register()
        reg_temp = self.allocate_register()
        
        # On prend une valeur unique pour les labels
        mult_num = self.loop_counter
        self.loop_counter += 1
        
        # On génère le code de multiplication
        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                # On sauvegarde les registres
                code += f"MOV R{reg_temp}, R{left}\n"  # Copie de left car il va être modifié
                
                # On gère les signes
                code += f"MOV R{reg_sign}, #0\n"       # Initialise signe à positif
                code += f"CMP R{reg_temp}, #0\n"       # Test si left < 0
                code += f"RSBLT R{reg_temp}, R{reg_temp}, #0\n"  # Si oui, on le rend positif
                code += f"EORLT R{reg_sign}, R{reg_sign}, #1\n"  # Et on inverse le signe
                
                code += f"CMP R{right}, #0\n"          # Test si right < 0
                code += f"RSBLT R{right}, R{right}, #0\n"
                code += f"EORLT R{reg_sign}, R{reg_sign}, #1\n"
                
                # On initialise le résultat
                code += f"MOV R{reg_result}, #0\n"
                
                # Boucle de multiplication
                code += f"mult_loop_{mult_num}\n"
                code += f"TST R{right}, #1\n"          # Test bit de poids faible
                code += f"ADDNE R{reg_result}, R{reg_result}, R{reg_temp}\n"  # Addition conditionnelle
                code += f"LSL R{reg_temp}, R{reg_temp}, #1\n"    # Décalage multiplicande
                code += f"LSR R{right}, R{right}, #1\n"          # Décalage multiplicateur
                code += f"CMP R{right}, #0\n"
                code += f"BNE mult_loop_{mult_num}\n"
                
                # On applique le signe final
                code += f"CMP R{reg_sign}, #0\n"
                code += f"RSBNE R{reg_result}, R{reg_result}, #0\n"
                
                self.code_res[i][1] = code
    
        # On libère les registres
        self.free_register(left)
        self.free_register(right)
        self.free_register(reg_sign)
        self.free_register(reg_temp)
        
        return reg_result

    def visit_Div(self, node):
        """Générer le code pour la division"""
        # On appelle visit récursivement pour évaluer les opérandes
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)
        
        # On récupère les registres contenant les valeurs des opérandes
        left = left_fun(node.children[0])
        right = right_fun(node.children[1])
        
        # On s'alloue les registres nécessaires
        reg_result = self.allocate_register()   # Pour le quotient
        reg_sign = self.allocate_register()     # Pour suivre le signe du résultat
        reg_divisor = self.allocate_register()  # Pour le diviseur décalé
        reg_bit = self.allocate_register()      # Pour le bit du quotient
        reg_temp = self.allocate_register()     # Pour les calculs temporaires
        
        # On prend une valeur unique pour les labels
        div_num = self.loop_counter
        self.loop_counter += 1
        
        # On génère le code de division
        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                # Initialisation du quotient et du signe
                code += f"MOV R{reg_result}, #0\n"      # Quotient = 0
                code += f"MOV R{reg_sign}, #0\n"        # Signe = 0 (positif)
                
                # On gère le signe du dividende (opérande gauche)
                code += f"CMP R{left}, #0\n"
                code += f"RSBLT R{left}, R{left}, #0\n"  # Le rend positif si négatif
                code += f"EORLT R{reg_sign}, R{reg_sign}, #1\n"  # Inverse le signe si négatif
                
                # On gère le signe du diviseur (opérande droite)
                code += f"CMP R{right}, #0\n"
                code += f"RSBLT R{right}, R{right}, #0\n"  # Le rend positif si négatif
                code += f"EORLT R{reg_sign}, R{reg_sign}, #1\n"  # Inverse le signe si négatif
                
                # Initialisation de la division
                code += f"MOV R{reg_divisor}, R{right}\n"  # reg_divisor = diviseur
                code += f"MOV R{reg_bit}, #1\n"            # reg_bit = 1
                
                # Trouve le plus grand multiple <= dividende
                code += f"div_max_{div_num}\n"
                code += f"MOV R{reg_temp}, R{reg_divisor}, LSL #1\n"  # Décalage à gauche
                code += f"CMP R{reg_temp}, R{left}\n"                  # Compare avec dividende
                code += f"BGT div_max_done_{div_num}\n"               # Sort si trop grand
                code += f"MOV R{reg_divisor}, R{reg_temp}\n"          # Sauvegarde multiple
                code += f"MOV R{reg_bit}, R{reg_bit}, LSL #1\n"       # Décale bit quotient
                code += f"B div_max_{div_num}\n"                      # Continue boucle
                
                # Boucle principale de division
                code += f"div_max_done_{div_num}\n"
                code += f"div_loop_{div_num}\n"
                code += f"CMP R{left}, R{reg_divisor}\n"              # Compare reste et multiple
                code += f"BLT div_next_{div_num}\n"                   # Passe si trop petit
                code += f"SUB R{left}, R{left}, R{reg_divisor}\n"     # Soustrait le multiple
                code += f"ADD R{reg_result}, R{reg_result}, R{reg_bit}\n"  # Ajoute au quotient
                
                # Prépare prochain multiple plus petit
                code += f"div_next_{div_num}\n"
                code += f"MOV R{reg_divisor}, R{reg_divisor}, LSR #1\n"  # Divise multiple par 2
                code += f"MOV R{reg_bit}, R{reg_bit}, LSR #1\n"          # Divise bit par 2
                code += f"CMP R{reg_divisor}, #0\n"                      # Vérifie si fini
                code += f"BNE div_loop_{div_num}\n"                      # Continue si pas fini
                
                # Application du signe final
                code += f"CMP R{reg_sign}, #0\n"
                code += f"RSBNE R{reg_result}, R{reg_result}, #0\n"  # Inverse si négatif
                
                self.code_res[i][1] = code
                
        # On libère les registres utilisés
        self.free_register(left)
        self.free_register(right)
        self.free_register(reg_sign)
        self.free_register(reg_divisor)
        self.free_register(reg_bit)
        self.free_register(reg_temp)
        
        return reg_result


    def visit_Modulo(self, node):
        """Générer le code pour le modulo"""
        
        # On appelle récursivement les fonctions pour évaluer les opérandes
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)

        # On récupère les registres contenant les valeurs des opérandes
        left = left_fun(node.children[0])
        right = right_fun(node.children[1])

        # On alloue les registres nécessaires
        reg_dividend = self.allocate_register()  # Pour stocker la copie du dividende
        reg_sign = self.allocate_register()      # Pour suivre le signe du résultat
        reg_divisor = self.allocate_register()   # Pour le diviseur
        reg_result = self.allocate_register()    # Pour stocker le résultat final

        # On prend une valeur unique pour les étiquettes
        mod_num = self.loop_counter
        self.loop_counter += 1

        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                # Copie les valeurs initiales
                code += f"MOV R{reg_dividend}, R{left}\n"       # Copie du dividende
                code += f"MOV R{reg_divisor}, R{right}\n"       # Copie du diviseur
                code += f"MOV R{reg_result}, R{reg_dividend}\n" # Résultat initial = dividende
                code += f"MOV R{reg_sign}, #0\n"                # Signe = 0 (positif)

                # Gère le signe du dividende
                code += f"CMP R{reg_result}, #0\n"
                code += f"RSBLT R{reg_result}, R{reg_result}, #0\n" # Si < 0 → prend l'opposé
                code += f"MOVLT R{reg_sign}, #1\n"                  # Signe = 1 si négatif

                # Rend le diviseur positif (le signe du diviseur ne change pas le résultat du modulo)
                code += f"CMP R{reg_divisor}, #0\n"
                code += f"RSBLT R{reg_divisor}, R{reg_divisor}, #0\n"

                # Boucle principale du modulo : on soustrait le diviseur jusqu'à ce que le reste soit < diviseur
                code += f"mod_loop_{mod_num}\n"
                code += f"CMP R{reg_result}, R{reg_divisor}\n"
                code += f"BLT mod_end_{mod_num}\n"
                code += f"SUB R{reg_result}, R{reg_result}, R{reg_divisor}\n"
                code += f"B mod_loop_{mod_num}\n"

                # Applique le signe final au résultat si nécessaire
                code += f"mod_end_{mod_num}\n"
                code += f"CMP R{reg_sign}, #0\n"
                code += f"RSBNE R{reg_result}, R{reg_result}, #0\n"

                self.code_res[i][1] = code

        # On libère les registres utilisés (sauf reg_result qui contient le résultat)
        self.free_register(left)
        self.free_register(right)
        self.free_register(reg_dividend)
        self.free_register(reg_sign)
        self.free_register(reg_divisor)

        # On renvoie le registre contenant le résultat final
        return reg_result


    # ====== Lise : CONTRÔLE DE FLUX & COMPARAISONS ======
    def visit_If(self, node):
        """Générer le code pour les conditions if"""

        condition = self.node_value_to_fun(node.children[0].value)
        reg_condition = condition(node.children[0])
        
        self.if_counter += 1

        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                code += f"CMP R{reg_condition}, #1\n"
                if len(node.children) == 3 :
                    self.else_counter += 1
                    code += f"BNE else_{self.else_counter}\n"
                else :
                    code += f"BNE end_if_{self.if_counter}\n"

                code += f"if "
                self.code_res[i][1] = code
                if_bloc = []
                if_bloc_children = node.children[1]
                for child in if_bloc_children.children :
                    self.visit_statement(child)
                code = self.code_res[i][1]

                if len(node.children) == 3 :
                    code += f"B end_if_{self.if_counter}\n"
                    code += f"else_{self.else_counter}  "
                    self.code_res[i][1] = code
                    else_bloc = []
                    else_bloc_children = (node.children[2]).children[0]
                    for child in else_bloc_children.children :
                        self.visit_statement(child)
                    code = self.code_res[i][1]
                
                code += f"end_if_{self.if_counter} "
                self.code_res[i][1] = code  

        self.free_register(reg_condition)

        for reg in if_bloc :
            self.free_register(reg)

        if len(node.children) == 3 :
            for reg in else_bloc :
                self.free_register(reg)

        return
    
    #jsp si visit_equal et visit_not_equal marchent quand c'est pas le même type
    def visit_Equal(self, node):
        """Générer le code pour la comparaison d'égalité"""
        """CMP -> MOVEQ"""
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)

        left = left_fun(node.children[0])
        right = right_fun(node.children[1])

        reg_result = self.allocate_register()

        if (type(left) == str and type(right) == str) or (type(left) == list and type(right) == list):
            if "LIST" in left:
                is_list = True
            else:
                is_list = False
            left = int(left.split(" ")[1])
            right = int(right.split(" ")[1])
            
            reg_length_left = self.allocate_register()
            reg_length_right = self.allocate_register()

            self.compare_loop_counter += 1

            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    
                    # On charge la longueur de left dans reg_length_left
                    code += f"LDR R{reg_length_left}, [R{left}, #4]\n"
                    code += f"LDR R{reg_length_left}, [R{reg_length_left}]\n"
                    
                    # On charge la longueur de right dans reg_length_right
                    code += f"LDR R{reg_length_right}, [R{right}, #4]\n"
                    code += f"LDR R{reg_length_right}, [R{reg_length_right}]\n"

                    code += f"CMP R{reg_length_left}, R{reg_length_right}\n"
                    code += f"BNE not_equal_{self.compare_loop_counter}\n"

                    reg_counter_left = self.allocate_register()
                    reg_counter_right = self.allocate_register()
                    
                    code += f"LDR R{reg_counter_left}, [R{left}]\n" # pointeur vers gauche
                    code += f"LDR R{reg_counter_right}, [R{right}]\n" # pointeur vers droite

                    index = self.allocate_register()

                    code += f"MOV R{index}, #0\n"
                    #code += f"MOV R{reg_result}, #1\n"

                    code += f"compare_loop_{self.compare_loop_counter}\n"
                    code += f"CMP R{index}, R{reg_length_left}\n"
                    code += f"BEQ equal_{self.compare_loop_counter}\n"

                    reg_element_left = self.allocate_register()
                    reg_element_right = self.allocate_register()

                    if is_list:
                        code += f"LDR R{reg_element_left}, [R{reg_counter_left}, R{index}, LSL #2]\n"
                        code += f"LDR R{reg_element_right}, [R{reg_counter_right}, R{index}, LSL #2]\n"
                    else:
                        code += f"LDRB R{reg_element_left}, [R{reg_counter_left}, R{index}]\n"
                        code += f"LDRB R{reg_element_right}, [R{reg_counter_right}, R{index}]\n"
                    code += f"CMP R{reg_element_left}, R{reg_element_right}\n"
                    code += f"BNE not_equal_{self.compare_loop_counter}\n"
                    code += f"ADD R{index}, R{index}, #1\n"
                    code += f"B compare_loop_{self.compare_loop_counter}\n"

                    code += f"not_equal_{self.compare_loop_counter}\n"
                    code += f"MOV R{reg_result}, #0\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"equal_{self.compare_loop_counter}\n"
                    code += f"MOV R{reg_result}, #1\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"end_compare_loop_{self.compare_loop_counter} "

                    self.code_res[i][1] = code

            self.free_register(reg_length_left)
            self.free_register(reg_length_right)
            self.free_register(reg_counter_left)
            self.free_register(reg_counter_right)
            self.free_register(reg_element_left)
            self.free_register(reg_element_right)
            self.free_register(index)
        
        else :
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    code += f"CMP R{left}, R{right}\n"
                    code += f"MOVEQ R{reg_result}, #1\n"

                    self.code_res[i][1] = code

        self.free_register(left)
        self.free_register(right)
        
        return reg_result

    def visit_Not_Equal(self, node):
        """Générer le code pour la comparaison d'inégalité"""
        """NE"""
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)

        left = left_fun(node.children[0])
        right = right_fun(node.children[1])

        reg_result = self.allocate_register()

        if (type(left) == str and type(right) == str) or (type(left) == list and type(right) == list):
            if "LIST" in left:
                is_list = True
            else:
                is_list = False
            left = int(left.split(" ")[1])
            right = int(right.split(" ")[1])

            self.compare_loop_counter += 1

            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    reg_length_left = self.allocate_register()
                    reg_length_right = self.allocate_register()

                    # On charge la longueur de left dans reg_length_left
                    code += f"LDR R{reg_length_left}, [R{left}, #4]\n"
                    code += f"LDR R{reg_length_left}, [R{reg_length_left}]\n"
                    
                    # On charge la longueur de right dans reg_length_right
                    code += f"LDR R{reg_length_right}, [R{right}, #4]\n"
                    code += f"LDR R{reg_length_right}, [R{reg_length_right}]\n"
                    
                    code += f"CMP R{reg_length_left}, R{reg_length_right}\n"
                    code += f"BNE not_equal_{self.compare_loop_counter}\n"

                    reg_counter_left = self.allocate_register()
                    reg_counter_right = self.allocate_register()

                    code += f"LDR R{reg_counter_left}, [R{left}]\n" # pointeur vers gauche
                    code += f"LDR R{reg_counter_right}, [R{right}]\n" # pointeur vers droite

                    index = self.allocate_register()

                    code += f"MOV R{index}, #0\n"
                    #code += f"MOV R{reg_result}, #1\n"

                    code += f"compare_loop_{self.compare_loop_counter}\n"
                    code += f"CMP R{index}, R{reg_length_left}\n"
                    code += f"BEQ equal_{self.compare_loop_counter}\n"

                    reg_element_left = self.allocate_register()
                    reg_element_right = self.allocate_register()

                    if is_list:
                        code += f"LDR R{reg_element_left}, [R{reg_counter_left}, R{index}, LSL #2]\n"
                        code += f"LDR R{reg_element_right}, [R{reg_counter_right}, R{index}, LSL #2]\n"
                    else:
                        code += f"LDRB R{reg_element_left}, [R{reg_counter_left}, R{index}]\n"
                        code += f"LDRB R{reg_element_right}, [R{reg_counter_right}, R{index}]\n"
                    code += f"CMP R{reg_element_left}, R{reg_element_right}\n"
                    code += f"BNE not_equal_{self.compare_loop_counter}\n"
                    code += f"ADD R{index}, R{index}, #1\n"
                    code += f"B compare_loop_{self.compare_loop_counter}\n"

                    code += f"not_equal_{self.compare_loop_counter}\n"
                    code += f"MOV R{reg_result}, #1\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"equal_{self.compare_loop_counter}\n"
                    code += f"MOV R{reg_result}, #0\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"end_compare_loop_{self.compare_loop_counter} "

                    self.code_res[i][1] = code

                    

            self.free_register(reg_length_left)
            self.free_register(reg_length_right)
            self.free_register(reg_counter_left)
            self.free_register(reg_counter_right)
            self.free_register(reg_element_left)
            self.free_register(reg_element_right)
            self.free_register(index)

        
        else :
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    code += f"CMP R{left}, R{right}\n"
                    code += f"MOVNE R{reg_result}, #1\n"

                    self.code_res[i][1] = code

        self.free_register(left)
        self.free_register(right)
            
        return reg_result

    def visit_GT(self, node):
        """Générer le code pour la comparaison 'plus grand que'"""
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)

        left = left_fun(node.children[0])
        right = right_fun(node.children[1])

        reg_result = self.allocate_register()

        if (type(left) == str and type(right) == str) or (type(left) == list and type(right) == list):
            if "LIST" in left:
                is_list = True
            else:
                is_list = False
            left = int(left.split(" ")[1])
            right = int(right.split(" ")[1])

            self.compare_loop_counter += 1
            self.than_counter += 1

            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    reg_length_left = self.allocate_register()
                    reg_length_right = self.allocate_register()

                    # On charge la longueur de left dans reg_length_left
                    code += f"LDR R{reg_length_left}, [R{left}, #4]\n"
                    code += f"LDR R{reg_length_left}, [R{reg_length_left}]\n"
                    
                    # On charge la longueur de right dans reg_length_right
                    code += f"LDR R{reg_length_right}, [R{right}, #4]\n"
                    code += f"LDR R{reg_length_right}, [R{reg_length_right}]\n"
                    
                    code += f"CMP R{reg_length_left}, R{reg_length_right}\n"
                    code += f"BGT greater_than_{self.than_counter}\n"

                    reg_counter_left = self.allocate_register()
                    reg_counter_right = self.allocate_register()

                    code += f"LDR R{reg_counter_left}, [R{left}]\n" # pointeur vers gauche
                    code += f"LDR R{reg_counter_right}, [R{right}]\n" # pointeur vers droite

                    index = self.allocate_register()

                    code += f"MOV R{index}, #0\n"
                    #code += f"MOV R{reg_result}, #0\n"

                    code += f"compare_loop_{self.compare_loop_counter}\n"
                    code += f"CMP R{index}, R{reg_length_left}\n"
                    code += f"BEQ equal_{self.compare_loop_counter}\n"

                    reg_element_left = self.allocate_register()
                    reg_element_right = self.allocate_register()

                    if is_list:
                        code += f"LDR R{reg_element_left}, [R{reg_counter_left}, R{index}, LSL #2]\n"
                        code += f"LDR R{reg_element_right}, [R{reg_counter_right}, R{index}, LSL #2]\n"
                    else:
                        code += f"LDRB R{reg_element_left}, [R{reg_counter_left}, R{index}]\n"
                        code += f"LDRB R{reg_element_right}, [R{reg_counter_right}, R{index}]\n"
                    code += f"CMP R{reg_element_left}, R{reg_element_right}\n"
                    code += f"BGT greater_than_{self.than_counter}\n"
                    code += f"BLT lesser_than_{self.than_counter}\n"
                    code += f"ADD R{index}, R{index}, #1\n"
                    code += f"B compare_loop_{self.compare_loop_counter}\n"

                    code += f"greater_than_{self.than_counter}\n"
                    code += f"MOV R{reg_result}, #1\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"lesser_than_{self.than_counter}\n"
                    code += f"MOV R{reg_result}, #0\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"equal_{self.compare_loop_counter}\n"
                    code += f"MOV R{reg_result}, #0\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"end_compare_loop_{self.compare_loop_counter} "

                    self.code_res[i][1] = code

            self.free_register(reg_length_left)
            self.free_register(reg_length_right)
            self.free_register(reg_counter_left)
            self.free_register(reg_counter_right)
            self.free_register(reg_element_left)
            self.free_register(reg_element_right)
            self.free_register(index)

        
        else :
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    code += f"CMP R{left}, R{right}\n"
                    code += f"MOVGT R{reg_result}, #1\n"

                    self.code_res[i][1] = code

        self.free_register(left)
        self.free_register(right)
            
        return reg_result
    
    def visit_GTE(self, node):
        """Générer le code pour la comparaison 'plus grand que ou égal'"""
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)

        left = left_fun(node.children[0])
        right = right_fun(node.children[1])

        reg_result = self.allocate_register()

        if (type(left) == str and type(right) == str) or (type(left) == list and type(right) == list):
            if "LIST" in left:
                is_list = True
            else:
                is_list = False
            left = int(left.split(" ")[1])
            right = int(right.split(" ")[1])

            self.compare_loop_counter += 1
            self.than_counter += 1
            
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    reg_length_left = self.allocate_register()
                    reg_length_right = self.allocate_register()

                    # On charge la longueur de left dans reg_length_left
                    code += f"LDR R{reg_length_left}, [R{left}, #4]\n"
                    code += f"LDR R{reg_length_left}, [R{reg_length_left}]\n"
                    
                    # On charge la longueur de right dans reg_length_right
                    code += f"LDR R{reg_length_right}, [R{right}, #4]\n"
                    code += f"LDR R{reg_length_right}, [R{reg_length_right}]\n"
                    
                    code += f"CMP R{reg_length_left}, R{reg_length_right}\n"
                    code += f"BGT greater_than_{self.than_counter}\n"

                    reg_counter_left = self.allocate_register()
                    reg_counter_right = self.allocate_register()

                    code += f"LDR R{reg_counter_left}, [R{left}]\n" # pointeur vers gauche
                    code += f"LDR R{reg_counter_right}, [R{right}]\n" # pointeur vers droite
                    
                    index = self.allocate_register()

                    code += f"MOV R{index}, #0\n"
                    #code += f"MOV R{reg_result}, #0\n"

                    code += f"compare_loop_{self.compare_loop_counter}\n"
                    code += f"CMP R{index}, R{reg_length_left}\n"
                    code += f"BEQ equal_{self.compare_loop_counter}\n"

                    reg_element_left = self.allocate_register()
                    reg_element_right = self.allocate_register()

                    if is_list:
                        code += f"LDR R{reg_element_left}, [R{reg_counter_left}, R{index}, LSL #2]\n"
                        code += f"LDR R{reg_element_right}, [R{reg_counter_right}, R{index}, LSL #2]\n"
                    else:
                        code += f"LDRB R{reg_element_left}, [R{reg_counter_left}, R{index}]\n"
                        code += f"LDRB R{reg_element_right}, [R{reg_counter_right}, R{index}]\n"
                    code += f"CMP R{reg_element_left}, R{reg_element_right}\n"
                    code += f"BGT greater_than_{self.than_counter}\n"
                    code += f"BLT lesser_than_{self.than_counter}\n"
                    code += f"ADD R{index}, R{index}, #1\n"
                    code += f"B compare_loop_{self.compare_loop_counter}\n"

                    code += f"greater_than_{self.than_counter}\n"
                    code += f"MOV R{reg_result}, #1\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"lesser_than_{self.than_counter}\n"
                    code += f"MOV R{reg_result}, #0\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"equal_{self.compare_loop_counter}\n"
                    code += f"MOV R{reg_result}, #1\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"end_compare_loop_{self.compare_loop_counter} "

                    self.code_res[i][1] = code

            self.free_register(reg_length_left)
            self.free_register(reg_length_right)
            self.free_register(reg_counter_left)
            self.free_register(reg_counter_right)
            self.free_register(reg_element_left)
            self.free_register(reg_element_right)
            self.free_register(index)

        
        else :
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    code += f"CMP R{left}, R{right}\n"
                    code += f"MOVGE R{reg_result}, #1\n"

                    self.code_res[i][1] = code

        self.free_register(left)
        self.free_register(right)
            
        return reg_result  

    def visit_LT(self, node):
        """Générer le code pour la comparaison 'plus petit que'"""
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)

        left = left_fun(node.children[0])
        right = right_fun(node.children[1])

        reg_result = self.allocate_register()

        if (type(left) == str and type(right) == str) or (type(left) == list and type(right) == list):
            if "LIST" in left:
                is_list = True
            else:
                is_list = False
            left = int(left.split(" ")[1])
            right = int(right.split(" ")[1])
            
            self.compare_loop_counter += 1
            self.than_counter += 1

            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    reg_length_left = self.allocate_register()
                    reg_length_right = self.allocate_register()

                    # On charge la longueur de left dans reg_length_left
                    code += f"LDR R{reg_length_left}, [R{left}, #4]\n"
                    code += f"LDR R{reg_length_left}, [R{reg_length_left}]\n"
                    
                    # On charge la longueur de right dans reg_length_right
                    code += f"LDR R{reg_length_right}, [R{right}, #4]\n"
                    code += f"LDR R{reg_length_right}, [R{reg_length_right}]\n"
                    
                    code += f"CMP R{reg_length_left}, R{reg_length_right}\n"
                    code += f"BLT lesser_than_{self.than_counter}\n"

                    reg_counter_left = self.allocate_register()
                    reg_counter_right = self.allocate_register()

                    code += f"LDR R{reg_counter_left}, [R{left}]\n" # pointeur vers gauche
                    code += f"LDR R{reg_counter_right}, [R{right}]\n" # pointeur vers droite

                    index = self.allocate_register()

                    code += f"MOV R{index}, #0\n"
                    #code += f"MOV R{reg_result}, #0\n"

                    code += f"compare_loop_{self.compare_loop_counter}\n"
                    code += f"CMP R{index}, R{reg_length_left}\n"
                    code += f"BEQ equal_{self.compare_loop_counter}\n"

                    reg_element_left = self.allocate_register()
                    reg_element_right = self.allocate_register()

                    if is_list:
                        code += f"LDR R{reg_element_left}, [R{reg_counter_left}, R{index}, LSL #2]\n"
                        code += f"LDR R{reg_element_right}, [R{reg_counter_right}, R{index}, LSL #2]\n"
                    else:
                        code += f"LDRB R{reg_element_left}, [R{reg_counter_left}, R{index}]\n"
                        code += f"LDRB R{reg_element_right}, [R{reg_counter_right}, R{index}]\n"
                    code += f"CMP R{reg_element_left}, R{reg_element_right}\n"
                    code += f"BGT greater_than_{self.than_counter}\n"
                    code += f"BLT lesser_than_{self.than_counter}\n"
                    code += f"ADD R{index}, R{index}, #1\n"
                    code += f"B compare_loop_{self.compare_loop_counter}\n"

                    code += f"greater_than_{self.than_counter}\n"
                    code += f"MOV R{reg_result}, #0\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"lesser_than_{self.than_counter}\n"
                    code += f"MOV R{reg_result}, #1\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"equal_{self.compare_loop_counter}\n"
                    code += f"MOV R{reg_result}, #0\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"end_compare_loop_{self.compare_loop_counter} "

                    self.code_res[i][1] = code

            self.free_register(reg_length_left)
            self.free_register(reg_length_right)
            self.free_register(reg_counter_left)
            self.free_register(reg_counter_right)
            self.free_register(reg_element_left)
            self.free_register(reg_element_right)
            self.free_register(index)

        
        else :
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    code += f"CMP R{left}, R{right}\n"
                    code += f"MOVLT R{reg_result}, #1\n"

                    self.code_res[i][1] = code

        self.free_register(left)
        self.free_register(right)
            
        return reg_result
    
    def visit_LTE(self, node):
        """Générer le code pour la comparaison 'plus petit que ou égal'"""
        left_fun = self.node_value_to_fun(node.children[0].value)
        right_fun = self.node_value_to_fun(node.children[1].value)

        left = left_fun(node.children[0])
        right = right_fun(node.children[1])

        reg_result = self.allocate_register()

        if (type(left) == str and type(right) == str) or (type(left) == list and type(right) == list):
            if "LIST" in left:
                is_list = True
            else:
                is_list = False
            left = int(left.split(" ")[1])
            right = int(right.split(" ")[1])

            self.compare_loop_counter += 1
            self.than_counter += 1

            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    reg_length_left = self.allocate_register()
                    reg_length_right = self.allocate_register()

                    # On charge la longueur de left dans reg_length_left
                    code += f"LDR R{reg_length_left}, [R{left}, #4]\n"
                    code += f"LDR R{reg_length_left}, [R{reg_length_left}]\n"
                    
                    # On charge la longueur de right dans reg_length_right
                    code += f"LDR R{reg_length_right}, [R{right}, #4]\n"
                    code += f"LDR R{reg_length_right}, [R{reg_length_right}]\n"
                    
                    code += f"CMP R{reg_length_left}, R{reg_length_right}\n"
                    code += f"BLT lesser_than_{self.than_counter}\n"

                    reg_counter_left = self.allocate_register()
                    reg_counter_right = self.allocate_register()

                    code += f"LDR R{reg_counter_left}, [R{left}]\n" # pointeur vers gauche
                    code += f"LDR R{reg_counter_right}, [R{right}]\n" # pointeur vers droite

                    index = self.allocate_register()

                    code += f"MOV R{index}, #0\n"
                    #code += f"MOV R{reg_result}, #0\n"

                    code += f"compare_loop_{self.compare_loop_counter}\n"
                    code += f"CMP R{index}, R{reg_length_left}\n"
                    code += f"BEQ equal_{self.compare_loop_counter}\n"

                    reg_element_left = self.allocate_register()
                    reg_element_right = self.allocate_register()

                    if is_list:
                        code += f"LDR R{reg_element_left}, [R{reg_counter_left}, R{index}, LSL #2]\n"
                        code += f"LDR R{reg_element_right}, [R{reg_counter_right}, R{index}, LSL #2]\n"
                    else:
                        code += f"LDRB R{reg_element_left}, [R{reg_counter_left}, R{index}]\n"
                        code += f"LDRB R{reg_element_right}, [R{reg_counter_right}, R{index}]\n"
                    code += f"CMP R{reg_element_left}, R{reg_element_right}\n"
                    code += f"BGT greater_than_{self.than_counter}\n"
                    code += f"BLT lesser_than_{self.than_counter}\n"
                    code += f"ADD R{index}, R{index}, #1\n"
                    code += f"B compare_loop_{self.compare_loop_counter}\n"

                    code += f"greater_than_{self.than_counter}\n"
                    code += f"MOV R{reg_result}, #0\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"lesser_than_{self.than_counter}\n"
                    code += f"MOV R{reg_result}, #1\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"equal_{self.compare_loop_counter}\n"
                    code += f"MOV R{reg_result}, #1\n"
                    code += f"B end_compare_loop_{self.compare_loop_counter}\n"

                    code += f"end_compare_loop_{self.compare_loop_counter} "

                    self.code_res[i][1] = code

            self.free_register(reg_length_left)
            self.free_register(reg_length_right)
            self.free_register(reg_counter_left)
            self.free_register(reg_counter_right)
            self.free_register(reg_element_left)
            self.free_register(reg_element_right)
            self.free_register(index)

        
        else :
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    code += f"CMP R{left}, R{right}\n"
                    code += f"MOVLE R{reg_result}, #1\n"

                    self.code_res[i][1] = code

        self.free_register(left)
        self.free_register(right)
            
        return reg_result
        

    # ====== Sylvie : BOOL & BOUCLE FOR & OPÉRATIONS BOOLÉENNES ====== 
    def visit_Bool_True(self, node):
        """Génère le code pour la valeur booléenne True"""
        register = self.allocate_register()
        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                code += f"MOV R{register}, #1\n"  # True = 1
                self.code_res[i][1] = code
        return register

    def visit_Bool_False(self, node):
        """Génère le code pour la valeur booléenne False"""
        register = self.allocate_register()
        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                code += f"MOV R{register}, #0\n"  # False = 0
                self.code_res[i][1] = code
        return register
    
    # N'est plus appelée dans NOT donc je pense bien qu'elle est inutile
    # def convert_to_bool(self, value_reg):
    #     """**Convertit n'importe quelle valeur en booléen (0 ou 1) :**\n
    #     None, False, 0, "", [] -> False\n
    #     le reste -> True
    #     """
    #     # si c'est déjà un bool
    #     if value_reg == "True":
    #         return self.visit_Bool_True(None)
    #     elif value_reg == "False":
    #         return self.visit_Bool_False(None)

    #     # sinon on convertit 
    #     if isinstance(value_reg, str):
    #         # Pour les listes et strings
    #         result = self.allocate_register()
    #         temp = self.allocate_register()

    #         for i, (fun, code) in enumerate(self.code_res):
    #             if fun == self.current_function:
    #                 if "LIST" in value_reg:
    #                     # Vérifie si la liste est vide
    #                     code += f"LDR R{temp}, ={value_reg}LEN\n"
    #                     code += f"LDR R{temp}, [R{temp}]\n"
    #                     code += f"CMP R{temp}, #0\n"
    #                     code += f"MOVEQ R{result}, #0\n"  # Si longueur = 0, retourne False
    #                     code += f"MOVNE R{result}, #1\n"  # Sinon retourne True
    #                 elif "STRING" in value_reg:
    #                     # Vérifie si la chaîne est vide
    #                     code += f"LDR R{temp}, [{value_reg}]\n"
    #                     code += f"CMP R{temp}, #0\n"
    #                     code += f"MOVEQ R{result}, #0\n"  # Si premier caractère = 0, retourne False
    #                     code += f"MOVNE R{result}, #1\n"  # Sinon retourne True
    #                 self.code_res[i][1] = code
    #         self.free_register(temp)

    #     else:
    #         # Pour les entiers et autres valeurs
    #         result = self.allocate_register()
    #         for i, (fun, code) in enumerate(self.code_res):
    #             if fun == self.current_function:
    #                 code += f"CMP R{value_reg}, #0\n"
    #                 code += f"MOVEQ R{result}, #0\n"  # Si valeur = 0, retourne False
    #                 code += f"MOVNE R{result}, #1\n"  # Sinon retourne True
    #                 self.code_res[i][1] = code
    #         self.free_register(value_reg)  # On libère le registre d'entrée
    #     return result

    def visit_And(self, node) -> int :
        """Générer le code pour l'opération `l AND r` logique -> return n° registre du résultat\n
        l'opération vérifie si l'opérateur `l` correspond à False -> renvoie `l`,
        sinon renvoie `r`"""
        # EN FAIT ON PEUT SAVOIR SI C UNE LISTE OU PAS DONC NIQUE CE COMPORTEMENT
        
        # Évalue récursivement chaque coté de l'opération
        left_fun = self.node_value_to_fun(node.children[0].value) 

        # recupère les registres pour chaque opérande
        leftRegister = left_fun(node.children[0])
        
        if type(leftRegister) == str:
            leftRegister = int(leftRegister.split(" ")[1])
            left_is_list = True
        else:
            left_is_list = False
        
        # left_bool = self.convert_to_bool(left)
        # print(left, left_bool)

        # alloue le registre pour le resultat
        result_register = self.allocate_register()
        label_id = self.loop_counter
        self.loop_counter += 1

        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                code += f"CMP R{leftRegister}, #0\n"  # Test si l est faux 
                code += f"BEQ false_{label_id}\n" # alors on saute au retour

                # Sinon : on renvoie r 
                right_fun = self.node_value_to_fun(node.children[1].value)
                rightRegister = right_fun(node.children[1])
                
                if type(rightRegister) == str:
                    right_is_list = True
                    rightRegister = int(rightRegister.split(" ")[1])
                else:
                    right_is_list = False
                
                code += f"MOV R{result_register}, R{rightRegister}\n"
                code += f"B end_and_{label_id}\n"

                # cas où l est faux -> renvoie l
                code += f"\nfalse_{label_id}\n"
                code += f"MOV R{result_register}, R{leftRegister}\n"

                code += f"\nend_and_{label_id}\n"
                self.code_res[i][1] = code

        self.free_register(leftRegister)
        self.free_register(rightRegister)

        # print("Ajout dans", self.current_function, ":", code)
        return result_register

        # print(enumerate(self.code_res))
        # self.free_register(left)
        # self.free_register(right)
        # return result_register

    def visit_Or(self, node):
        """Générer le code pour l'opération `l OR r` logique
        l'opération vérifie si l'opérateur `l` correspond à False -> renvoie `l`,
        sinon renvoie `r`"""
        # EN FAIT ON PEUT SAVOIR SI C UNE LISTE OU PAS DONC NIQUE CE COMPORTEMENT

        # Évalue récursivement le côté gauche
        left_fun = self.node_value_to_fun(node.children[0].value)
        leftRegister = left_fun(node.children[0])
        
        if type(leftRegister) == str:
            leftRegister = int(leftRegister.split(" ")[1])
            left_is_list = True
        else:
            left_is_list = False

        # Alloue le registre pour le résultat
        result_register = self.allocate_register()
        label_id = self.loop_counter
        self.loop_counter += 1

        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                new_code = f"CMP R{leftRegister}, #0\n"  # Test si l est vrai 
                new_code += f"BNE true_{label_id}\n" # alors on saute au retour

                # Sinon : on renvoie r
                right_fun = self.node_value_to_fun(node.children[1].value)
                rightRegister = right_fun(node.children[1])
                
                if type(rightRegister) == str:
                    right_is_list = True
                    rightRegister = int(rightRegister.split(" ")[1])
                else:
                    right_is_list = False
                
                new_code += f"MOV R{result_register}, R{rightRegister}\n"
                new_code += f"B end_or_{label_id}\n"

                # cas où l est faux -> renvoie l
                new_code += f"\ntrue_{label_id}\n"
                new_code += f"MOV R{result_register}, R{leftRegister}\n"

                new_code += f"\nend_or_{label_id}\n"
                self.code_res[i][1] += new_code

        self.free_register(leftRegister)
        self.free_register(rightRegister)

        # print("Ajout dans", self.current_function, ":\n", new_code)
        return result_register

    def visit_Not(self, node):
        """Générer le code pour l'opération NOT logique
        Inverse la valeur booléenne de l'opérande (0->1, non-0->0)"""
        # Évalue l'opérande
        fun = self.node_value_to_fun(node.children[0].value)
        # print(node.children[0].value)
        reg_val = fun(node.children[0])
        if type(reg_val) == str:
            is_list = True
            reg_val = int(reg_val.split(" ")[1])
        else:
            is_list = False
        # print("reg val : ", reg_val)
        # bool_val = self.convert_to_bool(node.children[0].value) # sert pas

        result_register = self.allocate_register()

        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                if is_list:
                    code += f"MOV R{result_register}, R{reg_val}\n"
                    code += f"LDR R{result_register}, [R{result_register}, #4]\n"
                    code += f"LDR R{result_register}, [R{result_register}]\n" # Ici on arrive au moment où on a la longueur de la liste
                else:
                    code += f"MOV R{result_register}, R{reg_val}\n"

                # Inverse la valeur booléenne
                # code += f"EOR R{result_register}, R{bool_val}, #1\n" # DONNE DES RESULTATS BIZARRES
                
                code += f"CMP R{result_register}, #0\n"
                code += f"MOVEQ R{result_register}, #1\n"  # Si valeur = 0, retourne True
                code += f"MOVNE R{result_register}, #0\n"  # Sinon retourne False
                
                self.code_res[i][1] = code

        # Libère les registres temporaires
        # self.free_register(bool_val)
        if not isinstance(reg_val, str):  # Ne libère reg_val que si c'est un registre
            self.free_register(reg_val)
        # print("Ajout dans", self.current_function, ":", code)
        return result_register


    def visit_For(self, node):
        """Générer le code pour les boucles `for i in list :`"""
        # Récupère l'ID de la variable d'itération et de la liste
        iter_var = int(node.children[0].value.split(": ")[1])  # i
        list_fun = self.node_value_to_fun(node.children[1].value)
        list_reg = list_fun(node.children[1])  # liste à itérer sous forme LIST<ID>
        type_i = node.children[1].children[0].value
        # print(list_reg, "", type_i)

        # Déclare la variable d'itération dans la section vars
        for i, (fun, code) in enumerate(self.code_res):
            if fun == "vars":
                code += f"VAR{iter_var} DCD 0\n"
                self.code_res[i][1] = code

        # Met à jour le type de la variable d'itération dans var_types   
        if "LIST" in list_reg:
            list_reg = int(list_reg.split(" ")[1])
            # Récupère le type du premier élément de la liste
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    reg_temp = self.allocate_register()
                    
                    code += f"LDR R{reg_temp}, [R{list_reg}]\n" # Charger le premier élément de la liste

                    # Vérifie le type du premier élément
                    if isinstance(type_i, str):
                        if "List" in type_i:
                            self.var_types[iter_var] = "LIST " + list_reg  # Type liste
                        elif "String" in type_i:
                            self.var_types[iter_var] = list_reg  # Type string
                        else:
                            self.var_types[iter_var] = ""  # Type int/bool

                    self.code_res[i][1] = code
                    self.free_register(reg_temp)
        # print(self.var_types)
                    
        # Registres nécessaires
        reg_counter = self.allocate_register()  # compteur de boucle
        reg_len = self.allocate_register()      # longueur de la liste
        reg_temp = self.allocate_register()     # valeur temporaire

        # Label unique pour la boucle
        loop_id = self.loop_counter
        self.loop_counter += 1

        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                # Initialisation du compteur
                code += f"MOV R{reg_counter}, #0\n"

                # Charge la longueur de la liste
                code += f"LDR R{reg_len}, [R{list_reg}, #4]\n"
                code += f"LDR R{reg_len}, [R{reg_len}]\n"

                # Début de la boucle
                code += f"for_loop_{loop_id}\n"
                # Compare le compteur avec la longueur
                code += f"CMP R{reg_counter}, R{reg_len}\n"
                code += f"BGE for_end_{loop_id}\n"

                # Charge l'élément courant dans la variable d'itération
                code += f"LDR R{reg_temp}, [R{list_reg}]\n"  # Adresse de la liste
                code += f"LDR R{reg_temp}, [R{reg_temp}, R{reg_counter}, LSL #2]\n"  # Charge l'élément [compteur]
                reg_var_addr = self.allocate_register()  # Alloue un nouveau registre pour l'adresse de la variable
                code += f"LDR R{reg_var_addr}, =VAR{iter_var}\n"  # Adresse de i
                code += f"STR R{reg_temp}, [R{reg_var_addr}]\n"  # Stocke l'élément dans i
                self.free_register(reg_var_addr)

                self.code_res[i][1] = code

                # Exécute le bloc de la boucle
                bloc = node.children[2]
                # print(bloc)
                for statement in bloc.children:
                    self.visit_statement(statement)

                code = self.code_res[i][1]
                # Incrémente le compteur et reboucle
                code += f"ADD R{reg_counter}, R{reg_counter}, #1\n"
                code += f"B for_loop_{loop_id}\n"

                # Fin de la boucle
                code += f"for_end_{loop_id}\n"
                self.code_res[i][1] = code

        # Libère les registres
        self.free_register(reg_counter)
        self.free_register(reg_len)
        self.free_register(reg_temp)
        self.free_register(list_reg)
        pass


    # ====== Chloé : GESTION DES FONCTIONS & PARAMÈTRES ======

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
        # save_current_function=self.current_function
        # self.current_function=self.lexique[int(node.children[0].value.split(": ")[1])]
        # print(self.current_function)
        func_id=node.children[0].value.split(": ")[1]
        func_name=self.lexique[int(func_id)]
        save_current_function=self.current_function
        self.current_function=func_name
        res=""
        res+="STMFD r13!, {R0-R11,R12,LR} ; sauvegarde des registres\n"
        res+="MOV R12, R13 ; met à jour la base\n"
        self.code_res.append([func_name,res])
        # création des paramètres comme pour les variables
        if len(node.children)==3:
            for param in node.children[1].children:
                num_param=param.value.split(": ")[1]
                
                for i, (fun, code) in enumerate(self.code_res):
                    if fun=="vars":
                        if self.var_types[int(num_param)]==None:
                            self.code_res[i][1]+=f"VAR{num_param} DCD 0\n"
                for p in self.symbol_table[0].identifiants[str(func_id)].parametres:
                    if p[0]==int(num_param) and str(p[1])=="list":
                        self.var_types[int(num_param)]=str(p[1]).upper() + " PARAM"
                    elif p[0]==int(num_param) and str(p[1])=="string":
                        self.var_types[int(num_param)]=str(p[1]).upper() + " PARAM"
                    elif p[0]==int(num_param):
                        self.var_types[int(num_param)]=""
        # appeler les bonnes fcts pour créer le code de la fonction
        if node.children[-1].value=="bloc":
            for child in node.children[-1].children:
                self.visit_statement(child)
        else:
            print(f"erreur : le noeud attendu était bloc mais est : {node.children[-1].value}")
        # type_retour=self.symbol_table[0].identifiants[func_id].type
        # if type_retour==None:
        res="" #le rajoute à la fin du code de la fonction mais inutile si tous les return mis (règle pb si par ex un else avec un return et un if sans)
        res+="MOV R13,R12 ; sort de la fonction (inutile s'il y avait un return)\n"
        res+="LDMFD R13!, {R0-R11,R12,PC} ; sort de la fonction (inutile s'il y avait un return)\n"
        for i, (fun, code) in enumerate(self.code_res):
            if fun==self.current_function:
                self.code_res[i][1]+=res

        self.current_function=save_current_function

        # # self.code_section[self.current_function]=[]
        # # empiler @ retour (qui est dans LR) et ch DYN
        #     # STMFD r13!,{r11,LR}
        # res+="STMFD r13!,{r11,LR}\n"
        # # maj base
        #     # MOV r11,r13
        # res+="MOV r11,r13\n"
        # # empiler ch.STAT (recalculé ds r0)
        #     # STMFD SP!,r0 ou STR r0,[SP,#4]
        # # réserver place pr les variables locales
        #     # SUB r13,r13,#taille_locales
        # # sauvegarder les registres de travail (r4 à r7 par ex)
        #     # STMFD SP!,{r4-r7}
        # res+="STMFD SP!,{r4-r7}\n"
        # self.code_res.append([self.current_function,res])
        # # appeler les instructions de la fonction
        # #restaurer les registres sauvegardés
        #     # LDMFD SP!, {r4-r7}
        # self.code_section[self.current_function].append("LDMFD SP!,{r4-r7}")
        # # dépiler var locales et ch STAT
        #     # MOV r13,r11
        # self.code_section[self.current_function].append("MOV r13,r11")
        # # restaurer ancienne base
        #     # LDMFD r13!,r11 ou STR r11,[SP,#4]
        # self.code_section[self.current_function].append("LDMFD r13!,r11")
        # #retour à l'appelant
        #     # LDMFD r13!,{PC}
        # self.code_section[self.current_function].append("LDMFD r13!,{PC}")
        # self.current_function=save_current_function
        return

    def visit_Call(self, node):
        """Générer le code pour les appels de fonction"""
        # On récupère l'identifiant de la fonction à appeler
        fun_id = int(node.children[0].value.split(": ")[1])
        if self.lexique[fun_id] == "len":
            # Si c'est len, on appelle la fonction visit_len
            return self.visit_len(node)
        elif self.lexique[fun_id] == "list" and self.lexique[int(node.children[1].children[0].children[0].value.split(": ")[1])] == "range":
            # Si c'est list(range(n)), on appelle la fonction visit_list_range
            return self.visit_list_range(node)
        else:
            # Sinon, demerde-toi quoi hein hahahaha
            # raise NotImplementedError("visit_Call not implemented yet")
            func_name=self.lexique[fun_id]
            res=""

            #aller chercher dans la tds le nombre de paramètres et récupérer les noms des paramètres
            parameters=self.symbol_table[0].identifiants[str(fun_id)].parametres
            nb_parameters=len(parameters)
            param=[] #liste des id des param
            for p in parameters:
                param.append(p[0])
            #aller chercher dans la tds s'il y a un return ou pas
            type_retour=self.symbol_table[0].identifiants[str(fun_id)].type
            
            for i, (fun, code) in enumerate(self.code_res):
                if fun==self.current_function:
                    self.code_res[i][1]+=res
            self.stack_Parameters(node.children[1],nb_parameters,param) #lui donner le noeud paramètre
            # ajoute les lignes pour stocker les paramètres
            res=""
            if type_retour!=None:
                res=self.stack_Result(res)
            res+=f"BL {func_name} ; envoie vers le code de la fonction\n"
            result_registers=None
            if type_retour!=None:
                res,result_registers=self.unstack_Result(res) #renvoie les registres ds lesquels sont stockés les résultats et les dépile
            for i, (fun, code) in enumerate(self.code_res):
                if fun==self.current_function:
                    self.code_res[i][1]+=res
            self.unstack_Parameters(nb_parameters,param) #inutile vu qu'on empile pas vraiment ?
            
            # On retourne le registre contenant le résultat
            # On spécifie le type de retour
            if str(type_retour)=="list":
                return f"LIST {result_registers}"
            else:
                return result_registers # renvoie le registre s'il y a un résultat, None sinon



        # JE T TOUT COMMENT PARCE QUE CT PAS FOU <3
        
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
        # self.code_section[self.current_function].append("MOV r14,r15")
        # Branchement au code de l'appelé
            # BL code fct
        # real_name_func=self.lexique[int(node.children[0].value.split(": ")[1])]
        # self.code_section[self.current_function].append(f"BL {real_name_func}")
        # dépile les params
            # ADD r13,r13,#taille_param (pour dépiler suffit de déplacer le sommet de la pile)

        return

    def visit_return(self, node):
        """Générer le code pour les instructions return"""
        # recup la valeur de l'expr à return et donne le registre correspondant
        fun = self.node_value_to_fun(node.children[0].value)
        reg_val = fun(node.children[0])
        if type(reg_val) == str:
            reg_val = int(reg_val.split(" ")[1])
        for i, (fun, code) in enumerate(self.code_res):
                if fun==self.current_function:
                    self.code_res[i][1]+=f"STR R{reg_val}, [R12,#4*14] ; met la valeur de retour à sa place\n"
                    self.code_res[i][1]+="MOV R13,R12 ; permet de sortir de la fonction (return)\n"
                    self.code_res[i][1]+="LDMFD R13!, {R0-R11,R12,PC} ; permet de sortir de la fonction (return)\n"
        self.free_register(reg_val)
        return 

    def stack_Parameters(self, node, nb_parameters, parameters): #parameters = la liste des noms des paramètres
        """Empiler les paramètres de fonction"""
        # on empile pas vraiment, juste on associe les valeurs aux VAR correspondants
        for i in range(nb_parameters):
            child=node.children[i]
            id_param=parameters[i]
            fun = self.node_value_to_fun(child.value)
            reg_val = fun(child)
            reg_temp=self.allocate_register()
            if type(reg_val) == str:
                reg_val = int(reg_val.split(" ")[1])
            for j, (fun, code) in enumerate(self.code_res):
                if fun==self.current_function:
                    self.code_res[j][1]+=f"LDR R{reg_temp}, =VAR{id_param} ; (paramètre)\n"
                    # empile les param dans leur état avant dans la pile pour pouvoir y revenir à la fin récursif
                    self.code_res[j][1]+=f"SUB R13, R13, #4\n" #place param
                    reg_ancienne_val=self.allocate_register()
                    self.code_res[j][1]+=f"LDR R{reg_ancienne_val}, [R{reg_temp}]\n"
                    self.code_res[j][1]+=f"STR R{reg_ancienne_val}, [R13]\n"
                    self.free_register(reg_ancienne_val)

                    #met à jour avec les nouvelles valeurs
                    self.code_res[j][1]+=f"STR R{reg_val}, [R{reg_temp}] ; (paramètre)\n"
            
            self.free_register(reg_val)
            self.free_register(reg_temp)
        return

    def unstack_Parameters(self,nb_parameters,parameters):
        """Dépiler les paramètres de fonction"""
        for i in range(nb_parameters-1,-1,-1):
            id_param=parameters[i]
            reg_temp=self.allocate_register()
            reg_val=self.allocate_register()
            for i, (fun, code) in enumerate(self.code_res):
                if fun==self.current_function:
                    self.code_res[i][1]+=f"LDR R{reg_temp}, =VAR{id_param} ; (paramètre)\n"
                    self.code_res[i][1]+=f"LDR R{reg_val}, [R13] ; (paramètre)\n"
                    self.code_res[i][1]+=f"ADD R13, R13, #4 ; (paramètre)\n"
                    self.code_res[i][1]+=f"STR R{reg_val}, [R{reg_temp}] ; (paramètre)\n"
            self.free_register(reg_temp)
            self.free_register(reg_val)
        return

    def stack_Result(self,res):
        """Laisse la place pour les valeurs de retour"""
        #pour l'instant considère qu'il y a un unique résultat
        res+="SUB r13,r13,#4 ; laisse une place pour le résultat\n"
        return res
    
    def unstack_Result(self,res):
        """dépile les résultats (doivent avoir été récupérés avant)"""
        #pour l'instant considère qu'il y a un unique résultat (pas plus pas moins)
        #doit permettre de mettre les résultats dans des registres qu'on renvoie
        result_register=self.allocate_register()
        res+=f"LDR R{result_register}, [r13] ; récupère la valeur résultat dans un registre libre\n" # récupère la valeur résultat (faut trouver dans quel registre elle est)
        res+="ADD R13, R13, #4 ; dépile le résultat\n" #dépile le résultat
        return res,result_register

    # ====== Victor Hugo : VARIABLES & GESTION MÉMOIRE ======
    def visit_len(self, node):
        """Code pour la fonction len"""     
        
        fun = self.node_value_to_fun(node.children[1].children[0].value)
        reg_val = fun(node.children[1].children[0])
        if type(reg_val) == str:
            reg_val = int(reg_val.split(" ")[1])
        else:
            raise ValueError("len() only works with lists or strings")
        
        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                code += f"LDR R{reg_val}, [R{reg_val}, #4]\n"
                code += f"LDR R{reg_val}, [R{reg_val}]\n" # Charger la longueur de la liste
                self.code_res[i][1] = code
        
        return reg_val # On renvoie le registre contenant la longueur de la liste
    
    def visit_list_element(self, node):
        """Code pour accéder à un élément d'une liste"""
        # On récupère un registre avec l'adresse de la liste
        fun = self.node_value_to_fun(node.children[0].value)
        reg_val = fun(node.children[0])
        
        # On récupère toutes les indexations
        index_list = []
        for child in node.children[1:]:
            index_list.append(int(child.children[0].value.split(": ")[1]))
        
        if type(reg_val) == str and "LIST" in reg_val:
            reg_val = int(reg_val.split(" ")[1])
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    # On charge l'adresse de la liste
                    code += f"LDR R{reg_val}, [R{reg_val}]\n"
                    
                    for index in index_list:
                        # On charge l'élément à l'index donné
                        code += f"LDR R{reg_val}, [R{reg_val}, #{index*4}]\n"
                    
                    self.code_res[i][1] = code
        else:
            raise ValueError("list_element() only works with lists")
        
        return reg_val # On renvoie le registre contenant l'adresse de la liste   
    
    def visit_list_range(self, node):
        """Code pour el famoso list(range), putain pourquoi c'est pas range(list)"""
        n = int(node.children[1].children[0].children[1].children[0].children[0].value.split(": ")[1])
        
        # On prend un nouveau numéro de liste
        num_list = self.list_counter
        self.list_counter += 1
        
        # On s'alloue un registre libre
        reg_return = self.allocate_register()
        
        # On génère le code pour créer la liste
        for i, (fun, code) in enumerate(self.code_res):
            if fun == "vars":
                # On génère le code pour créer la liste
                code += f"LIST{num_list} DCD " + str(list(range(n)))[1:-1] + "\n" # Initialiser la liste
                code += f"LIST{num_list}LEN DCD {n}, " + "0, "*(n-1) + "0\n" # Initialiser la longueur de la liste
                code += f"LIST{num_list}INIT DCD LIST{num_list}, LIST{num_list}LEN\n" # Initialiser la liste
                self.code_res[i][1] = code
                
            if fun == self.current_function:
                # On génère le code pour charger l'adresse de la liste
                code += f"LDR R{reg_return}, =LIST{num_list}INIT\n"
                self.code_res[i][1] = code
                
        return f"LIST {reg_return}" # On renvoie le registre contenant l'adresse de la liste et le numéro de la liste
    
    def visit_set(self, node):
        """Générer le code pour l'affectation de variables"""
        # On appelle visit récursivement pour évaluer la valeur à affecter
        fun = self.node_value_to_fun(node.children[1].value)
        reg_val = fun(node.children[1])
        
        # On récupère l'id de la variable à affecter
        if "list_element" in node.children[0].value:     
            index_list = []
            for i, child in enumerate(node.children[0].children):
                if i == 0:
                    var = int(child.value.split(": ")[1])
                else:
                    index_list.append(int(child.children[0].value.split(": ")[1]))
        else:
            var = int(node.children[0].value.split(": ")[1])
            index_list = None
        
        # On s'alloue un registre libre
        reg_var = self.allocate_register()
        
        # On vérifie si la variable a déjà été déclarée
        if self.var_types[var] is None:
            to_declare = True
        else:
            to_declare = False
            
                    
        if type(reg_val) == str:
            
            if index_list is None:
                self.var_types[var] = reg_val
            
            reg_val = int(reg_val.split(" ")[1])
            
            for i, (fun, code) in enumerate(self.code_res):
                if index_list is None :
                    if fun == "vars" and to_declare:
                        # On génère le code d'affectation
                        # Pas besoin de réaffecter les valeurs de la liste
                        # On peut juste faire un alias
                        code += f"VAR{var} DCD 0\n"
                        self.code_res[i][1] = code
                    if fun == self.current_function:
                        # On génère le code d'affectation
                        code += f"LDR R{reg_var}, =VAR{var}\n" # Charger l'adresse de la variable
                        code += f"STR R{reg_val}, [R{reg_var}]\n" # Stocker la valeur dans la variable
                        self.code_res[i][1] = code
                elif len(index_list) == 1:
                    if fun == self.current_function:
                        reg_temp = self.allocate_register()
                        code += f"LDR R{reg_var}, =VAR{var}\n" # Charger l'adresse de la variable
                        code += f"ADR R{reg_temp}, {reg_val}\n" # Charger l'adresse de la nouvelle sous liste
                        if index_list[0] == 0:
                            code += f"STR R{reg_temp}, [R{reg_var}]\n"
                        else:
                            code += f"STR R{reg_temp}, [R{reg_var}, #{index_list[-1]*4}]\n"
                        self.free_register(reg_temp) # Libérer le registre temporaire
                        self.code_res[i][1] = code
                else:
                    if fun == self.current_function:
                        reg_temp = self.allocate_register()
                        reg_temp_val = self.allocate_register()
                        code += f"LDR R{reg_var}, =VAR{var}\n" # Charger l'adresse de la variable
                        code += f"ADR R{reg_temp_val}, {reg_val}\n" # Charger l'adresse de la nouvelle sous liste
                        for index in index_list[:-1]:
                            # Pour chaque niveau on récupère l'adresse de la bonne sous liste
                            if index == 0:
                                code += f"LDR R{reg_temp}, [R{reg_var}]\n"
                            else:
                                code += f"LDR R{reg_temp}, [R{reg_var}, #{index*4}]\n"
                        # On stocke la valeur au bon index
                        if index_list[-1] == 0:
                            code += f"STR R{reg_temp_val}, [R{reg_temp}]\n"
                        else:
                            code += f"STR R{reg_temp_val}, [R{reg_temp}, #{index_list[-1]*4}]\n"
                        self.free_register(reg_temp) # Libérer le registre temporaire
                        self.free_register(reg_temp_val) # Libérer le registre temporaire
                        self.code_res[i][1] = code
                    
                    
            # CA C UN CODE POUR DUPPLIQUER UNE LISTE QUI SERT PAS
            # MAIS IL EST SI BEAU QUE JE LE LAISSE
            # nb_list = int(reg_val.split("LIST")[1].split("_")[0])
            # length_list = int(reg_val.split("LIST")[1].split("_")[1])
            # reg_val = self.allocate_register()
            # reg_len = self.allocate_register()
            # reg_counter = self.allocate_register()
            # reg_index = self.allocate_register()
            # reg_temp = self.allocate_register()
            
            # for i, (fun, code) in enumerate(self.code_res):
            #     if fun == self.current_function:
            #         # On génère le code d'affectation
            #         code += f"ADR R{reg_var}, VAR{var}\n" # Charger l'adresse de la variable
            #         code += f"ADR R{reg_val}, LIST{nb_list}\n" # Charger l'adresse de la liste
            #         code += f"ADR R{reg_len}, LIST{nb_list}LEN\n" # Charger la longueur de la liste
            #         code += f"LDR R{reg_len}, [R{reg_len}]\n" # Charger la longueur de la liste
            #         code += f"MOV R{reg_counter}, #0\n" # Initialiser le compteur à 0
            #         code += f"COPY_LOOP_{nb_list}\n" # Début de la boucle
            #         code += f"CMP R{reg_counter}, R{reg_len}\n" # Comparer le compteur à la longueur de la liste
            #         code += f"BEQ END_COPY_LOOP_{nb_list}\n" # Si l'index == longueur, sortir de la boucle
            #         code += f"LSL R{reg_index}, R{reg_counter}, #2\n" # Multiplier le compteur par 4 (taille d'un entier)
            #         code += f"LDR R{reg_temp}, [R{reg_val}, R{reg_index}]\n" # Charger la valeur de la liste dans un registre temporaire
            #         code += f"STR R{reg_temp}, [R{reg_var}, R{reg_index}]\n" # Stocker la valeur dans la variable
            #         code += f"ADD R{reg_counter}, R{reg_counter}, #1\n" # Incrémenter le compteur
            #         code += f"B COPY_LOOP_{nb_list}\n" # Retourner au début de la boucle
            #         code += f"END_COPY_LOOP_{nb_list}\n" # Fin de la boucle
            #         self.code_res[i][1] = code
            #     if fun == "vars":
            #         code += f"VAR{var} DCD {"0, "*(length_list-1)} 0\n"
            #         code += f"VAR{var}LEN DCD {length_list}\n"
            #         self.code_res[i][1] = code
            # self.free_register(reg_var)
            # self.free_register(reg_val)
            # self.free_register(reg_len)
            # self.free_register(reg_counter)
            # self.free_register(reg_index)
            # self.free_register(reg_temp)
            
        else:
            
            if index_list is None:
                self.var_types[var] = "" # C'est un int (ou bool c pareil)
            
            # On génère le code d'affectation
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    # On génère le code d'affectation
                    
                    # Dans ce cas là on modifie une valeur pas dans une liste donc facile
                    if index_list is None:
                        code += f"LDR R{reg_var}, =VAR{var}\n" # Charger l'adresse de la variable
                        code += f"STR R{reg_val}, [R{reg_var}]\n" # Stocker la valeur dans la variable
                        
                        
                    # Si c'est juste l'index direct d'une liste ça passe
                    elif len(index_list) == 1:
                        reg_temp = self.allocate_register()
                        code += f"LDR R{reg_var}, =VAR{var}\n"
                        code += f"LDR R{reg_temp}, [R{reg_var}]\n" # Charger l'adresse de la liste init
                        code += f"LDR R{reg_temp}, [R{reg_temp}]\n" # Charger l'adresse de la liste
                        code += f"STR R{reg_val}, [R{reg_temp}, #{index_list[0]*4}]\n"
                        self.free_register(reg_temp) # Libérer le registre temporaire
                            
                            
                    # Et là un code infernal pour gérer les listes de listes de listes de listes de listes ....
                    else:
                        reg_temp_list = self.allocate_register() # Registre temporaire pour stocker l'adresse de la liste
                        code += f"LDR R{reg_var}, =VAR{var}\n" # Charger l'adresse de la variable
                        code += f"LDR R{reg_temp_list}, [R{reg_var}]\n" # Charger l'adresse de la liste init
                        code += f"LDR R{reg_temp_list}, [R{reg_temp_list}]\n" # Charger l'adresse de la liste
                        reg_temp = self.allocate_register() # Registre temporaire pour stocker les sous listes
                        for index in index_list[:-1]:
                            # Pour chaque niveau on récupère l'adresse de la bonne sous liste
                            code += f"LDR R{reg_temp_list}, [R{reg_temp_list}, #{index*4}]\n"
                        # On stocke la valeur au bon index
                        code += f"STR R{reg_val}, [R{reg_temp_list}, #{index_list[-1]*4}]\n"
                        self.free_register(reg_temp_list) # Libérer le registre temporaire
                        self.free_register(reg_temp) # Libérer le registre temporaire
                        
                        
                    # On ajoute tout ça au code
                    self.code_res[i][1] = code
                
                if index_list is None and fun == "vars" and to_declare:
                    code += f"VAR{var} DCD 0\n"
                    self.code_res[i][1] = code
                    
        self.free_register(reg_val)
        self.free_register(reg_var)

    def visit_List(self, node):
        """Générer le code pour les opérations sur les listes"""
        # On prend une valeur pour la liste
        num_list = self.list_counter
        self.list_counter += 1
        
        # On alloue un registre libre pour stocker la liste
        reg_list = self.allocate_register()
        reg_list_len = self.allocate_register()
        reg_temp = self.allocate_register()
        
        # On garde en mémoire la valeur à mettre dans le DCD de la liste
        dcd_val = ""
        dcd_len_val = f"{len(node.children)}, "
        
        for i, child in enumerate(node.children):
            fun = self.node_value_to_fun(child.value)
            reg = fun(child)
            if type(reg) == str and "LIST" in reg:
                is_sublist = True
                reg = int(reg.split(" ")[1])
            else:
                is_sublist = False
            dcd_val += f"0, "
            dcd_len_val += f"0, "
            for j, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    # On génère le code d'affectation
                    if is_sublist:
                        if i==0:
                            code += f"LDR R{reg_list}, =LIST{num_list}\n" # Charger l'adresse de la liste
                            code += f"LDR R{reg_list_len}, =LIST{num_list}LEN\n" # Charger la longueur de la liste
                            code += f"LDR R{reg_temp}, [R{reg}]\n"
                            code += f"STR R{reg_temp}, [R{reg_list}]\n"
                            code += f"LDR R{reg_temp}, [R{reg}, #4]\n"
                            code += f"STR R{reg_temp}, [R{reg_list_len}, #4]\n"
                        else:
                            code += f"LDR R{reg_temp}, [R{reg}]\n"
                            code += f"STR R{reg_temp}, [R{reg_list}, #{i*4}]\n"
                            code += f"LDR R{reg_temp}, [R{reg}, #4]\n"
                            code += f"STR R{reg_temp}, [R{reg_list_len}, #{(i+1)*4}]\n"
                    else:
                        if i==0:
                            code += f"LDR R{reg_list}, =LIST{num_list}\n" # Charger l'adresse de la liste
                            code += f"LDR R{reg_list_len}, =LIST{num_list}LEN\n" # Charger la longueur de la liste
                            code += f"STR R{reg}, [R{reg_list}]\n"
                        else:
                            code += f"STR R{reg}, [R{reg_list}, #{i*4}]\n"
                    self.code_res[j][1] = code
            self.free_register(reg)
              
        for i, (fun, code) in enumerate(self.code_res):          
            if fun == "vars":
                if dcd_val == "":
                    dcd_val = "0, "
                    dcd_len_val = "0, "
                code += f"LIST{num_list} DCD {dcd_val[:-2]}\n"
                code += f"LIST{num_list}LEN DCD {dcd_len_val[:-2]}\n"
                code += f"LIST{num_list}INIT DCD LIST{num_list}, LIST{num_list}LEN\n"
                self.code_res[i][1] = code
        
        # On libère le registre utilisé pour la liste
        self.free_register(reg_list)
        self.free_register(reg_list_len)
        self.free_register(reg_temp)
        
        # On renvoie une valeur speciale pour indiquer que c'est une liste
        # return f"LIST{num_list}"
        # On peut potentiellement renvoyer la longueur si besoin
        # mais ça va faire de la merde dans les fonctions qui apppellent déjà cette fonction
        # /!\ c'est plus chiant de gérer les listes que les variables simples
        # PAS BESOIN DE FAIRE DE COPIE DE CETTE LISTE, ON PEUT JUSTE FAIRE UN ALIAS AVEC EQU
        
        # A la place on renvoie un registre où il y a l'adresse de la liste (init)
        reg_return = self.allocate_register()
        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                code += f"LDR R{reg_return}, =LIST{num_list}INIT\n"
                self.code_res[i][1] = code
        # On renvoie une valeur spéciale pour indiquer que c'est une liste
        return f"LIST {reg_return}"
        
        
        
    def visit_String(self, node):
        """Gérer les constantes string"""
        # On récupère la valeur string à partir du nœud
        str_val = self.lexique[int(node.children[0].value.split(": ")[1])][1:-1] # faut retirer les guillemets
                
        # Ajoute le null-terminator
        b = bytearray(str_val.encode("ascii") + b'\x00')
        
        # Complète à un multiple de 4
        while len(b) % 4 != 0:
            b.append(0)
        
        # Regroupe par blocs de 4 octets
        dcd_values = []
        for i in range(0, len(b), 4):
            word = b[i:i+4]
            # Little-endian: le 1er octet est le LSB
            value = int.from_bytes(word, byteorder='little')
            dcd_values.append(f"0x{value:08X}")
        
        # On écrit le code
        # On prend un nouveau numéro de chaîne
        num_string = self.string_counter
        self.string_counter += 1
        
        # On s'alloue un registre libre
        reg_string = self.allocate_register()
        
        for i, (fun, code) in enumerate(self.code_res):
            if fun == "vars":
                code += f"STRING{num_string} DCD " + ", ".join(dcd_values) + "\n"
                code += f"STRING{num_string}LEN DCD {len(str_val)}\n"
                code += f"STRING{num_string}INIT DCD STRING{num_string}, STRING{num_string}LEN\n"
                self.code_res[i][1] = code
                
            if fun == self.current_function:
                # On génère le code pour charger l'adresse de la chaîne
                code += f"LDR R{reg_string}, =STRING{num_string}INIT\n"
                self.code_res[i][1] = code
        
        # On renvoie une valeur spéciale pour indiquer que c'est une chaîne
        return f"STRING {reg_string}"
        

    def visit_Integer(self, node):
        """Gérer les constantes entières"""
        # On récupère la valeur entière à partir du nœud
        int_val = node.children[0].value.split(": ")[1]
        # On alloue un registre libre pour stocker la valeur entière
        reg_val = self.allocate_register()
        
        # On ajoute le code
        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                # Charger la valeur entière dans le registre
                code += f"MOV R{reg_val}, #{int_val}\n"
                self.code_res[i][1] = code
                
        # On renvoie le registre contenant la valeur entière
        return reg_val
    
    def visit_Neg(self, node):
        """Gérer les opérations de négation"""
        # On récupère la valeur entière à partir du nœud
        int_val = node.children[0].children[0].value.split(": ")[1]
        # On alloue un registre libre pour stocker la valeur entière
        reg_val = self.allocate_register()
        
        # On ajoute le code
        for i, (fun, code) in enumerate(self.code_res):
            if fun == self.current_function:
                # Charger la valeur entière dans le registre
                code += f"MOV R{reg_val}, #-{int_val}\n"
                self.code_res[i][1] = code
                
        # On renvoie le registre contenant la valeur entière
        return reg_val
    
    def visit_Ident(self, node):
        """Gérer les ident"""        
        # On récupère l'id de la variable à partir du nœud
        var = int(node.value.split(": ")[1])
        
        if self.var_types[var] == "":
            # On alloue un registre libre pour stocker la valeur de l'ident
            reg_val = self.allocate_register()
            # On charge en mémoire la valeur de la variable
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    # Charger l'adresse de la variable
                    code += f"LDR R{reg_val}, =VAR{var}\n"
                    # Charger la valeur de la variable dans le registre
                    code += f"LDR R{reg_val}, [R{reg_val}]\n"
                    self.code_res[i][1] = code
            
            # On renvoie le registre contenant la valeur de l'ident
            return reg_val
        elif self.var_types[var] == None:
            raise Exception(f"Variable {var} non initialisée")
        elif self.var_types[var] == "LIST PARAM":
            # C'est une liste ou une string
            # Donc on renvoie une valeur spéciale pour indiquer que c'est une liste ou une string
            # A la place on renvoie un registre où il y a l'adresse de la liste (init)
            reg_return = self.allocate_register()
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    code += f"LDR R{reg_return}, =VAR{var}\n"
                    code += f"LDR R{reg_return}, [R{reg_return}]\n" # Charger l'adresse de la variable
                    self.code_res[i][1] = code
            # On renvoie une valeur spéciale pour indiquer que c'est une liste
            return f"LIST {reg_return}"
        elif "LIST" in self.var_types[var]:
            # On s'alloue un registre libre
            reg_val = self.allocate_register()
            # On charge le contenu de VAR{var} dans un registre
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    # Charger l'adresse de la variable
                    code += f"LDR R{reg_val}, =VAR{var}\n"
                    # Charger la valeur de la variable dans le registre
                    code += f"LDR R{reg_val}, [R{reg_val}]\n"
                    self.code_res[i][1] = code
            # On renvoie une valeur spéciale pour indiquer que c'est une liste
            return f"LIST {reg_val}"
        elif self.var_types[var] == "STRING PARAM":
            # C'est une liste ou une string
            # Donc on renvoie une valeur spéciale pour indiquer que c'est une liste ou une string
            # A la place on renvoie un registre où il y a l'adresse de la liste (init)
            reg_return = self.allocate_register()
            for i, (fun, code) in enumerate(self.code_res):
                if fun == self.current_function:
                    code += f"LDR R{reg_return}, =VAR{var}\n"
                    code += f"LDR R{reg_return}, [R{reg_return}]\n" # Charger l'adresse de la variable
                    self.code_res[i][1] = code
            # On renvoie une valeur spéciale pour indiquer que c'est une liste
            return f"STRING {reg_return}"
        else:
            raise NotImplementedError(f"Type de variable non géré : {self.var_types[var]}")
            
    # ====== FONCTIONS UTILITAIRES (PARTAGÉES) ======
    # def get_new_label(self):
    #     """Générer une nouvelle étiquette unique"""
    #     self.label_counter += 1
    #     return f'.L{self.label_counter}'

    def allocate_register(self):
        """Allouer un registre libre

        Raises:
            Exception: Aucun registre libre disponible

        Returns:
            int: le numéro du registre alloué
        """
        for i in range(len(self.registers)):
            if not self.registers[i]:
                self.registers[i] = True
                return i
        raise Exception("Aucun registre libre disponible")

    def free_register(self, reg):
        """Libérer un registre

        Args:
            reg (int): le numéro du registre à libérer
        """
        self.registers[reg] = False
        

    # def visit(self, node):
    #     """Pattern visiteur pour parcourir l'AST"""
    #     method_name = f'visit_{node.value}'
    #     visitor = getattr(self, method_name, self.generic_visit)
    #     return visitor(node)

    # def generic_visit(self, node):
    #     """Méthode générique pour les nœuds sans visiteur spécifique"""
    #     pass
    
    def node_value_to_fun(self, v:str):
        """Convertit la valeur d'un nœud en fonction        
        v : \n
        return : la valeur correspondant à la clé
        """
        # A VERIFIER LES CLEFS DU DICO
        fun_map = {
            "Add": self.visit_Add,
            "Sub": self.visit_Sub,
            "Mult": self.visit_Mult,
            "Div": self.visit_Div,
            "Modulo": self.visit_Modulo,
            "If": self.visit_If,
            "Equal": self.visit_Equal,
            # "Not Equal": self.visit_Not_Equal, cas à part à cause du conflit avec equal
            "GT": self.visit_GT,
            #"GTE": self.visit_GTE,
            "LT": self.visit_LT,
            #"LTE": self.visit_LTE,
            "For": self.visit_For,
            "And": self.visit_And,
            "Or": self.visit_Or,
            "Not": self.visit_Not,
            "def": self.visit_def,
            "Call": self.visit_Call,
            "return": self.visit_return,
            # "Parameters": self.visit_Parameters,
            "set": self.visit_set,
            "Integer": self.visit_Integer,
            "String": self.visit_String,
            "List": self.visit_List,
            "Ident": self.visit_Ident,
            "True": self.visit_Bool_True,
            "False": self.visit_Bool_False,
            "NEG": self.visit_Neg,
            "list_element": self.visit_list_element,
        }
        # Cas à part pour "Not Equal" car il y a un conflit avec "Equal"
        if "Not Equal" in v:
            return self.visit_Not_Equal
        
        if "GTE" in v:
            return self.visit_GTE
        
        if "LTE" in v:
            return self.visit_LTE
        
        # Cas normal
        for key, value in fun_map.items():
            if key in v:
                return value
            
        # Si la clé n'est pas trouvée, on lève une exception
        raise Exception(f"Fonction non reconnue : {v}")
