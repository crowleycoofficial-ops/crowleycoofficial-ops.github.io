"""Original-language presentation. Title languages reviewed against the
author's committed metadata; full-text language detection is provisional,
not editorial translation or a change to the authoritative source language.
"""
from html import escape as h
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
import json
import re
from collections import Counter

# Reviewed title languages for the 71 records in the 2026-12-08 archive.
# Key by original URL rather than order. New records safely remain unknown.
TITLE_LANG = {
    "https://francoismathieu.substack.com/p/zenodo-48087-telechargements-3830-vues-qui-lit-mes-preprints": "fr",
    "https://francoismathieu.substack.com/p/thanquol-malepierre-miraculeuse-chanson-warhammer": "fr",
    "https://francoismathieu.substack.com/p/francois-mathieu-cognitive-warfare-uap-whip-three-books": "en",
    "https://francoismathieu.substack.com/p/francois-mathieu-guerre-cognitive-uap-fouet-trois-livres": "fr",
    "https://francoismathieu.substack.com/p/palantir-maven-aip-uap-anomalies": "en",
    "https://francoismathieu.substack.com/p/palantir-ou-ce-que-les-anomalies": "fr",
    "https://francoismathieu.substack.com/p/17-octobre-2026-crise-sociale-surveillance": "fr",
    "https://francoismathieu.substack.com/p/kuromaku-koan-et-les-yakuzas-anatomie": "fr",
    "https://francoismathieu.substack.com/p/avant-le-char-betail-bateaux-et-effort": "fr",
    "https://francoismathieu.substack.com/p/des-fjords-aux-abysses-proposition": "fr",
    "https://francoismathieu.substack.com/p/the-ahnenerbe-kammler-and-vril-anatomy": "en",
    "https://francoismathieu.substack.com/p/lahnenerbe-kammler-et-le-vril-anatomie": "fr",
    "https://francoismathieu.substack.com/p/analyse-technico-industrielle-dune": "fr",
    "https://francoismathieu.substack.com/p/whip-horse-clan-a-political-history": "en",
    "https://francoismathieu.substack.com/p/quand-linfrastructure-cloud-devient": "fr",
    "https://francoismathieu.substack.com/p/living-vessels-robotic-swarms-and": "en",
    "https://francoismathieu.substack.com/p/vaisseaux-vivants-essaims-robotiques": "fr",
    "https://francoismathieu.substack.com/p/la-fusee-la-bete-et-le-complexe-la": "fr",
    "https://francoismathieu.substack.com/p/de-la-theocratie-cognitive-a-la-cybernetique": "fr",
    "https://francoismathieu.substack.com/p/inverted-ooda-loops-how-institutional": "en",
    "https://francoismathieu.substack.com/p/rapport-technique-analyse-des-phenomenes": "fr",
    "https://francoismathieu.substack.com/p/vous-etes-en-superposition-quantique": "fr",
    "https://francoismathieu.substack.com/p/hyperstition-operative-modelisation": "fr",
    "https://francoismathieu.substack.com/p/do-the-prophetic-durations-of-daniel": "en",
    "https://francoismathieu.substack.com/p/des-boules-de-feu-vertes-au-controle": "fr",
    "https://francoismathieu.substack.com/p/the-green-fireballs-75-years-of-uap": "en",
    "https://francoismathieu.substack.com/p/bilderberg-entropy-and-the-cognitive": "en",
    "https://francoismathieu.substack.com/p/bilderberg-entropie-et-le-corset": "fr",
    "https://francoismathieu.substack.com/p/the-beijing-hallucination-trumps": "en",
    "https://francoismathieu.substack.com/p/the-blacksmith-who-touched-the-field": "en",
    "https://francoismathieu.substack.com/p/classification-is-not-a-shield-its": "en",
    "https://francoismathieu.substack.com/p/the-laguiole-and-the-naked-knife": "en",
    "https://francoismathieu.substack.com/p/le-laguiole-et-le-couteau-nu": "fr",
    "https://francoismathieu.substack.com/p/a-journey-through-the-history-of": "en",
    "https://francoismathieu.substack.com/p/when-the-cult-of-the-great-old-ones": "en",
    "https://francoismathieu.substack.com/p/quand-le-culte-des-grands-anciens": "fr",
    "https://francoismathieu.substack.com/p/the-france-libre-as-a-cognitive-warfare": "en",
    "https://francoismathieu.substack.com/p/the-invisible-battlefield-what-you": "en",
    "https://francoismathieu.substack.com/p/the-battle-for-knowledge-fragments": "en",
    "https://francoismathieu.substack.com/p/manifesto-for-an-embodied-ai": "en",
    "https://francoismathieu.substack.com/p/de-la-colere-algorithmique-et-de": "fr",
    "https://francoismathieu.substack.com/p/beyond-god-and-nothingness-a-sovereign": "en",
    "https://francoismathieu.substack.com/p/the-invisible-trajectory-toward-cognitivo": "en",
    "https://francoismathieu.substack.com/p/from-evocative-label-to-algorithmic": "en",
    "https://francoismathieu.substack.com/p/beyond-impact-toward-planetary-intelligence": "en",
    "https://francoismathieu.substack.com/p/toward-superaligned-artificial-general": "en",
    "https://francoismathieu.substack.com/p/negative-inference-and-strategic": "en",
    "https://francoismathieu.substack.com/p/the-pituffik-echo-ndaa-fy2024-confronts": "en",
    "https://francoismathieu.substack.com/p/from-grusch-to-ndaa-2024-tracing": "en",
    "https://francoismathieu.substack.com/p/beyond-death-epigenetic-legacy-thermodynamic": "en",
    "https://francoismathieu.substack.com/p/the-real-cost-of-automation-modeling": "en",
    "https://francoismathieu.substack.com/p/the-legacy-framework-as-a-performative": "en",
    "https://francoismathieu.substack.com/p/beyond-westphalia-an-anatomy-of-the": "en",
    "https://francoismathieu.substack.com/p/le-papillon-du-silence-modelisation": "fr",
    "https://francoismathieu.substack.com/p/la-privatisation-de-la-surveillance": "fr",
    "https://francoismathieu.substack.com/p/the-privatization-of-surveillance": "en",
    "https://francoismathieu.substack.com/p/beyond-the-glitch-the-glitch-as-a": "en",
    "https://francoismathieu.substack.com/p/emergence-convergence-and-sovereignty": "en",
    "https://francoismathieu.substack.com/p/analysis-by-negative-inference-the": "en",
    "https://francoismathieu.substack.com/p/of-artisans-when-the-mathematical": "en",
    "https://francoismathieu.substack.com/p/the-ghost-in-the-blockchain-reconsidering": "en",
    "https://francoismathieu.substack.com/p/the-aaro-2024-report-when-mathematics": "en",
    "https://francoismathieu.substack.com/p/le-rapport-aaro-2024-quand-les-mathematiques": "fr",
    "https://francoismathieu.substack.com/p/unified-field-protocols-a-systemic": "en",
    "https://francoismathieu.substack.com/p/operational-closure-as-a-falsifiable": "en",
    "https://francoismathieu.substack.com/p/architecture-cognitive-hybride-et": "fr",
    "https://francoismathieu.substack.com/p/lalchimie-numerique-du-desespoir": "fr",
    "https://francoismathieu.substack.com/p/etude-symbolique-et-anthropologique": "fr",
    "https://francoismathieu.substack.com/p/limperatif-darwinien-pourquoi-lhumanite": "fr",
    "https://francoismathieu.substack.com/p/banni-de-grok-pour-avoir-fait-des": "fr",
    "https://francoismathieu.substack.com/p/coming-soon": "en",
}
# Title-correspondence candidates, not verified equivalent translations.
RELATED_ORIGINAL = {
    "https://francoismathieu.substack.com/p/francois-mathieu-cognitive-warfare-uap-whip-three-books": "https://francoismathieu.substack.com/p/francois-mathieu-guerre-cognitive-uap-fouet-trois-livres",
    "https://francoismathieu.substack.com/p/francois-mathieu-guerre-cognitive-uap-fouet-trois-livres": "https://francoismathieu.substack.com/p/francois-mathieu-cognitive-warfare-uap-whip-three-books",
    "https://francoismathieu.substack.com/p/palantir-maven-aip-uap-anomalies": "https://francoismathieu.substack.com/p/palantir-ou-ce-que-les-anomalies",
    "https://francoismathieu.substack.com/p/palantir-ou-ce-que-les-anomalies": "https://francoismathieu.substack.com/p/palantir-maven-aip-uap-anomalies",
    "https://francoismathieu.substack.com/p/the-ahnenerbe-kammler-and-vril-anatomy": "https://francoismathieu.substack.com/p/lahnenerbe-kammler-et-le-vril-anatomie",
    "https://francoismathieu.substack.com/p/lahnenerbe-kammler-et-le-vril-anatomie": "https://francoismathieu.substack.com/p/the-ahnenerbe-kammler-and-vril-anatomy",
    "https://francoismathieu.substack.com/p/living-vessels-robotic-swarms-and": "https://francoismathieu.substack.com/p/vaisseaux-vivants-essaims-robotiques",
    "https://francoismathieu.substack.com/p/vaisseaux-vivants-essaims-robotiques": "https://francoismathieu.substack.com/p/living-vessels-robotic-swarms-and",
    "https://francoismathieu.substack.com/p/the-laguiole-and-the-naked-knife": "https://francoismathieu.substack.com/p/le-laguiole-et-le-couteau-nu",
    "https://francoismathieu.substack.com/p/le-laguiole-et-le-couteau-nu": "https://francoismathieu.substack.com/p/the-laguiole-and-the-naked-knife",
    "https://francoismathieu.substack.com/p/when-the-cult-of-the-great-old-ones": "https://francoismathieu.substack.com/p/quand-le-culte-des-grands-anciens",
    "https://francoismathieu.substack.com/p/quand-le-culte-des-grands-anciens": "https://francoismathieu.substack.com/p/when-the-cult-of-the-great-old-ones",
    "https://francoismathieu.substack.com/p/la-privatisation-de-la-surveillance": "https://francoismathieu.substack.com/p/the-privatization-of-surveillance",
    "https://francoismathieu.substack.com/p/the-privatization-of-surveillance": "https://francoismathieu.substack.com/p/la-privatisation-de-la-surveillance",
    "https://francoismathieu.substack.com/p/the-aaro-2024-report-when-mathematics": "https://francoismathieu.substack.com/p/le-rapport-aaro-2024-quand-les-mathematiques",
    "https://francoismathieu.substack.com/p/le-rapport-aaro-2024-quand-les-mathematiques": "https://francoismathieu.substack.com/p/the-aaro-2024-report-when-mathematics",
}
WORDS = {
    "fr": set("le la les des du une un dans pour avec sur par que qui est sont cette ces ses aux au ce nous vous mais comme entre leur leurs aussi ne pas elle elles il ils donc lorsque peut être dont sous ainsi".split()),
    "en": set("the a an and of to in for with from that which is are this these those its by as on not be was were they their we you but can would should into about between when where more also".split()),
}

