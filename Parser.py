class Parser:
    
    def Parser(self, tokens):
        self.tokens = tokens
        self.current = 0
        
    def avance(self):
        if self.current < len(self.tokens):
            self.current += 1
        else:
            print("error : fin de fichier atteinte")
        
    res = []
    erreur = False
    
    def Ana_file(self):
        pass
        
    def Ana_def(self) :
        pass
    
    def Ana_P(self) :
        """ P   :   <ident>, P (regle n° 5)
	            |	^ (regle n° 6)
        """
        if (self.erreur==False) :
            if (self.tokens[self.current]==)
                    self.Ana_term("ident")
                    self.Ana_term(",")
                    self.Ana_P()
                    self.res.append(105) 
            elif (self.tokens[self.current] == ) :  # différents cas pour epsilon 
                # TODO
                pass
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
                res.append()
            if self == 18 :
                res.append()
            if self == 19 :
                res.append()
        
        # gérer epsilon
        pass
    
    def Ana_expr_neg(self) :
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