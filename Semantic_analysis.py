from TDS import TDS
from Symbole import Symbole
from Node import Node

class SemanticAnalyzer:
    def __init__(self, ast_root: Node, tds: dict):
        """
        Initialisation de l'analyseur Semantique
        :param ast_root: Le noeud root de l'Arbre Abstrait
        :param tds: Dictionnaire de la table de symbole (region -> TDS instance).
        """
        self.ast_root = ast_root
        self.tds = tds
        self.errors = []  # Stores semantic errors
        self.regions_ouvertes=[0] # pile des régions ouvertes

    def analyze(self):
        """
        Débute l'analyse sémantique en traversant l'arbre abstrait.
        """
        self.traverse(self.ast_root, 0)  # Start with the global scope
        self.detect_unused_symbols()  # Check for unused symbols
        return self.errors

    def traverse(self, node: Node, current_region: int):
        """
        Fonction qui traverse l'AST de façon récursive pour détecter les erreurs sémantiques.
        :param node: Le noeud actuel de l'AST 
        :param current_region: Région (scope) actuelle de la TDS.
        """
        if not node:
            return
        
        if node.value == "def":
            self.check_function_def(node,current_region)

        # Vérification des déclarations de variables
        if node.value.startswith("Ident: "):
            var_name = node.value.split(": ")[1]
            self.check_variable_declaration(node, current_region, var_name)

        # Vérification des appels de fonction
        #if node.value == "Call":  
        #    self.check_function_call(node, current_region)

        # Vérification des return statements
        #if node.value == "return":  
        #    self.check_return_statement(node, current_region)

        #Vérifier les types de part et d'autre des opérateurs
        if node.value == "Or" or node.value == "And" or node.value == "Not" or node.value == "LT" or node.value == "GT" or node.value == "LTE" or node.value == "GTE" or node.value == "Not Equal" or node.value == "Equal" or node.value == "Add" or node.value == "Sub" or node.value == "Mult" or node.value == "Div" or node.value == "Modulo" :
            self.check_type_OP(node, current_region)

        #Vérifier que l'on accède à une liste avec des entiers
        if node.value == "List_element" :
            self.check_acces_list(node, current_region)

        #Vérifier les types dans une liste/un tableau
        if node.value == "List" :
            self.check_type_list(node)

        # Marquer les variables comme utilisées
        if node.value.startswith("Ident: "):
            var_name = node.value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):
                if var_name in self.tds[region].identifiants:
                    self.tds[region].identifiants[var_name].used = True

        # Vérification du type d'itération dans les boucles 'for'
        #if node.value == "For":
        #   self.check_forIn_type(node, current_region)

        # Vérification récursive des noeuds enfants
        for child in node.children:
            # gestion de la pile des régions ouvertes
            if child.value == "def":
                self.regions_ouvertes.append(child.region)
            if child.region == 0 and len(self.regions_ouvertes)>1:
                self.regions_ouvertes.pop()

            self.traverse(child, child.region)

    def check_function_def(self,node:Node,current_region:int):
        pass

    def check_variable_declaration(self, node: Node, current_region: int,var_name):
        """
        Vérification que la variable a été déclarée avant d'être utilisée.
        """
        # TODO : check que c'est déclaré avant et pas après dans la tds ? (avec la ligne de déclaration ?)
        # TODO : différencier ici si c'est une fonction ou une variable et enlever la redondance
        declaration=False
        for i in self.regions_ouvertes[::-1] :
            if var_name in self.tds[i].identifiants:
                declaration=True
                break

        if not declaration:
            self.errors.append(f"Error: Variable '{var_name}' utilisée avant déclaration.")

    def check_function_call(self, node: Node, current_region: int):
        """
        Vérification que la fonction existe et que les paramètres correspondent.
        """
        func_name = node.children[0].value.split(": ")[1]
        declaration=False
        for i in self.regions_ouvertes[::-1] :
            if func_name in self.tds[i].identifiants:
                declaration=True
                break

        if not declaration and func_name!= "len" and func_name!="range" and func_name!="list":
            self.errors.append(f"Error: Fonction '{func_name}' n'est pas déclarée.")
        else:
            expected_params = self.tds[0].identifiants[func_name].parametres
            passed_params = len(node.children) - 1  # Premier enfant = nom de la fonction
            if passed_params != len(expected_params):
                self.errors.append(f"Error: Fonction '{func_name}' attend {len(expected_params)} paramètre(s), mais {passed_params} ont été passés.")

    def check_return_statement(self, node: Node, current_region: int):
        """
        Vérification que les return statements sont bien placés et correspondent au type de la fonction.
        """
        func_name = self.tds[current_region].fun_name
        if not func_name:
            self.errors.append(f"Error: 'return' utilisé en dehors d'une fonction (région {current_region}).")
        else:
            expected_type = self.tds[0].identifiants[func_name].type
            returned_type = self.get_node_type(node.children[0])
            if expected_type is not None and expected_type != returned_type:
                self.errors.append(f"Error: Fonction '{func_name}' devrait retourner '{expected_type}', mais '{returned_type}' est renvoyé.")


    def detect_unused_symbols(self):
        """
        Détecte les variables et fonctions déclarées mais jamais utilisées.
        """
        for region, tds in self.tds.items():
            for name, symbol in tds.identifiants.items():
                if hasattr(symbol, "used") and not symbol.used:
                    self.errors.append(f"Warning: {symbol.utilite} '{name}' déclaré mais jamais utilisé.")

    def get_node_type(self, node: Node):
        """
        Détermine le type d'un noeud dans l'AST.
        """
        #print("node_type", node.value)
        if node.value.startswith("Int: "):
            return int
        elif node.value == "Integer" :
            return int
        elif node.value.startswith("Str: "):
            return str
        elif node.value == "String" :
            return str
        elif node.value in {"True", "False"}:
            return bool
        elif node.value.split(' - ')[0] in {"List"} :
            return list
        elif node.value in {"list_element"} :
            list_name = node.children[0].value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):  
                if list_name in self.tds[region].identifiants:
                    type_list_element = self.tds[region].identifiants[list_name].type
                    if type_list_element == list[int] :
                        return int
                    elif type_list_element == list[str] :
                        return str
                    elif type_list_element == list[bool] :
                        return bool
                    elif type_list_element == list or hasattr(type_list_element, "__args__"):
                        return type_list_element
        elif node.value in {"Call"} :
            ident = node.children[0].value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):  
                if ident in self.tds[region].identifiants:
                    return self.tds[region].identifiants[ident].type
        elif node.value.startswith("Ident: "):
            var_name = node.value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):  
                if var_name in self.tds[region].identifiants:
                    return self.tds[region].identifiants[var_name].type
        return None  # Type inconnu
    
    def check_forIn_type(self, node: Node, current_region: int):
        """
        Vérifie le type d'itération dans une boucle for : `for x in e:` 
        `e` doit etre une liste
        chaque élément de `e` doit être le même que celui de `x`
        """
        # un node "For" a 3 children : Indent, List, bloc
        identType = self.get_node_type(node.children[0])
        if (node.children[1].value != "List"): # si `e` n'est pas une liste
            self.errors.append(f"Error: Type d'itération invalide dans la boucle 'for' (région {current_region}).")
        else: # si `e` est une liste
            for child in node.children[1].children: # pour chaque élément de `e`
                if child.value != identType : 
                    self.errors.append(f"Error: Type d'itération invalide dans la boucle 'for' (région {current_region}).")
                    break
        return 
    

    def check_type_OP(self, node: Node, current_region):
        if node.value == "Or" or node.value == "And" or node.value == "Not" :
            return self.check_type_or_and_not(node, current_region)
            
        if node.value == "LT" or node.value == "GT" or node.value == "LTE" or node.value == "GTE" :
            return self.check_type_comp(node, current_region)

        if node.value == "Not Equal" or node.value == "Equal" :
            return self.check_type_equal(node, current_region)

        if node.value == "Add" :
            return self.check_type_add(node, current_region)
        
        if node.value == "Sub" or node.value == "Mult" or node.value == "Div" or node.value == "Modulo" :
            return self.check_type_op(node, current_region)
        
        else :
            return self.get_node_type(node)


    def check_type_or_and_not(self, node: Node, current_region):
        children = node.children
        self.check_type_OP(children[0], current_region)
        if len(children) != 1:
            self.check_type_OP(children[1], current_region)
        return bool


    def check_type_comp(self, node: Node, current_region):
        children = node.children
        type_g = self.get_node_type(children[0])
        if type_g != int and type_g != str and type_g != bool and not hasattr(type_g, "__args__") :
            self.errors.append(f"Error: ligne {node.ligne} Type int ou str ou list ou bool attendu, type {type_g} donné.")
        if len(children) == 1:
            return type_g
        type_d = self.check_type_OP(children[1], current_region)
        if type_d != int and type_d != str and type_d != bool and not hasattr(type_d, "__args__") :
            self.errors.append(f"Error: ligne {node.ligne} Type int ou str ou bool ou list attendu, type {type_d} donné.")
        if type_d != type_g :
            self.errors.append(f"Error: ligne {node.ligne} Deux types différents.")
        return type_g

    def check_type_equal(self, node: Node, current_region):
        children = node.children
        self.check_type_OP(children[0], current_region)
        self.check_type_OP(children[1], current_region)
        return bool
    
    def check_type_add(self, node: Node, current_region):
        children = node.children
        type_g = self.get_node_type(children[0])
        if type_g != int and type_g != str and not(hasattr(type_g, "__args__")) and type_g != list :
            print(hasattr(type_g, "__args__"))
            self.errors.append(f"Error: ligne {node.ligne} Type int ou str ou list attendu, type {type_g} donné.")
        if len(children) == 1:
            return type_g
        type_d = self.check_type_OP(children[1], current_region)
        if type_d != int and type_d != str and not(hasattr(type_d, "__args__")) :
            self.errors.append(f"Error: ligne {node.ligne} Type int ou str ou list attendu, type {type_d} donné.")
        if type_d != type_g and (not(type_d == list and hasattr(type_g, "__args__")) and not(type_g == list and hasattr(type_d, "__args__"))):
            self.errors.append(f"Error: ligne {node.ligne} Deux types différents.")
        return type_g
    
    def check_type_op(self, node: Node, current_region):
        children = node.children
        type_g = self.check_type_OP(children[0], current_region)
        if type_g != int :
            self.errors.append(f"Error: ligne {node.ligne} Type int attendu, type {type_g} donné.")
        if len(children) == 1:
            return int
        type_d = self.check_type_OP(children[1], current_region)
        if type_d != int :
            self.errors.append(f"Error: ligne {node.ligne} Type int attendu, type {type_d} donné.")
        if type_d != type_g :
            self.errors.append(f"Error: ligne {node.ligne} Deux types différents.")
        return int


    def check_acces_list(self, node: Node):
        children = node.children
        for child in children :
            if self.get_node_type(child) != int :
                self.errors.append(f"Error: ligne {node.ligne} Type int attendu, type {self.get_node_type(child)} donné.")

    
    def check_type_list(self, node: Node) :
        children = node.children
        type_l = self.get_node_type(children[0])
        sous_liste_type = None
        if  hasattr(self.get_node_type(children[0]), "__args__") :
            sous_liste_type= self.check_acces_list(self, children[0])
        for child in children :
            if self.get_node_type(child) != type_l :
                self.errors.append(f"Error: ligne {node.ligne} Au moins types différents dans une liste.")
            if  hasattr(self.get_node_type(child), "__args__") :
                sous_liste_type_child = self.check_acces_list(self, child)
                if sous_liste_type == None or sous_liste_type_child != sous_liste_type:
                    self.errors.append(f"Error: ligne {node.ligne} Au moins types différents dans une liste.")
        return type_l
