from graphviz import Digraph

class Node:
    """A class to represent a node in a tree"""
    
    _id_counter = 0 # Counter to give a unique id to each node

    def __init__(self, value, region=0, ligne=0, parent=None):
        """Initializes the Tree object

        Args:
            value (string): The value of the node
        """
        self.value = value
        self.id = Node._id_counter
        Node._id_counter += 1
        self.level = 0 # Gérer dans __str__ c'est pour l'indentation
        self.children = []
        self.region=region # numéro de région pour lier à la TDS 
        self.ligne=ligne # numéro de ligne pour les erreurs sémantiques
        self.parent=parent #se souvient de son père

    def add_children(self, children):
        """Adds a child to the node

        Args:
            children (Node): The child to be added to the node
        """
        self.children.append(children)

    def __str__(self):
        """Returns a string representation of the tree structure."""
        indentation = "  " * self.level
        result = f"{indentation}{self.level}. {self.value}\n"
        for child in self.children:
            if child is not None:
                child.level = self.level + 1
                result += child.__str__()
        return result
    
    def add_to_graph(self, dot, lexique, parent_id=None, debug_region=False):
        if debug_region:
            if "Ident:" in self.value:
                dot.node(str(self.id), label=self.value + f" ({lexique[int(self.value.split(' ')[1])]})"+f" - region : {self.region}"+f" - ligne : {self.ligne}"+f"\nparent : {self.parent.value if self.parent!=None else "None"}")
            elif "Str:" in self.value:
                dot.node(str(self.id), label=self.value + f" ({lexique[int(self.value.split(' ')[1])][1:-1]})"+f" - region : {self.region}"+f" - ligne : {self.ligne}"+f"\nparent : {self.parent.value if self.parent!=None else "None"}")
            else:
                dot.node(str(self.id), label=self.value+f" - region : {self.region}"+f" - ligne : {self.ligne}"+f"\nparent : {self.parent.value if self.parent!=None else "None"}")
            if parent_id is not None:
                dot.edge(str(parent_id), str(self.id))
            for child in self.children:
                child.add_to_graph(dot, lexique, self.id,debug_region=True)
        else:
            if "Ident:" in self.value:
                dot.node(str(self.id), label=self.value + f" ({lexique[int(self.value.split(' ')[1])]})")
            elif "Str:" in self.value:
                dot.node(str(self.id), label=self.value + f" ({lexique[int(self.value.split(' ')[1])][1:-1]})")
            else:
                dot.node(str(self.id), label=self.value)
            if parent_id is not None:
                dot.edge(str(parent_id), str(self.id))
            for child in self.children:
                child.add_to_graph(dot, lexique, self.id)
            
def draw_tree(root, lexique, filename="tree", debug_region=False):
    dot = Digraph(comment=filename, format='png')
    if debug_region:
        root.add_to_graph(dot, lexique, debug_region=True) # On inverse le lexique parce qu'en vrai on l'a codé à l'envers
    else:
        root.add_to_graph(dot, lexique) # On inverse le lexique parce qu'en vrai on l'a codé à l'envers
    dot.render(filename, view=True)