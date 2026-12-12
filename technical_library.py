"""Lux Ferox technical archive: originals, page derivatives, catalogue.
No writes to source PDFs, no model execution, no shell interpolation.
"""
from pathlib import Path
from html import escape
import hashlib, json, re, shutil, subprocess, tempfile
from collections import defaultdict, Counter
from archive_policy import admission
from archiva_provenance import load as load_provenance, official_admission

SCHEMA = '1.0'
ASSET = 'technical-library'
PUBLIC_BUDGET = 850 * 1024**2
REPO = 'https://github.com/crowleycoofficial-ops/crowleycoofficial-ops.github.io'
FIELDS = ('title', 'author', 'language', 'edition', 'version', 'date', 'provenance', 'license', 'work_id', 'description', 'publication_status', 'approved_sha256', 'rights_class', 'rights_basis', 'rights_review', 'sensitive_data_review', 'official_release', 'archive_record_id')

def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()

def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def command(args, timeout=60):
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=True, timeout=timeout).stdout.decode('utf-8', errors='replace')

def metadata(path, source):
    sidecar = path.with_suffix(path.suffix + '.json')
    meta = {}
    if sidecar.exists():
        if sidecar.is_symlink():
            raise ValueError('Symlink metadata: ' + str(sidecar))
        meta = json.loads(sidecar.read_text(encoding='utf-8'))
        if not isinstance(meta, dict):
            raise ValueError('Metadata must be an object: ' + str(sidecar))
        for key in FIELDS:
            if key in meta and (not isinstance(meta[key], str) or len(meta[key]) > 4096):
                raise ValueError('Invalid metadata field ' + key)
    result = {key: meta.get(key, '') for key in FIELDS}
    result['title'] = result['title'] or path.stem
    result['source_file'] = path.relative_to(source).as_posix()
    return result

def extract(path):
    info = command(['pdfinfo', str(path)])
    m = re.search(r'^Pages:\s*(\d+)\s*$', info, re.M)
    if not m:
        raise ValueError('PDF page count unavailable')
    count = int(m.group(1))
    if count < 1:
        raise ValueError('PDF page count invalid')
    raw = command(['pdftotext', '-layout', '-enc', 'UTF-8', str(path), '-'], timeout=180)
    pages = raw.split('\f')
    if len(pages) == count + 1 and not pages[-1].strip():
        pages.pop()
    if len(pages) != count:
        raise ValueError('Extracted page count mismatch')
    results = []
    for n, body in enumerate(pages, 1):
        method = 'native'
        status = 'ok'
        if sum(ch.isalnum() for ch in body) < 30:
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    image = Path(tmp) / 'page'
                    command(['pdftoppm', '-f', str(n), '-l', str(n), '-r', '180',
                             '-scale-to', '2200', '-singlefile', '-png', str(path), str(image)])
                    ocr = command(['tesseract', str(image) + '.png', 'stdout', '-l', 'fra+eng'], timeout=45)
                    if sum(ch.isalnum() for ch in ocr) > sum(ch.isalnum() for ch in body):
                        body, method = ocr, 'ocr'
            except (subprocess.SubprocessError, OSError):
                status = 'ocr_failed'
        if not body.strip() and status == 'ok':
            status = 'empty'
        # Physical PDF page, not a guessed printed page number.
        results.append({'page': n, 'method': method, 'status': status, 'text': body.rstrip()})
    return {'schema_version': SCHEMA, 'status': 'indexed', 'page_count': count, 'pages': results}

