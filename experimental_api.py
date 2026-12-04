"""Versioned read-only experimental exchange bundle; Python standard library only."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

VERSION = "1.0.0"
PREFIX = "api/v1/"
LAYERS = {
    "competencies": None,
    "physical": "physical_graph",
    "production": "production_graph",
    "components": "component_library",
    "simulation": "simulation_registry",
    "design": "design_registry",
    "industrial": "industrial_registry",
    "integration": "integration_registry",
}
FILES = tuple(PREFIX + x for x in ("index.json", "schema.json", *(k + ".json" for k in LAYERS)))
ROADMAP = [
    ("I", "API et formats d'échange machine", "API and machine exchange formats"),
    ("II", "Connexion des TECH MINERS", "TECH MINERS connection"),
    ("III", "Environnements de calcul scientifique", "Scientific computing environments"),
    ("IV", "Bibliothèque CAO paramétrique", "Parametric CAD library"),
    ("V", "Solveurs et orchestration numérique", "Solvers and numerical orchestration"),
    ("VI", "Environnements robotiques virtuels", "Virtual robotic environments"),
    ("VII", "Instrumentation et acquisition", "Instrumentation and acquisition"),
    ("VIII", "Boucle automatisée de R&D", "Automated R&D loop"),
]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha256(raw):
    return hashlib.sha256(raw).hexdigest()

def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("nonfinite JSON value: " + value)
    def finite_float(value):
        number = float(value)
        require(math.isfinite(number), "nonfinite JSON number: " + value)
        return number
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid, parse_float=finite_float)

def valid_hash(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None

SOURCE_FIELDS = ("discovery_version", "convergence_version", "craft_version", "history_version", "discovery_sha256")
SOURCE_SCHEMA = {
    "type": "object",
    "required": list(SOURCE_FIELDS),
    "additionalProperties": False,
    "properties": {k: {"type": "string", "minLength": 1} for k in SOURCE_FIELDS},
}
SOURCE_SCHEMA["properties"]["discovery_sha256"] = {"type": "string", "pattern": "^[a-f0-9]{64}$"}
SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "Lux Ferox experimental dataset envelope v1",
    "type": "object",
    "additionalProperties": False,
    "required": ["api_version", "kind", "source", "data"],
    "properties": {
        "api_version": {"const": VERSION},
        "kind": {"enum": list(LAYERS)},
        "source": SOURCE_SCHEMA,
        "data": {"type": "object"},
    },
}

def validate_source(source):
    require(isinstance(source, dict) and set(source) == set(SOURCE_FIELDS), "invalid source fields")
    require(all(isinstance(v, str) and v for v in source.values()), "invalid source values")
    require(valid_hash(source["discovery_sha256"]), "invalid discovery digest")

def validate_dataset(value, kind, source):
    require(isinstance(value, dict) and set(value) == {"api_version", "kind", "source", "data"}, "invalid envelope")
    require(value["api_version"] == VERSION and value["kind"] == kind and kind in LAYERS, "incompatible dataset")
    validate_source(value["source"])
    require(value["source"] == source and isinstance(value["data"], dict), "source mismatch or invalid data")

def verify_artifact(raw, record):
    require(type(record.get("bytes")) is int and record["bytes"] >= 0, "invalid byte count")
    require(valid_hash(record.get("sha256")), "invalid digest")
    require(len(raw) == record["bytes"] and sha256(raw) == record["sha256"], "artifact integrity mismatch")

def verify_bundle(directory, expected_index_sha256=None):
    """Read a local downloaded bundle; no network, writes or execution."""
    directory = Path(directory)
    raw = (directory / "index.json").read_bytes()
    if expected_index_sha256 is not None:
        require(valid_hash(expected_index_sha256) and sha256(raw) == expected_index_sha256, "index integrity mismatch")
    index = decode(raw)
    require(isinstance(index, dict) and index.get("api_version") == VERSION and index.get("mode") == "static_read_only", "incompatible index")
    source = index.get("source")
    validate_source(source)
    artifacts = index.get("artifacts")
    expected = {"schema.json", *(k + ".json" for k in LAYERS)}
    require(isinstance(artifacts, dict) and set(artifacts) == expected, "missing or unexpected artifacts")
    result = {}
    for filename in sorted(expected):
        record = artifacts[filename]
        require(isinstance(record, dict) and set(record) == {"bytes", "sha256"}, "invalid artifact descriptor")
        raw = (directory / filename).read_bytes()
        verify_artifact(raw, record)
        value = decode(raw)
        if filename == "schema.json":
            require(value == SCHEMA, "unsupported envelope schema")
        else:
            kind = filename[:-5]
            validate_dataset(value, kind, source)
            result[kind] = value["data"]
    return index, result

def negative_checks(source):
    def rejects(call):
        try:
            call()
        except ValueError:
            return
        raise RuntimeError("negative test unexpectedly accepted")
    rejects(lambda: decode(b'{"x":1,"x":2}'))
    rejects(lambda: decode(b'{"x":NaN}'))
    rejects(lambda: decode(b'{"x":1e999}'))
    rejects(lambda: verify_artifact(b"changed", {"bytes": 7, "sha256": sha256(b"initial")}))
    rejects(lambda: validate_dataset({"api_version": "9.0.0", "kind": "physical", "source": source, "data": {}}, "physical", source))
    rejects(lambda: validate_dataset({"api_version": VERSION, "kind": "physical", "source": source}, "physical", source))

def write_bundle(out, discovery):
    out = Path(out)
    conv = discovery["convergence"]
    source = {
        "discovery_version": discovery["version"],
        "convergence_version": conv["version"],
        "craft_version": conv["corpus_version"],
        "history_version": discovery["corpus_version"],
        "discovery_sha256": sha256((out / "discovery.json").read_bytes()),
    }
    directory = out / PREFIX
    directory.mkdir(parents=True, exist_ok=True)
    data = {"competencies": {k: conv[k] for k in ("types", "nodes", "edges", "evidence_policy")}}
    data.update({kind: conv[key] for kind, key in LAYERS.items() if key is not None})
    artifacts = {}
    def publish(filename, value):
        raw = encode(value)
        (directory / filename).write_bytes(raw)
        artifacts[filename] = {"bytes": len(raw), "sha256": sha256(raw)}
    publish("schema.json", SCHEMA)
    for kind in LAYERS:
        publish(kind + ".json", {"api_version": VERSION, "kind": kind, "source": source, "data": data[kind]})
    index = {
        "api_version": VERSION,
        "mode": "static_read_only",
        "source": source,
        "artifacts": artifacts,
        "convergence_roadmap": conv["roadmap"],
        "experimental_roadmap": [{"campaign": i, "title": {"fr": fr, "en": en}, "status": "implemented" if i == "I" else "planned"} for i, fr, en in ROADMAP],
        "integrity": "SHA-256; no signature or identity attestation",
        "policy": {
            "fr": "Lecture seule. Aucune exécution distante. Les valeurs inconnues et les statuts épistémiques du corpus sont conservés.",
            "en": "Read only. No remote execution. Unknown values and corpus evidence statuses are preserved.",
        },
    }
    (directory / "index.json").write_bytes(encode(index))
    verified, recovered = verify_bundle(directory)
    # Verify exact JSON-semantic round-trip and source digest, not a physical claim.
    require(verified == index and recovered == decode(encode(data)), "round-trip mismatch")
    negative_checks(source)
    return index

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Local api/v1 directory")
    parser.add_argument("--expected-index-sha256", help="Optional trusted index digest")
    args = parser.parse_args()
    index, datasets = verify_bundle(args.directory, args.expected_index_sha256)
    print(json.dumps({"api_version": index["api_version"], "verified_datasets": sorted(datasets), "source": index["source"]}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
