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
        if self.tokens[self.current] == 17 :
            n = Node(146)
            n.add_children(self.Ana_terminal(17))
            n.add_children(self.Ana_expr_mult())
            return n
                
        elif self.tokens[self.current] == 18 :
            n = Node(147)
            n.add_children(self.Ana_terminal(18))
            n.add_children(self.Ana_expr_mult())
            return n

        elif self.tokens[self.current] == 19 :
            n = Node(148)
            n.add_children(self.Ana_terminal(19))
            n.add_children(self.Ana_expr_mult())
            return n
                
        else :
            n = Node(145)
            return n
    
    
    def Ana_expr_neg(self) :
        if self.tokens[self.current] == 16 :
            n = Node(150)
            n.add_children(self.Ana_terminal(16))
            n.add_children(self.Ana_expr_neg())
            return n
            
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
                m = Node("ERREUR")
                self.erreur = True
                return m
            n.add_children(self.Ana_expr_crochet())
            return n
            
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
                m = Node("ERREUR")
                self.erreur = True
                return m
            return n
                    
        else :
            n = Node(154)
            return n
            
    
    def Ana_expr(self) :
        if self.tokens[self.current] in [28, 29, 30] or self.tokens[self.current][0] in [33, 34] :
            n = Node(155)
            n.add_children(self.Ana_const())
            return n
                
        elif self.tokens[self.current] == 9 :
            n = Node(157)
            n.add_children(self.Ana_terminal(9))
            n.add_children(self.Ana_X())
            if self.tokens[self.current] == 10 :
                n.add_children(self.Ana_terminal(10))
            else :
                m = Node("ERREUR")
                self.erreur = True
                return m
            return n
                    
        else :
            n = Node(156)
            n.add_children(self.Ana_ident())
            n.add_children(self.Ana_C())
            return n
            
    
    def Ana_C(self) :
        if self.tokens[self.current] == 2 :
            n = Node(158)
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
            n = Node(159)
            return n
    
    
    def Ana_const(self) :
        if self.tokens[self.current] == 28 :
            n = Node(162)
            n.add_children(self.Ana_terminal(28))
            return n
            
        elif self.tokens[self.current] == 29 :
            n = Node(163)
            n.add_children = self.Ana_terminal(29)
            return n
            
        elif self.tokens[self.current] == 30 :
            n = Node(164)
            n.add_children(self.Ana_terminal(30))
            return n
        
        elif type(self.tokens[self.current])==tuple :
            if self.tokens[self.current][0] == 33 :
                n = Node(160)
                n.add_children(self.Ana_terminal(33))
                return n
            
            elif self.tokens[self.current][0] == 34 :
                n = Node(161)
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
    
    #Ana_expr_mult_prime
    parser = Parser()
    parser.Parser([17,(33,15)])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([18,(33,15)])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([19,(33,15)])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([(33,15)])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    #test Ana_neg
    parser = Parser()
    parser.Parser([16])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([16,16])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([28])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    
    #test Ana_parenthese
    parser = Parser()
    parser.Parser([2,28,3])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([2,28,2])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    
    #test Ana_crochet
    parser = Parser()
    parser.Parser([9,28,10])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([9,28,9])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([28])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    
    #test Ana_expr
    parser = Parser()
    parser.Parser([28])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([(33,15)])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([9,28,10])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([9,28,9])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    
    #test Ana_C
    parser = Parser()
    parser.Parser([2,28,3])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([2,28])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([28])
    print(parser.Ana_C().value)
    print(parser.res)
    print(parser.erreur)
    
    
    #test Ana_const
    parser = Parser()
    parser.Parser([28])
    print(parser.Ana_const().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([(33,15)])
    print(parser.Ana_const().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([20])
    print(parser.Ana_const().value)
    print(parser.res)
    print(parser.erreur)
    
    parser = Parser()
    parser.Parser([(32,15)])
    print(parser.Ana_const().value)
    print(parser.res)
    print(parser.erreur)
    
    
    #test Ana_terminal
    parser = Parser()
    parser.Parser([(33,2)])
    print(parser.Ana_terminal(32).value)
    print(parser.res)
    print(parser.erreur)
    
    