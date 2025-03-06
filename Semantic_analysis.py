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

