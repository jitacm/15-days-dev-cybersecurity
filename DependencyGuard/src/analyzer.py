"""Evaluate exact declared versions against a fictional offline advisory snapshot."""

from collections import Counter
from dataclasses import asdict

from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import Version

from .models import Dependency, Finding


class DependencyAnalyzer:
    def __init__(self, catalog: dict):
        if catalog.get("dataset") != "synthetic-educational":
            raise ValueError("Use a labelled synthetic educational advisory catalog.")
        self.catalog = catalog
        self.advisories = catalog["advisories"]
        if not isinstance(self.advisories, list):
            raise ValueError("Advisories must be a list.")
        for advisory in self.advisories:
            if advisory["severity"] not in {"LOW", "MEDIUM", "HIGH"}:
                raise ValueError("Invalid advisory severity.")
            SpecifierSet(advisory["affected"])
            Version(advisory["reference_version"])
        self.versions = {
            canonicalize_name(k): Version(v)
            for k, v in catalog["reference_versions"].items()
        }

    def analyze(self, dependencies: list[Dependency]) -> dict:
        findings = []
        counts = Counter(d.name for d in dependencies if not d.issue)
        versions = {}
        for dependency in dependencies:
            if dependency.version is not None and not dependency.marker:
                versions.setdefault(dependency.name, set()).add(dependency.version)
        for dependency in dependencies:
            name = dependency.name
            if dependency.issue:
                findings.append(
                    Finding(
                        name,
                        "REVIEW REQUIRED",
                        "unsupported",
                        dependency.issue,
                        "Review the declaration offline.",
                    )
                )
                continue
            if dependency.marker:
                findings.append(
                    Finding(
                        name,
                        "REVIEW REQUIRED",
                        "conditional",
                        "Environment marker not evaluated; version applicability unknown.",
                        "Review the marker against the intended environment.",
                    )
                )
                continue
            if dependency.version is None:
                findings.append(
                    Finding(
                        name,
                        "MEDIUM",
                        "unpinned",
                        "Exact installed version is unknown.",
                        "Review a trusted resolved inventory.",
                    )
                )
                continue
            version = Version(dependency.version)
            for advisory in self.advisories:
                if canonicalize_name(advisory["package"]) == name and SpecifierSet(
                    advisory["affected"]
                ).contains(version, prereleases=True):
                    findings.append(
                        Finding(
                            name,
                            advisory["severity"],
                            advisory["id"],
                            f"Declared version {version} matches fictional affected range {advisory['affected']}.",
                            "Review the local advisory and evaluate a trusted update separately.",
                        )
                    )
            if name in self.versions and version < self.versions[name]:
                findings.append(
                    Finding(
                        name,
                        "LOW",
                        "older_reference",
                        f"Declared {version} is below local reference {self.versions[name]}.",
                        "Review compatibility with the reference version.",
                    )
                )
            if name not in self.versions and not any(
                canonicalize_name(a["package"]) == name for a in self.advisories
            ):
                findings.append(
                    Finding(
                        name,
                        "INFORMATIONAL",
                        "catalog_absent",
                        "No entry in this fictional catalog; coverage is unknown.",
                        "Use trusted current advisory sources in a real review.",
                    )
                )
        for name, count in counts.items():
            if count > 1:
                severity = (
                    "REVIEW REQUIRED"
                    if len(versions.get(name, set())) > 1
                    else "INFORMATIONAL"
                )
                findings.append(
                    Finding(
                        name,
                        severity,
                        "duplicate",
                        f"{count} declarations share this normalized name.",
                        "Review duplicate and potentially conflicting declarations.",
                    )
                )
        return {
            "summary": {
                "declarations": len(dependencies),
                "unconditional exact pins": sum(
                    d.version is not None and not d.marker for d in dependencies
                ),
                "findings": len(findings),
                "catalog_date": self.catalog["date"],
            },
            "dependencies": [asdict(d) for d in dependencies],
            "findings": [asdict(f) for f in findings],
            "severity": [
                {"severity": k, "count": v}
                for k, v in sorted(Counter(f.severity for f in findings).items())
            ],
            "note": "Fictional local advisory matches are not real-world vulnerability findings or a safety guarantee.",
        }
