from TDS import TDS
from Symbole import Symbole
from Node import Node

class SemanticAnalyzer:
    def __init__(self, ast_root: Node, tds: dict, lexique: dict):
        """
        Initialisation de l'analyseur Semantique
        :param ast_root: Le noeud root de l'Arbre Abstrait
        :param tds: Dictionnaire de la table de symbole (region -> TDS instance).
        :param lexique: Dictionnaire qui mappe les IDs vers les noms des identifiants.
        """
        self.ast_root = ast_root
        self.tds = tds
        self.lexique = lexique
        self.errors = []  # Stores semantic errors
        self.regions_ouvertes=[0] # pile des régions ouvertes

    def analyze(self):
        """
        Débute l'analyse sémantique en traversant l'arbre abstrait.
        """
        self.traverse(self.ast_root, 0, None)  # Start with the global scope
        self.detect_unused_symbols()  # Check for unused symbols
        return self.errors

    def traverse(self, node: Node, current_region: int, parent_node: Node):
        """
        Fonction qui traverse l'AST de façon récursive pour détecter les erreurs sémantiques.
        :param node: Le noeud actuel de l'AST 
        :param current_region: Région (scope) actuelle de la TDS.
        """
        if not node:
            return
        
        if node.value == "def":
            self.check_function_def(node,current_region)

        # Vérification des déclarations de variables
        if node.value.startswith("Ident: "):
            var_name = node.value.split(": ")[1]
            self.check_variable_declaration(node, var_name, parent_node)

        # Vérification des appels de fonction
        if node.value == "Call":  
            self.check_function_call(node)
        
        # Vérification des affectations
        if node.value == "set":
            self.check_list_size_modification(node, current_region)
            self.check_var_unmodified(node, current_region)

        # Vérification des return statements
        if node.value == "return":
            self.check_return_statement(node, current_region)

        # Marquer les variables comme utilisées
        if node.value.startswith("Ident: "):
            var_name = node.value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):
                if var_name in self.tds[region].identifiants:
                    self.tds[region].identifiants[var_name].used = True

        # Vérification du type d'itération dans les boucles 'for'
        if node.value == "For":
            self.check_forIn_type(node, current_region)

        # Vérification récursive des noeuds enfants
        for child in node.children:
            # gestion de la pile des régions ouvertes
            if child.value == "def":
                self.regions_ouvertes.append(child.region)
            if child.region == 0 and len(self.regions_ouvertes)>1:
                self.regions_ouvertes.pop()
            self.traverse(child, child.region,node)


