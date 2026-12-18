"""
Premier livrable - Résolveur du problème des n reines
Démarche : logique propositionnelle -> CNF -> solveur SAT

Utilisation :
    python n_reines.py 8           affiche une solution pour n = 8
    python n_reines.py 8 toutes    compte aussi toutes les solutions
"""
import sys
import time
from itertools import product
from pysat.solvers import Glucose3


# ----------------------------------------------------------------------
# ETAPE 1 : les contraintes en logique propositionnelle
#
# Variable : Q(i,j) est vraie si une reine est sur la ligne i, colonne j.
# Le solveur veut des nombres, donc Q(i,j) = i * n + j + 1 (de 1 à n²).
#
# Une formule est écrite avec :
#    un nombre          une variable
#    ("non", A)         ¬A
#    ("et", [A, B])     A ∧ B
#    ("ou", [A, B])     A ∨ B
#    ("implique", A, B) A → B
# ----------------------------------------------------------------------
def Q(i, j, n):
    return i * n + j + 1


def au_plus_une(cases):
    # S'il y a une reine sur une case, il n'y en a aucune sur les suivantes :
    #    a → ¬(b ∨ c ∨ d)     b → ¬(c ∨ d)     c → ¬(d)
    formules = []
    for k in range(len(cases) - 1):
        formules.append(("implique", cases[k], ("non", ("ou", cases[k + 1:]))))
    return formules


def contraintes(n):
    formules = []

    # Contrainte de ligne : au plus une reine par ligne
    for i in range(n):
        formules += au_plus_une([Q(i, j, n) for j in range(n)])

    # Contrainte de colonne : au plus une reine par colonne
    for j in range(n):
        formules += au_plus_une([Q(i, j, n) for i in range(n)])

    # Diagonales descendantes : i - j est le même sur toute la diagonale
    for d in range(-(n - 1), n):
        formules += au_plus_une([Q(i, i - d, n) for i in range(n) if 0 <= i - d < n])

    # Diagonales ascendantes : i + j est le même sur toute la diagonale
    for s in range(2 * n - 1):
        formules += au_plus_une([Q(i, s - i, n) for i in range(n) if 0 <= s - i < n])

    # Contrainte d'existence : au moins une reine par ligne
    #    Q(i,0) ∨ Q(i,1) ∨ ... ∨ Q(i,n-1)
    # Avec "au plus une par ligne", cela fait exactement une reine
    # sur chacune des n lignes, donc exactement n reines.
    for i in range(n):
        formules.append(("ou", [Q(i, j, n) for j in range(n)]))

    return formules


# ----------------------------------------------------------------------
# ETAPE 2 : conversion en forme normale conjonctive (CNF)
#
# Exemple :  a → ¬(b ∨ c)
#   implication    ¬a ∨ ¬(b ∨ c)
#   De Morgan      ¬a ∨ (¬b ∧ ¬c)
#   distributivité (¬a ∨ ¬b) ∧ (¬a ∨ ¬c)
# ----------------------------------------------------------------------
def eliminer_implications(f):
    # A → B  devient  ¬A ∨ B
    if isinstance(f, int):
        return f
    if f[0] == "implique":
        return ("ou", [("non", eliminer_implications(f[1])), eliminer_implications(f[2])])
    if f[0] == "non":
        return ("non", eliminer_implications(f[1]))
    return (f[0], [eliminer_implications(g) for g in f[1]])


def de_morgan(f):
    # ¬(A ∨ B)  devient  ¬A ∧ ¬B
    # ¬(A ∧ B)  devient  ¬A ∨ ¬B
    # ¬¬A       devient  A
    # Une variable niée ¬a s'écrit -a (format du solveur).
    if isinstance(f, int):
        return f
    if f[0] != "non":
        return (f[0], [de_morgan(g) for g in f[1]])
    g = f[1]
    if isinstance(g, int):
        return -g
    if g[0] == "non":
        return de_morgan(g[1])
    inverse = "et" if g[0] == "ou" else "ou"
    return (inverse, [de_morgan(("non", h)) for h in g[1]])


