"""Offline documentary checkpoints for existing Lux Ferox artefacts."""
import fcntl
import json
import os
from pathlib import Path
import tempfile

from artifex.episteme.ledger import canonical, event_hash, sha
from substack_errata import ERRATA

FILES = (
    "assistant-corpus.json", "substack-corpus.json", "substack-miners.json",
    "substack-bibliotheca.json", "substack-convergentia.json",
    "quaestio-fr.json", "quaestio-en.json",
)
OPTIONAL = ("site-release.json", "substack.json", "substack-feed.json", "substack-rss.xml", "public-index.json",
            "episteme/ledger.json", "episteme/manifest.json")
MANIFEST = "lf.memoria.documentary.v1"
SHADOW = "ontology-shadow.json"


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def index(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        ensure(key not in result, f"Identifiant dupliqué : {key}")
        result[key] = row
    return result


def fingerprint(value):
    return sha(canonical(value))


def read_capture(source, shadow=None):
    ensure(source.is_dir(), "Répertoire de capture introuvable")
    files = {name: (source / name).read_bytes() for name in FILES}
    files.update({name: (source / name).read_bytes() for name in OPTIONAL if (source / name).is_file()})
    if shadow is not None:
        files[SHADOW] = shadow.read_bytes()
    return files


def guards_for(files):
    """Reuse the bilingual SYNCHRONIA notices as the minimum editorial guard."""
    corpus = json.loads(files["assistant-corpus.json"])["passages"]
    by_id = index(corpus, "id")
    guards = {
        article_id: {"route": by_id[article_id]["route"], "anchor": "erratum-" + erratum["id"],
                     "text": erratum["text"], "sources": erratum["sources"]}
        for article_id, erratum in ERRATA.items()
        if article_id in by_id
    }
    if SHADOW in files:
        for case in json.loads(files[SHADOW])["cases"]:
            ident = case["notice_pointer"]["id"]
            if ident in guards:
                guards[ident]["historical_quotes"] = sorted({
                    segment["archival_quote"] for segment in case["segments"]
                    if segment["claim"] == case["claim"]
                })
    return guards


def assess(files, guards):
    """Check links in current projections while allowing originals to remain historical."""
    corpus = json.loads(files["assistant-corpus.json"])["passages"]
    active = index(corpus, "id")
    archived = index(json.loads(files["substack-corpus.json"])["articles"], "id")
    miners = index(json.loads(files["substack-miners.json"])["records"], "id")
    bibliotheca = index(json.loads(files["substack-bibliotheca.json"])["nodes"], "id")
    graph = json.loads(files["substack-convergentia.json"])
    convergence = index(graph["records"], "id")
    indexes = {lang: json.loads(files[f"quaestio-{lang}.json"])["entries"] for lang in ("fr", "en")}
    issues = []
    for article_id, erratum in ERRATA.items():
        route = "notes/substack/" + article_id
        guard = guards.get(article_id)
        if guard is None:
            issues.append({"code": "correction_missing", "id": article_id, "artefact": "assistant-corpus.json"})
            continue
        ensure(guard["route"] == route and guard["text"] == erratum["text"]
               and guard["sources"] == erratum["sources"], f"Référence corrective incohérente : {article_id}")
        passage = active.get(article_id, {})
        if any(passage.get(field) != guard[field] for field in ("route", "anchor", "text", "sources")):
            issues.append({"code": "correction_changed", "id": article_id, "artefact": "assistant-corpus.json"})
        if any(row["route"] == route and (row["id"] != article_id or row["anchor"] != guard["anchor"])
               for row in corpus):
            issues.append({"code": "historical_passage_active", "id": article_id, "artefact": "assistant-corpus.json"})
        for lang, rows in indexes.items():
            same_route = [row for row in rows if row["route"] == route]
            if not any(row["anchor"] == guard["anchor"] and row["text"] == guard["text"][lang]
                       for row in same_route):
                issues.append({"code": "correction_missing", "id": article_id, "artefact": f"quaestio-{lang}.json"})
            if any(row.get("anchor") not in ("", guard["anchor"]) or row["text"] != guard["text"][lang]
                   for row in same_route):
                issues.append({"code": "unreviewed_index_entry", "id": article_id, "artefact": f"quaestio-{lang}.json"})
        for quote in guard.get("historical_quotes", ()):
            normalized = " ".join(quote.casefold().split())
            ensure(normalized, "Citation obsolète vide")
            for name, entries in [("assistant-corpus.json", [text for row in corpus for text in row["text"].values()]),
                                  *[(f"quaestio-{lang}.json", [row["text"] for row in rows])
                                    for lang, rows in indexes.items()]]:
                if any(normalized in " ".join(text.casefold().split()) for text in entries):
                    issues.append({"code": "known_obsolete_quote_present", "id": article_id, "artefact": name})
        original = archived.get(article_id, {})
        provenance = miners.get(article_id, {})
        if not isinstance(original.get("text"), str) or sha(original["text"].encode()) != provenance.get("text_sha256"):
            issues.append({"code": "archive_digest_mismatch", "id": article_id, "artefact": "substack-miners.json"})
        if article_id not in bibliotheca:
            issues.append({"code": "bibliography_missing", "id": article_id, "artefact": "substack-bibliotheca.json"})
        link = convergence.get(article_id, {})
        if link.get("route") != route or link.get("source") != original.get("url"):
            issues.append({"code": "provenance_missing", "id": article_id, "artefact": "substack-convergentia.json"})
    ledger_name, ledger_manifest = "episteme/ledger.json", "episteme/manifest.json"
    if ledger_name in files or ledger_manifest in files:
        ensure(ledger_name in files and ledger_manifest in files, "Paquet EPISTEME incomplet")
        ledger = json.loads(files[ledger_name])
        manifest = json.loads(files[ledger_manifest])
        ensure(manifest["sha256"] == sha(files[ledger_name]) and manifest["bytes"] == len(files[ledger_name]),
               "Manifeste EPISTEME incohérent")
        previous = None
        for seq, event in enumerate(ledger["events"], 1):
            ensure(event["seq"] == seq and event["previous_event_sha256"] == previous
                   and event["event_sha256"] == event_hash(event), "Chaîne EPISTEME invalide")
            previous = event["event_sha256"]
        ensure(ledger["head_sha256"] == manifest["head_sha256"] == previous, "Tête EPISTEME incohérente")
    if SHADOW in files:
        shadow = json.loads(files[SHADOW])
        ensure(shadow["schema"] == "lf.ontologia.shadow.v1", "Format ONTOLOGIA inconnu")
        ensure(shadow["base_corpus_sha256"] == sha(files["assistant-corpus.json"]), "Projection ONTOLOGIA désappariée")
        cases = index(shadow["cases"], "claim")
        for claim, case in cases.items():
            event = case.get("correction")
            if event:
                ensure(event["claim"] == claim and event_hash(event) == event["event_sha256"],
                       f"Événement ONTOLOGIA incohérent : {claim}")
            pointer = case["notice_pointer"]
            guard = guards.get(pointer["id"])
            ensure(guard is not None and pointer["anchor"] == guard["anchor"]
                   and case["route"] == guard["route"], f"Notice ONTOLOGIA désappariée : {claim}")
            ensure(event is not None and event["messages"] == guard["text"]
                   and event["evidence"] == guard["sources"], f"Preuves ONTOLOGIA désappariées : {claim}")
            original = archived[pointer["id"]]["text"]
            ensure(sha(original.encode()) == case["archived_text_sha256"], f"Archive ONTOLOGIA désappariée : {claim}")
            for segment in case["segments"]:
                start, end = segment["span"]
                ensure(0 <= start < end <= len(original) and original[start:end] == segment["archival_quote"],
                       f"Passage ONTOLOGIA désapparié : {claim}")
    return {"issues": issues, "passages": len(corpus), "articles": len(archived),
            "relations": len(graph["relations"]), "guards": len(guards)}


def validate_capture(files, *, require_release=False):
    """Shared admissibility check for a build and for persisted checkpoints."""
    guards = guards_for(files)
    report = assess(files, guards)
    ensure(not report["issues"], "Capture refusée : " + json.dumps(report["issues"], ensure_ascii=False))
    release = json.loads(files.get("site-release.json", b"{}"))
    if require_release:
        ensure(release.get("schema") == "lf.site.release.v1", "Manifeste de diffusion introuvable")
        required = set(FILES) | {"episteme/ledger.json", "episteme/manifest.json"}
        ensure(required <= files.keys() and required <= release["files"].keys(),
               "Artefacts documentaires non couverts par le manifeste de diffusion")
    for name, digest in release.get("files", {}).items():
        if name in files:
            ensure(sha(files[name]) == digest, f"Manifeste de diffusion incohérent : {name}")
    return guards, report, release



def atomic_write(path, data):
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".memoria-")
    try:
        with os.fdopen(fd, "wb") as file:
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
        fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        Path(temporary).unlink(missing_ok=True)


