class Node:
    """A class to represent a node in a tree"""
    
    def __init__(self, value):
        """Initializes the Tree object

        Args:
            value (string): The value of the node
        """
        self.value = value
        self.children = []
    
    def add_children(self, children):
        """Adds a child to the node

        Args:
            children (Node): The child to be added to the node
        """
        self.children.append(children)