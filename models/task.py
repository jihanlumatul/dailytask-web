
# Class induk
class BaseTask:

    def __init__(self, title):
        self.__title = title

    # Mengambil judul tugas
    @property
    def title(self):
        return self.__title

    # Mengubah judul tugas
    @title.setter
    def title(self, value):
        if not value.strip():
            raise ValueError("Judul tugas tidak boleh kosong")

        self.__title = value


# Class anak
class Task(BaseTask):

    def __init__(self, title, completed=False):
        super().__init__(title)
        self.__completed = bool(completed)

    @property
    def completed(self):
        return self.__completed

    # Mengubah status tugas
    def toggle_status(self):
        self.__completed = not self.__completed
