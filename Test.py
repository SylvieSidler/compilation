import argparse
from Syntax_analysis import Syntax_analysis
from Semantic_analysis import SemanticAnalyzer
from arm_generator import ARMGenerator



def Test(fileName, treeName="tree", nosemantic=False):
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
    # sa.draw_tree(filename=treeName, debug_region=True)
    
    print("\nTDS : \n")
    
    for key, value in sa.abstract.tds.items():
        # print(f"{key} : {value}")
        print(f"{key} : {value.toStr(sa.lexer.lexique)}")
    
    # Initiate Semantic Analysis
    if hasattr(sa.abstract, 'res') and hasattr(sa.abstract, 'tds'):
        analyzer = SemanticAnalyzer(sa.abstract.res, sa.abstract.tds, sa.lexer.lexique)
        if not nosemantic:
            semantic_errors = analyzer.analyze()

        # Print semantic analysis errors
        if not nosemantic and semantic_errors:
            print("\nSemantic Errors Found:")
            for error in semantic_errors:
                print(error)
        else:
            print("\nNo semantic errors found. Generating ARM code...")
            arm_gen = ARMGenerator(sa.abstract.res, sa.abstract.tds, sa.lexer.lexique)
            arm_gen.generate()
            print("\nARM code generated in output.s")
    else:
        print("No AST or TDS available for semantic analysis.")

    return

if __name__ == '__main__':
    # Configuration des arguments
    parser = argparse.ArgumentParser(description="Script pour lancer des tests.")
    parser.add_argument('--nosemantic', '-ns', action='store_true', help="Ne pas faire l'analyse sémantique.")
    parser.add_argument('test', type=str, help="Nom du fichier de test à utiliser.")

    # Parsing des arguments
    args = parser.parse_args()

    # Exécution du test correspondant
    print("Démo affichage erreurs lexicales : \n")
    Test(args.test, nosemantic=args.nosemantic)
