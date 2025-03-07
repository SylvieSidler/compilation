from Lexer import Lexer
from Abstract import Abstract
from Node import draw_tree


lexer = Lexer([c for c in """x(y, z,)
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """2-3
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """if x == 0:
    x = 2
else: print("test")"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
def add(x,y,):
    return x+y
add(2,3,)
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
def add(x,y,):
    return x+y
def sub(x,y,):
    return y-x
def mult(x,y,):
    return x*y
print(add(2,3,))
print(sub(2,5,))
print(mult(2,3,))
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# print(lexer.lexique)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
for i in [1,2,3,] : print(i)
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
x[0 and 1] == 2
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
x[0 and 1] = 2
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
def f(a,b,c,):
    return a+b+c
f(1,2,3,)
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
if l[(((i+1)*2)%2)//2] == 4:
    print("Bravo ! Tu as trouvé un secret.")
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
1 - 2 - 3 + 4 + 5
"""]) # Pour vérifier que les + penchent à gauche
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
1 * 2 * 3 // 4 // 5 % 6 % 7 * 8 * 9
"""]) # Pour vérifier les mult que ça penche à gauche
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)


lexer = Lexer([c for c in """
a and b and c or d or e and f
"""]) # Pour vérifier les mult que ça penche à gauche
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# abstract.Ana_file()
# print(abstract.res)
# draw_tree(abstract.res, lexer.lexique)

from Semantic_analysis import SemanticAnalyzer
from Node import Node

print("\nTest 1 -> valide : est une liste d'éléments du même type\n")

lexer = Lexer([c for c in """for x in [1, 2, 3,]:"""]) # Pour vérifier les mult que ça penche à gauche
tokens = lexer.automate_main()
print(tokens)
abstract = Abstract(tokens)
nodeRes = abstract.Ana_stmt()
print(nodeRes)
print(abstract.tds[0])
sem = SemanticAnalyzer(nodeRes, abstract.tds)
sem.check_forIn_type(nodeRes, 0)
print(sem.errors)


print("\n\ntest 2 -> erreur : pas une liste\n")

lexer = Lexer([c for c in """for x in 42:"""]) # Pour vérifier les mult que ça penche à gauche
tokens = lexer.automate_main()
print(tokens)
abstract = Abstract(tokens)
nodeRes = abstract.Ana_stmt()
print(nodeRes)
print(abstract.tds[0])
sem = SemanticAnalyzer(nodeRes, abstract.tds)
sem.check_forIn_type(nodeRes, 0)
print(sem.errors)
print("\n\ntest 3 -> erreur type dans la liste\n")

lexer = Lexer([c for c in """for x in [1, 2, 3,]:"""]) # Pour vérifier les mult que ça penche à gauche
tokens = lexer.automate_main()
print(tokens)
abstract = Abstract(tokens)
nodeRes = abstract.Ana_stmt()
print(nodeRes)
print(abstract.tds[0])
sem = SemanticAnalyzer(nodeRes, abstract.tds)
sem.check_forIn_type(nodeRes, 0)
print(sem.errors)


for i in [] : 
    print(i)