import json
from pathlib import Path


class SettingsManager:
    def __init__(self):
        self.directory = Path.home() / ".division_display"
        self.path = self.directory / "settings.json"
        self.data = {
            "divisions": [],
            "current_id": None,
            "theme": "light",
            "display_screen": 1,
            "font_size": 110,
            "show_display": True,
        }
        self._read()

    def _read(self):
        try:
            if self.path.exists():
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.data.update(loaded)
        except (OSError, json.JSONDecodeError):
            pass

    def save(self):
        self.directory.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary.replace(self.path)

    def load_divisions(self):
        result = self.data.get("divisions", [])
        return result if isinstance(result, list) else []

    def load_current_id(self):
        return self.data.get("current_id")

    def update_from_manager(self, manager):
        self.data["divisions"] = manager.serialize()
        self.data["current_id"] = manager.current_id
        self.save()

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value
        self.save()
