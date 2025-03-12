from Lexer import Lexer
from Parser import Parser
from Abstract import Abstract
from Node import draw_tree

class Syntax_analysis:
    """Classe qui regroupe le lexer et le parser"""
    
    def __init__(self, code, add_eof=False):
        """Initialise l'analyse avec le code fournit. Mettre add_eof à True si on donne une string sans EOF.

        Args:
            code (String): Le code à analyser.
            add_eof (bool, optional): Ajoute un EOF à la fin du code si mit à True. Defaults to False.
        """
        self.code = code
        self.add_eof = add_eof
    
    def run(self):
        """Fonction pour lancer l'analyse syntaxique. Crée le lexer, le parser et l'abstract. Si une erreur est détectée dans le parser, on passe pas à l'abstract.
        """
        self.lexer = Lexer([c for c in self.code])
        self.tokens = self.lexer.automate_main()
        if None in self.tokens:
            self.lexer_erreur = True
            self.erreur = True
            return # Erreur dans le lexer donc on va pas dans le parser
        else:
            self.lexer_erreur = False
        if self.add_eof:
            self.tokens.append(36)
        self.parser = Parser(self.tokens)
        self.parser.Ana_file()
        if not self.parser.erreur:
            self.erreur = False
            self.abstract = Abstract(self.tokens)
            self.abstract.Ana_file()
        else:
            self.erreur = True
            
    def print_parser(self):
        """Affiche le résultat du parser. Utile pour le debuggage.
        """
        if not self.lexer_erreur:
            print(self.parser.res)
        else:
            print("Impossible d'afficher le parser suite à une erreur dans le lexer.")
    
    def print(self):
        """Affiche le résultat de l'abstract. Moins bien que draw_tree.
        """
        if not self.erreur:
            print(self.abstract.res)
        else:
            print("Impossible d'afficher l'abstract suite à une erreur dans le parser.")
        
    def draw_tree(self, filename="tree", debug_region=False):
        """Dessine l'arbre de l'abstract.
        """
        if not self.erreur:
            if debug_region:
                draw_tree(self.abstract.res, self.lexer.lexique, filename=filename, debug_region=True)
            else:
                draw_tree(self.abstract.res, self.lexer.lexique, filename=filename)
        else:
            print("Impossible de dessiner l'arbre suite à une erreur dans le parser.")
        
    def __str__(self):
        self.print()