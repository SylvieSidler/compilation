class TDS:

    def __init__(self, region, fun_name=""):
        self.region=region # entier correspondant au numéro de région
        self.identifiants={} # dictionnaire avec pour clé le nom de l'identifiant et pour valeur la liste des informations correspondantes
        self.fun_name=fun_name # nom de la fonction courante
        
