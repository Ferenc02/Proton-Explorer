
from PySide6.QtCore import QObject, QRunnable, Signal

from core.storage import get_storage_info


class StorageSignals(QObject):
    finished = Signal(int, object, object)
    error = Signal(int, object, str)


class StorageWorker(QRunnable):
    def __init__(self, request_id, prefix):
        super().__init__()

        self.request_id = request_id
        self.prefix = prefix
        self.key = str(prefix["prefix"])
        self.signals = StorageSignals()

    def run(self):
        try:
            result = get_storage_info(self.prefix)

        except Exception as error:
            self.signals.error.emit(
                self.request_id,
                self.key,
                str(error),
            )
            return

        self.signals.finished.emit(
            self.request_id,
            self.key,
            result,
        )