def title_language(record):
    return TITLE_LANG.get(record.get("url") or record.get("source"), "und")

def body_language(record):
    declared = str(record.get("language") or "und").split("-")[0]
    if declared in WORDS:
        return declared, "source-metadata"
    counts = Counter(re.findall(r"[^\W\d_]+", record.get("text", "").casefold()))
    scores = {lang: sum(counts[w] for w in words) for lang, words in WORDS.items()}
    ranked = sorted(scores, key=scores.get, reverse=True)
    first, second = ranked
    # Short texts and multilingual/ambiguous documents remain undetermined.
    if scores[first] >= 24 and scores[first] >= 3 * max(1, scores[second]):
        return first, "automatic-estimate"
    return "und", "unknown"

def title_markup(record):
    title = h(record["title"])
    lang = title_language(record)
    return f'<span lang="{lang}">{title}</span>' if lang != "und" else title

def label(l, record):
    fr = l == "fr"
    body, basis = body_language(record)
    title = title_language(record)
    names = {"fr": ("français", "French"), "en": ("anglais", "English")}
    if body != "und":
        language = names[body][0 if fr else 1]
        qualifier = ("langue estimée" if fr else "estimated language") if basis == "automatic-estimate" else ("langue déclarée" if fr else "declared language")
        text = f"Original en {language} · {qualifier}" if fr else f"Original in {language} · {qualifier}"
        code = body
    elif title != "und":
        language = names[title][0 if fr else 1]
        text = f"Titre en {language} · langue du texte non vérifiée" if fr else f"{language} title · body language unverified"
        code = title
        basis = "title-only"
    else:
        text = "Langue originale indéterminée" if fr else "Original language undetermined"
        code = "und"
    return f'<span class="muted" data-editorial-language="{code}" data-language-basis="{basis}">{h(text)}</span>'

