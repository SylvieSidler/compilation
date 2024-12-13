from Parser2 import Parser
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

programme1 = [c for c in """def fonction (x,y,) : 
    return x
x = 3
"""]
# [1, (35, 0), 2, (35, 1), 4, (35, 2), 4, 3, 5, 0, 31, 6, (35, 1), 0, 32, (35, 1), 11, (33, 3), 36]
lexer = Lexer(programme1)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme1 = [c for c in """def fonction (x,y) : 
    return x

x = 3
y = 5
z = fonction(x,y)

print(z)"""]
#
lexer = Lexer(programme1)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme2 = [c for c in """y = [1, 2, 3, 4]
for x in y :
    x--
print(y)"""]
#
lexer = Lexer(programme2)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme3 = [c for c in """y = [1, 2, 3, 4]
if y[0] != 0 :
    y[0] = 0
print(y)
"""]
#
lexer = Lexer(programme3)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme4 = [c for c in """y = "test
"

print(y)"""]
#
lexer = Lexer(programme4)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme5 = [c for c in "\nx =!= 5"] # on attend une erreur pas vue au lexer
#
lexer = Lexer(programme5)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme6 = [c for c in """
x = "hello"
y = "there" 
z = "general
kenobi"
"""]
lexer = Lexer(programme6)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme7 = [c for c in """$ = 123
def & ($)
    return 0
@ = &($)
print(@)"""]
lexer = Lexer(programme6)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme8 = [c for c in """# hehehehehehe
def bouh() #hehehehehe
    x = 3
    return x-1 # hehehe ?

print(bouh())"""]
lexer = Lexer(programme8)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme9 = [c for c in """def fonction (x,y) : 
    return x // y * 2  # tester avec '/' pas accepté par grammaire
x = 3 // 2
y = 5 % 1
z = fonction(x,y)

print(x)"""]
lexer = Lexer(programme9)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme10 = [c for c in """if 5 < 4 : 
    print(-1) # correct
else : 
    print(1) # correct
else : 
    print(-1) # y’a déjà un else

if 6 > 5 : 
    print(-1) # correct
else if : 
    print(-1) # else if existe pas"""]
lexer = Lexer(programme10)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)


programme11 = [c for c in """def superfonction() : return - 3

test = None
bool = not True

if bool == False and True : 
    print(1) # 3 espaces"""]
lexer = Lexer(programme11)
tokens = lexer.automate_main()
parser = Parser(tokens)
parser.tokens.append(36)
print(parser.tokens)
node = parser.Ana_file()
node = parser.res
print(node)
