# Prédictions · TP4 (IA éteinte)

| Besoin de SoukConnect | Structure choisie | Opération dominante | Complexité prédite |
| :--- | :--- | :--- | :--- |
| Annuler la dernière modification du panier | Pile (LIFO) | `pop()` / `append()` | O(1) |
| Préparer les commandes dans l'ordre d'arrivée | File (FIFO) (`collections.deque`) | `popleft()` / `append()` | O(1) |
| Retrouver un produit par sa référence (SKU) | Table de hachage (`dict`) | Accès par clé | O(1) moy. |
| Retirer le premier élément d'une liste Python (`list.pop(0)`) | Tableau dynamique (`list`) | Décalage des éléments | O(n) |

Prédiction : si la recherche linéaire prend 1 unité pour 1 000 produits, elle prendra 100 unités pour 100 000.
