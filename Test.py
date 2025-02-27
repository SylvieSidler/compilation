import argparse
from Syntax_analysis import Syntax_analysis



def Test(fileName, treeName="tree"):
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
    # sa.draw_tree(filename=treeName)
    
    print("\nTDS : \n")
    
    for key, value in sa.abstract.tds.items():
        print(f"{key} : {value}")
    return

if __name__ == '__main__':
    # Configuration des arguments
    parser = argparse.ArgumentParser(description="Script pour lancer des tests.")
    parser.add_argument('test', type=str, help="Nom du fichier de test à utiliser.")

    # Parsing des arguments
    args = parser.parse_args()

    # Exécution du test correspondant
    print("Démo affichage erreurs lexicales : \n")
    Test(args.test)
