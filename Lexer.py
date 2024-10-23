class Lexer:
    
    # Variables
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
        'None': 30
    }
    # BEGIN : 31
    # END : 32
    # integer : 33
    # string : 34
    # identificateur (nom de variables et de fonctions) : 35
    # EOF : 36
    
    symbols = ['/', ':', '[', ']', '(', ')', ',', '+', '-', '*', '%', '<', '>', '=', '!']
    
    lexique = {} # On y met les noms des variables, les noms des fonctions et les strings
    valeur_prochain_lexique = 0
    
    code = ""
    cursor = 0
    current_indentation = 0
    
    # Constructor
    def Lexer(self, code):
        self.code = code
    
    # Methods
    def avance(self):
        self.cursor += 1
        # TODO : Gérer les cas où on arrive à la fin du code
        self.automate_main()
    
    def automate_main(self):
        res = []
        match self.code[self.cursor]:
            case ' ':
                res.append(self.avance())
            case '"':
                res.append(self.automate_string())
            case _ if self.code[self.cursor].isalpha():
                res.append(self.automate_ident())
            case _ if self.code[self.cursor].isdigit():
                res.append(self.automate_integer())
            case _ if self.code[self.cursor] in self.symbols:
                res.append(self.automate_op())
            case '\n':
                res.append(self.automate_indentation())
            case '#':
                res.append(self.automate_comment())
        
    def automate_string(self):
        pass
    
    def automate_ident(self):
        ident = ""
        while self.code[self.cursor].isalpha() or self.code[self.cursor].isdigit() or self.code[self.cursor] == '_' :
            ident += self.code[self.cursor]
            self.avance()
        if ident not in self.lexique.keys():
            self.lexique[ident] = self.valeur_prochain_lexique
            self.valeur_prochain_lexique += 1
        return (35, self.lexique[ident])
    
    def automate_integer(self):
        if (self.code[self.cursor]==0):
            self.avance()
            return (33,0)
        else :
            token=""
            while (self.code[self.cursor].isdigit):
                token+=self.code[self.cursor]
                self.avance()
            return (33,int(token))
    
    def automate_op(self):
        pass
    
    def automate_indentation(self):
        compteur=0
        self.avance()
        while (self.code[self.cursor]==' '):
            compteur+=1
            self.avance()
        if (compteur%4==0):
            compteur=compteur//4
            if (self.current_indentation==compteur) :
                return 0
            elif (self.current_indentation>compteur):
                self.current_indentation-=1
                return 0,32
            else:
                self.current_indentation+=1
                return 0,31
        #else :
            # gérer l'erreur (nombre d'espace impossible)
    
    def automate_comment(self):
        pass