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
                print(f"ligne de déclaration : {self.tds[i].identifiants[var_name].ligne_declaration}\nligne d'utilisation : {node.ligne}")
                print(var_name)
                if self.tds[i].identifiants[var_name].ligne_declaration<=node.ligne:
                    print("true")
                    declaration=True
                break

        if not declaration:
            self.errors.append(f"Error l{node.ligne}: Variable '{var_name}' utilisée avant déclaration.")

    def check_function_call(self, node: Node, current_region: int):
        """
        Vérification que la fonction existe et que les paramètres correspondent.
        """
        func_name = node.children[0].value.split(": ")[1]
        declaration = False
        
        # Vérifier si la fonction est prédéfinie
        predefined_functions = ["len", "range", "list"]
        if func_name in predefined_functions:
            return
            
        # Chercher la déclaration de la fonction
        for i in self.regions_ouvertes[::-1]:
            if func_name in self.tds[i].identifiants:
                declaration = True
                break

        if not declaration:
            self.errors.append(f"Erreur ligne {node.ligne}: La fonction '{func_name}' n'a pas été déclarée dans le programme.")
        else:
            expected_params = self.tds[0].identifiants[func_name].parametres
            passed_params = len(node.children) - 1  # Premier enfant = nom de la fonction
            expected_count = len(expected_params)
            
            if passed_params < expected_count:
                missing = expected_count - passed_params
                s = "s" if missing > 1 else ""
                self.errors.append(
                    f"Erreur ligne {node.ligne}: La fonction '{func_name}' n'a pas reçu assez de paramètres. "
                    f"Il manque {missing} paramètre{s}. "
                    f"({passed_params} fourni{s if passed_params > 1 else ''} au lieu de {expected_count} attendu{s if expected_count > 1 else ''})."
                )
            elif passed_params > expected_count:
                excess = passed_params - expected_count
                s = "s" if excess > 1 else ""
                self.errors.append(
                    f"Erreur ligne {node.ligne}: La fonction '{func_name}' a reçu trop de paramètres. "
                    f"Il y a {excess} paramètre{s} en trop. "
                    f"({passed_params} fourni{s if passed_params > 1 else ''} au lieu de {expected_count} attendu{s if expected_count > 1 else ''})."
                )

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

 