from Parser import Parser


### Ana_def et Ana_P
"""<def>    :	def <ident> (P) : <suite> <def> (3)
	        |	^ (4)

        P   :   <ident>, P (5)
            |	^ (6)
"""
print("Ana_def")
print("--- Simple")
p = Parser([1,(35,2),2, (35,2),4, 3,5])
n = p.Ana_def()
print("arbre :\n",n)

print("--- double")
p = Parser([1,(35,2),2, (35,2),4,(35,3),4, 3,5])
n = p.Ana_def()
print("arbre :\n",n)

print("--- erreur P virgule manquante")
p = Parser([1,(35,2),2, (35,2),(35,3),4, 3,5])
n = p.Ana_def()
print("arbre :\n",n)

print("--- pas d'args (P -> epsilon)")
p = Parser([1,(35,2),2, 3,5])
n = p.Ana_def()
print("arbre :\n",n)

print("\n--- erreur identificateur") 
p = Parser([1,(35,2),2, (35,2),4,4, 3,5])
n = p.Ana_def()
print("arbre :\n",n)

