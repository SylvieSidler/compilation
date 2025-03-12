
from Semantic_analysis import SemanticAnalyzer
from Node import Node
from Abstract import Abstract
from Lexer import Lexer

print("\nTest 1 -> valide : est une liste d'éléments du même type\n")

lexer = Lexer([c for c in """for x in [1, 2, 3,]:"""]) 
tokens = lexer.automate_main()
print(tokens)
abstract = Abstract(tokens)
nodeRes = abstract.Ana_stmt()
print(nodeRes)
sem = SemanticAnalyzer(nodeRes, abstract.tds)
sem.check_forIn_type(nodeRes, 0)
print(sem.errors)


print("\n\ntest 2 -> erreur : pas une liste\n")

lexer = Lexer([c for c in """for x in 42:"""]) 
tokens = lexer.automate_main()
print(tokens)
abstract = Abstract(tokens)
nodeRes = abstract.Ana_stmt()
print(nodeRes)
sem = SemanticAnalyzer(nodeRes, abstract.tds)
sem.check_forIn_type(nodeRes, 0)
print(sem.errors)
print("\n\ntest 3 -> erreur type dans la liste\n")

lexer = Lexer([c for c in """for x in [1, "2", True,]:"""]) 
tokens = lexer.automate_main()
print(tokens)
abstract = Abstract(tokens)
nodeRes = abstract.Ana_stmt()
print(nodeRes)
sem = SemanticAnalyzer(nodeRes, abstract.tds)
sem.check_forIn_type(nodeRes, 0)
print(sem.errors)


for i in [] : 
    print(i)