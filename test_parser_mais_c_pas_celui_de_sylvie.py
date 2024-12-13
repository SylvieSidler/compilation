from Parser2 import Parser
from Lexer import Lexer

lexer = Lexer([c for c in """if x == 0:
    x = 2
"""])
tokens = lexer.automate_main()
tokens.append(36)
parser = Parser(tokens)
# parser.Ana_file()
# print(parser.res)

lexer = Lexer([c for c in """
def add(x,y,):
    return x+y
def sub(x,y,):
    return y-x
print(add(2,3,))
print(sub(2,5,))
"""])
tokens = lexer.automate_main()
tokens.append(36)
parser = Parser(tokens)
# parser.Ana_file()
# print(parser.res)


lexer = Lexer([c for c in """
def add(x,y z ijgrn 0 4 + - 4 e):
    return 
x = [1,2,
y = 2
"""])
tokens = lexer.automate_main()
tokens.append(36)
parser = Parser(tokens)
# parser.Ana_file()
# print(parser.res)


lexer = Lexer([c for c in """
for i in [1,2,3,] : print(i)
"""])
tokens = lexer.automate_main()
tokens.append(36)
parser = Parser(tokens)
# parser.Ana_file()
# print(parser.res)

lexer = Lexer([c for c in """
x[0 and 1] == 2
"""])
tokens = lexer.automate_main()
tokens.append(36)
parser = Parser(tokens)
# parser.Ana_file()
# print(parser.res)


lexer = Lexer([c for c in """
x[0 and 1] == 2
"""])
tokens = lexer.automate_main()
tokens.append(36)
parser = Parser(tokens)
# parser.Ana_file()
# print(parser.res)