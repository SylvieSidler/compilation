from Lexer import Lexer
from Abstract import Abstract

lexer = Lexer([c for c in """x(y, z,)
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
print(abstract.Ana_stmts())


lexer = Lexer([c for c in """2-3
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# print(abstract.Ana_stmts())

lexer = Lexer([c for c in """if x == 0:
    x = 2"""])
tokens = lexer.automate_main()
tokens.append(36)
parser = Abstract(tokens)
# print(parser.Ana_stmts())

lexer = Lexer([c for c in """if x <= 0:
    return True
else : print("hello world")"""])
tokens = lexer.automate_main()
tokens.append(36)
parser = Abstract(tokens)
print(parser.Ana_stmts())
print(tokens)