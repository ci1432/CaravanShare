# src/services/observer.py
from abc import ABC, abstractmethod
from typing import List

class Observer(ABC):
    """
    The Observer interface declares the update method, used by subjects.
    """
    @abstractmethod
    def update(self, notifier, event: str, data: any):
        pass

class Subject:
    """
    The Subject owns some important state and notifies observers when the state changes.
    """
    def __init__(self):
        self._observers: List[Observer] = []

    def register(self, observer: Observer):
        """Attaches an observer to the subject."""
        if observer not in self._observers:
            self._observers.append(observer)

    def unregister(self, observer: Observer):
        """Detaches an observer from the subject."""
        self._observers.remove(observer)

    def notify(self, notifier, event: str, data: any):
        """Notify all observers about an event."""
        for observer in self._observers:
            observer.update(notifier, event, data)