def distribuer(f):
    # A ∨ (B ∧ C)  devient  (A ∨ B) ∧ (A ∨ C)
    # Le résultat est une liste de clauses : [[-1, -2], [-1, -3]]
    # veut dire (¬1 ∨ ¬2) ∧ (¬1 ∨ ¬3).
    if isinstance(f, int):
        return [[f]]
    parties = [distribuer(g) for g in f[1]]
    if f[0] == "et":
        return [clause for partie in parties for clause in partie]
    return [sum(choix, []) for choix in product(*parties)]


def convertir_en_cnf(formules):
    # Toutes les formules doivent être vraies en même temps (∧),
    # donc on met simplement leurs clauses à la suite.
    clauses = []
    for f in formules:
        clauses += distribuer(de_morgan(eliminer_implications(f)))
    return clauses


# ----------------------------------------------------------------------
# ETAPE 3 : résolution avec le solveur SAT (Glucose3)
# ----------------------------------------------------------------------
def resoudre(clauses, n):
    # Renvoie la colonne de la reine de chaque ligne, ou None si insatisfiable
    with Glucose3(bootstrap_with=clauses) as solveur:
        if not solveur.solve():
            return None
        return lire_modele(solveur.get_model(), n)


def lire_modele(modele, n):
    # Le modèle contient v si la variable est vraie et -v si elle est fausse.
    # Pour v > 0 on retrouve la colonne avec l'inverse de i * n + j + 1.
    return [(v - 1) % n for v in modele if v > 0]


def compter_solutions(clauses, n):
    # Après chaque solution, on ajoute une clause qui l'interdit :
    #    ¬(q1 ∧ q2 ∧ ... ∧ qn)  =  ¬q1 ∨ ¬q2 ∨ ... ∨ ¬qn
    total = 0
    with Glucose3(bootstrap_with=clauses) as solveur:
        while solveur.solve():
            total += 1
            solveur.add_clause([-v for v in solveur.get_model() if v > 0])
    return total


# ----------------------------------------------------------------------
# Vérification et affichage
# ----------------------------------------------------------------------
def est_valide(colonnes, n):
    # Contrôle fait sans le solveur : n reines et aucune attaque
    if len(colonnes) != n:
        return False
    for i in range(n):
        for k in range(i + 1, n):
            ecart = abs(colonnes[i] - colonnes[k])
            if ecart == 0 or ecart == k - i:
                return False
    return True


def afficher(colonnes, n):
    bord = "+" + "---+" * n
    print(bord)
    for colonne in colonnes:
        print("|" + "".join(" Q |" if j == colonne else "   |" for j in range(n)))
        print(bord)


def main():
    texte = sys.argv[1] if len(sys.argv) > 1 else input("Valeur de n : ")
    try:
        n = int(texte)
    except ValueError:
        print("Erreur : n doit être un nombre entier.")
        return
    if n < 1:
        print("Erreur : n doit être plus grand ou égal à 1.")
        return

    print(f"Problème des {n} reines")
    debut = time.time()
    clauses = convertir_en_cnf(contraintes(n))
    colonnes = resoudre(clauses, n)
    duree = time.time() - debut
    print(f"{n * n} variables, {len(clauses)} clauses, {duree:.3f} s")

    if colonnes is None:
        print(f"Aucune solution pour n = {n}.")
        return
    afficher(colonnes, n)
    print("Colonne de la reine, ligne par ligne :", [c + 1 for c in colonnes])
    print("Solution valide :", "oui" if est_valide(colonnes, n) else "non")

    if len(sys.argv) > 2 and sys.argv[2] == "toutes":
        print("Nombre total de solutions :", compter_solutions(clauses, n))


if __name__ == "__main__":
    main()
