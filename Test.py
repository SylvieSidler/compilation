from Lexer import Lexer
from Node import Node
from Parser import Parser
from Abstract import Abstract

f = open("demo.txt", "rt")
content = f.read()
print (content)

programme = [c for c in content]

lexer = Lexer(programme)
tokens = lexer.automate_main()
tokens.append(36)
parser = Parser(tokens)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)

assert parser.erreur == False

# faire l'arbre abstrait si pas d'erreur

print("\nPas d'erreur\n")
abstractTree = Abstract(tokens)
node = abstractTree.Ana_file()
node = abstractTree.res
print(node)
