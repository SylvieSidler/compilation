class Symbole:
    def __init__(self, identifiant, type, utilite, taille, ligne_declaration, deplacement, parametres=None):
        self.identifiant = identifiant
        self.type = type
        self.utilite = utilite
        self.taille = taille
        self.ligne_declaration = ligne_declaration
        self.deplacement = deplacement
        self.parametres = parametres if parametres else [] # Changer le else si besoin
        
    def __str__(self):
        return f"Symbole(identifiant={self.identifiant}, type={self.type}, utilite={self.utilite}, taille={self.taille}, ligne_declaration={self.ligne_declaration}, deplacement={self.deplacement}, parametres={self.parametres})"
    
    def toStr(self,lexique):
        return f"Symbole(identifiant={lexique[int(self.identifiant)]}, type={self.type}, utilite={self.utilite}, taille={self.taille}, ligne_declaration={self.ligne_declaration}, deplacement={self.deplacement}, parametres={self.parametres})"