# ------------------------------- DÉBUT Contrôles sémantiques de Divya -------------------------------
    def check_function_def(self,node:Node,current_region:int):
        """
        Vérifie :
        1. Que le nom de la fonction n'est pas réservé
        2. Que les paramètres sont uniques (pas de doublons)
        
        Structure des régions:
        - TDS[0]: région globale, contient toutes les déclarations de fonctions
        - TDS[1..n]: régions pour chaque fonction, contiennent les paramètres locaux
        """
        if not node.children:
            return
            
        # 1. Vérification du nom réservé
        if node.children[0].value.startswith("Ident: "):
            func_id = node.children[0].value.split(": ")[1]  # Récupère l'ID numérique
            func_name = self.lexique[int(func_id)]  # Convertit l'ID en nom de fonction
            
            # Vérification du nom réservé avant même de l'ajouter à la TDS
            reserved_functions = ["len", "range", "list"]
            if func_name in reserved_functions:
                self.errors.append(
                    f"Error ligne {node.ligne}: Impossible de définir la fonction '{func_name}' "
                    f"car c'est un nom de fonction prédéfinie réservé."
                )
                return  # Arrête la vérification si le nom est réservé
        
        # 2. Vérification des paramètres uniques

            # Debug prints for Parameters node

            # print(f"\nDebug for function {func_name}:")
            # parameters_node = node.children[1]  # Second child is Parameters node
            # print(f"Number of parameters in AST: {len(parameters_node.children)}")
            # print("Parameters node children values:")
            # for i, param in enumerate(parameters_node.children):
            #     print(f"  Parameter {i}: {param.value}")


            # Debug prints for Local TDS entries (function's region)

            # function_region = node.region
            # if function_region in self.tds:
            #     print(f"\nLocal TDS entries (Region {function_region}):")
            #     print(f"Number of entries in TDS: {len(self.tds[function_region].identifiants)}")
            #     for id, symbol in self.tds[function_region].identifiants.items():
            #         print(f"  {id}: {symbol.identifiant} ({self.lexique[int(id)] if str(id).isdigit() else id})")


            # Vérification sémantique: les paramètres ne doivent pas être similaires
            parameters_node = node.children[1]  # Second child is Parameters node
            seen_params = {}  # Dictionary to track parameter names and their positions

            # Check parameters as we encounter them
            for i, param in enumerate(parameters_node.children):
                if param.value.startswith("Ident: "):
                    param_id = param.value.split(": ")[1]
                    param_name = self.lexique[int(param_id)]
                    
                    if param_name in seen_params:
                        # If we find a duplicate, raise error with both positions
                        first_pos = seen_params[param_name]
                        self.errors.append(
                            f"Error ligne {node.ligne}: Le paramètre '{param_name}' est défini "
                            f"plusieurs fois dans la fonction '{func_name}' "
                            f"(positions {first_pos + 1} et {i + 1})"
                        )
                    else:
                        seen_params[param_name] = i
    
    def check_function_call(self, node: Node):
        """
        Vérification que la fonction existe et que les paramètres correspondent.
        Vérification de l'utilisation de list et range seulement dans l'expression list(range(e))
        """
        func_name = node.children[0].value.split(": ")[1]
        declaration = False
        
        # Vérifier si la fonction est prédéfinie
        predefined_functions = ["len", "range", "list"]
        func_real_name=self.lexique[int(func_name)]
        if func_real_name in predefined_functions:

            #vérifier que range et list sont utilisés que dans l'expression list(range(e))
            if func_real_name == "list":
                #on récupère son paramètre et on vérifie que c'est l'appel de range
                node_param=node.children[1].children[0]
                if node_param.value=="Call" and self.lexique[int(node_param.children[0].value.split(": ")[1])]=="range":
                    return
                else :
                    self.errors.append(f"Error l.{node.ligne}: la fonction list ne peut être utilisée que dans l'expression list(range(e))")
                    return
                
            elif func_real_name == "range":
                if node.parent.value=="Parameters" and node.parent.parent.value=="Call" and self.lexique[int(node.parent.parent.children[0].value.split(": ")[1])]=="list":
                    return
                else:
                    self.errors.append(f"Error l.{node.ligne}: la fonction range ne peut être utilisée que dans l'expression list(range(e))")

            return
                        
        # On cherche le symbole par son ID
        if func_name in self.tds[0].identifiants:
            symbol = self.tds[0].identifiants[func_name]
            real_name = self.lexique[int(symbol.identifiant)]  # Convertit l'ID en nom de fonction
            
            # Vérification que c'est bien une fonction
            if symbol.utilite != "function":  
                self.errors.append(f"Error ligne {node.ligne}: '{real_name}' n'est pas une fonction.")
                return
            
            # Vérification des paramètres
            expected_params = symbol.parametres
            expected_count = len(expected_params)
            
            # Compte le nombre réel de paramètres en tenant compte des opérations
            actual_params = self.count_actual_parameters(node)
            
            if actual_params < expected_count:
                missing = expected_count - actual_params
                s = "s" if missing > 1 else ""
                self.errors.append(
                    f"Error ligne {node.ligne}: La fonction '{real_name}' n'a pas reçu assez de paramètres. "
                    f"Il manque {missing} paramètre{s}. "
                    f"({actual_params} fourni{s if actual_params > 1 else ''} au lieu de {expected_count} attendu{s if expected_count > 1 else ''})."
                )
            elif actual_params > expected_count:
                excess = actual_params - expected_count
                s = "s" if excess > 1 else ""
                self.errors.append(
                    f"Error ligne {node.ligne}: La fonction '{real_name}' a reçu trop de paramètres. "
                    f"Il y a {excess} paramètre{s} en trop. "
                    f"({actual_params} fourni{s if actual_params > 1 else ''} au lieu de {expected_count} attendu{s if expected_count > 1 else ''})."
                )

    def count_actual_parameters(self, call_node: Node) -> int:
        """
        Compte le nombre réel de paramètres d'un appel de fonction.
        Structure AST:
        Call
        ├── Ident: nom_fonction  # Premier enfant = identifiant
        └── Params              # Deuxième enfant = noeud contenant les paramètres
            ├── param1 (ex: i+1)
            └── param2 (ex: n)
        """
        if not call_node or len(call_node.children) != 2:  # Call node doit avoir exactement 2 enfants
            return 0
            
        # Le deuxième enfant contient le noeud des paramètres
        params_node = call_node.children[1]
        return len(params_node.children)  # Nombre de paramètres = nombre d'enfants du noeud paramètres
    
    def check_list_size_modification(self, node: Node, current_region: int):
        left_node = node.children[0]  # Identifier being assigned to
        right_node = node.children[1]  # List or operation
        
        if not left_node.value.startswith("Ident: "):
            return
            
        left_id = left_node.value.split(": ")[1]
        var_name = self.lexique[int(left_id)]

        # Case 1: Direct list assignment [1,2,3]
        if right_node.value.startswith("List"):
            if left_id in self.tds[current_region].identifiants:
                symbol = self.tds[current_region].identifiants[left_id]
                new_size = len(right_node.children)
                if symbol.taille != 0 and symbol.taille != new_size:
                    self.errors.append(
                        f"Error ligne {node.ligne}: Modification interdite de la taille de la liste '{var_name}'"
                    )
        
        # Case 2: Operations on lists
        elif right_node.value in ["Add", "Sub", "Mult", "Div", "Modulo"]:
            if right_node.value != "Add":
                # Only + is allowed on lists
                self.errors.append(
                    f"Error ligne {node.ligne}: L'opération '{right_node.value}' n'est pas définie pour les listes"
                )
                return
                
            # For Add operation, check if we're modifying an existing list
            left_operand = right_node.children[0]
            if left_operand.value.startswith("Ident: "):
                op_id = left_operand.value.split(": ")[1]
                if op_id == left_id:  # x = x + ...
                    self.errors.append(
                        f"Error ligne {node.ligne}: Impossible de modifier la taille de la liste '{var_name}' par concaténation"
                    )
