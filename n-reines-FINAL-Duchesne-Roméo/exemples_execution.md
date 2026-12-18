# Exemples d'exécution

Chaque rond noir est une reine.

## n = 4

```
> python n_reines.py 4 toutes
Problème des 4 reines
16 variables, 80 clauses, 0.001 s
Colonne de la reine, ligne par ligne : [3, 1, 4, 2]
Solution valide : oui
Nombre total de solutions : 2
```

![Solution pour n = 4](images/n4.png)

## n = 8

```
> python n_reines.py 8 toutes
Problème des 8 reines
64 variables, 736 clauses, 0.001 s
Colonne de la reine, ligne par ligne : [3, 6, 4, 2, 8, 5, 7, 1]
Solution valide : oui
Nombre total de solutions : 92
```

![Solution pour n = 8](images/n8.png)

## n = 1

```
> python n_reines.py 1
Problème des 1 reines
1 variables, 1 clauses, 0.000 s
Colonne de la reine, ligne par ligne : [1]
Solution valide : oui
```

![Solution pour n = 1](images/n1.png)

## n = 2

```
> python n_reines.py 2
Problème des 2 reines
4 variables, 8 clauses, 0.000 s
Aucune solution pour n = 2.
```

## n = 3

```
> python n_reines.py 3
Problème des 3 reines
9 variables, 31 clauses, 0.000 s
Aucune solution pour n = 3.
```

## n = 5

```
> python n_reines.py 5
Problème des 5 reines
25 variables, 165 clauses, 0.001 s
Colonne de la reine, ligne par ligne : [4, 2, 5, 3, 1]
Solution valide : oui
```

![Solution pour n = 5](images/n5.png)

## n = 20

```
> python n_reines.py 20
Problème des 20 reines
400 variables, 12560 clauses, 0.028 s
Colonne de la reine, ligne par ligne : [2, 13, 15, 6, 4, 10, 20, 18, 14, 7, 19, 12, 8, 17, 5, 9, 11, 1, 3, 16]
Solution valide : oui
```

![Solution pour n = 20](images/n20.png)

## Entrée invalide

```
> python n_reines.py abc
Erreur : n doit être un nombre entier.
```

## n = 0

```
> python n_reines.py 0
Erreur : n doit être plus grand ou égal à 1.
```
