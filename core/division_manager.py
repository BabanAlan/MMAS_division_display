import uuid


class DivisionManager:
    """Хранит список дивизионов и идентификатор текущего."""

    def __init__(self, divisions=None, current_id=None):
        self.divisions = divisions or []
        self.current_id = current_id
        self._normalize_current()

    @staticmethod
    def make_division(name):
        return {"id": str(uuid.uuid4()), "name": name.strip()}

    def _normalize_current(self):
        if not self.divisions:
            self.current_id = None
        elif not any(d["id"] == self.current_id for d in self.divisions):
            self.current_id = self.divisions[0]["id"]

    @property
    def current_index(self):
        for i, division in enumerate(self.divisions):
            if division["id"] == self.current_id:
                return i
        return -1

    @property
    def current(self):
        i = self.current_index
        return self.divisions[i]["name"] if i >= 0 else ""

    @property
    def next(self):
        i = self.current_index
        if i >= 0 and i + 1 < len(self.divisions):
            return self.divisions[i + 1]["name"]
        return ""

    def can_advance(self):
        return self.current_index >= 0 and self.current_index < len(self.divisions) - 1

    def advance(self):
        if not self.can_advance():
            return False
        self.current_id = self.divisions[self.current_index + 1]["id"]
        return True

    def set_current(self, division_id):
        if any(d["id"] == division_id for d in self.divisions):
            self.current_id = division_id
            return True
        return False

    def add(self, name):
        name = name.strip()
        if not name:
            return False
        division = self.make_division(name)
        self.divisions.append(division)
        if self.current_id is None:
            self.current_id = division["id"]
        return division["id"]

    def remove(self, division_id):
        index = next((i for i, d in enumerate(self.divisions) if d["id"] == division_id), -1)
        if index < 0:
            return False
        was_current = self.divisions[index]["id"] == self.current_id
        self.divisions.pop(index)
        if was_current:
            if self.divisions:
                self.current_id = self.divisions[min(index, len(self.divisions) - 1)]["id"]
            else:
                self.current_id = None
        self._normalize_current()
        return True

    def rename(self, division_id, name):
        name = name.strip()
        if not name:
            return False
        for division in self.divisions:
            if division["id"] == division_id:
                division["name"] = name
                return True
        return False

    def replace(self, names):
        self.divisions = [self.make_division(name) for name in names if name.strip()]
        self.current_id = self.divisions[0]["id"] if self.divisions else None

    def reorder(self, ordered_ids):
        by_id = {d["id"]: d for d in self.divisions}
        reordered = [by_id[i] for i in ordered_ids if i in by_id]
        # Не теряем элементы, если виджет передал неполный список.
        included = {d["id"] for d in reordered}
        reordered.extend(d for d in self.divisions if d["id"] not in included)
        self.divisions = reordered
        self._normalize_current()

    def serialize(self):
        return self.divisions