# ------------------------------- FIN Contrôles sémantiques de Divya -------------------------------

    def check_variable_declaration(self, node: Node, var_name, parent_node: Node):
        """
        Vérification que la variable a été déclarée avant d'être utilisée.
        """
        #TODO : check si c'est une variable qu'est appelée list, range, ou len ?
        declaration=False

        # Convert variable ID to name using lexique
        var_real_name = self.lexique[int(var_name)] if var_name.isdigit() else var_name
        
        
        if parent_node.value == "Parameters": #cas des paramètres
            for i in self.regions_ouvertes[::-1] :
                if var_name in self.tds[i].identifiants:
                    # if self.tds[i].identifiants[var_name].ligne_declaration<node.ligne:
                    declaration=True
                    break

            if not declaration:
                # Convert variable ID to name using lexique
                var_real_name = self.lexique[int(var_name)] if var_name.isdigit() else var_name
                self.errors.append(f"Error l{node.ligne}: Variable '{var_real_name}' utilisée avant déclaration.")
        
        else: #cas des fonctions et variables
            
            # Si c'est une fonction, vérifier qu'elle est prédéfinie
            predefined_functions = ["len", "range", "list"]
            if var_real_name in predefined_functions and parent_node.value=="Call":
                return

            if self.is_a_set_first_node(node, parent_node):
                # Si c'est le premier enfant d'un noeud set, on ne vérifie pas la déclaration
                return

            if parent_node.value == "def":
                # Si c'est la définition d'une fonction on vérifie pas la déclaration
                return

            for i in self.regions_ouvertes[::-1] :
                if var_name in self.tds[i].identifiants:
                    if self.tds[i].identifiants[var_name].ligne_declaration<node.ligne:
                        declaration=True
                    break

            if not declaration:
                if parent_node.value=="Call":
                    self.errors.append(f"Error l{node.ligne}: Fonction '{var_real_name}' utilisée avant déclaration.")
                elif not parent_node.value=="For" :
                    self.errors.append(f"Error l{node.ligne}: Variable '{var_real_name}' utilisée avant déclaration.")
            
    
    def is_a_set_first_node(self, node: Node, parent_node: Node):
        """
        Vérifie si le noeud est le premier enfant d'un noeud set.
        """
        if parent_node and parent_node.value == "set" and len(parent_node.children) > 0:
            return parent_node.children[0] == node
        return False

    def check_return_statement(self, node: Node, current_region: int):
        """
        Vérification que les return statements sont bien placés et correspondent au type de la fonction.
        """
        func_name = self.tds[current_region].fun_name
        if not func_name:
            self.errors.append(f"Error: 'return' utilisé en dehors d'une fonction (région {current_region}).")
        else:
            expected_type = self.tds[0].identifiants[func_name].type
            returned_type = self.get_node_type(node.children[0])
            if expected_type is not None and expected_type != returned_type:
                self.errors.append(f"Error: Fonction '{func_name}' devrait retourner '{expected_type}', mais '{returned_type}' est renvoyé.")

    def detect_unused_symbols(self):
        """
        Détecte les variables et fonctions déclarées mais jamais utilisées.
        """
        for region, tds in self.tds.items():
            for name, symbol in tds.identifiants.items():
                if hasattr(symbol, "used") and not symbol.used:
                    self.errors.append(f"Warning: {symbol.utilite} '{name}' déclaré mais jamais utilisé.")


    def get_node_type(self, node: Node):
        """
        Détermine le type d'un noeud dans l'AST.
        """
        #print("node_type", node.value)
        if node.value.startswith("Int: "):
            return int
        elif node.value == "Integer" :
            return int
        elif node.value.startswith("Str: "):
            return str
        elif node.value == "String" :
            return str
        elif node.value in {"True", "False"}:
            return bool
        elif node.value.split(' - ')[0] in {"List"} :
            return list
        elif node.value in {"list_element"} :
            list_name = node.children[0].value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):  
                if list_name in self.tds[region].identifiants:
                    type_list_element = self.tds[region].identifiants[list_name].type
                    if type_list_element == list[int] :
                        return int
                    elif type_list_element == list[str] :
                        return str
                    elif type_list_element == list[bool] :
                        return bool
                    elif type_list_element == list or hasattr(type_list_element, "__args__"):
                        return type_list_element
        elif node.value in {"Call"} :
            ident = node.children[0].value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):  
                if ident in self.tds[region].identifiants:
                    return self.tds[region].identifiants[ident].type
        elif node.value.startswith("Ident: "):
            var_name = node.value.split(": ")[1]
            for region in sorted(self.tds.keys(), reverse=True):  
                if var_name in self.tds[region].identifiants:
                    return self.tds[region].identifiants[var_name].type
        return None  # Type inconnu
    
    def check_forIn_type(self, node: Node, current_region: int):
        """ Vérifie le type d'itération dans une boucle for `for x in e:` :
        - `e` doit etre une liste
        - chaque élément de `e` doit être le même que celui de `x`
        retourne : 1 si erreur, 0 sinon 
        """
        # un node "For" a 3 children : Indent, List, bloc
        if node is None or not node.children or len(node.children) != 3: # si commentaire du dessus pas respectée 
            self.errors.append(f"Error line {node.ligne}: Syntaxe invalide dans la boucle 'for'.")
            return 1
        nodeIdent = int(node.children[0].value.split(": ")[1]) # id de la variable d'itération 'i'
        nameVar = self.lexique[nodeIdent]
        nodeList = node.children[1]
        if ("List" not in nodeList.value): # si `e` n'est pas une liste
            self.errors.append(f"Error line {node.ligne}: Type d'itération invalide dans la boucle 'for' : l'itération doit être faite dans une liste.")
            return 1
        else: # si `e` est une liste
            if  "List - 0" not in nodeList.value : # si la liste n'a pas une taille 0
                listType = nodeList.children[0].value # type de l'identifiant 'i'
                print(listType) # correspond à la valeur du dico

                # Déterminer le type des éléments de la liste
                dicoTypes = {"Integer":"int", "String":"string", "True False":"bool", "List":"list", "None":"None"}
                element_type = dicoTypes[listType]
                self.tds[current_region].identifiants[str(nodeIdent)].type = element_type
                print(f"type dans la tds : '{self.tds[current_region].identifiants[str(nodeIdent)].type}'")
                print(f"type de la var d'itération '{nameVar}' depuis les enfants de 'For': {nodeList.children[0].value}")

                for child in nodeList.children: # pour chaque élément de 'e'
                    if child.value != listType and not ( (child.value == "True" and listType == "False") or (child.value == "False" and listType == "True") ) : 
                        # True et False sont des booléens enregistré par leur valeur
                        self.errors.append(f"Error line {node.ligne}: Type d'itération invalide dans la boucle 'for' : les éléments de la liste doivent avoir le même type. {listType} != {child.value}.")
                        return 1
        return 0

    
    def check_var_unmodified(self, node: Node, current_region: int):
        """ Vérifie que les variables ne sont pas modifiées après leur déclaration.\n
        vérifie que la nouvelle valeur est du même type que celui de la variable\n
        retourne : 1 si erreur, 0 sinon 
        """
        # le node "set" a 2 children : Ident, valeur 
        res = 0
        if node is None or not node.children or len(node.children) != 2 : # si le neud est vide ou n'a pas le bon nb d'enfants
            self.errors.append(f"Error line {node.ligne}") 
            res = 1 
        
        dicoTypes = {"int": "Integer", "string": "String", "bool": "True False", "list": "List", "None": "None"}
        IdentID = node.children[0].value.split(": ")[1]                         # id de la variable à set
        identType = str(self.tds[current_region].identifiants[IdentID].type)    # type de la variable récupéré dans la TDS 
        valType = str(node.children[1].value)                                   # type de la valeur à set 

        if valType.startswith("List - "):
            # si c'est une liste on récupère uninquement le type (la taille on s'en fiche)
            valType = valType.split(" - ")[0]
        elif valType.startswith("Ident: "):
            valType = str(self.get_node_type(node.children[1]))
            print(f"Something type on line {node.ligne} : {valType}")
        
        # if node.ligne == 9 :
        #     print(node.parent.parent.value)
        if node.parent.parent is not None and node.parent.parent.value == "For":
            print("For loop detected at line ", node.ligne)
            if valType not in dicoTypes[identType]: 
                self.errors.append(f"Error line {node.ligne}: '{valType}' ne peut pas être assigné à une variable de type '{identType.lower()}'.") 


        elif valType not in dicoTypes[identType]: 
            # en général : type identifiant correspond pas au type de la valeur à set
            self.errors.append(f"Error line {node.ligne}: le type '{valType.lower()}' ne peut pas être assigné à une variable de type '{identType.lower()}'.") 
            res = 1 
        # if res == 0: # si pas de problème : print de verif 
        #     print(f"Line {node.ligne}: variable of type {valType} is assigned {identType}.")
        return res
