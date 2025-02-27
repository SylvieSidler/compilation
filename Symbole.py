class Symbole:
    def __init__(self, identifiant, type, utilite, taille, ligne_declaration, deplacement, parametres=None):
        self.identifiant = identifiant
        self.type = type
        self.utilite = utilite
        self.taille = taille
        self.ligne_declaration = ligne_declaration
        self.deplacement = deplacement
        self.parametres = parametres if parametres else [] # Changer le else si besoin
        
        