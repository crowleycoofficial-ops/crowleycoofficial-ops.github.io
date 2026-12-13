"""Read-only propagation previews from reviewed documentary checkpoints."""
import argparse
import json
from pathlib import Path

from artifex.episteme.ledger import canonical, sha
from artifex.memoria.documentary import SHADOW, Store, assess, ensure, read_capture, validate_capture

INDEX_FIELDS = {"assistant-corpus.json": "passages", "quaestio-fr.json": "entries", "quaestio-en.json": "entries"}
REPAIR_CODES = {"correction_changed", "correction_missing", "historical_passage_active", "unreviewed_index_entry"}


def artefact_delta(previous, candidate):
    return [{"artefact": name, "before": sha(previous[name]) if name in previous else None,
             "candidate": sha(candidate[name]) if name in candidate else None}
            for name in sorted(previous.keys() | candidate.keys()) if previous.get(name) != candidate.get(name)]


def editor_dependencies(files, identifiers):
    graph = json.loads(files["substack-convergentia.json"])
    return [edge for edge in graph["relations"]
            if identifiers.intersection((edge["source"], edge["target"]))]


def preview(store, candidate, expected_head):
    store.verify(expected_head)
    snapshot = store.history(expected_head)[-1]["snapshot"]
    manifest = store.manifest(snapshot)
    before = {name: store.get(digest) for name, digest in manifest["files"].items()}
    guards = manifest["guards"]
    changes = artefact_delta(before, candidate)
    # A changed corpus invalidates a derived ONTOLOGIA projection. Observe the
    # candidate without the stale derivative, and disclose it in the plan.
    inputs = dict(candidate)
    invalidated = []
    if SHADOW in inputs and json.loads(inputs[SHADOW])["base_corpus_sha256"] != sha(inputs["assistant-corpus.json"]):
        del inputs[SHADOW]
        invalidated.append(SHADOW)
    initial = assess(inputs, guards)
    preview_files = dict(inputs)
    repairs = []
    for name, field in INDEX_FIELDS.items():
        ids = {issue["id"] for issue in initial["issues"]
               if issue["artefact"] == name and issue["code"] in REPAIR_CODES}
        if not ids:
            continue
        routes = {guards[ident]["route"] for ident in ids}
        current = json.loads(inputs[name])
        reference = json.loads(before[name])
        retained = [row for row in current[field] if row["route"] not in routes]
        restored = [row for row in reference[field] if row["route"] in routes]
        current[field] = retained + restored
        ensure([row for row in current[field] if row["route"] not in routes] == retained,
               "Régression hors des routes contrôlées")
        preview_files[name] = canonical(current)
        repairs.append({"artefact": name, "claims": sorted(ids), "rows_restored": len(restored),
                        "untouched_rows": len(retained), "mode": "reviewed_checkpoint_rows_only"})
    if SHADOW in preview_files and json.loads(preview_files[SHADOW])["base_corpus_sha256"] != sha(preview_files["assistant-corpus.json"]):
        del preview_files[SHADOW]
        invalidated.append(SHADOW)
    after = assess(preview_files, guards)
    affected = {issue["id"] for issue in initial["issues"]}
    editorial = list(after["issues"])
    # A valid hash pair does not establish that an archival or provenance edit
    # was authorized. Preserve evidence and route these changes to review.
    for delta in changes:
        name = delta["artefact"]
        if name not in INDEX_FIELDS and name not in ("site-release.json", SHADOW):
            editorial.append({"code": "documentary_change_requires_review", "artefact": name})
    for name in invalidated:
        editorial.append({"code": "derived_projection_requires_regeneration", "artefact": name})
    if "site-release.json" in candidate:
        release = json.loads(candidate["site-release.json"])
        for name, digest in release.get("files", {}).items():
            if name in candidate and sha(candidate[name]) != digest:
                editorial.append({"code": "release_digest_mismatch", "artefact": name})
    return {"schema": "lf.cybernetica.simulation.v1", "baseline_head": expected_head,
            "baseline_snapshot": snapshot, "changed_artefacts": changes,
            "observed": initial, "simulated": after, "repair_preview": repairs,
            "related_convergentia_edges": editor_dependencies(before, affected),
            "editorial_review": editorial, "invalidated_derivatives": invalidated,
            "virtual_artefact_delta": artefact_delta(inputs, preview_files),
            "published": False, "applied": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    gate = actions.add_parser("check-build")
    gate.add_argument("source", type=Path)
    capture = actions.add_parser("capture")
    capture.add_argument("source", type=Path)
    capture.add_argument("--shadow", type=Path)
    capture.add_argument("--expect-head")
    simulation = actions.add_parser("simulate")
    simulation.add_argument("candidate", type=Path)
    simulation.add_argument("--shadow", type=Path)
    simulation.add_argument("--expect-head", required=True)
    simulation.add_argument("--record", action="store_true")
    verify = actions.add_parser("verify")
    verify.add_argument("trusted_head")
    restore = actions.add_parser("restore")
    restore.add_argument("snapshot")
    restore.add_argument("destination", type=Path)
    rollback = actions.add_parser("rollback")
    rollback.add_argument("snapshot")
    rollback.add_argument("--expect-head", required=True)
    options = parser.parse_args()
    if options.action == "check-build":
        _, report, release = validate_capture(read_capture(options.source), require_release=True)
        print(json.dumps({"check": "documentary_integrity", "release": release["commit"], **report},
                         ensure_ascii=False))
        return
    if options.store is None:
        parser.error("--store est requis pour cette action")
    store = Store(options.store)
    if options.action == "capture":
        result = store.capture(read_capture(options.source, options.shadow), options.expect_head)
    elif options.action == "simulate":
        result = preview(store, read_capture(options.candidate, options.shadow), options.expect_head)
        if options.record:
            result["journal"] = store.record_simulation(result["baseline_snapshot"], result.copy(), options.expect_head)
    elif options.action == "verify":
        result = store.verify(options.trusted_head)
    elif options.action == "restore":
        result = store.restore(options.snapshot, options.destination)
    else:
        result = store.rollback(options.snapshot, options.expect_head)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Contrôle bloqué : {error}") from None
