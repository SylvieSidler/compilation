from Lexer import Lexer
from Node import Node
from Parser import Parser
from Abstract import Abstract
from Syntax_analysis import Syntax_analysis

# f = open("demo.txt", "rt")
# content = f.read()
# print (content)

# programme = [c for c in content]

# lexer = Lexer(programme)
# tokens = lexer.automate_main()
# tokens.append(36)
# parser = Parser(tokens)
# print(parser.tokens)
# node = parser.Ana_file()
# node = parser.res
# print(node)

# assert parser.erreur == False

# # faire l'arbre abstrait si pas d'erreur

# print("\nPas d'erreur\n")
# abstractTree = Abstract(tokens)
# node = abstractTree.Ana_file()
# node = abstractTree.res
# print(node)


def Test(fileName, treeName):
    # récupère le texte
    f = open(fileName, "rt")
    content = f.read()
    print("Programme testé :\n")
    print (content)

    # fait l'analyse
    sa = Syntax_analysis(content,add_eof=True)
    sa.run()
    
    # affiche la liste des tokens
    print("\nLa liste des tokens : \n")
    print(sa.tokens)
    print("\nLe lexique : \n")
    print(sa.lexer.lexique)
    # if sa.tokens==tokens_attendus:
    #     print("résultat correct pour les tokens")
    # else :
    #     print("mauvais tokens")

    # affiche l'arbre syntaxique
    # print("\nL'arbre syntaxique : \n")
    # sa.print_parser()

    # créé l'affichage de l'arbre abstrait
    sa.draw_tree(filename=treeName)
    return

if __name__=='__main__':
    # print("Test lexeur")
    # Test("Test2_rapport_lexeur.txt")
    # print("Test parseur")
    # Test("Test2_rapport_parseur.txt")
    # print("petit test parseur")
    # Test("mini_test.txt")
    # print("Test 1 AST")
    # Test("Test1_rapport_AST.txt")
    # print("Test 2 AST")
    # Test("Test2_rapport_AST.txt")

    ## demo soutenance
    print("Démo affichage erreurs lexicales : \n")
    Test("Test2_rapport_lexeur.txt")

    # print("Démo affichage erreurs syntaxiques : \n")
    # Test("Test2_rapport_parseur.txt")

    # print("Démo construction de l'arbre abstrait : \n")
    # Test("Test1_rapport_AST.txt")

    # print("Démo construction de l'arbre abstrait : \n")
    # Test("Demo_longue.txt")
