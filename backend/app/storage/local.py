from pathlib import Path


class LocalPaperStorage:
    def __init__(self, root: Path) -> None:
        self.root = root

    def save(self, *, sha256: str, content: bytes) -> Path:
        destination = self.root / sha256[:2] / f"{sha256}.pdf"
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            destination.write_bytes(content)
        return destination
