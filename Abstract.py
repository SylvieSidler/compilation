from Node import Node
from Parser import Parser

class Abstract :
    
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.res = None
        self.erreur = False