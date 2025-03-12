from Node import Node

class Parser:
    
    table_tokens = {
        '\n': 0,
        'def': 1,
        '(': 2,
        ')': 3,
        ',': 4,
        ':': 5,
        'return': 6,
        'print': 7,
        'not': 8,
        '[': 9,
        ']': 10,
        '=': 11,
        'if': 12,
        'else': 13,
        'for': 14,
        '+': 15,
        '-': 16,
        '*': 17,
        '//': 18,
        '%': 19,
        '<': 20,
        '>': 21,
        '<=': 22,
        '>=': 23,
        '!=': 24,
        '==': 25,
        'and': 26,
        'or': 27,
        'True': 28,
        'False': 29,
        'None': 30,
        'in' : 37
    }
    
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.res = None
        self.erreur = False
        self.line_number = 1
        
    def avance(self):
        if self.current < len(self.tokens)-1:
            self.current += 1
            
    def avance_newline(self):
        while self.tokens[self.current] not in [0, 36]:
            self.avance()
    
    def Ana_file(self):
        # if not self.erreur:
        # TODO : gérer l'erreur ? l'erreur est gérée dans le prog principal ou ici ?
        self.res = Node("file")
        if self.tokens[self.current]==0:
            self.res.add_children(self.Ana_terminal(0))
        self.res.add_children(self.Ana_def())
        self.res.add_children(self.Ana_stmt())
        node_stmts = self.Ana_stmts()
        # Si on est pas au EOF, on a une erreur, il faut continuer à parser jusqu'à la fin
        while self.tokens[self.current] != 36:
            self.avance_newline() # On avance jusqu'au newline parce qu'il y a une erreur
            self.Ana_terminal(0) # On consomme le newline
            self.Ana_terminal(32) # On consomme le end s'il y en a un
            new_stmts = self.Ana_stmts()
            if new_stmts.children[0].value == "epsilon":
                new_stmts.children[0].value = "ERREUR"
            node_parcours = node_stmts
            continuer = True
            while continuer:
                if node_parcours.children[0].value == "epsilon":
                    node_parcours.children[0].value = "ERREUR" # On met ERREUR pour pas avoir de epsilon au milieu des stmts
                # On ajoute les stmts qu'on trouve au bon endroit
                if len(node_parcours.children) == 1:
                    node_parcours.add_children(new_stmts)
                    continuer = False
                else:
                    node_parcours = node_parcours.children[1]
        self.res.add_children(node_stmts)
        self.res.add_children(self.Ana_terminal(36))
        
        # A la fin, on regarde s'il y a une node ERREUR et s'il y a on met self.erreur à True
        # Comme ça on passe pas à Abstract si on a une erreur
        self.erreur = test_erreur(self.res)
        return
        
    def Ana_def(self) :
        if self.tokens[self.current]==1:
            c1=self.Ana_terminal(1)
            c2=self.Ana_terminal(35)
            if self.erreur:
                print(f"ERREUR : La fonction à la ligne {self.line_number} n'a pas de nom.")
            c3=self.Ana_terminal(2)
            c4=self.Ana_P()
            c5=self.Ana_terminal(3)
            if c5.value == "ERREUR" and c2.value!="ERREUR":
                print(f"ERREUR : Il manque la parenthèse fermante dans les paramètres de la fonction à la ligne {self.line_number}.")
            c6=self.Ana_terminal(5)
            if (c6.value=="ERREUR" and c2.value!="ERREUR"):
                print(f"ERREUR : Il manque les deux points à la ligne {self.line_number}.")
            if self.erreur and 'ERREUR' in c6.value:
                c7=self.Ana_suite(erreur=True)
            else:
                self.erreur = False
                c7=self.Ana_suite()
            c8=self.Ana_def()
            n=Node("<def>")
            n.add_children(c1)
            n.add_children(c2)
            n.add_children(c3)
            n.add_children(c4)
            n.add_children(c5)
            n.add_children(c6)
            n.add_children(c7)
            n.add_children(c8)
            return n
        else:
            n=Node("<def>")
            n.add_children(Node("epsilon"))
            return n

    
    def Ana_P(self) : # Sylvie
        """ P   :   <ident>, P (regle n° 5)
	            |	^ (regle n° 6)
        """
        if not self.erreur:
            if (type(self.tokens[self.current])==tuple) and (self.tokens[self.current][0] == 35) : # ident -> tuple (35, id_ident)
                node5 = Node("<P>")
                node5.add_children(self.Ana_terminal(35))
                node5.add_children(self.Ana_terminal(4))
                node5.add_children(self.Ana_P())
                if self.erreur == True : # erreur true pdt enfants
                    print(f"ERREUR : Il manque une virgule dans les paramètres de la fonction à la ligne {self.line_number}.")
                    return Node("ERREUR")
                return  node5
            else : # epsilon
                nodeEpsilon = Node("epsilon")
                return nodeEpsilon
            return
    
    def Ana_suite(self, erreur=False):
        if erreur:
            self.avance_newline()
            if self.tokens[self.current] == 36:
                # On est au bout du fichier
                return Node("ERREUR")
            elif self.tokens[self.current+1] == 31: # 31 pour begin
                # On est à la règle 8
                node_res = Node("suite")
                node_res.add_children(self.Ana_terminal(0)) # newline
                node_begin = self.Ana_terminal(31)
                if node_begin.value == "ERREUR":
                    print(f"ERREUR : Il manque un bloc indenté à la ligne {self.line_number}.")
                    return Node("ERREUR")
                node_res.add_children(node_begin)
                node_res.add_children(self.Ana_stmt())
                node_stmts = self.Ana_stmts()
                # Si on est pas au end, on a une erreur, il faut continuer à parser jusqu'à la fin du bloc
                while self.tokens[self.current] != 32:
                    self.avance_newline() # On avance jusqu'au newline parce qu'il y a une erreur
                    self.Ana_terminal(0) # On consomme le newline
                    if self.tokens[self.current] in [32,36]:
                        break # On est arrivé au bout du bloc
                    new_stmts = self.Ana_stmts()
                    if new_stmts.children[0].value == "epsilon":
                        new_stmts.children[0].value = "ERREUR"
                    node_parcours = node_stmts
                    continuer = True
                    while continuer:
                        if node_parcours.children[0].value == "epsilon":
                            node_parcours.children[0].value = "ERREUR" # On met ERREUR pour pas avoir de epsilon au milieu des stmts
                        # On ajoute les stmts qu'on trouve au bon endroit
                        if len(node_parcours.children) == 1:
                            node_parcours.add_children(new_stmts)
                            continuer = False
                        else:
                            node_parcours = node_parcours.children[1]
                node_res.add_children(node_stmts)
                node_res.add_children(self.Ana_terminal(32)) # end
            else:
                # On est à la règle 7
                node_res = Node("suite")
                node_res.add_children(Node("ERREUR")) # Il y a pas de print parce que ça doit être une erreur qui est gérer au-dessus 
                node_res.add_children(self.Ana_terminal(0)) # newline
            return node_res
        else:
            node_newline = self.Ana_terminal(0)
            if self.erreur:
                self.erreur = False
                node_simple_stmt = self.Ana_simple_stmt()
                if self.erreur:
                    # Erreur
                    # Ce message d'erreur est fait plus haut dans le code donc pas besoin d'en afficher ici
                    return Node("ERREUR")
                else:
                    # Règle 7
                    node_res = Node("suite")
                    node_res.add_children(node_simple_stmt)
                    node_res.add_children(self.Ana_terminal(0))
                    return node_res
            else:
                # Règle 8
                node_res = Node("suite")
                node_res.add_children(node_newline)
                node_begin = self.Ana_terminal(31)
                if node_begin.value == "ERREUR":
                    print(f"ERREUR : Il manque un bloc indenté à la ligne {self.line_number}.")
                    return Node("ERREUR")
                node_res.add_children(node_begin)
                if self.erreur:
                    print(f"ERREUR : Il manque un bloc indenté à la ligne {self.line_number}.")
                node_res.add_children(self.Ana_stmt())
                node_stmts = self.Ana_stmts()
                # Si on est pas au end, on a une erreur, il faut continuer à parser jusqu'à la fin du bloc
                while self.tokens[self.current] != 32:
                    self.avance_newline() # On avance jusqu'au newline parce qu'il y a une erreur
                    self.Ana_terminal(0) # On consomme le newline
                    if self.tokens[self.current] in [32,36]:
                        break # On est arrivé au bout du bloc
                    new_stmts = self.Ana_stmts()
                    if new_stmts.children[0].value == "epsilon":
                        new_stmts.children[0].value = "ERREUR"
                    node_parcours = node_stmts
                    continuer = True
                    while continuer:
                        if node_parcours.children[0].value == "epsilon":
                            node_parcours.children[0].value = "ERREUR" # On met ERREUR pour pas avoir de epsilon au milieu des stmts
                        # On ajoute les stmts qu'on trouve au bon endroit
                        if len(node_parcours.children) == 1:
                            node_parcours.add_children(new_stmts)
                            continuer = False
                        else:
                            node_parcours = node_parcours.children[1]
                node_res.add_children(node_stmts)
                node_res.add_children(self.Ana_terminal(32)) # end
                if self.erreur:
                    return Node("ERREUR")
                return node_res
    
    def Ana_simple_stmt(self) :
        if self.tokens[self.current]==6: # return
            c1=self.Ana_terminal(6)
            c2=self.Ana_expr_or()
            n=Node("simple_stmt")
            n.add_children(c1)
            n.add_children(c2)
            return n
        elif type(self.tokens[self.current])==tuple and self.tokens[self.current][0]==35 and self.tokens[self.current+1]==11: # ident =
            c1=self.Ana_terminal(35)
            c2=self.Ana_terminal(11)
            c3=self.Ana_expr_or()
            n=Node("simple_stmt")
            n.add_children(c1)
            n.add_children(c2)
            n.add_children(c3)
            return n
        elif self.tokens[self.current]==7: # print
            c1=self.Ana_terminal(7)
            c2=self.Ana_terminal(2)
            c3=self.Ana_expr_or()
            c4=self.Ana_terminal(3)
            n=Node("simple_stmt")
            n.add_children(c1)
            n.add_children(c2)
            n.add_children(c3)
            n.add_children(c4)
            return n
        else:
            c1=self.Ana_expr_or()
            c2=self.Ana_A()
            if self.erreur:
                # Faut pas faire le message d'erreur d'ici parce qu'on sait pas identifier l'erreur
                return Node("ERREUR")
            else:
                n=Node("simple_stmt")
                n.add_children(c1)
                n.add_children(c2)
                return n
    
    def Ana_X(self) :
        if not self.erreur:
            c1=self.Ana_expr_or()
            if self.erreur:
                self.erreur=False
                n=Node("X")
                n.add_children(Node("epsilon"))
                return n
            else:
                c2=self.Ana_terminal(4)
                if self.erreur:
                    print(f"ERREUR : Il manque une virgule à la ligne {self.line_number}.")
                c3=self.Ana_X()
                n=Node("X")
                n.add_children(c1)
                n.add_children(c2)
                n.add_children(c3)
                return n
    
    def Ana_A(self):
        if not self.erreur:
            if self.tokens[self.current]==11:
                n=Node("A")
                n.add_children(self.Ana_terminal(11))
                n.add_children(self.Ana_expr_or())
                return n
            else:
                n=Node("A")
                n.add_children(Node("epsilon"))
                return n

    # def Ana_A(self) : # sylvie
    #     """ A 	:   [<expr_or>]=<expr_or> (15)
    #             | 	^ (16)
    #     """
    #     if not self.erreur:
    #         if self.tokens[self.current] == 9 : 
    #             node115 = Node("<A>")
    #             node115.add_children(self.Ana_terminal(9)) # [
    #             node115.add_children(self.Ana_expr_or())
    #             node115.add_children(self.Ana_terminal(10)) # ] TODO si erreurs ?
    #             node115.add_children(self.Ana_terminal(11)) # =
    #             node115.add_children(self.Ana_expr_or())
    #             if self.erreur == True : # erreur true pdt enfants
    #                 return Node("ERREUR")
    #             return node115
    #         else : # si epsilon 
    #             nodeEpsilon = Node("epsilon")
    #             return nodeEpsilon
    #         return 
    
    def Ana_stmts(self) :
        if self.tokens[self.current] in [2, 6, 7, 8, 9, 12, 14, 16, 28, 29, 30] or (type(self.tokens[self.current]) == tuple and self.tokens[self.current][0] in [33, 34, 35]):
            node_res = Node("stmts")
            node_res.add_children(self.Ana_stmt())
            node_res.add_children(self.Ana_stmts())
        else:
            if self.tokens[self.current] != 32 and self.tokens[self.current] != 36 : # des fois on se retrouve ici avec end sans trop de raison donc on check si c'est pas end
                print(f"ERREUR : Instruction non valide à la ligne {self.line_number}.")
            node_res = Node("stmts")
            node_res.add_children(Node("epsilon"))
        return node_res
                
    def Ana_stmt(self) :            
        node_if = self.Ana_terminal(12)
        if self.erreur:
            self.erreur = False
            node_for = self.Ana_terminal(14)
            if self.erreur:
                self.erreur = False
                node_simple_stmt = self.Ana_simple_stmt()
                if self.erreur:
                    self.erreur = False
                    # Aucune règle valide donc on avance jusqu'au newline
                    # On utilise la règle 19 avec une erreur dans simple_stmt
                    self.avance_newline()
                    node_res = Node("stmt")
                    node_res.add_children(Node("ERREUR"))
                    print(f"ERREUR : Instruction non valide à la ligne {self.line_number}.")
                    node_newline = self.Ana_terminal(0) # newline
                    if node_newline.value == "ERREUR":
                        print(f"ERREUR : Il manque un retour à la ligne à la ligne {self.line_number}")
                    node_res.add_children(node_newline)
                    return node_res
                else:
                    # Règle 19
                    node_res = Node("stmt")
                    node_res.add_children(node_simple_stmt)
                    node_newline = self.Ana_terminal(0) # newline
                    if node_newline.value == "ERREUR":
                        print(f"ERREUR : Il manque un retour à la ligne à la ligne {self.line_number}")
                    node_res.add_children(node_newline)
                    return node_res   
            else:
                # Règle 21
                node_res = Node("stmt")
                node_res.add_children(node_for)
                node_res.add_children(self.Ana_terminal(35))
                node_res.add_children(self.Ana_terminal(37))
                node_res.add_children(self.Ana_expr_or())
                node_res.add_children(self.Ana_terminal(5))
                if node_res.children[4].value=="ERREUR":
                    print(f"ERREUR : Il manque les deux points à la ligne {self.line_number}.")
                if self.erreur:
                    self.erreur = False
                    # On a une erreur avant suite donc il faut partir dans suite et aller jusqu'au newline
                    node_res.add_children(self.Ana_suite(erreur=True))
                else:
                    node_res.add_children(self.Ana_suite())
                return node_res
        else:
            # Règle 20
            node_res = Node("stmt")
            node_res.add_children(node_if)
            node_res.add_children(self.Ana_expr_or())
            node_res.add_children(self.Ana_terminal(5)) # :
            if (node_res.children[2].value=="ERREUR"):
                print(f"ERREUR : Il manque les deux points à la ligne {self.line_number}.")
            if self.erreur:
                # On a une erreur avant suite donc il faut partir dans suite et aller jusqu'au newline
                node_res.add_children(self.Ana_suite(erreur=True))
            else:
                node_res.add_children(self.Ana_suite())
                node_res.add_children(self.Ana_B())
            return node_res        
                
    
    def Ana_B(self) :
        node_res = Node("B")
        node_res.add_children(self.Ana_terminal(13)) # else
        if self.erreur:
            self.erreur = False
            node_res = Node("B")
            node_res.add_children(Node("epsilon"))
            return node_res
        else:
            node_res.add_children(self.Ana_terminal(5)) # :
            if node_res.children[1].value=="ERREUR":
                print(f"ERREUR : Il manque les deux points à la ligne {self.line_number}.")
                node_res.add_children(self.Ana_suite(erreur=True))
            else:
                node_res.add_children(self.Ana_suite())
        return node_res
    
    def Ana_expr_or(self) :
        if not self.erreur :
            node_res = Node("expr_or")
            node_res.add_children(self.Ana_expr_and())
            node_res.add_children(self.Ana_expr_or_prime())
            return node_res
    
    def Ana_expr_or_prime(self) :
        if not self.erreur :
            node_res = Node("expr_or_prime")
            node_or = self.Ana_terminal(27) # or
            if self.erreur:
                self.erreur = False
                node_res.add_children(Node("epsilon"))
                return node_res
            else:
                node_res.add_children(node_or)
                node_res.add_children(self.Ana_expr_or())
                return node_res
    
    def Ana_expr_and(self) :
        if not self.erreur :
            node_res = Node("expr_and")
            node_res.add_children(self.Ana_expr_not())
            node_res.add_children(self.Ana_expr_and_prime())
            return node_res
    
    def Ana_expr_and_prime(self) :
        if not self.erreur :
            node_res = Node("expr_and_prime")
            node_and = self.Ana_terminal(26) # and
            if self.erreur:
                self.erreur = False
                node_res.add_children(Node("epsilon"))
                return node_res
            else:
                node_res.add_children(node_and)
                node_res.add_children(self.Ana_expr_and())
                return node_res
        
    def Ana_expr_not(self) : 
        """< expr_not >   :  < expr_comp > (30)
                        |   not < expr_not > (31)
        """
        if not self.erreur :
            if self.tokens[self.current] == 8 : # not 
                node31 = Node("<expr_not>")
                node31.add_children(self.Ana_terminal(8))
                node31.add_children(self.Ana_expr_not())
                if self.erreur == True : # erreur true pdt enfants
                    return Node("ERREUR")
                return node31
            else : 
                node30 = Node("<expr_not>")
                node30.add_children(self.Ana_expr_comp())
                if self.erreur == True : # erreur true pdt enfants
                    return Node("ERREUR")
                return node30
            return 
    
    def Ana_expr_comp(self, is_a_right_member=False) :
        """< expr_comp>  :  < exrp_add> < expr_comp’> (32)"""
        if not self.erreur :
            node32 = Node("<expr_comp>")
            node32.add_children(self.Ana_expr_add())
            node32.add_children(self.Ana_expr_comp_prime(is_a_right_member=is_a_right_member))
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERREUR")
            return node32
        
    def Ana_expr_comp_prime(self, is_a_right_member=False) :    
        """<expr_comp’> :   ^ (33)
	                    |   <E <expr_comp> (34)
	                    |   >E <expr_comp> (35)
                        |   != <expr_comp> (36)
                        |   == <expr_comp> (37)
        """
        if not self.erreur:
            if self.tokens[self.current] == 20 : # < regle 34
                node34 = Node("<expr_comp’>")
                node34.add_children(self.Ana_terminal(20))
                node34.add_children(self.Ana_expr_comp(is_a_right_member=True))
                if is_a_right_member:
                    print(f"ERREUR : Condition imbriquée à la ligne {self.line_number}.")
                    return Node("ERREUR")
                if self.erreur == True : # erreur true pdt enfants
                    return Node("ERREUR")
                return node34
            elif self.tokens[self.current] == 21 : # > regle 35
                node35 = Node("<expr_comp’>")
                node35.add_children(self.Ana_terminal(21))
                node35.add_children(self.Ana_expr_comp(is_a_right_member=True))
                if is_a_right_member:
                    print(f"ERREUR : Condition imbriquée à la ligne {self.line_number}.")
                    return Node("ERREUR")
                if self.erreur == True : # erreur true pdt enfants
                    return Node("ERREUR")
                return node35
            elif self.tokens[self.current] == 22 : # > regle 35
                node35 = Node("<expr_comp’>")
                node35.add_children(self.Ana_terminal(22))
                node35.add_children(self.Ana_expr_comp(is_a_right_member=True))
                if is_a_right_member:
                    print(f"ERREUR : Condition imbriquée à la ligne {self.line_number}.")
                    return Node("ERREUR")
                if self.erreur == True : # erreur true pdt enfants
                    return Node("ERREUR")
                return node35
            elif self.tokens[self.current] == 23 : # > regle 35
                node35 = Node("<expr_comp’>")
                node35.add_children(self.Ana_terminal(23))
                node35.add_children(self.Ana_expr_comp(is_a_right_member=True))
                if is_a_right_member:
                    print(f"ERREUR : Condition imbriquée à la ligne {self.line_number}.")
                    return Node("ERREUR")
                if self.erreur == True : # erreur true pdt enfants
                    return Node("ERREUR")
                return node35
            elif self.tokens[self.current] == 24: # '!=' regle 36
                node36 = Node("<expr_comp’>")
                node36.add_children(self.Ana_terminal(24))
                node36.add_children(self.Ana_expr_comp(is_a_right_member=True))
                if self.erreur == True : # erreur true pdt enfants
                    return Node("ERREUR")
                return node36 
            elif self.tokens[self.current] == 25: # '==' regle 37
                node37 = Node("<expr_comp’>")
                node37.add_children(self.Ana_terminal(25))
                node37.add_children(self.Ana_expr_comp(is_a_right_member=True))
                if self.erreur == True : # erreur true pdt enfants
                    return Node("ERREUR")
                return node37
            else : # si epsilon 
                nodeEpsilon = Node("epsilon")
                return nodeEpsilon
            return

    # def Ana_E(self) :
    #     """ E 	: 	= (38)
    #             | 	^ (39)
    #     """
    #     if not self.erreur:
    #         if self.tokens[self.current] == 11 :
    #             node38 = Node("<E>")
    #             node38.add_children(self.Ana_terminal(11))
    #             if self.erreur == True : # erreur true pdt enfants
    #                 return Node("ERREUR")
    #             return node38
    #         else : # si epsilon 
    #             nodeEpsilon = Node("<E>")
    #             return nodeEpsilon
    #         return 


    def Ana_expr_add(self) :
        """ < expr_add>  :   < expr_mult> < expr_add’> (40) 
        """
        if not self.erreur:
            node40 = Node("<expr_add>")
            node40.add_children(self.Ana_expr_mult())
            node40.add_children(self.Ana_expr_add_prime())
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERREUR")
            return node40

    
    def Ana_expr_add_prime(self) :
        if not self.erreur:
            node_res = Node("expr_add_prime")
            node_plus = self.Ana_terminal(15) # +
            if self.erreur:
                self.erreur = False
                node_moins = self.Ana_terminal(16) # -
                if self.erreur:
                    self.erreur = False
                    node_res.add_children(Node("epsilon"))
                    return node_res
                else:
                    node_res.add_children(node_moins)
                    node_res.add_children(self.Ana_expr_add())
                    return node_res
            else:
                node_res.add_children(node_plus)
                node_res.add_children(self.Ana_expr_add())
                return node_res
        
    
    def Ana_expr_mult(self) :
        if not self.erreur:
            node_res = Node("expr_mult")
            node_res.add_children(self.Ana_expr_neg())
            node_res.add_children(self.Ana_expr_mult_prime())
            return node_res
        
        
    def Ana_expr_mult_prime(self) :
        if not self.erreur :
            if self.tokens[self.current] == 17 :
                n = Node("MUL")
                n.add_children(self.Ana_terminal(17))
                n.add_children(self.Ana_expr_mult())
                return n
                    
            elif self.tokens[self.current] == 18 :
                n = Node("DIV")
                n.add_children(self.Ana_terminal(18))
                n.add_children(self.Ana_expr_mult())
                return n

            elif self.tokens[self.current] == 19 :
                n = Node("MOD")
                n.add_children(self.Ana_terminal(19))
                n.add_children(self.Ana_expr_mult())
                return n
                    
            else :
                n = Node("mult_prime_epsilon")
                return n
    
    
    def Ana_expr_neg(self) :
        if not self.erreur :
            if self.tokens[self.current] == 16 :
                n = Node("NEG")
                n.add_children(self.Ana_terminal(16))
                n.add_children(self.Ana_expr_neg())
                return n
                
            else :
                n = Node("expr_neg")
                n.add_children(self.Ana_expr_parenthese())
                return n
            
    
    def Ana_expr_parenthese(self) :
        if not self.erreur :
            if self.tokens[self.current] == 2 :
                n = Node("PARENTHESE")
                n.add_children(self.Ana_terminal(2))
                n.add_children(self.Ana_expr_or())
                if self.tokens[self.current] == 3 : # )
                    n.add_children(self.Ana_terminal(3))
                else :
                    m = Node("ERREUR")
                    self.erreur = True
                    return m
                n.add_children(self.Ana_expr_crochet())
                return n
                
            else :
                n = Node("expr_parenthese")
                n.add_children(self.Ana_expr())
                n.add_children(self.Ana_expr_crochet())
                return n

    
    def Ana_expr_crochet(self) :
        if not self.erreur :
            if self.tokens[self.current] == 9 : # [
                n = Node("CROCHET")
                n.add_children(self.Ana_terminal(9))
                n.add_children(self.Ana_expr_or())
                if self.tokens[self.current] == 10 : # ]
                    n.add_children(self.Ana_terminal(10))
                    n.add_children(self.Ana_expr_crochet())
                else :
                    m = Node("ERREUR")
                    self.erreur = True
                    return m
                return n
                        
            else :
                n = Node("expr_crochet_epsilon")
                return n
            
    
    def Ana_expr(self) :
        if not self.erreur :
            if self.tokens[self.current] == 9 :
                n = Node("expr")
                n.add_children(self.Ana_terminal(9))
                n.add_children(self.Ana_X())
                if self.tokens[self.current] == 10 :
                    n.add_children(self.Ana_terminal(10))
                else :
                    print(f"ERREUR : Crochet fermant manquant à la ligne {self.line_number}.")
                    m = Node("ERREUR")
                    self.erreur = True
                    return m
                return n
            
            elif type(self.tokens[self.current])==tuple and self.tokens[self.current][0] == 35 :
                n = Node("SET")
                n.add_children(self.Ana_terminal(35))
                n.add_children(self.Ana_C())
                return n
                        
            else :
                n = Node("expr")
                n.add_children(self.Ana_const())
                return n
            
    
    def Ana_C(self) :
        if not self.erreur :
            if self.tokens[self.current] == 2 :
                n = Node("C")
                n.add_children(self.Ana_terminal(2))
                n.add_children(self.Ana_X())
                if self.tokens[self.current] == 3 :
                    n.add_children(self.Ana_terminal(3))
                else :
                    m = Node("ERREUR")
                    self.erreur = True
                    return m
                return n
            
            else :
                n = Node("C_epsilon")
                return n
    
    
    def Ana_const(self) :
        if not self.erreur :
            if self.tokens[self.current] == 28 :
                n = Node("const")
                n.add_children(self.Ana_terminal(28))
                return n
                
            elif self.tokens[self.current] == 29 :
                n = Node("const")
                n.add_children(self.Ana_terminal(29))
                return n
                
            elif self.tokens[self.current] == 30 :
                n = Node("const")
                n.add_children(self.Ana_terminal(30))
                return n
            
            elif type(self.tokens[self.current])==tuple :
                if self.tokens[self.current][0] == 33 :
                    n = Node("const")
                    n.add_children(self.Ana_terminal(33))
                    return n
                
                elif self.tokens[self.current][0] == 34 :
                    n = Node("const")
                    n.add_children(self.Ana_terminal(34))
                    return n
                
                else :
                    m = Node("ERREUR")
                self.erreur = True
                return m
            

            else :
                m = Node("ERREUR")
                self.erreur = True
                return m
            

    def Ana_terminal(self,terminal): #terminal est sous la forme d'un token
        token = self.tokens[self.current]
        if token == terminal or (type(token) == tuple and token[0] == terminal):
            self.avance()
            if token == 31:
                return Node("BEGIN")
            elif token == 32:
                return Node("END")
            elif token == 36:
                return Node("EOF")
            elif token == 0:
                self.line_number += 1
                return Node("NEWLINE")
            elif type(token) == tuple:
                if token[0] == 33:
                    return Node(f"Int: {token[1]}")
                elif token[0] == 34:
                    return Node(f"Str: {token[1]}")
                elif token[0] == 35:
                    return Node(f"Ident: {token[1]}")
            else:
                return Node(list(self.table_tokens.keys())[list(self.table_tokens.values()).index(token)])
        else:
            self.erreur=True
            return Node("ERREUR")