def cached_extract(path, digest, cache):
    target = cache / (digest + '.json')
    if target.is_file():
        try:
            data = json.loads(target.read_text(encoding='utf-8'))
            if (data.get('schema_version') == SCHEMA and data.get('status') == 'indexed'
                and data.get('sha256') == digest
                and [p['page'] for p in data['pages']] == list(range(1, data['page_count'] + 1))):
                return data
        except (ValueError, KeyError, TypeError):
            pass
    try:
        data = extract(path)
    except (subprocess.SubprocessError, OSError, ValueError):
        # Original remains available even if encrypted, malformed or unreadable.
        data = {'schema_version': SCHEMA, 'status': 'extraction_failed', 'page_count': None, 'pages': []}
    data['sha256'] = digest
    if data['status'] == 'indexed' and all(p['status'] != 'ocr_failed' for p in data['pages']):
        write_json(target, data)
    return data

def build(root, out):
    source = root / 'library-input'
    cache = root / '.library-cache' / ('extract-' + SCHEMA)
    target = out / ASSET
    # Only generated derivatives are replaced; never library-input.
    if target.exists():
        if target.is_symlink():
            raise ValueError('Unexpected symlink in generated archive')
        shutil.rmtree(target)
    target.mkdir(parents=True)
    registry = load_provenance(root)
    from archiva_acquisition import inspect
    _, archive_states = inspect(root)
    groups = defaultdict(list)
    withheld = 0
    decisions = Counter()
    for path in sorted(source.rglob('*')):
        if path.suffix.lower() != '.pdf' or not path.is_file():
            continue
        try:
            if path.is_symlink() or not path.resolve().is_relative_to(source.resolve()):
                raise ValueError('Unsafe source path')
            with path.open('rb') as stream:
                if b'%PDF-' not in stream.read(1024):
                    raise ValueError('Not a PDF')
            digest = sha(path)
            meta = metadata(path, source)
        except (ValueError,OSError):
            decisions['quarantined'] += 1
            withheld += 1
            continue
        # Admission precedes extraction, cache reuse, original copy and index.
        decision = admission(meta, digest)
        if decision == 'full-text' and meta['rights_class'] == 'official-public-record' and not official_admission(meta, digest, path.stat().st_size, registry):
            decision = 'provenance-review-required'
        if meta['rights_class'] == 'official-public-record' and archive_states.get(meta['archive_record_id']) == 'approved-mismatch':
            decision = 'quarantined'
        decisions[decision] += 1
        if decision != 'full-text':
            withheld += 1
            continue
        groups[digest].append((path, meta))
    if sum(files[0][0].stat().st_size for files in groups.values()) > PUBLIC_BUDGET:
        raise ValueError('Archive exceeds Pages storage budget; use separate object storage')
    entries = []
    for digest, files in sorted(groups.items()):
        path = files[0][0]
        dest = target / digest
        dest.mkdir()
        original = dest / 'original.pdf'
        shutil.copyfile(path, original)
        if sha(original) != digest:
            raise ValueError('Original integrity mismatch')
        pages = cached_extract(path, digest, cache)
        write_json(dest / 'pages.json', pages)
        entries.append({'sha256': digest, 'bytes': original.stat().st_size,
                        'records': [m for _, m in files], 'status': pages['status'],
                        'page_count': pages['page_count'],
                        'ocr_pages': sum(p['method'] == 'ocr' for p in pages['pages']),
                        'ocr_failed_pages': sum(p['status'] == 'ocr_failed' for p in pages['pages']),
                        'pages_sha256': sha(dest / 'pages.json')})
    write_json(target / 'index.json', {'schema_version': SCHEMA, 'entries': entries,
               'originals': len(entries), 'source_files': sum(len(e['records']) for e in entries),
               'original_bytes': sum(e['bytes'] for e in entries),
               'admission_policy': 'lf.archive.admission.v1', 'admission_counts': dict(sorted(decisions.items()))})
    shutil.copyfile(root / 'technical-library.js', target / 'browser.js')
    if sum(p.stat().st_size for p in out.rglob('*') if p.is_file()) > PUBLIC_BUDGET:
        raise ValueError('Generated site exceeds reserved storage budget')
    print(f'PASS: {len(entries)} distinct original PDFs; {sum(len(e["records"]) for e in entries)} source records. {withheld} held from generated publication.')
    return {e['sha256'] for e in entries}

