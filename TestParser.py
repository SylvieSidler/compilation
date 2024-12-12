from Parser import Parser
from Lexer import Lexer

### Ana_def et Ana_P
"""<def>    :	def <ident> (P) : <suite> <def> (3)
	        |	^ (4)

        P   :   <ident>, P (5)
            |	^ (6)
"""
# print("--- Ana_def ---")
# print("-- Simple")
# p = Parser([1,(35,2),2, (35,2),4, 3,5])
# n = p.Ana_def()
# print("arbre :\n",n)

# print("-- double")
# p = Parser([1,(35,2),2, (35,2),4,(35,3),4, 3,5])
# n = p.Ana_def()
# print("arbre :\n",n)

# print("-- erreur P virgule manquante")
# p = Parser([1,(35,2),2, (35,2),(35,3),4, 3,5])
# n = p.Ana_def()
# print("arbre :\n",n)

# print("-- pas d'args (P -> epsilon)")
# p = Parser([1,(35,2),2, 3,5])
# n = p.Ana_def()
# print("arbre :\n",n)

# print("-- erreur identificateur") 
# p = Parser([1,(35,2),2, (35,2),4,4, 3,5])
# n = p.Ana_def()
# print("arbre :\n",n)


######### test Général #########
print("\n--- TEST GÉNÉRAL 1 ---\n")
programmeErreur = [c for c in """def fonction () : 
    return 3
"""] 
# erreur : retour à la ligne après indentation est interdit par la grammaire
lexer = Lexer(programmeErreur)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)

print("\n--- TEST GÉNÉRAL 2 ---\n")
programmeErreur2 = [c for c in """def fonction (x,y,) : 
    return x
x = 3"""]
# manque le Newline à la fin du fichier
# [1, (35, 0), 2, (35, 1), 4, (35, 2), 4, 3, 5, 0, 31, 6, (35, 1), 0, 32, (35, 1), 11, (33, 3), 36]
lexer = Lexer(programmeErreur2)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)

programme2 = [c for c in """def fonction (x,y,) : 
    return x
x = 3
"""]
# [1, (35, 0), 2, (35, 1), 4, (35, 2), 4, 3, 5, 0, 31, 6, (35, 1), 0, 32, (35, 1), 11, (33, 3), 36]
lexer = Lexer(programme2)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)
