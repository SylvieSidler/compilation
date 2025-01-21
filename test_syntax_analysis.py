from Syntax_analysis import Syntax_analysis

def test_syntax_analysis_error_parser():
    sa = Syntax_analysis("""
def add(x,y z ijgrn 0 4 + - 4 e):
    return 
x = [1,2,
y = 2
""", add_eof=True)
    sa.run()
    assert sa.parser.erreur == True
    sa.print_parser()
    
def test_syntax_analysis_without_error():
    sa = Syntax_analysis("""
def sum_10_except_3(a,b,c,):
    sum = 0
    for i in [1,2,3,4,5,6,7,8,9,10,]:
        if i != a and i != b and i != c:
            sum = sum + i
        else:
            print(i + " n'a pas été ajouté.")
    return sum
def modulo_3(x,):
    return x % 3
def get_i_elt(l,i,):
    if l[(((i+1)*2)%2)//2] == 4:
        print("Bravo ! Tu as trouvé un secret.")
    return -l[i] # On retourne l'opposé de l'élément i de la liste l.
print(sum_10_except_3(4,2,7,))
print(modulo_3(4,))
l = [1,2,3,4,]
print(get_i_elt(l,2,))
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    
def test_range():
    sa = Syntax_analysis("""
def range(n,):
    return range_bis(0,n,)
def range_bis(i,n,):
    if i == n:
        return []
    else:
        return [i,] + range_bis(i+1,n,)
for i in range(10,): print(i)
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    
def test_miss_indented_bloc():
    sa = Syntax_analysis("""
def add(x,:
    print()"coucou")
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()

def test_erreur_nom_fonction():
    sa = Syntax_analysis("""
def (t,):
    [1,2,]=2
print(a)
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    
def test_lots_of_errrors_in_parameters():
    sa = Syntax_analysis("""
def (x,y z ijgrn 0 4 + - 4 e):
    return 
x = [1,2,
y = 2
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    # sa.print_parser()
    
def test_missing_statement():
    sa = Syntax_analysis("""def fonction (x,y,) : 
    return x
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    
def test_pour_tester():
    sa = Syntax_analysis("""y = [1, 2, 3, 4]
for x in y :
    x--
print(y)
print()
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    
def test_str_on_multiple_lines():
    sa = Syntax_analysis("""y = "test
"

print(y)""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    

def test_erreur_deux_points():
    sa = Syntax_analysis("""
def y(t,)
    [1,2,]=2
for i in [1,2,]
    a=2
if a==b
    g=2
if a==b:
    g=2
else 
    g=5
print(a)
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    
def test_invalid_instruction():
    sa = Syntax_analysis("""x =!= 5""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()

def test_specials_characters():
    sa = Syntax_analysis("""$ = 123
def & ($)
    return 0
@ = &($)
print(@)""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    
def test_too_much_else():
    sa = Syntax_analysis("""if 5 < 4 : 
    print(-1) # correct
else : 
    print(1) # correct
else : 
    print(-1) # y’a déjà un else
print("test")
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    
def test_else_if():
    sa = Syntax_analysis("""if 6 > 5 : 
    print(-1) # correct
else if :
    print(-1) # else if existe pas
print(1)
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    
def test_error_in_else():
    sa = Syntax_analysis("""if 6 > 5 : 
    print(-1) # correct
else :
    print(-1) # else if existe pas
    print(
    print("coucou")
    print("test")
print(1)
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    
def test_a_last_one():
    sa = Syntax_analysis("""def superfonction() : return - 3
test = None
bool = not True
if bool == False and True : 
   print(1) # 3 espaces
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    # sa.print_parser()
    
def test_nested_condition():
    sa = Syntax_analysis("""
if x < y < z:
    print("test")
""", add_eof=True)
    sa.run()
    sa.draw_tree()
    sa.print_parser()
    
def test_left_associativity():
    sa = Syntax_analysis("""
if a and b and c or d and e:
    x = 2 * 3 % 4 // 2
else:
    x = 1 + 2 + 3 - 4 - 5 * 2
""", add_eof=True)
    sa.run()
    sa.draw_tree()

if __name__ == '__main__':
    # test_syntax_analysis_error_parser()
    # test_syntax_analysis_without_error()
    # test_range()
    # test_miss_indented_bloc()
    # test_lots_of_errrors_in_parameters()
    # test_missing_statement()
    # test_pour_tester()
    # test_str_on_multiple_lines()
    # test_erreur_nom_fonction()
    # test_erreur_deux_points()
    # test_invalid_instruction()
    # test_specials_characters()
    # test_too_much_else()
    # test_else_if()
    # test_error_in_else()
    # test_a_last_one()
    # test_nested_condition()
    test_left_associativity()