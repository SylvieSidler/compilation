import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Semantic_analysis import SemanticAnalyzer
from Abstract import Abstract
from Lexer import Lexer
from Syntax_analysis import Syntax_analysis
from Test import Test

def print_errors(errors: list) :
    for error in errors :
        print(error)


def test(char):
    print(char)

    # fait l'analyse
    syntax = Syntax_analysis(char,add_eof=True)
    syntax.run()
    
    # affiche la liste des tokens
    # print("\nLa liste des tokens : ")
    # print(syntax.tokens)
    # print("\nLe lexique : ")
    # print(syntax.lexer.lexique)
    # print(syntax.parser.erreur)
    # print(syntax.parser.res)  # Pour voir le résultat du parsing
    # syntax.draw_tree(filename="tree", debug_region=True)
    
    # print("\nTDS : ")
    # for key, value in syntax.abstract.tds.items():
    #     print(f"TDS_{key} : {value}")
        #print(f"{key} : {value.toStr(sa.lexer.lexique)}")
    
    # Initiate Semantic Analysis
    if hasattr(syntax.abstract, 'res') and hasattr(syntax.abstract, 'tds'):
        analyzer = SemanticAnalyzer(syntax.abstract.res, syntax.abstract.tds, syntax.lexer.lexique)
        semantic_errors = analyzer.analyze()

        # Print semantic analysis errors
        if semantic_errors:
            print("Semantic Errors Found:")
            print_errors(semantic_errors)
    else:
        print("No AST or TDS available for semantic analysis.")

    return


def testOLD(char) : 
    lexer = Lexer([c for c in char]) 
    tokens = lexer.automate_main()
    # print(tokens)
    abstract = Abstract(tokens)
    nodeRes = abstract.Ana_stmts()
    # print(nodeRes)
    # print(abstract.tds[0])
    sem = SemanticAnalyzer(nodeRes, abstract.tds, )
    print_errors(sem.analyze())


def test1():
    """ Test de la fonction check_forIn_type
    """
    print("\nTest 1 -> valide : est une liste d'éléments du même type\n")
    char = """for x in [1, 2, 3,]:
    print(x)
"""
    test(char)
    

    print("\n\ntest 2 -> erreur : pas une liste\n")
    char = """for x in 42:
    print(x)
"""
    test(char)

    print("\n\ntest 3 -> erreur type dans la liste\n")
    char = """for x in [1, "2", True,]:
    print(x)
"""
    test(char)

    print("\n\ntest 4 -> itération dans la liste vide \n")
    char = """for x in []:
    print(x)
"""
    test(char)


def test2() :
    """test de la fonction `check_var_unmodified`"""

    print("\nTest 1 -> `x` garde le type int")
    test("""x = 5
x = 10
""")
    
    print("\nTest 2 -> ERREUR : `x` change à bool")
    test("""x = 5
x = [1, 2, 3,]
""")

    print("\nTest 3 -> `x` garde le type str")
    test("""x = "hello"
x = "world"
""")
    
    print("\nTest 4 -> ERREUR : `x` change à None") 
    test("""x = "hello"
x = None
""")
    # TODO : Variable of type None is assigned None (region 0).
    # Error: String cannot be assigned to variable of type None (region 0).
    
    print("\nTest 5 -> `x` garde le type bool")
    test("""x = True
x = False
""")
    
    print("\nTest 6 -> ERREUR : `x` change à str")
    test("""x = True
x = "False"
""")
    
    print("\nTest 7 -> `x` garde le type list")
    test("""x = [1, 2, 3,]
x = [4, 5, 6,]
""")
    
    print("\nTest 8 -> ERREUR : `x` change à int")
    test("""x = [1, 2, 3,]
x = 42
""")
    
    print("\nTest 9 -> `x` change de type de liste mais c'est pas grave c'est toujours une liste")
    test("""x = [1, 2, 3,]
x = ["4", "5", "6",]
""")


def test3():
    Test("tests/testSemSyl.txt")


if __name__ == '__main__':
    test1()
    test2()
    test3()


    # def check_func_return(self, node: Node, current_region: int):
    #     """ Vérifie que les fonctions retournent bien une valeur de leur type de retour\n
    #     retourne : 1 si erreur, type de retour sinon
    #     """
    #     # le node "return" a 1 children : ident
    #     if node is None or not node.children or len(node.children) != 1 :
    #         self.errors.append(f"Error: (region {current_region}).")
    #         return 1
    #     if self.tds[current_region].identifiants[identKey].utilite == "fonction":
    #         identKey = self.tds[current_region].fun_name
    #         identType = self.tds[0].identifiants[identKey].type
    #         return 0
    #     else:
    #         self.errors.append(f"Error:  (region {current_region}).")
    #     return 0
