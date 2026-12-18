# Premier livrable : problème des n reines

import sys
import time
from itertools import product
from pysat.solvers import Glucose3


# ETAPE 1 : logique propositionnelle

# Variable
def Q(i, j, n):
    return i * n + j + 1


# Au plus une reine
def au_plus_une(cases):
    formules = []
    for k in range(len(cases) - 1):
        formules.append(("implique", cases[k], ("non", ("ou", cases[k + 1:]))))
    return formules


# Contraintes
def contraintes(n):
    formules = []

    # Lignes
    for i in range(n):
        formules += au_plus_une([Q(i, j, n) for j in range(n)])

    # Colonnes
    for j in range(n):
        formules += au_plus_une([Q(i, j, n) for i in range(n)])

    # Diagonales descendantes
    for d in range(-(n - 1), n):
        formules += au_plus_une([Q(i, i - d, n) for i in range(n) if 0 <= i - d < n])

    # Diagonales ascendantes
    for s in range(2 * n - 1):
        formules += au_plus_une([Q(i, s - i, n) for i in range(n) if 0 <= s - i < n])

    # Existence
    for i in range(n):
        formules.append(("ou", [Q(i, j, n) for j in range(n)]))

    return formules


# ETAPE 2 : conversion en CNF

# Implications
def eliminer_implications(f):
    if isinstance(f, int):
        return f
    if f[0] == "implique":
        return ("ou", [("non", eliminer_implications(f[1])), eliminer_implications(f[2])])
    if f[0] == "non":
        return ("non", eliminer_implications(f[1]))
    return (f[0], [eliminer_implications(g) for g in f[1]])


# De Morgan
def de_morgan(f):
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


# Distributivité
def distribuer(f):
    if isinstance(f, int):
        return [[f]]
    parties = [distribuer(g) for g in f[1]]
    if f[0] == "et":
        return [clause for partie in parties for clause in partie]
    return [sum(choix, []) for choix in product(*parties)]


# Conversion complète
def convertir_en_cnf(formules):
    clauses = []
    for f in formules:
        clauses += distribuer(de_morgan(eliminer_implications(f)))
    return clauses


# ETAPE 3 : solveur SAT

# Résolution
def resoudre(clauses, n):
    with Glucose3(bootstrap_with=clauses) as solveur:
        if not solveur.solve():
            return None
        return lire_modele(solveur.get_model(), n)


# Lecture du résultat
def lire_modele(modele, n):
    return [(v - 1) % n for v in modele if v > 0]


# Nombre de solutions
def compter_solutions(clauses, n):
    total = 0
    with Glucose3(bootstrap_with=clauses) as solveur:
        while solveur.solve():
            total += 1
            solveur.add_clause([-v for v in solveur.get_model() if v > 0])
    return total


# Vérification
def est_valide(colonnes, n):
    if len(colonnes) != n:
        return False
    for i in range(n):
        for k in range(i + 1, n):
            ecart = abs(colonnes[i] - colonnes[k])
            if ecart == 0 or ecart == k - i:
                return False
    return True


# Affichage
def afficher(colonnes, n):
    bord = "+" + "---+" * n
    print(bord)
    for colonne in colonnes:
        print("|" + "".join(" Q |" if j == colonne else "   |" for j in range(n)))
        print(bord)


# Programme principal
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