def intro(l, record, row, by_url):
    interface = "PORTAIL" if l == "fr" else "PORTAL"
    counterpart = by_url.get(RELATED_ORIGINAL.get(record.get("url")))
    related = ""
    if counterpart:
        name = "Article associé par le titre (équivalence non vérifiée)" if l == "fr" else "Related article by title (equivalence unverified)"
        related = f'<p data-related-original><span>{h(name)} : </span><a href="../{h(counterpart["id"])}/">{title_markup(counterpart)}</a></p>'
    return (f'<section class="intro"><span class="kicker">LUX FEROX / {interface}</span>'
            f'<p class="scope-note" data-original-language>{label(l,row)} · '
            + ("Version originale conservée ; traduction non annoncée." if l == "fr" else "Original text preserved; no translation is claimed.")
            + f'</p><h1>{title_markup(record)}</h1><p>Substack · François Mathieu</p>{related}</section>')

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.switch = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and "href" in a:
            self.hrefs.append(a["href"])
            if "lang" in a.get("class", "").split():
                self.switch.append(a["href"])

def audit(out, base, rows, books, author):
    assert body_language({"text":"le la les une dans pour avec cette que qui "*10}) == ("fr","automatic-estimate")
    assert body_language({"text":"the and of to from with that which these they "*10}) == ("en","automatic-estimate")
    assert body_language({"text":"the le and la"}) == ("und","unknown")
    # Test the rendered pages, not merely the common generator.
    counts = {"article_pages": 0, "title_languages_reviewed": sum(title_language(x)!="und" for x in rows), "detected_body_languages": 0, "body_language_unknown": 0, "paired_routes_checked": 0}
    by_url = {row["url"]:row for row in rows}
    for row in rows:
        lang, basis = body_language(row)
        counts["detected_body_languages" if lang != "und" else "body_language_unknown"] += 1
        for l in ("fr","en"):
            page = (out/l/row["route"]/"index.html").read_text(encoding="utf-8")
            assert 'data-original-language' in page and label(l,row) in page, (l,row["id"])
            if row["coverage"] == "full-text" and lang != "und":
                assert f'class="substack-article" lang="{lang}"' in page, (l,row["id"])
            counterpart = by_url.get(RELATED_ORIGINAL.get(row["url"]))
            if counterpart:
                assert f'href="../{counterpart["id"]}/"' in page and "data-related-original" in page
            counts["article_pages"] += 1
    for l in ("fr","en"):
        other = "en" if l == "fr" else "fr"
        for route in ("about","research","notes/substack"):
            page = (out/l/route/"index.html").read_text(encoding="utf-8")
            parser = Links()
            parser.feed(page)
            here = base+l+"/"+route+"/"
            links = {urljoin(here,x).rstrip("/") for x in parser.hrefs}
            assert base+other+"/"+route in {urljoin(here,x).rstrip("/") for x in parser.switch}, (l,route,"language switch")
            if route == "about":
                expected = [base+l+"/craft/profile", *[base+l+"/books/"+b["slug"] for b in books], *[a["url"].rstrip("/") for a in author["links"] if a["group"] in {"research","craft","technology","archive","media"}]]
            elif route == "research":
                expected = [base+l+"/"+r for r in ("research/publications","research/methodology","research/civilizational-cognitive-war","notes")]
            else:
                expected = [base+l+"/"+row["route"] for row in rows]
                for row in rows:
                    assert label(l,row) in page, (l,row["id"],"language label")
            assert set(expected) <= links, (l,route,sorted(set(expected)-links))
            counts["paired_routes_checked"] += 1
    report = {"schema":"lf.editorial-language.v1", "status":"PASS", "scope":"Generated HTML and provisional language classification; no translation or human body-language validation.", **counts}
    (out/"editorial-language-audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("EDITORIAL LANGUAGE:", json.dumps(report,ensure_ascii=False))
