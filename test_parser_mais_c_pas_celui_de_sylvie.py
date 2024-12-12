from Parser import Parser
from Lexer import Lexer

lexer = Lexer([c for c in """if x == 0:
    x = 2"""])
tokens = lexer.automate_main()
parser = Parser(tokens)
node = parser.Ana_stmt()
print(node)
