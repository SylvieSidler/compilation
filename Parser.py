class Parser:
    
    def Parser(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.res = []
        self.erreur = False
        
    def avance(self):
        if self.current < len(self.tokens):
            self.current += 1
        else:
            print("error : fin de fichier atteinte")
    
    
    def Ana_file(self):
        pass
        
    def Ana_def(self) :
        pass
    
    def Ana_P(self) :
        pass
    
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
        if self.tokens[self.current] == 17 :
            n = Node(146)
            n.add_children(self.Ana_terminal(17))
            n.add_children(self.Ana_expr_mult())
                
        else if self.tokens[self.current] == 18 :
            n = Node(147)
            n.add_children(self.Ana_terminal(18))
            n.add_children(self.Ana_expr_mult())

        else if self.tokens[self.current] == 19 :
            n = Node(148)
            n.add_children(self.Ana_terminal(19))
            n.add_children(self.Ana_expr_mult())
                
        else :
            n = Node(145)
    
        return n
    
    def Ana_expr_neg(self) :
        if self.tokens[self.current] == 16 :
            n = Node(150)
            n.add_children(self.Ana_terminal(16))
            n.add_children(self.Ana_expr_neg())
            
        else :
            n = Node(149)
            n.add_children(self.Ana_expr_parenthese())
            
        return n
    
    def Ana_expr_parenthese(self) :
        if self.tokens[self.current] == 2 :
            n = Node(151)
            n.add_children(self.Ana_terminal(2))
            n.add_children(self.Ana_expr_or())
            if self.tokens[self.current] == 3 :
                n.add_children(self.Ana_terminal(3))
            else :
                self.erreur = True
            n.add_children(self.Ana_expr_crochet())
            
        else :
            n = Node(152)
            n.add_children(self.Ana_expr())
            n.add_children(self.Ana_expr_crochet())

        return n
    
    def Ana_expr_crochet(self) :
        if self.tokens[self.current] == 9 :
            n = Node(153)
            n.add_children(self.Ana_terminal(9))
            n.add_children(self.Ana_expr_or())
            if self.tokens[self.current] == 10 :
                n.add_children(self.Ana_terminal(10))
            else :
                self.erreur = True
                    
        else :
            n = Node(154)
            
        return n
    
    def Ana_expr(self) :
        if self.tokens[self.current] in [28, 29, 30] or self.tokens[self.current] > 37 :
            n = Node(155)
            n.add_children(self.Ana_const())
                
        else if self.tokens[self.current] == 9 :
            n = Node(157)
            n.add_children(self.Ana_terminal(9))
            n.add_children(self.Ana_X())
            if self.tokens[self.current] == 10 :
                n.add_children(self.Ana_terminal(10))
            else :
                self.erreur = True
                    
        else :
            n = Node(156)
            n.add_children(self.Ana_ident())
            n.add_children(self.Ana_C())
            
        return n
    
    def Ana_C(self) :
        if self.tokens[self.current] == 2 :
            n = Node(158)
            n.add_children(self.Ana_terminal(2))
            n.add_children(self.Ana_C())
            if self.tokens[self.current] == 3 :
                n.add_children(self.Ana_terminal(3))
            else :
                self.erreur = True
                
        else :
            n = Node(159)
            
        return n
    
    def Ana_const(self) :
        if self.tokens[self.current] == 28 :
            n = Node(162)
            n.add_children(self.Ana_terminal(28))
            
        if self.tokens[self.current] == 29 :
            n = Node(163)
            n.add_children = self.Ana_terminal(29)
            
        if self.tokens[self.current] == 30 :
            n = Node(164)
            n.add_children(self.Ana_terminal(30))
            
        if (self.tokens[self.current])[0] == 33 :
            n = Node(160)
            n.add_children(self.Ana_terminal(33))
            
        if (self.tokens[self.current])[0] == 34 :
            n = Node(161)
            n.add_children(self.Ana_terminal(34))
            
        return n

    def Ana_terminal(self,terminal): #terminal est sous la forme d'un token
        if not erreur :
            if self.tokens[self.current] == terminal:
                self.res.append(terminal)
                self.avance()
            else:
                self.erreur=True
        return