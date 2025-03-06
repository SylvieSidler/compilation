from TDS import TDS
from Symbole import Symbole
from Node import Node

class SemanticAnalyzer:
    def __init__(self, ast_root: Node, tds: dict):
        """
        Initialisation de l'analyseur Semantique
        :param ast_root: Le noeud root de l'Abre Abstrait
        :param tds: Dictionnaire de la table de symbole (region -> TDS instance).
        """
        self.ast_root = ast_root
        self.tds = tds
        self.errors = []  # Stores semantic errors
        self.regions_ouvertes=[0] # pile des régions ouvertes

    def analyze(self):
        """
        Débute l'analyse semantique en traversant l'arbre abstrait
        """
        self.traverse(self.ast_root, 0)  # Start with the global scope
        return self.errors

    def traverse(self, node: Node, current_region: int):
        """
        Fonction qui traverse l'AST de façon récursive pour détecter les erreurs sémantiques
        :param node: Le noeud actuel de l'AST 
        :param current_region: Région (scope) actuelle de la TDS.
        """
        if not node:
            return
        
        # Vérification des déclarations de variables
        if node.value == "set":  
            self.check_variable_declaration(node, current_region)

        # Vérification des appels de fonction
        if node.value == "Call":  
            self.check_function_call(node, current_region)

        # Vérificqtion des retours des stmnt
        if node.value == "return":  
            self.check_return_statement(node, current_region)

        # Vérification des constructeurs comme If, For (à compléter...)
        if node.value in {"If", "For"}:  
            self.check_scope_rules(node, current_region)

        # Vérificqtion récursive des noeuds enfant
        for child in node.children:
            self.traverse(child, current_region)

    def check_variable_declaration(self, node: Node, current_region: int):
        """
        Vérification que la variable a été déclaré avant d'etre utiliser
        """
        var_name = node.children[0].value.split(": ")[1]  # Extract identifier
        if var_name not in self.tds[current_region].identifiants:
            self.errors.append(f"Error: Variable '{var_name}' utilisée avant la declaration dans la region {current_region}.") 

    def check_function_call(self, node: Node, current_region: int):
        """
        Vérification que lque la fonction existe et que les paramètres correspondent 
        """
        func_name = node.children[0].value.split(": ")[1]
        if func_name not in self.tds[0].identifiants:  # Functions dans la région globale
            self.errors.append(f"Error: Fonction '{func_name}' n'est pas déclarée")
        else:
            # Validate parameters
            expected_params = self.tds[0].identifiants[func_name].parametres
            passed_params = len(node.children) - 1  # First child is function name
            if passed_params != len(expected_params):
                self.errors.append(f"Error: Fonction '{func_name}' attendait {len(expected_params)} paramètre(s), mais a reçu {passed_params}")

    def check_return_statement(self, node: Node, current_region: int):
        """
        Vérification que les return statements se trouvent à l'intérieur d'une fonction et qu'ils correspondent au type de la fonction
        """
        func_name = self.tds[current_region].fun_name
        if not func_name:
            self.errors.append(f"Error: 'return' statement utilisé à l'extérieur d'une fonction dans la region {current_region}.")
        else:
            expected_type = self.tds[0].identifiants[func_name].type
            if expected_type is not None and expected_type != self.get_node_type(node.children[0]):
                self.errors.append(f"Error: Fonction '{func_name}' devrait retourner '{expected_type}', mais '{self.get_node_type(node.children[0])}' est renvoyé à la place")

    def check_scope_rules(self, node: Node, current_region: int):
        pass

    def get_node_type(self, node: Node):
        """
        Vérification du genre de noeud d'AST (for type checking).
        """
        if node.value.startswith("Int: "):
            return int
        elif node.value.startswith("Str: "):
            return str
        elif node.value in {"True", "False"}:
            return bool
        elif node.value.startswith("Ident: "):
            var_name = node.value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):  # Check from local to global scope
                if var_name in self.tds[region].identifiants:
                    return self.tds[region].identifiants[var_name].type
        return None  # Unknown type

