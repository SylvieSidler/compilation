from Lexer import Lexer
from Abstract import Abstract

lexer = Lexer([c for c in """x[0 and 1] = 2
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
# print(abstract.Ana_stmts())


lexer = Lexer([c for c in """2*3
"""])
tokens = lexer.automate_main()
tokens.append(36)
abstract = Abstract(tokens)
print(abstract.Ana_stmts())