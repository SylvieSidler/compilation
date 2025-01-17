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
        'None': 30,
        'in' : 37
    }
    # BEGIN : 31
    # END : 32
    # integer : 33
    # string : 34
    # identificateur (nom de variables et de fonctions) : 35
    # EOF : 36
    
    symbols = ['/', ':', '[', ']', '(', ')', ',', '+', '-', '*', '%', '<', '>', '=', '!']
    
    # Constructor
    def __init__(self, code):
        self.code = code
        self.cursor = 0
        self.len_code = len(code)
        self.lexique = {}
        self.valeur_prochain_lexique = 0
        self.current_indentation = 0
        self.nbErreurs = 0 
        self.numLigne = 0
    
    # Methods
    def avance(self):
        if self.cursor < self.len_code-1:
            self.cursor += 1
        else:
            self.code += '\0'
            self.cursor += 1
        # TODO : Gérer les cas où on arrive à la fin du code
    
    def automate_main(self):
        if self.code == []:
            return []
        res = []
        while True:
            match self.code[self.cursor]:
                case ' ':
                    self.avance()
                case '"':
                    res.append(self.automate_string())
                case _ if self.code[self.cursor].isalpha():
                    res.append(self.automate_ident())
                case _ if self.code[self.cursor].isdigit():
                    res.append(self.automate_integer())
                case _ if self.code[self.cursor] in self.symbols:
                    res.append(self.automate_op())
                case '\n':
                    self.numLigne += 1
                    res+=self.automate_indentation()
                case '#':
                    self.automate_comment()
                case '\0':
                    res += [32]*self.current_indentation
                    return res
                case _:
                    print(f"ERREUR : ligne {self.numLigne} : caractère inconnu")
                    res.append(None)
                    self.nbErreurs += 1
                    self.avance()
        return res
        
    def automate_string(self):
        string = ""
        key = -1
        string += self.code[self.cursor] # enregistre le 1er " de la chaine
        self.avance()
        while self.code[self.cursor] != '"' : 
            if self.code[self.cursor] == '\n' : 
                print(f"ERREUR : ligne {self.numLigne} : retour à la ligne dans une chaîne de caractères")
                self.nbErreurs += 1
                return
            elif self.code[self.cursor] == '\\' :
                string += self.code[self.cursor] 
                self.avance()
                # permet que \ " ne marque pas la fin de la string
            
            #continue jusqu'au " 
            string += self.code[self.cursor] 
            self.avance()
        
        string += self.code[self.cursor] # enregistre le " fermant
        self.avance()
        if string not in self.lexique.items() : # mettre la nouvelle string dans le lexique
            self.lexique[self.valeur_prochain_lexique] = string 
            key = self.valeur_prochain_lexique
            self.valeur_prochain_lexique += 1
        if key == -1 : # retrouver la key correspondant à la string 
            key = {i for i in self.lexique if self.lexique[i]==string}
    
        return (34, key) # value correspondant au token (34) , key correspondant à la string
                
    
    def automate_ident(self):
        ident = ""
        while self.code[self.cursor].isalpha() or self.code[self.cursor].isdigit() or self.code[self.cursor] == '_' :
            ident += self.code[self.cursor]
            self.avance()
        if ident in self.table_tokens.keys():
            return self.table_tokens[ident]
        if ident not in self.lexique.values():
            self.lexique[self.valeur_prochain_lexique] = ident
            self.valeur_prochain_lexique += 1
        for key in self.lexique.keys():
            if self.lexique[key] == ident:
                return (35, key)
        raise Exception("Erreur dans l'automate_ident")
    
    def automate_integer(self):
        if (self.code[self.cursor]=='0'):
            self.avance()
            return (33,0)
        else :
            token=""
            while (self.code[self.cursor].isdigit()):
                token+=self.code[self.cursor]
                self.avance()
            return (33,int(token))
    
    def automate_op(self):
        if self.code[self.cursor] not in ['=', '>', '<', '/', '!'] :
            token = self.table_tokens[self.code[self.cursor]]
            self.avance()
            return token
        
        elif self.code[self.cursor] == '!' :
            self.avance()
            if self.code[self.cursor] == '=' :
                self.avance()
                return 24
            else :
                print(f"ERREUR : ligne {self.numLigne} : il n'y a pas de '=' après le '!'")
                self.nbErreurs += 1
                return
                
        elif self.code[self.cursor] == '/' :
            self.avance()
            if self.code[self.cursor] == '/':
                self.avance()
                return 18
            else :
                print(f"ERREUR : ligne {self.numLigne} : il n'y a pas de '/' après le '/'")
            
        else :
            op = self.code[self.cursor]
            self.avance()
            if self.code[self.cursor] == '=' :
                op += self.code[self.cursor]
                self.avance()
                return self.table_tokens[op]
            else :
                return self.table_tokens[op]
    
    def automate_indentation(self):
        compteur=0
        self.avance()
        while (self.code[self.cursor]==' '):
            compteur+=1
            self.avance()
        if (compteur%4==0):
            compteur=compteur//4
            if (self.current_indentation==compteur) :
                # print(1)
                return [0]
            elif (self.current_indentation>=compteur):
                L= [0]+[32]*(self.current_indentation-compteur)
                self.current_indentation-=self.current_indentation-compteur
                return L
            elif (self.current_indentation+1==compteur):
                # print(3)
                self.current_indentation+=1
                return [0,31]
            else :
                print("ERREUR : à la ligne "+str(self.numLigne)+" problème d'indentation")
                return [0,None]
        else :
            # gérer l'erreur (nombre d'espace impossible), gérer le cas où il y a plusieurs indentations
            print(f"ERREUR : à la ligne {self.numLigne} nombre d'espaces interdit")
            return [0,None]
    
    def automate_comment(self):
        while self.code[self.cursor] not in ['\n', '\0']:
            self.avance()
        return
    
    
