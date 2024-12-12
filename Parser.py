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
            
            c1=self.Ana_terminal(0)
            c2=self.Ana_def()
            c3=self.Ana_stmt()
            c4=self.Ana_stmts()
            c5=self.Ana_terminal(36)
            if self.erreur :
                self.res=Node("ERROR")
            else:
                self.res=Node("file")
                self.res.add_children(c1)
                self.res.add_children(c2)
                self.res.add_children(c3)
                self.res.add_children(c4)
                self.res.add_children(c5)
        else:
            c1=self.Ana_def()
            if self.erreur:
                self.res=Node("ERROR")
            else:
                self.res=Node("file")
                c2=self.Ana_stmt()
                c3=self.Ana_stmts()
                c4=self.Ana_terminal(36)
                if self.erreur:
                    self.res=Node("ERREUR")
                else:
                    self.res.add_children(c1)
                    self.res.add_children(c2)
                    self.res.add_children(c3)
                    self.res.add_children(c4)
        return

        
    def Ana_def(self) :
        if self.tokens[self.current]==1:
            c1=self.Ana_terminal(1)
            c2=self.Ana_terminal(35)
            c3=self.Ana_terminal(2)
            c4=self.Ana_P()
            c5=self.Ana_terminal(3)
            c6=self.Ana_terminal(5)
            if self.error:
                c7=self.Ana_suite(erreur=True)
            else:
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
            return
        else:
            n=Node("<def>")
            n.add_children(Node("epsilon"))
            return n

    
    def Ana_P(self) :
        """ P   :   <ident>, P (regle n° 5)
	            |	^ (regle n° 6)
        """
        if (self.erreur==False) :
            if (self.tokens[self.current] == 35) :
                    self.Ana_terminal(35)
                    self.Ana_terminal(4)
                    self.Ana_P()
                    self.res.append(105) 
            # pour epsilon on lit la parenthese de la regle 3
            elif (self.tokens[self.current] == 3) : 
                self.res.append(106)
            else :
                self.erreur = True
        return
    
    def Ana_suite(self) :
        pass
    
    def Ana_simple_stmt(self) :
        pass
    
    def Ana_X(self) :
        pass
    
    def Ana_A(self) :
        """ A 	:   [<expr_or>]=<expr_or> (15)
                | 	^ (16)
        """
        if self.erreur == False :
            if self.tokens[self.current] == 9 : 
                self.Ana_terminal(9)
                self.Ana_expr_or()
                self.Ana_terminal(10)
                self.Ana_terminal(11)
                self.Ana_expr_or()
                self.res.append(115)
            if self.tokens[self.current] == 0 : # Newline esr lu en 7 ou 19 si espilon à 16
                self.res.append(116)
            else : 
                self.erreur = True
        return 
    
    def Ana_stmts(self) :
        if not self.erreur:
            self.Ana_stmt()
            if self.erreur:
                return # On est sur le espilon de stmts
            else:
                self.Ana_stmts()
                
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
        """< expr_not >   :  < expr_comp > (30)
                        |   not < expr_not > (31)
        """
        if self.erreur == False :
            if self.tokens[self.current] == 8 : # not 
                self.Ana_terminal(8)
                self.Ana_expr_not()
                self.res.append(131)
            else : 
                self.Ana_expr_comp() 
                self.res.append(130)
        return 
    
    def Ana_expr_comp(self) :
        """<expr_comp>  :  <exrp_add><expr_comp’> (32)"""
        if self.erreur == False :
            self.Ana_expr_add()
            self.Ana_expr_comp()
            self.res.append(132)
        return
        
    def Ana_expr_comp_prime(self) :    
        """<expr_comp’> :   ^ (33)
	                    |   <E <expr_comp> (34)
	                    |   >E <expr_comp> (35)
                        |   != <expr_comp> (36)
                        |   == <expr_comp> (37)
        """

        pass

    def Ana_E(self) :
        """ E 	: 	= (38)
                | 	^ (39)
        """
        
        pass


    def Ana_expr_add(self) :
        """ <expr_add>  :   <expr_mult><expr_add’> (40) 
        """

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