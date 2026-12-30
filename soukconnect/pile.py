"""Pile générique LIFO utilisée pour l'historique des actions."""


class Pile[T]:
    """Pile LIFO simple avec opérations standard."""

    def __init__(self) -> None:
        self._items: list[T] = []

    def empiler(self, item: T) -> None:
        self._items.append(item)

    def depiler(self) -> T:
        if not self._items:
            raise IndexError("Pile vide")
        return self._items.pop()

    def sommet(self) -> T:
        if not self._items:
            raise IndexError("Pile vide")
        return self._items[-1]

    def vider(self) -> None:
        self._items.clear()

    def est_vide(self) -> bool:
        return not self._items

    def __len__(self) -> int:
        return len(self._items)
