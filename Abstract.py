from Node import Node
from TDS import TDS
from Symbole import Symbole
from Types import *

class Abstract :
    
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
    
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.res = None
        self.erreur = False
        self.tds = {0: TDS(0)}
        self.region = 0
        self.type_expression = None
        self.line_number = 1
        self.fun_def = False
        self.set_ident = False
        self.new_for = False
        self.current_indentation = 0
        self.param_compteur = 0
        self.f = None
        
    def avance(self):
        if self.current < len(self.tokens)-1:
            self.current += 1
            
    def avance_newline(self):
        while self.tokens[self.current] not in [0, 36]:
            self.avance()
    
    def Ana_file(self):
        self.res = Node("Root",self.region,self.line_number)
        if self.tokens[self.current]==0:
               self.Ana_terminal(0)
        c1=self.Ana_def()
        save_l=self.line_number
        c2=self.Ana_stmt()
        c3=self.Ana_stmts()
        self.Ana_terminal(36)
        #self.Ana_terminal(36)
        if (c1.value!="epsilon"):
            c1.parent=self.res
            self.res.add_children(c1)
        if (c2.value!="epsilon"):
            if c3.value=="epsilon":
                # On met statements dans tous les cas pour que ça soit cohérent et plus pratique pour la suite
                node_statements = Node("Statements",self.region,save_l)
                c2.parent=node_statements
                node_statements.add_children(c2)
                node_statements.parent=self.res
                self.res.add_children(node_statements)
            else:
                # Si on a au moins un statement après le statement obligatoire, on regroupe tout
                # On recrée une nouvelle node pour qu'ils soient dans le bon ordre
                new_statements = Node("Statements",self.region,save_l)
                c2.parent=new_statements
                new_statements.add_children(c2)
                for child in c3.children:
                    child.parent=new_statements
                    new_statements.add_children(child)
                new_statements.parent=self.res
                self.res.add_children(new_statements)
        self.transform_to_left_associative(self.res)
        return

        
    def Ana_def(self) :
        if self.tokens[self.current]==1:
            self.fun_def = True
            self.region = len(self.tds)
            reg=self.region
            l=self.line_number
            self.Ana_terminal(1)
            c2=self.Ana_terminal(35)
            self.tds[self.region] = TDS(self.region, c2.value.split(': ')[1])
            symbole = Symbole(c2.value.split(': ')[1], None, "function", 0, self.line_number,0)
            self.f = c2.value.split(': ')[1]
            (self.tds[0]).identifiants[c2.value.split(': ')[1]] = symbole
            self.Ana_terminal(2) # (
            c4=self.Ana_P() # Parameters
            for child in c4.children :
                symbole.parametres.append([int(child.value.split(': ')[1]), self.param_compteur])
                tds_actuelle=self.tds[self.region] # la tds actuelle
                utilite="variable locale"
                tds_actuelle.identifiants[child.value.split(': ')[1]]= Symbole(child.value.split(': ')[1],self.param_compteur,utilite,0,self.line_number,0) # TODO : gérer la taille et le déplacement
                self.param_compteur += 1
            self.Ana_terminal(3) # )
            self.Ana_terminal(5) # :
            self.fun_def = False
            #if self.erreur and 'ERREUR' in c6.value:
            #    c7=self.Ana_suite(erreur=True)
            #else:
            #    self.erreur = False
            #    c7=self.Ana_suite()
            c7=self.Ana_suite()
            c8=self.Ana_def()
            n=Node("def",reg,l)
            #n.add_children(c1)
            c2.parent=n
            n.add_children(c2)
            #n.add_children(c3)
            if (c4.value!="epsilon"):
                c4.parent=n
                n.add_children(c4)
            #n.add_children(c5)
            #n.add_children(c6)
            c7.parent=n
            n.add_children(c7)
            if (c8.value!="epsilon"):
                m=Node("functions",self.region,l) # On regroupe les fonctions pour qu'elles soients au même niveau de l'arbre après
                n.parent=m
                m.add_children(n)
                if c8.value=="functions":
                    # S'il y a plusieurs fonctions après celle-ci, on les ajoute toutes, pour être au même niveau
                    for child in c8.children:
                        child.parent=m
                        m.add_children(child)
                else:
                    # Il y a une seule fonction après celle-ci et on l'ajoute
                    c8.parent=m
                    m.add_children(c8)
                return m
            else:
                # On met functions dans tous les cas pour que ça soit cohérent et plus pratique pour la suite
                res = Node("functions",self.region,l)
                n.parent=res
                res.add_children(n)
                return res
        else:
            n=Node("epsilon",self.region,self.line_number)
            return n

    
    def Ana_P(self) :
        """ P   :   <ident>, P (regle n° 5)
	            |	^ (regle n° 6)
        """
        #if not self.erreur:
        if (type(self.tokens[self.current])==tuple) and (self.tokens[self.current][0] == 35) : # ident -> tuple (35, id_ident)
            node5 = Node("Parameters",self.region,self.line_number)
            child=self.Ana_terminal(35)
            child.parent=node5
            node5.add_children(child)
            self.Ana_terminal(4)
            c=self.Ana_P()
            if (c.value!="epsilon"):
                # On récupère les enfants de c pour les ajouter à node5, plutôt qu'avoir pleins de parameters imbriqués
                for child in c.children:
                    child.parent=node5
                    node5.add_children(child)
            #if self.erreur == True : # erreur true pdt enfants
            #    return Node("ERREUR")
            return  node5
        else : # epsilon
            nodeEpsilon = Node("epsilon",self.region,self.line_number)
            return nodeEpsilon
        #return
    
    def Ana_suite(self, erreur=False):
        # if erreur:
        #     self.avance_newline()
        #     if self.tokens[self.current] == 36:
        #         # On est au bout du fichier
        #         return Node("ERREUR")
        #     elif self.tokens[self.current+1] == 31: # 31 pour begin
        #         # On est à la règle 8
        #         node_res = Node("suite")
        #         node_res.add_children(self.Ana_terminal(0)) # newline
        #         node_res.add_children(self.Ana_terminal(31)) # begin
        #         node_res.add_children(self.Ana_stmt())
        #         node_res.add_children(self.Ana_stmts())
        #         node_res.add_children(self.Ana_terminal(32)) # end
        #     else:
        #         # On est à la règle 7
        #         node_res = Node("suite")
        #         node_res.add_children(Node("ERREUR"))
        #         node_res.add_children(self.Ana_terminal(0)) # newline
        #     return node_res
        # else:
        #node_newline = self.Ana_terminal(0)
        if self.tokens[self.current]!=0:
            # self.erreur = False
            node_simple_stmt = self.Ana_simple_stmt()
            # if self.erreur:
            #     # Erreur
            #     return Node("ERREUR")
            # else:
            # Règle 7
            node_res = Node("suite",self.region,self.line_number)
            node_simple_stmt.parent=node_res
            node_res.add_children(node_simple_stmt)
            # if self.erreur:
            #     self.erreur = False
            #     # On avance jusqu'au prochain newline pour reprendre le parcours à la ligne suivante
            #     self.avance_newline()
            self.Ana_terminal(0)
            return node_res
        else:
            # Règle 8
            self.Ana_terminal(0)
            node_res = Node("bloc",self.region,self.line_number)
            self.Ana_terminal(31) # begin
            node_res.add_children(self.Ana_stmt())
            node_res.children[-1].parent=node_res
            c1=self.Ana_stmts()
            if (c1.value!="epsilon"):
                # On récupère tous les statements plutôt que d'avoir un noeud statements imbriqué évitable
                for child in c1.children:
                    child.parent=node_res
                    node_res.add_children(child)
            self.Ana_terminal(32) # end
            # if self.erreur:
            #     # Erreur
            #     return Node("ERREUR")
            return node_res
    
    def Ana_simple_stmt(self) :
        if self.tokens[self.current]==6: # return
            self.Ana_terminal(6)
            c2=self.Ana_expr_or()

            # ajout du type de la valeur de retour de la fonction à la tds
            symbole = self.tds[0].identifiants[self.tds[self.region].fun_name] #le symbole correspondant à la fonction actuelle
            if isinstance(symbole.type, AnyType):
                # C'est un AnyType, on laisse à AnyType
                symbole.type = self.type_expression
            elif symbole.type is None:
                # Pourquoi des fois on a des None ?
                # Peut être à la création de l'entrée dans la TDS...
                # Ouais je me réponds à moi-même
                symbole.type = self.type_expression
            elif symbole.type != self.type_expression and isinstance(self.type_expression, AnyType):
                # Le nouveau type est AnyType, on touche pas
                pass
            elif symbole.type != self.type_expression and isinstance(symbole.type, list):
                # Le type est déjà une liste, on ajoute le nouveau type à la liste
                symbole.type.append(self.type_expression)
            elif symbole.type != self.type_expression:
                # Le type est différent, on crée une liste avec les deux types
                symbole.type = [symbole.type, self.type_expression]
            else:
                # Cas de base, on met le nouveau type
                symbole.type = self.type_expression

            n=Node("return",self.region,self.line_number)
            c2.parent=n
            n.add_children(c2)
            return n
        elif type(self.tokens[self.current])==tuple and self.tokens[self.current][0]==35 and self.tokens[self.current+1]==11: # ident =
            self.set_ident = True
            c1=self.Ana_terminal(35) # ident
            self.Ana_terminal(11) 
            self.set_ident = False
            c3=self.Ana_expr_or()

            # ajout de l'ident à la TDS
            tds_actuelle=self.tds[self.region] # la tds actuelle
            if self.region==0:
                utilite="variable globale"
            else :
                utilite="variable locale"
            # gestion de la taille si c'est une liste
            if "List" in c3.value:
                size = int(c3.value.split(" - ")[1])
            else:
                size = 0
                
            # On change le type de l'identifiant seulement s'il n'a pas déjà de type comme les types ne peuvent pas changer ou si c'est un AnyType
            try:
                current_type = tds_actuelle.identifiants[c1.value.split(': ')[1]].type
                if isinstance(current_type, AnyType):
                    current_type = self.type_expression
            except KeyError:
                current_type = self.type_expression
            
            try:
                save_line_declaration=tds_actuelle.identifiants[c1.value.split(': ')[1]].ligne_declaration
                tds_actuelle.identifiants[c1.value.split(': ')[1]]= Symbole(c1.value.split(': ')[1],current_type,utilite,size,save_line_declaration,0) # TODO : gérer la taille et le déplacement Et c'est le bon type ?
            except KeyError:
                # Si l'identifiant n'existe pas encore, on l'ajoute
                tds_actuelle.identifiants[c1.value.split(': ')[1]]= Symbole(c1.value.split(': ')[1],current_type,utilite,size,self.line_number,0)
            n=Node("set",self.region,self.line_number)
            c1.parent=n
            n.add_children(c1)
            c3.parent=n
            n.add_children(c3)
            return n
        elif self.tokens[self.current]==7: # print
            self.Ana_terminal(7)
            self.Ana_terminal(2)
            c3=self.Ana_expr_or()
            self.Ana_terminal(3)
            n=Node("print",self.region,self.line_number)
            c3.parent=n
            n.add_children(c3)
            return n
        else:
            c1=self.Ana_expr_or()
            c2=self.Ana_A()
            # if self.erreur:
            #     return Node("ERREUR")
            # else:
            if (c2.value=="epsilon"): #expression
                return c1
            else: #set
                n=Node("set",self.region,self.line_number)
                c1.parent=n
                n.add_children(c1)
                c2.parent=n
                n.add_children(c2)
                return n
            
    
    def Ana_X(self, call=False, fun_name=None):
        # if not self.erreur:
        # c1=self.Ana_expr_or()
        # print(c1)
        # if c1.value=="ERREUR":
        #     return Node("epsilon")
        # else:
        #     self.Ana_terminal(4)
        #     c2=self.Ana_X()
        #     n=Node("List_content")
        #     n.add_children(c1)
        #     if (c2.value!="epsilon"):
        #         n.add_children(c2)
        #     return n
        return self.Ana_X_bis(Node("epsilon"), call=call, fun_name=fun_name)
        
    def Ana_X_bis(self, n, call=False, fun_name=None, current_param=0):
        if call:
            print(f"\n\nOn est à la ligne {self.line_number} et fun_name vaut {fun_name}")
        c1=self.Ana_expr_or()
        if call:
            print(self.type_expression)
        if c1.value=="ERREUR":
            return n, 0
        else:
            self.Ana_terminal(4) # ,
            n.value="List_content"
            c1.parent=n
            n.add_children(c1)
            
            # Faut potentiellement changer le type du paramètre de la fonction après un call
            if call and not isinstance(self.type_expression, AnyType):
                try :
                    old_type = self.tds[0].identifiants[fun_name].parametres[current_param][1]
                    self.change_type(fun_name, current_param, old_type, self.type_expression)
                except (IndexError,KeyError):
                    # Si on a pas de paramètre, on fait rien
                    pass
            
            n, size = self.Ana_X_bis(n, call=call, fun_name=fun_name, current_param=current_param+1)
            size += 1
            return n, size
    
    def Ana_A(self):
        # if not self.erreur:
        if self.tokens[self.current]==11:
            self.Ana_terminal(11)
            return self.Ana_expr_or()
        else:
            return Node("epsilon",self.region,self.line_number)

    def Ana_stmts(self) :
        if self.tokens[self.current] in [2, 6, 7, 8, 9, 12, 14, 16, 28, 29, 30] or (type(self.tokens[self.current]) == tuple and self.tokens[self.current][0] in [33, 34, 35]):
            node_res = Node("Statements",self.region,self.line_number)
            node_res.add_children(self.Ana_stmt())
            node_res.children[-1].parent=node_res
            node_stmts = self.Ana_stmts()
            if node_stmts.value != "epsilon":
                for child in node_stmts.children:
                    child.parent=node_res
                    node_res.add_children(child)
        else:
            return Node("epsilon",self.region,self.line_number)
        return node_res
                
    def Ana_stmt(self) :
        node1 = self.Ana_terminal(12) # if
        if node1.value == "ERREUR":
            node1 = self.Ana_terminal(14) # for
            if node1.value == "ERREUR":
                # Règle 19
                node_res = self.Ana_simple_stmt()
                self.Ana_terminal(0) # newline
            else:
                # Règle 21
                self.new_for = True
                node_res = Node("For",self.region,self.line_number)
                c=self.Ana_terminal(35)
                c.parent=node_res
                node_res.add_children(c) # ident

                self.Ana_terminal(37) # in
                self.new_for = False
                node_res.add_children(self.Ana_expr_or()) # Expression
                node_res.children[-1].parent=node_res
                
                 # ajout de l'ident à la TDS
                tds_actuelle=self.tds[self.region] # la tds actuelle
                
                if self.region==0:
                    utilite="variable globale"
                else :
                    utilite="variable locale"
                try:
                    tds_actuelle.identifiants[c.value.split(': ')[1]]= Symbole(c.value.split(': ')[1],IntType(),utilite,0,self.line_number,0) # TODO : gérer la taille et le déplacement Et c'est le bon type ?
                except IndexError:
                    try:
                        # Récupérer le type de la variable dans la tds
                        typ = self.tds[self.region].identifiants[c.value.split(': ')[1]].type
                        tds_actuelle.identifiants[c.value.split(': ')[1]]= Symbole(c.value.split(': ')[1],typ,utilite,0,self.line_number,0) # TODO : gérer la taille et le déplacement
                    except KeyError:
                        tds_actuelle.identifiants[c.value.split(': ')[1]]= Symbole(c.value.split(': ')[1],typ,utilite,0,self.line_number,0)
                
                self.Ana_terminal(5) # :
                node_res.add_children(self.Ana_suite()) # Suite / Bloc
                node_res.children[-1].parent=node_res
        else:
            # Règle 20
            node_res = Node("If",self.region,self.line_number)
            node_expr = self.Ana_expr_or()
            node_expr.parent=node_res
            node_res.add_children(node_expr) # Expression
            self.Ana_terminal(5) # :
            node_res.add_children(self.Ana_suite()) # Suite / Bloc
            node_res.children[-1].parent=node_res
            node_else = self.Ana_B() # Else
            if node_else.value != "Epsilon":
                node_else.parent=node_res
                node_res.add_children(node_else)
        return node_res
                
    
    def Ana_B(self) : # Else
        node_res = Node("Else",self.region,self.line_number)
        # En vrai je pense que il y a pas besoin de la node "Else"
        # Parce que si on a un deuxième bloc dans if, c'est forcément un else
        # à méditer
        node_else = self.Ana_terminal(13) # else
        if node_else.value == "ERREUR":
            return Node("Epsilon",self.region,self.line_number)
        else:
            self.Ana_terminal(5) # :
            node_res.add_children(self.Ana_suite())
            node_res.children[-1].parent=node_res
            return node_res
    
    def Ana_expr_or(self) :
        node1 = self.Ana_expr_and()
        node2 = self.Ana_expr_or_prime()
        if node2.value == "epsilon":
            return node1
        else:
            node_res = Node("Or",self.region,self.line_number)
            node1.parent=node_res
            node_res.add_children(node1)
            node2.parent=node_res
            node_res.add_children(node2)
            self.type_expression = BoolType()
            return node_res
    
    def Ana_expr_or_prime(self) :
        node_or = self.Ana_terminal(27) # or
        if node_or.value == "ERREUR":
            return Node("epsilon",self.region,self.line_number)
        else:
            return self.Ana_expr_or()
    
    def Ana_expr_and(self) :
        node1 = self.Ana_expr_not()
        node2 = self.Ana_expr_and_prime()
        if node2.value == "epsilon":
            return node1
        else:
            node_res = Node("And",self.region,self.line_number)
            node1.parent=node_res
            node_res.add_children(node1)
            node2.parent=node_res
            node_res.add_children(node2)
            self.type_expression = BoolType()
            return node_res
    
    def Ana_expr_and_prime(self) :
        node_and = self.Ana_terminal(26) # and
        if node_and.value == "ERREUR":
            return Node("epsilon",self.region,self.line_number)
        else:
            return self.Ana_expr_and()
        
    def Ana_expr_not(self) : 
        """< expr_not >   :  < expr_comp > (30)
                        |   not < expr_not > (31)
        """
        if self.tokens[self.current] == 8 : # not 
            node31 = Node("Not",self.region,self.line_number)
            self.Ana_terminal(8) # not
            nextNode = self.Ana_expr_not()
            if nextNode.value == "epsilon" : # si on trouve epsilon on le remonte
                return nextNode
            nextNode.parent=node31
            node31.add_children(nextNode)
            self.type_expression = BoolType()
            return node31
        else : 
            nextNode = self.Ana_expr_comp()
            if self.erreur == True : # erreur true pdt enfants
                return Node("ERREUR",self.region,self.line_number)
            return nextNode
    
    def Ana_expr_comp(self) :
        """< expr_comp>  :  < exrp_add> < expr_comp’> (32)"""
        addNode = self.Ana_expr_add()
        if addNode.value == "ERREUR":
            return addNode
        nextNode = self.Ana_expr_comp_prime()
        if nextNode.value == "epsilon":
            return addNode
        else:
            node32 = Node(nextNode.value,nextNode.region,nextNode.ligne,nextNode.parent)
            addNode.parent=node32
            node32.add_children(addNode)
            node32.add_children(nextNode.children[0])
            node32.children[-1].parent=node32
            self.type_expression = BoolType()
            return node32

    def Ana_expr_comp_prime(self) :    
        """<expr_comp’> :   ^ (33)
	                    |   <E <expr_comp> (34)
	                    |   >E <expr_comp> (35)
                        |   != <expr_comp> (36)
                        |   == <expr_comp> (37)
        """
        if self.tokens[self.current] == 20 : # < regle 34
            self.avance()
            node34 = Node("LT",self.region,self.line_number)
            nodeComp = self.Ana_expr_comp()
            if nodeComp.value == "ERREUR":
                return Node("ERREUR",self.region,self.line_number)
            nodeComp.parent=node34
            node34.add_children(nodeComp)
            self.type_expression = BoolType()
            return node34
        
        elif self.tokens[self.current] == 21 : # > regle 35
            self.avance()
            node35 = Node("GT",self.region,self.line_number)
            nodeComp = self.Ana_expr_comp()
            if nodeComp.value == "ERREUR":
                return Node("ERREUR",self.region,self.line_number)
            nodeComp.parent=node35
            node35.add_children(nodeComp)
            self.type_expression = BoolType()
            return node35
        
        elif self.tokens[self.current] == 22 : # <= regle 34 bis
            self.avance()
            node35 = Node("LTE",self.region,self.line_number)
            nodeComp = self.Ana_expr_comp()
            if nodeComp.value == "ERREUR":
                return Node("ERREUR",self.region,self.line_number)
            nodeComp.parent=node35
            node35.add_children(nodeComp)
            self.type_expression = BoolType()
            return node35
        
        elif self.tokens[self.current] == 23 : # >= regle 35 bis
            self.avance()
            node35 = Node("GTE",self.region,self.line_number)
            nodeComp = self.Ana_expr_comp()
            if nodeComp.value == "ERREUR":
                return Node("ERREUR",self.region,self.line_number)
            nodeComp.parent=node35
            node35.add_children(nodeComp)
            self.type_expression = BoolType()
            return node35
        
        elif self.tokens[self.current] == 24: # '!=' regle 36
            self.avance()
            node36 = Node("Not Equal",self.region,self.line_number)
            nodeComp = self.Ana_expr_comp()
            if nodeComp.value == "ERREUR":
                return Node("ERREUR",self.region,self.line_number)
            nodeComp.parent=node36
            node36.add_children(nodeComp)
            self.type_expression = BoolType()
            return node36 
        
        elif self.tokens[self.current] == 25: # '==' regle 37
            self.avance()
            node37 = Node("Equal",self.region,self.line_number)
            nodeComp = self.Ana_expr_comp()
            if nodeComp.value == "ERREUR":
                return Node("ERREUR",self.region,self.line_number)
            nodeComp.parent=node37
            node37.add_children(nodeComp)
            self.type_expression = BoolType()
            return node37
        
        else : # si epsilon 
            nodeEpsilon = Node("epsilon",self.region,self.line_number)
            return nodeEpsilon


    def Ana_expr_add(self) :
        """ < expr_add>  :   < expr_mult> < expr_add’> (40) 
        """
        multNode = self.Ana_expr_mult()
        addPrimeNode = self.Ana_expr_add_prime()
        if addPrimeNode.value == "epsilon":
            return multNode
        else:
            node40 = Node(addPrimeNode.value,addPrimeNode.region,addPrimeNode.ligne,addPrimeNode.parent)
            multNode.parent=node40
            node40.add_children(multNode)
            node40.add_children(addPrimeNode.children[0])
            node40.children[-1].parent=node40
            return node40

    
    def Ana_expr_add_prime(self) :
        node_plus = self.Ana_terminal(15) # +
        if node_plus.value == "ERREUR":
            self.erreur = False
            node_moins = self.Ana_terminal(16) # -
            if node_moins.value == "ERREUR":
                self.erreur = False
                return Node("epsilon",self.region,self.line_number)
            else:
                self.type_expression = IntType()
                node_res = Node("Sub",self.region,self.line_number)
                node_res.add_children(self.Ana_expr_add())
                node_res.children[-1].parent=node_res
                return node_res
        else:
            self.type_expression = AnyType()
            node_res = Node("Add",self.region,self.line_number)
            node_res.add_children(self.Ana_expr_add())
            node_res.children[-1].parent=node_res
            return node_res
        
    
    def Ana_expr_mult(self) :
        negNode = self.Ana_expr_neg()
        multPrimeNode = self.Ana_expr_mult_prime()
        if multPrimeNode.value == "epsilon":
            return negNode
        else:
            resNode = Node(multPrimeNode.value,multPrimeNode.region,multPrimeNode.ligne,multPrimeNode.parent)
            negNode.parent=resNode
            resNode.add_children(negNode)
            resNode.add_children(multPrimeNode.children[0])
            resNode.children[-1].parent=resNode            
            return resNode
        
        
    def Ana_expr_mult_prime(self) :
        if self.tokens[self.current] == 17 :
            self.type_expression = IntType()
            n = Node("Mult",self.region,self.line_number)
            self.Ana_terminal(17)
            m = self.Ana_expr_mult()
            if (m.value != "epsilon") :
                m.parent=n
                n.add_children(m)
            return n
                
        elif self.tokens[self.current] == 18 :
            self.type_expression = IntType()
            n = Node("Div",self.region,self.line_number)
            self.Ana_terminal(18)
            m = self.Ana_expr_mult()
            if (m.value != "epsilon") :
                m.parent=n
                n.add_children(m)
            return n

        elif self.tokens[self.current] == 19 :
            self.type_expression = IntType()
            n = Node("Modulo",self.region,self.line_number)
            self.Ana_terminal(19)
            m = self.Ana_expr_mult()
            if (m.value != "epsilon") :
                m.parent=n
                n.add_children(m)
            return n
                
        else :
            n = Node("epsilon",self.region,self.line_number)
            return n
    
    
    def Ana_expr_neg(self) :
        if self.tokens[self.current] == 16 :
            self.type_expression = IntType()
            n = Node("NEG",self.region,self.line_number)
            self.Ana_terminal(16)
            m = self.Ana_expr_neg()
            if (m.value != "epsilon") :
                m.parent=n
                n.add_children(m)
            return n
            
        else :
            return self.Ana_expr_parenthese()
            
    
    def Ana_expr_parenthese(self) :
        if self.tokens[self.current] == 2 : # (
            n1 = Node("list_element",self.region,self.line_number)
            self.Ana_terminal(2)
            m = self.Ana_expr_or()
            if (m.value != "epsilon") :
                n = m
            if self.tokens[self.current] != 3 :
                m = Node("ERREUR",self.region,self.line_number)
                self.erreur = True
                return m
            else:
                self.Ana_terminal(3)
            n.parent=n1
            n1.add_children(n)
            m = self.Ana_expr_crochet()
            if (m.value != "epsilon") :
                for child in m.children:
                    child.parent=n1
                    n1.add_children(child)
            else :
                return n
            return n1
            
        else :
            n = Node("list_element",self.region,self.line_number)
            node = self.Ana_expr()
            node.parent=n
            n.add_children(node)
            m = self.Ana_expr_crochet()
            if (m.value != "epsilon") :
                nb_child = 0
                for child in m.children:
                    nb_child += 1
                    child.parent=n
                    n.add_children(child)
                self.type_expression = AnyType()
            else :
                return node
            return n

    
    def Ana_expr_crochet(self) :
        if self.tokens[self.current] == 9 : # [
            n = Node("Crochet",self.region,self.line_number)
            self.Ana_terminal(9) # [
            m = self.Ana_expr_or()
            if (m.value != "epsilon") :
                m.parent=n
                n.add_children(m)
            if self.tokens[self.current] == 10 : # ]
                self.Ana_terminal(10)
                new_crochet = self.Ana_expr_crochet()
                if new_crochet.value != "epsilon":
                    n.add_children(new_crochet.children[0])
                    n.children[-1].parent=n
            else :
                m = Node("ERREUR",self.region,self.line_number)
                self.erreur = True
                return m
            return n
                    
        else :
            n = Node("epsilon",self.region,self.line_number)
            return n
            
    
    def Ana_expr(self) :
        if self.tokens[self.current] == 9 : # [
            self.Ana_terminal(9) # [
            m, list_size = self.Ana_X()
            if (m.value != "epsilon") :
                self.type_expression = ListType()
                m.value = f"List - {list_size}"
                m.ligne=self.line_number
                m.region=self.region
            else:
                # Dans ce cas, c'est une liste vide logiquement
                self.type_expression = ListType()
                m = Node("List - 0",self.region,self.line_number)
            if self.tokens[self.current] != 10 :
                n = Node("ERREUR",self.region,self.line_number)
                return n
            else:
                self.Ana_terminal(10) # Pour avancer
            return m
        
        elif type(self.tokens[self.current])==tuple and self.tokens[self.current][0] == 35 :
            
            n = Node("Call",self.region,self.line_number)
            node35 = self.Ana_terminal(35)
            node35.parent=n
            n.add_children(node35)
            m = self.Ana_C(call=True, fun_name=node35.value.split(': ')[1])
            if (m.value == "epsilon") :
                return node35
            m.value = "Parameters" # On renomme en parameters plutôt que parenthèses
            m.parent=n
            n.add_children(m)
            try:
                self.type_expression = self.tds[0].identifiants[node35.value.split(': ')[1]].type
            except KeyError:
                self.type_expression=self.param_compteur
            return n
                    
        else :
            return self.Ana_const()
            
    
    def Ana_C(self, call=False, fun_name=None) :
        if self.tokens[self.current] == 2 :
            n = Node("Parenthèses",self.region,self.line_number)
            self.Ana_terminal(2)
            for child in self.Ana_X(call=call, fun_name=fun_name)[0].children:
                child.parent=n
                n.add_children(child)
            if self.tokens[self.current] != 3 :
                m = Node("ERREUR",self.region,self.line_number)
                self.erreur = True
                return m
            else:
                self.Ana_terminal(3) # Pour avancer
            return n
        
        else :
            n = Node("epsilon",self.region,self.line_number)
            return n
    
    
    def Ana_const(self) :
        if self.tokens[self.current] == 28 : # True
            self.Ana_terminal(28) # True
            self.type_expression = BoolType()
            return Node("True",self.region,self.line_number)
            
        elif self.tokens[self.current] == 29 : # False
            self.Ana_terminal(29) # False
            self.type_expression = BoolType()
            return Node("False",self.region,self.line_number)
            
        elif self.tokens[self.current] == 30 : # None
            self.Ana_terminal(30) # None
            self.type_expression = AnyType()
            return Node("None",self.region,self.line_number)
        
        elif type(self.tokens[self.current])==tuple :
            if self.tokens[self.current][0] == 33 :
                n = Node("Integer",self.region,self.line_number)
                # Le type d'expression est changé dans terminal
                n.add_children(self.Ana_terminal(33)) # Integer
                n.children[-1].parent=n
                return n
            
            elif self.tokens[self.current][0] == 34 :
                n = Node("String",self.region,self.line_number)
                # Le type d'expression est changé dans terminal
                n.add_children(self.Ana_terminal(34)) # String
                n.children[-1].parent=n
                return n
            
            else :
                m = Node("ERREUR",self.region,self.line_number)
            self.erreur = True
            return m
        

        else :
            m = Node("ERREUR",self.region,self.line_number)
            self.erreur = True
            return m
            

    def Ana_terminal(self,terminal): #terminal est sous la forme d'un token
        token = self.tokens[self.current]
        if token == terminal or (type(token) == tuple and token[0] == terminal):
            self.avance()
            if token == 31:
                self.current_indentation += 1
                return Node("BEGIN",self.region,self.line_number)
            elif token == 32:
                self.current_indentation -= 1
                if self.current_indentation == 0:
                    self.region = 0
                return Node("END",self.region,self.line_number)
            elif token == 36:
                return Node("EOF",self.region,self.line_number)
            elif token == 0:
                self.line_number += 1
                return Node("NEWLINE",self.region,self.line_number)
            elif type(token) == tuple:
                if token[0] == 33:
                    self.type_expression = IntType()
                    return Node(f"Int: {token[1]}",self.region,self.line_number)
                elif token[0] == 34:
                    self.type_expression = StringType()
                    return Node(f"Str: {token[1]}",self.region,self.line_number)
                elif token[0] == 35: # Ident
                    if not self.fun_def and not self.set_ident and not self.new_for:                        
                        try:
                            self.type_expression = self.tds[self.region].identifiants[f"{token[1]}"].type
                        except KeyError:
                            try:
                                self.type_expression = self.tds[0].identifiants[f"{token[1]}"].type
                            except KeyError:
                                self.type_expression=self.param_compteur

                    return Node(f"Ident: {token[1]}",self.region,self.line_number)
            else:
                return Node(list(self.table_tokens.keys())[list(self.table_tokens.values()).index(token)],self.region,self.line_number)
        else:
            self.erreur=True
            return Node("ERREUR",self.region,self.line_number)
            # Faut laisser la node ERREUR pour que le parent sache qu'il y a eu une erreur
            # Genre c'est vraiment utile

    def transform_to_left_associative(self, node: Node):
        if len(node.children) == 0:
            return node

        # Check if the current node is one of the operations to be transformed
        if node.value in {"Add", "Sub", "Mult", "Div", "Modulo", "And", "Or"}:
            # List to accumulate nodes in the current right-skewed chain
            nodes_chain = []
            nodes_chain_name = []
            nodes_chain_region = []
            nodes_chain_line = []
            # Traverse to collect all nodes in the chain of the same operation
            current = node
            while current and (current.value == node.value or
                               (node.value == "Add" and current.value == "Sub") or
                               (node.value == "Sub" and current.value == "Add") or
                               (node.value == "Mult" and current.value in ["Mult", "Div", "Modulo"]) or
                               (node.value == "Div" and current.value in ["Mult", "Div", "Modulo"]) or
                               (node.value == "Modulto" and current.value in ["Mult", "Div", "Modulo"])):
                if len(current.children) == 2:
                    nodes_chain.append(current.children[0])
                    nodes_chain_name.append(current.value)
                    nodes_chain_region.append(current.region)
                    nodes_chain_line.append(current.ligne)
                    current = current.children[1]
                else:
                    break
            
            # Add the last node (which might not have been added in the loop)
            nodes_chain.append(current)
            
            # Reconstruct the left-associative tree from the accumulated nodes
            new_root = nodes_chain.pop(0)
            while nodes_chain:
                left_node = new_root
                right_node = nodes_chain.pop(0)
                new_root = Node(nodes_chain_name.pop(0),nodes_chain_region.pop(0),nodes_chain_line.pop(0))
                new_root.add_children(left_node)
                new_root.add_children(right_node)
            
            # Recursively transform the new left-associative tree
            for i, child in enumerate(new_root.children):
                new_root.children[i] = self.transform_to_left_associative(child)
            
            return new_root
        # Recursively transform children of the current node
        for i, child in enumerate(node.children):
            node.children[i] = self.transform_to_left_associative(child)
        
        return node
    
    def change_type(self, fun_name, current_param, old_type, new_type):
        # Faut commencer par changer le type des paramètres dans l'entrée de la fonction
        self.tds[0].identifiants[fun_name].parametres[current_param][1] = new_type
        
        # Ensuite, faut parcourir la TDS pour changer toutes les occurences de l'ancien type
        for tds in self.tds.values():
            for symbole in tds.identifiants.values():
                if symbole.type == old_type:
                    symbole.type = new_type
                # On parcourt aussi les paramètres parce que quand des fonctions s'appellent entre elles c'est utile
                for param in symbole.parametres:
                    if param[1] == old_type:
                        param[1] = new_type