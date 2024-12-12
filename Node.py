class Node:
    """A class to represent a node in a tree"""

    def __init__(self, value):
        """Initializes the Tree object

        Args:
            value (string): The value of the node
        """
        self.value = value
        self.level = 0 # Gérer dans __str__ c'est pour l'indentation
        self.children = []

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