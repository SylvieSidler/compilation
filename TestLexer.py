from Lexer import Lexer


if __name__ == "__main__":
        
    # Test de string

    print("=============== Test de String ===============")
    lexer = Lexer()
    lexer.Lexer([c for c in '"test"'])
    print(f"\nOn attend (34, 0).\nOn a : {lexer.automate_string()}.\n")
    lexer.cursor = 0 # pour revenir au début de la chaine
    lexer.Lexer([c for c in '"test"'])
    print(f"\nOn attend (34, 0).\nOn a : {lexer.automate_string()}.\n")
    lexer.cursor = 0 
    lexer.Lexer([c for c in '" "'])
    print(f"\nOn attend (34, 0).\nOn a : {lexer.automate_string()}.\n")
    lexer.cursor = 0 
    lexer.Lexer([c for c in '"\n"'])
    print(f"\nOn attend (34, 0).\nOn a : {lexer.automate_string()}.\n")
    lexer.cursor = 0 
    lexer.Lexer([c for c in '"\""'])
    print(f"\nOn attend (34, 0).\nOn a : {lexer.automate_string()}.\n")
    lexer.cursor = 0 
    lexer.Lexer([c for c in '''"
                "'''])
    print(f"\nOn attend une erreur.\n")
    lexer.automate_string()
    print(lexer.lexique)


    # Test de ident
    print("=============== Test de Ident ===============")
    lexer = Lexer()
    lexer.Lexer([c for c in "for"])
    print(f"\nOn attend 14 pour for.\nOn a : {lexer.automate_ident()}.\n")
    
    lexer = Lexer()
    lexer.Lexer([c for c in "return"])
    print(f"\nOn attend 6 pour return.\nOn a : {lexer.automate_ident()}.\n")
    
    lexer = Lexer()
    lexer.Lexer(["x"])
    print(f"\nOn attend (35, 0) pour x.\nOn a : {lexer.automate_ident()}.\n")
    
    lexer2 = Lexer()
    lexer2.Lexer([c for c in "x y"])
    print(f"\nOn attend [(35, 0), (35, 1)] pour x y.\nOn a : {lexer2.automate_main()}.\n")
    
    # Test de integer
    print("=============== Test de Integer ===============")
    lexer = Lexer()
    lexer.Lexer(["0"])
    print(f"\nOn attend (33,0).\nOn a : {lexer.automate_integer()}.\n")
    lexer = Lexer()
    lexer.Lexer([c for c in "450"])
    print(f"\nOn attend (33,450).\nOn a : {lexer.automate_integer()}.\n")
    lexer = Lexer()
    lexer.Lexer([c for c in "04"])
    print(f"\nOn attend (33,0).\nOn a : {lexer.automate_integer()}.\n")

    # Test de op
    print("=============== Test de Op ===============")
    lexer = Lexer()
    lexer.Lexer([c for c in ">="])
    print(f"\nOn attend 23 pour >=.\nOn a : {lexer.automate_op()}.\n")
    
    lexer = Lexer()
    lexer.Lexer([c for c in "//"])
    print(f"\nOn attend 18 pour //.\nOn a : {lexer.automate_op()}.\n")
    
    lexer = Lexer()
    lexer.Lexer([":"])
    print(f"\nOn attend 5 pour :.\nOn a : {lexer.automate_op()}.\n")
    
    lexer = Lexer()
    lexer.Lexer("x !=")
    print(f"\nOn attend [(35,0),24]. \nOn a : {lexer.automate_main()}.\n")
    
    lexer = Lexer()
    lexer.Lexer("x !")
    print(f"\nOn attend une erreur de '!' seul : [(35,0), None]. \nOn a : {lexer.automate_main()}.\n")
    
    # Test de indentation
    print("=============== Test de Indentation ===============")
    lexer = Lexer()
    lexer.Lexer(["\n"])
    print(f"\nOn attend [0].\nOn a : {lexer.automate_indentation()}.\n")
    lexer = Lexer()
    lexer.Lexer([c for c in "\n    "])
    print(f"\nOn attend [0,31].\nOn a : {lexer.automate_indentation()}.\n")
    #reste à tester end et même niveau d'indentation seront testés avec main

    # Test de comment
    print("=============== Test de Comment ===============")
    lexer = Lexer()
    lexer.Lexer([c for c in "# je suis un commentaire"])
    lexer.automate_comment()
    print("\nOn a testé les commentaires en fin de code, il n'y a pas de retour.\n")
    
    lexer = Lexer()
    lexer.Lexer([c for c in "# je suis un commentaire\n"])
    lexer.automate_comment()
    print("\nOn a testé les commentaires, il n'y a pas de retour.\n")
    
    # Test de indentation
    print("=============== Test de Indentation ===============")
    lexer = Lexer()
    lexer.Lexer([c for c in "\n\n    \n        \n    \n"])
    print(f"\nOn attend [0,0,31,0,31,0,32,0,32].\nOn a : {lexer.automate_main()}.\n")
    lexer = Lexer()
    lexer.Lexer("\n\n    \n            \n    \n")
    print(f"\nOn attend [0,0,31,0,None,0,0,32].\nOn a : {lexer.automate_main()}.\n")
    lexer = Lexer()
    lexer.Lexer("\n\n  \n    \n        \n    \n")
    print(f"\nOn attend [0,0,None,0,31,0,31,0,32,0,32].\nOn a : {lexer.automate_main()}.\n")
    
    # Test de main
    print("=============== Test de Main ===============")
    lexer = Lexer()
    programme1 = [c for c in """def fonction (x,y) : 
    return x

x = 3
y = 5
z = fonction(x,y)

print(z)"""]
    lexer.Lexer(programme1)
    print(f"\nOn attend [1,(35,0),2,(35,1),4,(35,2),3,5,0,31,6,(35,1),0,32,(35,1),11,(33,3),0,(35,2),11,(33,5),0,(35,3),11,(35,0),2,(35,1),4,(35,2),3,0,0,7,2,(35,3),3].\nOn a : {lexer.automate_main()}.\n")
    
    lexer = Lexer()
    programme2 = [c for c in """y = [1, 2, 3, 4]
for x in y :
    x--
print(y)"""]
    lexer.Lexer(programme2)
    print(f"\nOn attend [(35,0),11,9,(33,1),4,(33,2),4,(33,3),4,(33,4),10,0,14,(35,1),31,(35,0),5,0,32,(35,1),16,16,0,32,7,2,(35,0),3].\nOn a : {lexer.automate_main()}.\n")

    lexer = Lexer()
    programme3 = [c for c in """y = [1, 2, 3, 4]
if y[0] != 0 :
    y[0] = 0
print(y)
"""]
    lexer.Lexer(programme3)
    print(f"On attend [(35,0),11,9,(33,1),4,(33,2),4,(33,3),4,(33,4),10,0,12,(35,0),9,(33,0),10,24,(33,0),5,0,31,(35,0),9,(33,0),10,11,(33,0),0,32,7,2,(35,0),3,0].\nOn a : {lexer.automate_main()}.")
    
    lexer = Lexer()
    programme4 = [c for c in """y = "test
"

print(y)"""]
    lexer.Lexer(programme4)
    print(f"\nOn attend [(35,0),11,None,0,None,0,0,7,2,(35,0),3].\nOn a : {lexer.automate_main()}.\n")
    
    lexer = Lexer()
    programme5 = [c for c in "\nx =!= 5"]
    lexer.Lexer(programme5)
    print(f"\nOn attend [0,(35,0),11,24,(33,5)].\nOn a : {lexer.automate_main()}.\n")
    
    lexer = Lexer()
    programme6 = [c for c in """
x = "hello"
y = "there" 
z = "general
kenobi"
"""]
    
    lexer.Lexer(programme6)
    print(f"\nOn attend [0, (35, 0), 11, (34, 1), 0, (35, 2), 11, (34, 3), 0, (35, 4), 11, None, 0, (35, 5), None, 0].\nOn a : {lexer.automate_main()}.\n")

    lexer = Lexer()
    programme7 = [c for c in """$ = 123
def & ($)
    return 0
@ = &($)
print(@)"""]
    lexer.Lexer(programme7)
    print(f"\nOn attend [None,11,(33,123),0,1,None,2,None,3,0,31,6,(33,0),0,32,None,11,None,2,None,3,0,7,2,None,3].\nOn a : {lexer.automate_main()}.\n")
    
    lexer = Lexer()
    programme8 = [c for c in """# hehehehehehe
def bouh() #hehehehehe
    x = 3
    return x-1 # hehehe ?

print(bouh())"""]
    lexer.Lexer(programme8)
    print(f"\nOn attend [0,1,(35,0),2,3,0,31,(35,1),11,(33,3),0,6,(35,1),16,(33,1),0,32,0,7,2,(35,0),2,3,3].\nOn a : {lexer.automate_main()}.\n")
    
    lexer = Lexer()
    programme9 = [c for c in """def fonction (x,y) : 
    return x / y * 2
x = 3 // 2
y = 5 % 1
z = fonction(x,y)

print(x)"""]
    lexer.Lexer(programme9)
    print(f"\nOn attend : [1,(35,0),2,(35,1),4,(35,2),5,0,31,6,(35,1),None,(35,2),17,(33,2),0,32,(35,1),11,(33,3),18,(33,2),0,(35,2),11,(33,5),19,(33,1),0,(35,3),11,(35,0),2,(35,1),4,(35,2),3,0,0,7,2,(35,1),3].\nOn a : {lexer.automate_main()}.\n")
    
    lexer = Lexer()
    programme10 = [c for c in """if 5 < 4 : 
     print(-1) # 5 espaces
else : 
    print(1) # correct
else : 
    print(-1) # y’a déjà un else

if 6 > 5 : 
   print(-1) # 4 espaces
else if : 
    print(-1) # else if existe pas"""]
    lexer.Lexer(programme10)
    print(f"\nOn attend : [12,(33,5),20,(33,4),5,0,None,7,2,16,(33,1),3,0,13,5,0,31,7,2,(33,1),3,0,32,13,5,0,31,7,2,16,(33,1),3,0,32,0,12,(33,6),21,(33,5),5,0,None,7,2,16,(33,1),3,0,13,12,5,0,31,7,2,16,(33,1),3,32].\nOn a : {lexer.automate_main()}.\n")
    
    lexer = Lexer()
    programme11 = [c for c in """def superfonction() : return - 3

test = None
bool = not True

if bool == False and True : 
    print(1) # 3 espaces"""]
    lexer.Lexer(programme11)
    print(f"\nOn attend [1,(35,0),2,3,5,6,16,(33,3),0,0,(35,1),11,30,0,(35,2),11,8,28,0,0,12,(35,2),25,29,26,28,5,0,31,7,2,(33,1),3,32].\nOn a : {lexer.automate_main()}.\n")
    