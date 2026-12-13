"""Bilingual corrections for historical Substack mirrors."""
from html import escape

ERRATA = {
    "substack-c46fe3f53da442acc1f5": {
        "id": "ndaa-fy2024",
        "date": "2026-12-13",
        "status": "corrected",
        "title": {"fr": "Erratum · NDAA FY2024", "en": "Erratum · FY2024 NDAA"},
        "text": {
            "fr": "La proposition du Sénat envisageait une commission indépendante de révision et un pouvoir d’expropriation concernant les UAP. Le NDAA FY2024 promulgué (Public Law 118-31, §§ 1841–1843) établit une collection d’archives, prévoit le transfert et l’examen des dossiers et encadre leur divulgation. La commission et le pouvoir d’expropriation ont été écartés du texte final. Toute conclusion de l’article fondée sur leur adoption doit être relue à la lumière de cette correction.",
            "en": "The Senate proposal contemplated an independent UAP review board and eminent domain authority. The enacted FY2024 NDAA (Public Law 118-31, §§ 1841–1843) establishes a records collection, requires transfer and review of records and governs disclosure. The final law omitted the review board and eminent domain authority. Conclusions in the article that rely on their enactment should be read in light of this correction.",
        },
        "sources": [
            {"title": "Public Law 118-31, §§ 1841–1843", "url": "https://www.govinfo.gov/content/pkg/PLAW-118publ31/pdf/PLAW-118publ31.pdf"},
            {"title": "FY2024 NDAA Joint Explanatory Statement, p. 1330", "url": "https://www.armed-services.senate.gov/imo/media/doc/fy24_ndaa_joint_explanatory_statement.pdf"},
        ],
    },
    "substack-cf7f0b5fea30de4b3b06": {
        "id": "jqtm",
        "date": "2026-12-13",
        "status": "awaiting-author-confirmation",
        "title": {"fr": "Note terminologique · JQTM", "en": "Terminology note · JQTM"},
        "text": {
            "fr": "Les développements français et anglais donnés dans l’article historique ne correspondent pas aux initiales JQTM. Le titre Janusian Quantum Topology figure dans l’index de l’auteur, qui ne suffit pas à établir le développement complet de l’acronyme. La définition originale reste à confirmer par l’auteur.",
            "en": "The French and English expansions in the historical article do not correspond to the initials JQTM. Janusian Quantum Topology appears as a title in the author's index, which does not establish the full expansion of the acronym. The original definition awaits the author's confirmation.",
        },
        "sources": [
            {"title": "AGI Lux Ferox — ZENODO_INDEX.md", "url": "https://github.com/crowleycoofficial-ops/AGI-Lux-Ferox/blob/c4db85ceb2485e2582b7a6cddd70ea6854ce591b/ZENODO_INDEX.md"},
        ],
    },
}


def render(lang, erratum):
    if not erratum:
        return ""
    anchor = "erratum-" + erratum["id"]
    sources = " · ".join(
        f'<a href="{escape(source["url"], quote=True)}">{escape(source["title"])}</a>'
        for source in erratum["sources"]
    )
    note = ("Le texte historique est conservé ci-dessous."
            if lang == "fr" else "The historical text is preserved below.")
    return (
        f'<aside class="scope-note" id="{anchor}" aria-label="{escape(erratum["title"][lang], quote=True)}">'
        f'<p><strong>{escape(erratum["title"][lang])}</strong> · <time datetime="{erratum["date"]}">{erratum["date"]}</time></p>'
        f'<p>{escape(erratum["text"][lang])}</p><p>{sources}</p><p>{note}</p></aside>'
    )
