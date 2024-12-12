from Parser import Parser

### ANA_P

print("\n--- Simple") # OK
p = Parser()
p.Parser([(35,2),4])
n = p.Ana_P()
print("axiome :", n.value)
print("enfant.s direct.s :", n.children)
print("erreur =", p.erreur)

print("\n--- double") # FIXME  
p = Parser()
p.Parser([(35,2),4,(35,3),4])
n = p.Ana_P()
print("axiome :", n.value)
print("enfant.s direct.s :", n.children)
print("erreur =", p.erreur)

print("\n--- erreur ident") #FIXME
p = Parser()
p.Parser([(35,2),4,4])
n = p.Ana_P()
print("axiome :", n.value)
print("enfant.s direct.s :", n.children)
print("erreur =", p.erreur)

print("\n--- erreur virgule au milieu") # OK
p = Parser()
p.Parser([(35,2),(35,3),4])
n = p.Ana_P()
print("axiome :", n.value)
print("enfant.s direct.s :", n.children)
print("erreur =", p.erreur)

print("\n--- Liste vide") #FIXME
p = Parser()
p.Parser([])
n = p.Ana_P()
print("axiome :", n.value)
print("enfant.s direct.s :", n.children)
print("erreur =", p.erreur)

""" 
Ana_P(self) : 
    P   :   <ident>, P (regle n° 5)
        |	^ (regle n° 6)
"""