def test_erreur(node):
    """Fonction récursive qui parcourt l'arbre et retourne True si on trouve un noeud ERREUR, utile à la fin de l'analyse pour ne pas passer à l'abstract s'il y a une erreur."""
    if node.value == "ERREUR":
        res = True
    else:
        res = False
        for child in node.children:
            if test_erreur(child):
                res = True
                break
    return res

if __name__=='__main__':
    
    #parser = Parser([28,1])
    #print(parser.Ana_const())
    #print(parser.erreur)
    
    #parser = Parser([28,1])
    # print(parser.Ana_terminal(28))
    # print(parser.erreur)
    
    #Ana_expr_mult_prime
    #
    # parser = Parser([17,(33,15),1],)
    # print(parser.Ana_expr_mult_prime(), parser.erreur)
    #
    # parser = Parser([18,(33,15),1])
    # print(parser.Ana_expr_mult_prime(), parser.erreur)
    #
    # parser = Parser([19,(33,15),1])
    # print(parser.Ana_expr_mult_prime(), parser.erreur)
    #
    # parser = Parser([(33,15),1])
    # print(parser.Ana_expr_mult_prime(), parser.erreur)
    #
    
    #test Ana_expr_neg
    
    # parser = Parser([16,1])
    # print(parser.Ana_expr_neg(), parser.erreur)
    # 
    # parser = Parser([16,16,1])
    # print(parser.Ana_expr_neg(), parser.erreur)
    # 
    # parser = Parser([28,1])
    # print(parser.Ana_expr_neg(), parser.erreur)
    
    
    #test Ana_parenthese
    
    # parser = Parser([2,28,3,1])
    # print(parser.Ana_expr_parenthese(), parser.erreur)
    # 
    # parser = Parser([2,28,2,1])
    # print(parser.Ana_expr_parenthese(), parser.erreur)
    # 
    
    #test Ana_crochet
    
    # parser = Parser([9,28,10,1])
    # print(parser.Ana_expr_crochet(), parser.erreur)
    # 
    # parser = Parser([9,28,9,1])
    # print(parser.Ana_expr_crochet(), parser.erreur)
    # 
    # parser = Parser([28,1])
    # print(parser.Ana_expr_crochet(), parser.erreur)
    
    
    #test Ana_expr
    # 
    # parser = Parser([28,1])
    # print(parser.Ana_expr(), parser.erreur)
    #  
    # parser = Parser([(33,15),1])
    # print(parser.Ana_expr(), parser.erreur)
    # 
    # parser = Parser([9,28,4,10,1])
    # print(parser.Ana_expr(), parser.erreur)
    # 
    # parser = Parser([9,28,9,1])
    # print(parser.Ana_expr(), parser.erreur)
    # 
    # 
    #test Ana_C
    
    # parser = Parser([2,28,4,3,1])
    # print(parser.Ana_C(), parser.erreur)
    
    # parser = Parser([2,28,1])
    # print(parser.Ana_C(), parser.erreur)
    
    # parser = Parser([28,1])
    # print(parser.Ana_C(), parser.erreur)
    
    
    #test Ana_const
    
    #parser = Parser([28,1])
    #print(parser.Ana_const(), parser.erreur)
    
    
    #parser = Parser([(33,15),1])
    #print(parser.Ana_const(), parser.erreur)
    
    
    #parser = Parser([20,1])
    #print(parser.Ana_const(), parser.erreur)
    
    
    #parser = Parser([(32,15),1])
    #print(parser.Ana_const(), parser.erreur)
    
    
    #test Ana_terminal
    
    parser = Parser([(33,2)])
    print(parser.Ana_terminal(32).value)
    print(parser.res)
    print(parser.erreur)
    print(parser.erreur)

    # test Ana_X

    print("test X")
    parser=Parser([(33,2),4,(33,3),4])
    p=parser.Ana_X()
    print(p) #ok, ne pas oublier qu'il faut mettre une virgule après : ex : 34,4,
    print(parser.erreur)



    # test de Ana_simple_stmt

    print("test de Ana_simple_stmt")
    parser=Parser([7,2,(33,5),3])
    p=parser.Ana_simple_stmt()
    print(p)
    print(parser.erreur)

    parser=Parser([6,(33,5)])
    p=parser.Ana_simple_stmt()
    print(p)
    print(parser.erreur)

    parser=Parser([(35,0),11,(33,5)])
    p=parser.Ana_simple_stmt()
    print(p)
    print(parser.erreur)

    parser=Parser([(35,0),36])
    p=parser.Ana_simple_stmt()
    print(p)
    print(parser.erreur)

    parser=Parser([(33,0),36])
    p=parser.Ana_simple_stmt()
    print(p)
    print(parser.erreur)

    # test de def

    parser=Parser([36])
    p=parser.Ana_def()
    print(p)
    print(parser.erreur)

    parser=Parser([1,(35,0),2,3,5,7,2,(33,2),3,0,36])
    p=parser.Ana_def()
    print(p)
    print(parser.erreur)