class Store:
    """Immutable, deduplicated objects and a single atomic head for EPISTEME-style events."""

    def __init__(self, path):
        self.path = Path(path).resolve()
        self.objects = self.path / "objects"
        self.ref = self.path / "HEAD"
        self.lock = self.path / ".lock"

    def _object_path(self, digest):
        ensure(isinstance(digest, str) and len(digest) == 64
               and all(c in "0123456789abcdef" for c in digest), "Empreinte invalide")
        return self.objects / digest

    def get(self, digest):
        raw = self._object_path(digest).read_bytes()
        ensure(sha(raw) == digest, f"Objet altéré : {digest}")
        return raw

    def put(self, raw):
        digest = sha(raw)
        path = self._object_path(digest)
        if path.exists():
            self.get(digest)
        else:
            atomic_write(path, raw)
        return digest

    def head(self):
        return self.ref.read_text().strip() if self.ref.exists() else None

    def history(self, head=None):
        current = self.head() if head is None else head
        events = []
        seen = set()
        while current:
            ensure(current not in seen, "Cycle dans le journal")
            seen.add(current)
            event = json.loads(self.get(current))
            ensure(event["event_sha256"] == event_hash(event), "Empreinte EPISTEME invalide")
            events.append(event)
            current = event["previous"]
        events.reverse()
        ensure(all(e["seq"] == i for i, e in enumerate(events, 1)), "Séquence invalide")
        return events

    def manifest(self, snapshot):
        manifest = json.loads(self.get(snapshot))
        ensure(manifest["schema"] == MANIFEST, "Format de capture inconnu")
        names = set(manifest["files"])
        ensure(set(FILES) <= names <= set(FILES + OPTIONAL + (SHADOW,)), "Liste de capture invalide")
        return manifest

    def capture(self, files, expected_head):
        guards, report, release = validate_capture(files)
        return self._record("capture", expected_head, files=files, guards=guards, report=report,
                            release=release.get("commit"))

    def _record(self, kind, expected_head, *, files=None, guards=None, report=None, release=None, snapshot=None):
        self.objects.mkdir(parents=True, exist_ok=True)
        with self.lock.open("a") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            ensure(self.head() == expected_head, "Tête modifiée depuis la lecture")
            history = self.history()
            if kind == "capture":
                if history:
                    previous = self.manifest(history[-1]["snapshot"])["guards"]
                    for ident, old in previous.items():
                        guards[ident]["historical_quotes"] = sorted(set(guards[ident].get("historical_quotes", ()))
                                                                    | set(old.get("historical_quotes", ())))
                    report = assess(files, guards)
                    ensure(not report["issues"], "Capture refusée : " + json.dumps(report["issues"], ensure_ascii=False))
                snapshot = self.put(canonical({"schema": MANIFEST, "release": release,
                                               "files": {name: self.put(raw) for name, raw in files.items()},
                                               "guards": guards, "report": report}))
            else:
                ensure(any(event["snapshot"] == snapshot for event in history), "Capture hors du journal")
                manifest = self.manifest(snapshot)
                restored = {name: self.get(digest) for name, digest in manifest["files"].items()}
                guards = manifest["guards"]
                current = self.manifest(history[-1]["snapshot"])["guards"]
                for ident, guard in current.items():
                    ensure(ident in guards and set(guard.get("historical_quotes", ())) <=
                           set(guards[ident].get("historical_quotes", ())),
                           "Retour documentaire incompatible : perte de protections")
                ensure(not assess(restored, guards)["issues"], "Retour documentaire incompatible")
            event = {"seq": len(history) + 1, "type": kind, "snapshot": snapshot, "previous": expected_head}
            if kind == "simulation":
                ensure(snapshot == history[-1]["snapshot"], "Simulation hors de la capture courante")
                event["report"] = self.put(canonical(report))
            event["event_sha256"] = event_hash(event)
            head = self.put(canonical(event))
            atomic_write(self.ref, (head + "\n").encode())
            return {"head": head, "snapshot": snapshot, "event": event}

    def record_simulation(self, snapshot, report, expected_head):
        return self._record("simulation", expected_head, snapshot=snapshot, report=report)

    def rollback(self, snapshot, expected_head):
        return self._record("rollback", expected_head, snapshot=snapshot)

    def verify(self, trusted_head):
        ensure(trusted_head and self.head() == trusted_head, "Tête locale différente de la référence de confiance")
        events = self.history(trusted_head)
        for snapshot in {event["snapshot"] for event in events}:
            manifest = self.manifest(snapshot)
            for digest in manifest["files"].values():
                self.get(digest)
        for event in events:
            if "report" in event:
                self.get(event["report"])
        return {"head": trusted_head, "events": len(events), "snapshots": len({x["snapshot"] for x in events})}

    def restore(self, snapshot, target):
        target = Path(target).resolve()
        ensure(not target.exists() and not target.is_relative_to(self.path), "Destination neuve et extérieure au dépôt requise")
        ensure(any(event["snapshot"] == snapshot for event in self.history()), "Capture hors du journal")
        manifest = self.manifest(snapshot)
        files = {name: self.get(digest) for name, digest in manifest["files"].items()}
        target.mkdir(parents=False, exist_ok=False)
        # A restore without this final receipt is visibly incomplete.
        for name, raw in files.items():
            file = target / name
            file.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(file, raw)
        atomic_write(target / "MEMORIA-RESTORE.json", canonical({"snapshot": snapshot, "scope": "offline", "files": manifest["files"]}))
        return {"snapshot": snapshot, "files": len(files), "destination": str(target)}
