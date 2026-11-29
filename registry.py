import json
from pathlib import Path

class VendorRegistry:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def list_vendors(self):
        return self._read()

    def _read(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return sorted(set(str(x).strip() for x in data if str(x).strip()))
        except (ValueError, OSError):
            return []

    def is_approved(self, name):
        normalized = name.casefold().strip()
        return any(v.casefold().strip() == normalized for v in self._read())

    def allow(self, name):
        name = name.strip()
        if not name:
            return
        vendors = self._read()
        if not any(v.casefold() == name.casefold() for v in vendors):
            vendors.append(name)
        self.path.write_text(json.dumps(sorted(vendors, key=str.casefold), indent=2), encoding="utf-8")
