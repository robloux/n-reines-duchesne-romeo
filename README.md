# Résolveur du problème des n reines

Premier livrable du cours de Mathématiques appliquées à l'informatique.

Auteur : Roméo Duchesne

## Le probleme

Il faut placer n reines sur un échiquier de n x n cases sans qu'aucune reine n'en menasse une autre.
Le programme trouve une solution avec la logique propositionnelle et un solveur SAT.

## Instalation

Il faut Python 3 et la librairie `python-sat` :

```
pip install python-sat
```

## Utilisation

```
python n_reines.py 8
```

Le nombre est la valeur de n. Si on ne met rien, le programme la demande.

Pour compter aussi toutes les solutions :

```
python n_reines.py 8 toutes
```

## Comment sa marche

Une variable Q(i,j) est vraie si il y a une reine sur la ligne i et la colonne j.

1. **Logique propositionnelle** : les contraintes sont écrites avec des formules.
   - ligne, colonne et diagonales (au plus une reine) : `a → ¬(b ∨ c ∨ d)`
   - existance (au moins une reine par ligne) : `a ∨ b ∨ c ∨ d`
2. **Conversion en CNF** : on élimine les implications, puis on aplique De Morgan et la distributivité.
   - `a → ¬(b ∨ c)`
   - `¬a ∨ ¬(b ∨ c)`
   - `¬a ∨ (¬b ∧ ¬c)`
   - `(¬a ∨ ¬b) ∧ (¬a ∨ ¬c)`
3. **Solveur SAT** : Glucose3 cherche une solution et on relis le résultat pour replacer les reines.

Au moins une reine par ligne et au plus une par ligne, sa donne exactement n reines.

## Résultats

| n | Solutions |
|---|---|
| 1 | 1 |
| 2 | aucune |
| 3 | aucune |
| 4 | 2 |
| 5 | 10 |
| 6 | 4 |
| 8 | 92 |

Pour n = 8 on trouve bien les 92 solutions de l'énoncé. La résolution prend moin d'une seconde jusqu'a n = 50.

Chaque solution afichée est aussi vérifiée par une fonction qui n'utilise pas le solveur.

Les exemples d'éxécution complets sont dans `exemples_execution.txt`.

## Fichiers

- `n_reines.py` : le programme
- `exemples_execution.txt` : les résultats pour plusieurs valeurs de n
