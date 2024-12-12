from Node import Node

class Parser:
    
    def Parser(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.res = Node()
        self.erreur = False
        
    def avance(self):
        if self.current < len(self.tokens):
            self.current += 1
        else:
            print("error : fin de fichier atteinte")
            
    def avance_newline(self):
        while self.tokens[self.current] not in [0, 36]:
            self.avance()
    
    def Ana_file(self):
        pass
        
    def Ana_def(self) :
        pass
    
    def Ana_P(self) :
        """ P   :   <ident>, P (regle n° 5)
	            |	^ (regle n° 6)
        """
        if (self.erreur==False) :
            if self.tokens[self.current] == 35 :
                    self.Ana_terminal(35)
                    self.Ana_terminal(4)
                    self.Ana_P()
                    self.res.append(105) 
            # pour epsilon on lit la parenthese de la regle 3
            elif (self.tokens[self.current] == 3) : 
                self.res.append(106)
            else :
                erreur = True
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
                node_res.add_children(self.Ana_terminal(31)) # begin
                node_res.add_children(self.Ana_stmt())
                node_res.add_children(self.Ana_stmts())
                node_res.add_children(self.Ana_terminal(32)) # end
            else:
                # On est à la règle 7
                node_res = Node("suite")
                node_res.add_children(Node("ERREUR"))
                node_res.add_children(self.Ana_terminal(0)) # newline
                return node_res
        else:
            node_simple_stmt = self.Ana_simple_stmt()
            if self.erreur:
                node_newline = self.Ana_terminal(0)
                if self.erreur:
                    # Erreur
                    return Node("ERREUR")
                else:
                    # Règle 8
                    node_res = Node("suite")
                    node_res.add_children(node_newline)
                    node_res.add_children(self.Ana_terminal(31)) # begin
                    node_res.add_children(self.Ana_stmt())
                    node_res.add_children(self.Ana_stmts())
                    node_res.add_children(self.Ana_terminal(32)) # end
                    if self.erreur:
                        # Erreur
                        return Node("ERREUR")
            else:
                # Règle 7
                node_res = Node("suite")
                node_res.add_children(node_simple_stmt)
                if self.erreur:
                    # On avance jusqu'au prochain newline pour reprendre le parcours à la ligne suivante
                    self.avance_newline()
                node_res.add_children(node_newline)
                return node_res
    
    def Ana_simple_stmt(self) :
        pass
    
    def Ana_X(self) :
        pass
    
    def Ana_A(self) :
        pass
    
    def Ana_stmts(self) :
        node_stmt = self.Ana_stmt()
        if self.erreur:
            self.erreur = False
            return Node("epsilon") # On est sur le espilon de stmts
        else:
            node_stmts = self.Ana_stmts()
            node_res = Node("stmts")
            node_res.add_children(node_stmt)
            node_res.add_children(node_stmts)
            return node_res
                
    def Ana_stmt(self) :
        node_simple_stmt = self.Ana_simple_stmt()
        if self.erreur:
            self.erreur = False
            node_if = self.Ana_terminal(12)
            if self.erreur:
                node_for = self.Ana_terminal(14)
                if self.erreur:
                    # Aucune règle valide donc on avance jusqu'au newline
                    # On utilise la règle 19 avec une erreur dans simple_stmt
                    self.avance_newline()
                    node_res = Node("stmt")
                    node_res.add_children(Node("ERREUR"))
                    node_res.add_children(self.Ana_terminal(0)) # newline
                    return node_res
                else:
                    # Règle 21
                    node_res = Node("stmt")
                    node_res.add_children(node_for)
                    node_res.add_children(self.Ana_terminal(35))
                    node_res.add_children(self.Ana_terminal(37))
                    node_res.add_children(self.Ana_expr_or())
                    node_res.add_children(self.Ana_terminal(5))
                    if self.erreur:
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
                if self.erreur:
                    # On a une erreur avant suite donc il faut partir dans suite et aller jusqu'au newline
                    node_res.add_children(self.Ana_suite(erreur=True))
                else:
                    node_res.add_children(self.Ana_suite())
                    node_res.add_children(self.Ana_B())
                return node_res
        else:
            # Règle 19
            node_res = Node("stmt")
            node_res.add_children(node_simple_stmt)
            node_res.add_children(self.Ana_terminal(0)) # newline
            return node_res       
                
    
    def Ana_B(self) :
        pass
    
    def Ana_expr_or(self) :
        pass
    
    def Ana_expr_or_prime(self) :
        pass
    
    def Ana_expr_and(self) :
        pass
    
    def Ana_expr_and_prime(self) :
        pass
        
    def Ana_expr_not(self) :
        pass
    
    def Ana_expr_comp(self) :
        pass
        
    def Ana_expr_comp_prime(self) :
        pass
    
    def Ana_expr_add(self) :
        pass
    
    def Ana_expr_add_prime(self) :
        pass
    
    def Ana_expr_mult(self) :
        pass
        
    def Ana_expr_mult_prime(self) :
        if (not erreur) :
            if self == 17 :
                res.append(17)
                res.append(146)
            if self == 18 :
                res.append(18)
                res.append(147)
            if self == 19 :
                res.append(19)
                res.append(148)
        
        # gérer epsilon
        pass
    
    def Ana_expr_neg(self) :
        if (not erreur) :
            if self == 16 :
                res.append(50)
        pass
    
    def Ana_expr_parenthese(self) :
        pass
    
    def Ana_expr_crochet(self) :
        pass
    
    def Ana_expr(self) :
        pass
    
    def Ana_C(self) :
        pass
    
    def Ana_const(self) :
        pass

    def Ana_terminal(self,terminal): #terminal est sous la forme d'un token
        if not self.erreur :
            if self.tokens[self.current] == terminal:
                self.res.append(terminal)
                self.avance()
            else:
                self.erreur=True
        return

if __name__=='__main__':
    parser = Parser()
    parser.Parser([2])
    parser.Ana_terminal(0)
    print(parser.res)
    print(parser.erreur)