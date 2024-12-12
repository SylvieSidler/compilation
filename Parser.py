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
    
    
    def Ana_file(self):
        pass
        
    def Ana_def(self) :
        pass
    
    def Ana_P(self) : # Sylvie
        """ P   :   <ident>, P (regle n° 5)
	            |	^ (regle n° 6)
        """
        if (self.tokens[self.current] == 35) :
            node105 = Node("105")
            node105.add_children(self.Ana_terminal(35))
            node105.add_children(self.Ana_terminal(4))
            node105.add_children(self.Ana_P())
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERROR")
            return  node105
        else : # sinon on a fait la regle 106
            nodeEpsilon = Node("106")
            return nodeEpsilon
        return
    
    def Ana_suite(self) :
        pass
    
    def Ana_simple_stmt(self) :
        pass
    
    def Ana_X(self) :
        pass
    
    def Ana_A(self) : # sylvie
        """ A 	:   [<expr_or>]=<expr_or> (15)
                | 	^ (16)
        """
        if self.tokens[self.current] == 9 : 
            node115 = Node("115")
            node115.add_children(self.Ana_terminal(9)) # [
            node115.add_children(self.Ana_expr_or())
            node115.add_children(self.Ana_terminal(10)) # ] TODO si erreurs ?
            node115.add_children(self.Ana_terminal(11)) # =
            node115.add_children(self.Ana_expr_or())
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERROR")
            return node115
        else : # si espilon 
            nodeEpsilon = Node("116")
            return nodeEpsilon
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
        if self.tokens[self.current] == 8 : # not 
            node131 = Node("131")
            node131.add_children(self.Ana_terminal(8))
            node131.add_children(self.Ana_expr_not())
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERROR")
            return node131
        else : 
            node130 = Node("130")
            node130.add_children(self.Ana_expr_comp())
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERROR")
            return node130
        return 
    
    def Ana_expr_comp(self) :
        """<expr_comp>  :  <exrp_add><expr_comp’> (32)"""
        node32 = Node("132")
        node32.add_children(self.Ana_expr_add())
        node32.add_children(self.Ana_expr_comp())
        if self.erreur == True : # erreur true pdt enfants
            return Node("ERROR")
        return node32
        
    def Ana_expr_comp_prime(self) :    
        """<expr_comp’> :   ^ (33)
	                    |   <E <expr_comp> (34)
	                    |   >E <expr_comp> (35)
                        |   != <expr_comp> (36)
                        |   == <expr_comp> (37)
        """
        if self.tokens[self.current] == 20 : # < regle 34
            node34 = Node("134")
            node34.add_children(self.Ana_terminal(20))
            node34.add_children(self.Ana_E())
            node34.add_children(self.Ana_expr_comp())
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERROR")
            return node34
        elif self.tokens[self.current] == 21 : # > regle 35
            node35 = Node("135")
            node35.add_children(self.Ana_terminal(21))
            node35.add_children(self.Ana_E())
            node35.add_children(self.Ana_expr_comp())
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERROR")
            return node35 
        elif self.tokens[self.current] == 24: # '!=' regle 36
            node36 = Node("136")
            node36.add_children(self.Ana_terminal(24))
            node36.add_children(self.Ana_expr_comp())
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERROR")
            return node36 
        elif self.tokens[self.current] == 25: # '==' regle 37
            node37 = Node("137")
            node37.add_children(self.Ana_terminal(25))
            node37.add_children(self.Ana_expr_comp())
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERROR")
            return node37
        else : # si espilon 
            nodeEpsilon = Node("116")
            return nodeEpsilon
        return

    def Ana_E(self) :
        """ E 	: 	= (38)
                | 	^ (39)
        """
        if self.tokens[self.current] == 11 :
            node38 = Node("138")
            node38.add_children(self.Ana_terminal(11))
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERROR")
            return node38
        else : # si espilon 
            nodeEpsilon = Node("139")
            return nodeEpsilon
        return 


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