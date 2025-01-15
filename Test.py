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
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)

assert parser.erreur == False

if (parser.erreur == False) : 
    print("\nPas d'erreur\n")
    # faire l'arbre abstrait 
    pass 
