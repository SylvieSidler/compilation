
from Semantic_analysis import SemanticAnalyzer
from Node import Node
from Abstract import Abstract
from Lexer import Lexer

def test1():
    """ Test de la fonction check_forIn_type
    """
    print("\nTest 1 -> valide : est une liste d'éléments du même type\n")

    lexer = Lexer([c for c in """for x in [1, 2, 3,]:"""]) 
    tokens = lexer.automate_main()
    print(tokens)
    abstract = Abstract(tokens)
    nodeRes = abstract.Ana_stmt()
    # print(nodeRes)
    sem = SemanticAnalyzer(nodeRes, abstract.tds)
    sem.check_forIn_type(nodeRes, 0)
    print(sem.errors)


    print("\n\ntest 2 -> erreur : pas une liste\n")

    lexer = Lexer([c for c in """for x in 42:"""]) 
    tokens = lexer.automate_main()
    print(tokens)
    abstract = Abstract(tokens)
    nodeRes = abstract.Ana_stmt()
    # print(nodeRes)
    sem = SemanticAnalyzer(nodeRes, abstract.tds)
    sem.check_forIn_type(nodeRes, 0)
    print(sem.errors)

    print("\n\ntest 3 -> erreur type dans la liste\n")

    lexer = Lexer([c for c in """for x in [1, "2", True,]:"""]) 
    tokens = lexer.automate_main()
    print(tokens)
    abstract = Abstract(tokens)
    nodeRes = abstract.Ana_stmt()
    # print(nodeRes)
    sem = SemanticAnalyzer(nodeRes, abstract.tds)
    sem.check_forIn_type(nodeRes, 0)
    print(sem.errors)

    print("\n\ntest 4 -> itération dans la liste vide \n")

    lexer = Lexer([c for c in """for x in []:"""]) 
    tokens = lexer.automate_main()
    print(tokens)
    abstract = Abstract(tokens)
    nodeRes = abstract.Ana_stmt()
    print(nodeRes)
    sem = SemanticAnalyzer(nodeRes, abstract.tds)
    sem.check_forIn_type(nodeRes, 0)
    print(sem.errors)

def test2() :
    return

if __name__ == '__main__':
    test1()
    test2()