from Parser import Parser
from Lexer import Lexer

lexer = Lexer([c for c in """if x == 0:
    x = 2
"""])
tokens = lexer.automate_main()
tokens.append(36)
print(tokens)
parser = Parser(tokens)
parser.Ana_file()
# print(parser.res)

lexer = Lexer([c for c in """
def add(x,y,):
    return x+y
print(add(2,3,))"""])
tokens = lexer.automate_main()
tokens.append(36)
parser = Parser(tokens)
print(tokens)
parser.Ana_file()
print(parser.res)