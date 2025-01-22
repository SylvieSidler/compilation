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


def Test(fileName, treeName, tokens_attendus):
    # récupère le texte
    f = open(fileName, "rt")
    content = f.read()
    print("Programme testé :")
    print (content)

    # fait l'analyse
    sa = Syntax_analysis(content,add_eof=True)
    sa.run()
    
    # affiche la liste des tokens
    print(sa.tokens)
    if sa.tokens==tokens_attendus:
        print("résultat correct pour les tokens")
    else :
        print("mauvais tokens")

    # affiche l'arbre syntaxique
    # sa.print_parser()

    # créé l'affichage de l'arbre abstrait
    sa.draw_tree(filename=treeName)
    return

if __name__=='__main__':
    print("Test lexeur")
    Test("Test2_rapport_lexeur.txt","tree1",[1, (35, 0), 2, (35, 1), 4, (35, 2), 4, 3, 5, 0, 31, 12, (35, 1), None, (35, 2), 5, 0, 31, 6, None, 0, 32, 13, 5, 0, None, 6, (35, 2), 15, (33, 2), 0, 32, (35, 0), 2, (33, 2), 4, (33, 5), 3, 0])
    print("Test parseur")
    Test("Test2_rapport_parseur.txt","tree2",[1, 2, (35, 0), 4, (35, 1), 4, 3, 5, 0, 31, 12, (35, 0), 20, (35, 1), 20, (33, 5), 5, 0, 31, 6, (35, 0), 9, (33, 2), 10, 0, 32, 6, (35, 0), 0, 32, (35, 2), 2, (33, 2), 4, (33, 5), 4, 3, 0, (35, 3), 11, 9, (33, 1), 4, (33, 2), 4, 0, (35, 0), 16, 16, 0, 12, (33, 2), 22, (33, 5), 5, 0, 31, (35, 3), 11, 9, (33, 1), 4, (33, 2), 4, (33, 3), 4, 10, 0, 32, 12, (33, 2), 25, (33, 5), 5, 0, 31, (35, 3), 11, 9, (33, 1), 4, (33, 2), 4, (33, 4), 10, 0, 32, 13, 0, 31, (35, 2), 2, (33, 2), 4, (33, 3), 4, 3, 0, 32, 7, 2, (35, 3), 3, 0, 36])
    print("petit test parseur")
    Test("mini_test.txt","tree3",[(35, 0), 11, (33, 2), 0, 36])
    print("Test 1 AST")
    Test("Test1_rapport_AST.txt","tree4",[0, 1, (35, 0), 2, (35, 1), 4, (35, 2), 4, (35, 3), 4, 3, 5, 0, 31, (35, 4), 11, (33, 0), 0, 14, (35, 5), 37, 9, (33, 1), 4, (33, 2), 4, (33, 3), 4, (33, 4), 4, (33, 5), 4, (33, 6), 4, (33, 7), 4, (33, 8), 4, (33, 9), 4, (33, 10), 4, 10, 5, 0, 31, 12, (35, 5), 24, (35, 1), 26, (35, 5), 24, (35, 2), 26, (35, 5), 24, (35, 3), 5, 0, 31, (35, 4), 11, (35, 4), 15, (35, 5), 0, 32, 13, 5, 0, 31, 7, 2, (35, 5), 15, (34, 6), 3, 0, 32, 32, 6, (35, 4), 0, 32, 1, (35, 7), 2, (35, 8), 4, 3, 5, 0, 31, 6, (35, 8), 19, (33, 3), 0, 32, 1, (35, 9), 2, (35, 10), 4, (35, 5), 4, 3, 5, 0, 31, 12, (35, 10), 9, 2, 2, 2, (35, 5), 15, (33, 1), 3, 17, (33, 2), 3, 19, (33, 2), 3, 18, (33, 2), 10, 25, (33, 4), 5, 0, 31, 7, 2, (34, 11), 3, 0, 32, 6, 16, (35, 10), 9, (35, 5), 10, 0, 32, 7, 2, (35, 0), 2, (33, 4), 4, (33, 2), 4, (33, 7), 4, 3, 3, 0, 7, 2, (35, 7), 2, (33, 4), 4, 3, 3, 0, (35, 10), 11, 9, (33, 1), 4, (33, 2), 4, (33, 3), 4, (33, 4), 4, 10, 0, 7, 2, (35, 9), 2, (35, 10), 4, (33, 2), 4, 3, 3, 0, 36])
    print("Test 2 AST")
    Test("Test2_rapport_AST.txt","tree5",[0, 1, (35, 0), 2, (35, 1), 4, 3, 5, 0, 31, 6, (35, 2), 2, (33, 0), 4, (35, 1), 4, 3, 0, 32, 1, (35, 2), 2, (35, 3), 4, (35, 1), 4, 3, 5, 0, 31, 12, (35, 3), 25, (35, 1), 5, 0, 31, 6, 9, 10, 0, 32, 13, 5, 0, 31, 6, 9, (35, 3), 4, 10, 15, (35, 2), 2, (35, 3), 15, (33, 1), 4, (35, 1), 4, 3, 0, 32, 32, 14, (35, 3), 37, (35, 0), 2, (33, 10), 4, 3, 5, 7, 2, (35, 3), 3, 0, 36])