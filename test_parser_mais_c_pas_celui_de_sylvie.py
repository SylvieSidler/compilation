from Parser import Parser
from Lexer import Lexer

lexer = Lexer([c for c in """if x == 0:
    x = 2
"""])
tokens = lexer.automate_main()
tokens.append(36)
print(tokens)
parser = Parser(tokens)
node = parser.Ana_file()
print(parser.res)