def render(l, local, d):
    fr = l == 'fr'
    def tr(a,b): return a if fr else b
    def h(s): return escape(str(s), quote=True)
    root = h(local(d, ASSET))
    manifest = h(local(d, 'data-manifest.json'))
    return f'''<section class="section" data-technical-library data-root="{root}" data-manifest="{manifest}">
    <h2>{tr("Fonds documentaire technique","Technical document collection")}</h2>
    <p>{tr("PDF autorisés à la publication et notices. Empreintes SHA-256, éditions, provenance et pagination physique. Les dérivés ne modifient jamais les sources.","Publication-cleared PDFs and records. SHA-256, editions, provenance and physical page numbers. Derivatives never modify sources.")}</p>
    <p data-library-status role="status">{tr("Chargement de l’index…","Loading index…")}</p>
    <label for="lf-library-query">{tr("Rechercher dans les notices","Search records")}</label>
    <input id="lf-library-query" type="search" placeholder="{tr("Titre, auteur, édition, provenance…","Title, author, edition, provenance…")}">
    <div data-library-results class="grid"></div>
    <button type="button" class="button ghost" data-library-more hidden>{tr("Afficher plus de notices","Show more records")}</button>
    <noscript><p>{tr("Consultez les notices et les références dans le catalogue ci-dessus.","Browse records and references in the catalogue above.")}</p></noscript>
    <section class="section" data-document-panel hidden>
      <h3 data-document-title></h3><p data-document-status role="status"></p>
      <label for="lf-page-query">{tr("Rechercher un terme dans ce document","Find a term in this document")}</label>
      <input id="lf-page-query" type="search">
      <ol data-page-results></ol>
    </section>
    <p class="muted">{tr("Recherche lexicale. Modèles sémantiques et interprétation générative non connectés. L’OCR peut introduire des erreurs : consulter la page originale.","Lexical search. Semantic models and generative interpretation are not connected. OCR can introduce errors: consult the original page.")}</p>
    <script defer src="{h(local(d, ASSET+'/browser.js'))}"></script>
    </section>'''


def render_batch(l, local, d):
    fr = l == 'fr'
    def tr(a,b): return a if fr else b
    def h(s): return escape(str(s), quote=True)
    root = h(local(d, ASSET))
    manifest = h(local(d, 'data-manifest.json'))
    upload = REPO + '/upload/main/library-input'
    return f'''<section data-technical-library data-root="{root}" data-manifest="{manifest}">
    <details class="section"><summary>{tr("Contrôler un lot de PDF dans le navigateur","Check a PDF batch in your browser")}</summary>
      <p>{tr("Les fichiers sélectionnés restent dans le navigateur. Ne déposez jamais d’articles tiers, de brouillons ou de fichiers privés dans ce dépôt public. Seuls les ouvrages de l’auteur et les documents officiels publics examinés et autorisés sont admissibles. Vérifiez les droits et les données personnelles avant le dépôt.","Selected files remain in the browser. Never upload third-party articles, drafts or private files to this public repository. Only the author's own works and reviewed, authorized public official records are eligible. Review rights and personal data before upload.")}</p>
      <label for="lf-files">{tr("Sélection multiple de PDF","Select multiple PDFs")}</label>
      <input id="lf-files" type="file" accept=".pdf,application/pdf" multiple>
      <p data-batch-status role="status"></p><ul data-batch-results></ul>
      <button type="button" data-batch-export disabled>{tr("Exporter le manifeste du lot","Export batch manifest")}</button>
      <a class="button ghost" href="{h(upload)}">{tr("Déposer via GitHub","Upload via GitHub")} ↗</a>
      <a class="button ghost" href="{h(REPO+'/blob/main/LIBRARY.md')}">{tr("Guide et métadonnées","Guide and metadata")} ↗</a>
    </details>
    <script defer src="{h(local(d, ASSET+'/browser.js'))}"></script>
    </section>'''
