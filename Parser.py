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
        
        
    def ana_expr_mult_prime(self) :
        if (not erreur) :
            if self == 17 :
                res.append()
            if self == 18 :
                res.append()
            if self == 19 :
                res.append()
        
        # gérer epsilon