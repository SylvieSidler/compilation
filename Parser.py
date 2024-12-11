class Parser:
    
    def Parser(self, tokens):
        self.tokens = tokens
        self.current = 0
        
    def avance(self):
        if self.current < len(self.tokens):
            self.current += 1
        else:
            print("error : fin de fichier atteinte")
        
    