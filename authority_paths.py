"""Bilingual reading paths through existing resources."""
from html import escape

PATHS = {
    "notes/uap-rapports-institutionnels": (
        "Lire les rapports, examiner les données",
        "Read the reports, then examine the data",
        ("books/agency-wars", "notes/uap-qualite-donnees", "notes/substack/themes/uap"),
    ),
    "books/agency-wars": (
        "Des rapports institutionnels aux données",
        "From institutional reports to the underlying data",
        ("notes/uap-rapports-institutionnels", "notes/uap-qualite-donnees"),
    ),
    "books/rocket-beast-complex": (
        "Suivre les institutions, les financements et les transferts",
        "Trace institutions, funding and technology transfer",
        ("notes/economie-recherche-industrie", "notes/infrastructures-transfert-technologique",
         "notes/calcul-guerre-froide", "notes/chronologies-graphes-institutionnels"),
    ),
    "notes/economie-recherche-industrie": (
        "Poursuivre l’enquête sur l’industrie de défense",
        "Continue the inquiry into the defence industry",
        ("books/rocket-beast-complex", "notes/infrastructures-transfert-technologique",
         "notes/calcul-guerre-froide"),
    ),
    "notes/archives-renseignement": (
        "Situer les archives dans leur chronologie institutionnelle",
        "Place the records in their institutional chronology",
        ("notes/chronologies-graphes-institutionnels", "archives", "archives/publica", "books/rocket-beast-complex"),
    ),
    "notes/chronologies-graphes-institutionnels": (
        "Remonter aux archives et aux institutions",
        "Trace the records and institutions",
        ("notes/archives-renseignement", "archives", "notes/economie-recherche-industrie"),
    ),
    "craft/leatherwork": (
        "Du cuir à la mécanique du contact",
        "From leather to contact mechanics",
        ("notes/tribologie-interfaces",),
    ),
    "notes/spectroscopie-archeometrie-cuirs": (
        "De la caractérisation à la conservation",
        "From characterization to conservation",
        ("craft/living-heritage/conservation-patrimoine-scientifique",),
    ),
    "craft/living-heritage/conservation-patrimoine-scientifique": (
        "Conserver les objets et documenter les gestes",
        "Preserving objects and documenting skills",
        ("craft/living-heritage/connaissances-tacites-memoire",),
    ),
    "archives/publica": (
        "Lire la provenance des notices",
        "Tracing the provenance of records",
        ("notes/provenance-relations-documentaires",),
    ),
    "notes/provenance-relations-documentaires": (
        "Identifier la version d’un document",
        "Identifying a document version",
        ("notes/archivage-scientifique-versions",),
    ),
    "notes/conservation-integrite-numerique": (
        "Du principe au banc d’essai",
        "From the principle to the test bench",
        ("notes/banc-essai-integrite",),
    ),
    "notes/simulation-optique-refraction": (
        "Les limites des modèles idéaux",
        "Limits of idealized models",
        ("craft/living-heritage/limites-modeles-realite-materielle",),
    ),
    "craft/living-heritage/limites-modeles-realite-materielle": (
        "Un autre contexte : l’apprentissage en robotique",
        "A different context: learning in robotics",
        ("craft/living-heritage/apprentissage-humain-robotique",),
    ),
}


def render(lang, route, labels, link):
    if route not in PATHS:
        return ""
    french, english, targets = PATHS[route]
    heading = french if lang == "fr" else english
    items = "".join(
        f'<li><a href="{escape(link(lang + "/" + target))}">{escape(labels[target])}</a></li>'
        for target in targets
    )
    return f'<section class="section"><h2>{escape(heading)}</h2><ol>{items}</ol></section>'
