"""Parse a subset of requirements files without invoking pip."""

from pathlib import Path

from packaging.requirements import InvalidRequirement, Requirement
from packaging.utils import canonicalize_name
from packaging.version import InvalidVersion, Version

from .models import Dependency
from .utils import input_file, read_json


class ManifestParser:
    """Read local declarations or a JSON inventory, retaining unsupported entries."""

    def parse(self, path: Path) -> list[Dependency]:
        path = input_file(path, {".txt", ".json"})
        if path.stat().st_size > 2_000_000:
            raise ValueError("Manifest exceeds the 2 MB limit.")
        if path.suffix.lower() == ".json":
            document = read_json(path)
            if not isinstance(document, dict) or not isinstance(
                document.get("dependencies"), list
            ):
                raise ValueError("JSON inventory requires a dependencies list.")
            declarations = []
            for item in document["dependencies"]:
                if not isinstance(item, dict) or not all(
                    isinstance(item.get(k), str) for k in ("name", "version")
                ):
                    raise ValueError(
                        "Inventory requires string name and version fields."
                    )
                if not item["name"].strip() or not item["version"].strip():
                    raise ValueError("Inventory name and version cannot be empty.")
                declarations.append(item["name"] + "==" + item["version"])
        else:
            declarations = path.read_text(encoding="utf-8-sig").splitlines()
        entries = []
        for line, raw in enumerate(declarations, 1):
            declaration = raw.split(" #", 1)[0].strip()
            if not declaration or declaration.startswith("#"):
                continue
            try:
                req = Requirement(declaration)
                name = canonicalize_name(req.name)
                if req.url:
                    entries.append(
                        Dependency(
                            line,
                            name,
                            "",
                            None,
                            "",
                            "Direct reference is not evaluated.",
                        )
                    )
                    continue
                specs = list(req.specifier)
                version = None
                if (
                    len(specs) == 1
                    and specs[0].operator == "=="
                    and "*" not in specs[0].version
                ):
                    version = str(Version(specs[0].version))
                entries.append(
                    Dependency(
                        line, name, str(req.specifier), version, str(req.marker or "")
                    )
                )
            except (InvalidRequirement, InvalidVersion):
                entries.append(
                    Dependency(
                        line,
                        f"line-{line}",
                        "",
                        None,
                        "",
                        "Unsupported or malformed declaration; not evaluated.",
                    )
                )
        if not entries:
            raise ValueError("Manifest contains no dependency declarations.")
        return entries
