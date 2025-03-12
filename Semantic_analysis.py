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
        self.errors = []  # Stocke les erreurs sémantiques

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
        if node.value == "set":  
            if self.check_variable_declaration(node, current_region) == 0 : # si variable bien déclarée -> vérifie type de var pas modifié
                self.check_var_unmodified(node, current_region)

        # Vérification des appels de fonction
        if node.value == "Call":  
            self.check_function_call(node, current_region)

        # Vérification des return statements
        if node.value == "return":  
            self.check_return_statement(node, current_region)

        # Marquer les variables comme utilisées
        if node.value.startswith("Ident: "):
            var_name = node.value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):
                if var_name in self.tds[region].identifiants:
                    self.tds[region].identifiants[var_name].used = True

        # Vérification du type d'itération dans les boucles 'for'
        if node.value == "For":
            self.check_forIn_type(node, current_region)

        # Vérification récursive des noeuds enfants
        for child in node.children:
            self.traverse(child, child.region)

    def check_function_def(self,node:Node,current_region:int):
        pass

    def check_variable_declaration(self, node: Node, current_region: int):
        """
        Vérification que la variable a été déclarée avant d'être utilisée.
        """
        var_name = node.children[0].value.split(": ")[1]
        if var_name not in self.tds[current_region].identifiants:
            self.errors.append(f"Error: Variable '{var_name}' utilisée avant déclaration dans la région {current_region}.")
            return 1
        return 0
    
    def check_function_call(self, node: Node, current_region: int):
        """
        Vérification que la fonction existe et que les paramètres correspondent.
        """
        func_name = node.children[0].value.split(": ")[1]
        if func_name not in self.tds[0].identifiants:  # Fonctions stockées dans la région globale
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
        if node.value.startswith("Int: "):
            return int
        elif node.value.startswith("Str: "):
            return str
        elif node.value in {"True", "False"}:
            return bool
        elif node.value.startswith("Ident: "):
            var_name = node.value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):  
                if var_name in self.tds[region].identifiants:
                    return self.tds[region].identifiants[var_name].type
        return None  # Type inconnu
    
    def check_forIn_type(self, node: Node, current_region: int):
        """ Vérifie le type d'itération dans une boucle for `for x in e:` :
        - `e` doit etre une liste
        - chaque élément de `e` doit être le même que celui de `x`
        retourne : 1 si erreur, 0 sinon 
        """
        # un node "For" a 3 children : Indent, List, bloc
        if node is None or not node.children or len(node.children) != 3:
            self.errors.append(f"Error: Syntaxe invalide dans la boucle 'for' (région {current_region}).")
            return 1
        if ("List" not in node.children[1].value): # si `e` n'est pas une liste
            self.errors.append(f"Error: Type d'itération invalide dans la boucle 'for' (région {current_region}) : on doit itérer dans une liste.")
            return 1
        else: # si `e` est une liste
            if  "List - 0" not in node.children[1].value : # si la liste n'est pas vide
                identType = node.children[1].children[0].value # type de l'identifiant `x`
                for child in node.children[1].children: # pour chaque élément de `e`
                    if child.value != identType : 
                        self.errors.append(f"Error: Type d'itération invalide dans la boucle 'for' (région {current_region}) : les éléments de la liste doivent avoir le même type.")
                        return 1
        return 0
    
    def check_var_unmodified(self, node: Node, current_region: int):
        """ Vérifie que les variables ne sont pas modifiées après leur déclaration.\n
        vérifie que la nouvelle valeur est du même type que celui de la variable\n
        retourne : 1 si erreur, 0 sinon 
        """
        # le node "set" a 2 children : Ident, valeur 
        res = 0
        if node is None or not node.children or len(node.children) != 2 : 
            self.errors.append(f"Error: (region {current_region}).") 
            res = 1 
        valueKey = node.children[0].value.split(": ")[1] 
        valueType = self.tds[current_region].identifiants[valueKey].type 
        identType = node.children[1].value
        dicoTypes = {int: "Integer", str: "String", bool: "True False", list: "List", None: "None"}
        if "list" in str(valueType) and not "List" in identType: 
            self.errors.append(f"Error: {valueType} cannot be assigned to variable of type {identType} (region {current_region}).")
            res = 1
        elif "list" in str(valueType) and "List" in identType: 
            res = 0
        elif identType not in dicoTypes[valueType]: 
            self.errors.append(f"Error: {valueType} cannot be assigned to variable of type {identType} (region {current_region}).") 
            res = 1 
        if res == 0: 
            print(f"Variable of type {identType} is assigned {valueType} (region {current_region}).")
        return res