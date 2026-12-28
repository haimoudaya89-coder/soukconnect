# Rapport de mesures · TP5

Binôme : Aya HAIMOUD (seule) · Date : 2026-12-28 · Machine : processeur Dell (x64), mémoire ____ Go, Python 3.11.2

## 1. Prédictions (écrites AVANT de lancer le script, IA éteinte)

| Opération | Complexité prédite | Temps prédit pour n = 100 000 si n = 1 000 prend 1 unité |
|---|---|---|
| Filtre linéaire d'une fourchette de prix | O(n log n) (tri) / O(n) (scan) | ~167 unités (avec tri) / ~100 unités (scan) |
| Recherche dans l'arbre binaire (prix aléatoires) | O(log n + k) | ~7–10 unités (+ part liée à k) |
| Liste triée + bisect | O(log n + k) | ~7–10 unités (+ part liée à k) |
| Construction de l'arbre avec des prix déjà triés | O(n²) | doubler n multiplie le temps par ~4 |

## 2. Mesures

Collez ici le tableau affiché par `python -m mesures.bench_tp5` (médiane de 5 séries).

| n | hauteur de l'arbre | linéaire (ms) | arbre (ms) | bisect (ms) |
|---|---|---|---|---|
| 1 000 | | | | |
| 10 000 | | | | |
| 100 000 | | | | |
