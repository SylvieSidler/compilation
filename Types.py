class Type:
    def __str__(self):
        return "type"

class BoolType(Type):
    def __str__(self):
        return "bool"

class IntType(Type):
    def __str__(self):
        return "int"

class ListType(Type):
    #def __init__(self,type):
    #    self.type=type
    #def typeList(self,type):
    #    self.type=type
    def __str__(self):
        return "list"

class StringType(Type):
    def __str__(self):
        return "string"

class AnyType(Type):
    def __str__(self):
        return "any"
