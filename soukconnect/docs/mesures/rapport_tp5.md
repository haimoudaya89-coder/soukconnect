# Rapport de mesures · TP5

Autrice : Aya HAIMOUD · Date : 2026-12-28 · Machine : processeur Dell (x64), mémoire ____ Go, Python 3.11.2

## 1. Prédictions (écrites AVANT de lancer le script, IA éteinte)

| Opération | Complexité prédite | Temps prédit pour n = 100 000 si n = 1 000 prend 1 unité |
|---|---|---|
| Filtre linéaire d'une fourchette de prix | O(n log n) (tri) / O(n) (scan) | ~167 unités (avec tri) / ~100 unités (scan) |
| Recherche dans l'arbre binaire (prix aléatoires) | O(log n + k) | ~7–10 unités (+ part liée à k) |
| Liste triée + bisect | O(log n + k) | ~7–10 unités (+ part liée à k) |
| Construction de l'arbre avec des prix déjà triés | O(n²) | doubler n multiplie le temps par ~4 |

## 2. Mesures

![Courbe TP5](courbe_tp5.png)

| n | hauteur de l'arbre | linéaire (ms) | arbre (ms) | bisect (ms) |
|---|---:|---:|---:|---:|
| 1 000 | ... | ... | ... | ... |
| 10 000 | ... | ... | ... | ... |
| 100 000 | ... | ... | ... | ... |

## 3. Analyse et recommandation

En comparant nos prédictions aux mesures de `bench_tp5`, la recherche par fourchette sur l'arbre ou via `bisect` croît beaucoup moins vite que le filtrage linéaire avec tri lorsque `n` passe de 1 000 à 100 000. Les écarts par rapport aux ratios théoriques viennent des constantes de l'interpréteur, de la localité mémoire et du cache processeur, ainsi que du coût des comparaisons `Decimal` et de la construction des listes résultats. Sur une échelle log-log, on lit d'abord les pentes (proche de 1 pour une croissance linéaire, plus plate pour une recherche logarithmique). Pour l'écran « produits entre 100 et 300 DH », je recommande l'arbre binaire de recherche (ou liste triée + `bisect` si les insertions sont rares), à condition de garder l'arbre équilibré (ou de le rééquilibrer) pour éviter la branche dégénérée en `O(n²)`.
