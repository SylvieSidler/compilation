from Node import Node

class Parser:
    
    def Parser(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.res = None
        self.erreur = False
        
    def avance(self):
        if self.current < len(self.tokens):
            self.current += 1
        else:
            print("error : fin de fichier atteinte")
    
    
    def Ana_file(self):
        # if not self.erreur:
        # TODO : gérer l'erreur ? l'erreur est gérée dans le prog principal ou ici ?
        if self.tokens[self.current]==0:
            self.res=Node(1)
            self.res.add_children(self.Ana_terminal(0))
            self.res.add_children(self.Ana_def())
            self.res.add_children(self.Ana_stmt())
            self.res.add_children(self.Ana_stmts())
            self.res.add_children(self.Ana_terminal(36))
        else:
            child=self.Ana_def()
            if self.erreur:
                self.res=Node("ERROR")
            else:
                self.res=Node(2)
                self.res.add_children(child)
                self.res.add_children(self.Ana_stmt())
                self.res.add_children(self.Ana_stmts())
                self.res.add_children(self.Ana_terminal(36))
        return

        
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
    
    def Ana_suite(self) :
        pass
    
    def Ana_simple_stmt(self) :
        pass
    
    def Ana_X(self) :
        pass
    
    def Ana_A(self) :
        pass
    
    def Ana_stmts(self) :
        pass
    
    def Ana_stmt(self) :
        pass
    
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
        if type(self.tokens[self.current])==tuple :
            token=self.tokens[self.current][0]
        else :
            token=self.tokens[self.current]
        if token == terminal:
            self.avance()
            return Node(terminal)
        else:
            self.erreur=True
            self.avance()
            return Node("ERREUR")

if __name__=='__main__':
    parser = Parser()
    parser.Parser([(33,2)])
    print(parser.Ana_terminal(32).value)
    print(parser.res)
    print(parser.erreur)