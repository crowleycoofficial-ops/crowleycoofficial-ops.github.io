"""Public archival source directory. No requests, document copying or extraction."""
import json,re
from datetime import date
from html import escape
from pathlib import Path
from archive_policy import official_url
from urllib.parse import urlsplit

HOSTS={"FR":{"www.archives-nationales.culture.gouv.fr"},
       "US":{"www.archives.gov","www.foia.gov"},
       "GB":{"discovery.nationalarchives.gov.uk"}}
KINDS={"catalogue","access-guidance","reuse-guidance","bibliographic-reference"}
# Exact institutional communication pointer only; not a new document host.
COMMUNICATION_ONLY={"us-pursue-announcement":"https://www.war.gov/serve-from-netstorage/News/Releases/Release/Article/4480582/department-of-war-releases-unidentified-anomalous-phenomena-files-in-historic-t/index.html"}

# Exact public civilian reference links; no broader host or intake permission.
CIVIL_REFERENCE_ONLY={
    "wiki-dtic-history":("https://en.wikipedia.org/wiki/Defense_Technical_Information_Center","US","bibliographic-reference"),
    "ornl-library-technical-reports":("https://www.ornl.gov/content/technical-reports","US","bibliographic-reference"),
    "wikisource-aaro-history-page13":("https://en.wikisource.org/wiki/Page:AARO_Historical_Record_Report_Volume_1_2024.pdf/13","US","bibliographic-reference"),
    "aaro-historical-announcement-2024":("https://www.war.gov/News/Releases/Release/Article/3700894/statement-by-pentagon-press-secretary-maj-gen-pat-ryder-on-the-historical-recor/","US","bibliographic-reference"),
    "aaro-ornl-metallic-supplement":("https://www.aaro.mil/Portals/136/PDFs/Information%20Papers/AAROs_Supplement_to_ORNLs_Analysis_of_a_Metallic_Specimen.pdf","US","bibliographic-reference"),
    "ornl-metallic-synopsis":("https://www.aaro.mil/Portals/136/PDFs/Information%20Papers/ORNL-Synopsis_Analysis_of_a_Metallic_Specimen.pdf","US","bibliographic-reference"),
    "afcn-annual-portal":("https://afcn.fgov.be/fr/lafcn/rapport-annuel","BE","catalogue"),
    "afcn-annual-index":("https://afcn.fgov.be/fr/publications/rapports-annuels","BE","catalogue"),
    "wiki-aaro-institution":("https://en.wikipedia.org/wiki/All-domain_Anomaly_Resolution_Office","US","bibliographic-reference"),
    "house-uap-opening-2024":("https://oversight.house.gov/release/mace-grothman-open-joint-hearing-on-unidentified-anomalous-phenomena/","US","bibliographic-reference"),
    "uk-gnosis-spa0063":("https://committees.parliament.uk/writtenevidence/140526/html/","GB","bibliographic-reference"),
    "uap-coalition-nl-news":("https://uapcoalitienederland.nl/en/news/","NL","bibliographic-reference"),
    "cook-zero-point-2001":("https://openlibrary.org/books/OL3532625M/The_hunt_for_zero_point","US","bibliographic-reference"),
    "ieec-annual-2023":("https://www.ieec.cat/wp-content/uploads/2024/06/IEEC-Annual-Report-2023_web.pdf","ES","bibliographic-reference"),
    "cnes-geipan-public-catalogue":("https://www.cnes-geipan.fr/fr/recherche/cas","FR","catalogue"),
    "condon-1969-catalogue":("https://catalog.library.tamu.edu/Record/in00000098380","US","bibliographic-reference"),
    "mcdonald-critique-1969":("https://rr0.org/time/1/9/6/9/02/12/McDonald_CondonReportAScientistCritique/index.html","FR","bibliographic-reference"),
    "wiki-condon-committee":("https://en.wikipedia.org/wiki/Condon_Committee","US","bibliographic-reference"),
    "wiki-gepan":("https://fr.wikipedia.org/wiki/Groupe_d%27%C3%A9tudes_des_ph%C3%A9nom%C3%A8nes_a%C3%A9rospatiaux_non_identifi%C3%A9s","FR","bibliographic-reference"),
    "nasa-independent-study-2023":("https://science.nasa.gov/uap/","US","bibliographic-reference"),
    "skylab-1973-debrief-candidate":("https://ntrs.nasa.gov/citations/20160012436","US","bibliographic-reference"),
    "iflscience-moul-2024":("https://www.iflscience.com/strange-metal-shard-probably-isnt-evidence-of-alien-technology-a-us-national-laboratory-concludes-75994","GB","bibliographic-reference"),
    "nasa-apollo11-debrief-history":("https://nasa.gov/wp-content/uploads/static/history/alsj/a11/a11tecdbrf.html","US","bibliographic-reference"),
    "usra-apollo17-science-debrief":("https://repository.hou.usra.edu/handle/20.500.11753/1779","US","bibliographic-reference"),
    "nasa-study-announcement-2023":("https://www.nasa.gov/news-release/update-nasa-shares-uap-independent-study-report-names-director/","US","bibliographic-reference"),
    "cnes-geipan-history":("https://www.cnes-geipan.fr/fr/histoire-du-geipan","FR","bibliographic-reference"),
    "nasa-history-transcripts":("https://www.nasa.gov/history/mission-transcripts-mercury-gemini-and-apollo/","US","catalogue"),
    "keech-2017":("https://www.ornl.gov/publication/thickness-dependent-domain-wall-reorientation-7030-lead-magnesium-niobate-lead-titanate","US","bibliographic-reference"),
    "aytug-2005-bibliography":("https://cir.nii.ac.jp/crid/1370579811722836240","JP","bibliographic-reference"),
    "wiki-archetype-analytique":("https://fr.wikipedia.org/wiki/Arch%C3%A9type_%28psychologie_analytique%29","FR","bibliographic-reference"),
    "wiki-tripartition":("https://fr.wikipedia.org/wiki/Fonctions_tripartites_indo-europ%C3%A9ennes","FR","bibliographic-reference"),
    "wiki-hacker-history":("https://fr.wikipedia.org/wiki/Histoire_de_la_culture_hacker","FR","bibliographic-reference"),
    "wiki-hero-faces":("https://fr.wikipedia.org/wiki/Le_H%C3%A9ros_aux_mille_et_un_visages","FR","bibliographic-reference"),
    "iris-barbet-ia-2026":("https://www.iris-france.org/geopolitique-de-lia-quels-nouveaux-rapports-de-force-mondiaux/","FR","bibliographic-reference"),
    "quaderni-loveluck-holeindre":("https://cis.cnrs.fr/les-ruses-du-hacking/","FR","bibliographic-reference"),
    "esa-unoosa-education":("https://www.esa.int/articles/esa-and-unoosa-space-debris-infographics-and-podcast","EU","bibliographic-reference"),
    "euspa-accounts-2023":("https://www.euspa.europa.eu/about/how-we-work/register-of-documents/euspa-annual-accounts-2023","EU","bibliographic-reference"),
    "thomas-hacker-culture":("https://www.jstor.org/stable/10.5749/j.cttttnjb","US","bibliographic-reference"),
    "campbell-hero-thousand-faces":("https://newworldlibrary.com/product/the-hero-with-a-thousand-faces","US","bibliographic-reference"),
    "poitevin-dumezil":("https://snphi.fr/la-mythologie-comparee/","FR","bibliographic-reference"),
    "cjd-glitch":("https://www.cjd.net/ressources/le-glitch-miroir-des-failles-du-capitalisme-numerique/","FR","bibliographic-reference"),
    "renard-review-2007":("https://www.cesnur.org/2007/mi_lavage_02.htm","FR","bibliographic-reference"),
    "esa-report-index":("https://www.esa.int/articles/about-us/esa-s-annual-report","EU","catalogue"),
    "esa-report-2023":("https://www.esa.int/articles/about-us/esa-annual-report-2023","EU","bibliographic-reference"),
    "ieec-transparency":("https://www.ieec.cat/en/ieec/transparency/","ES","catalogue"),
    "anthropen-rites-de-passage":("https://revues.ulaval.ca/ojs/index.php/anthropen/fr_CA/article/view/52101","CA","bibliographic-reference"),
}
COMMUNICATION_ONLY.update({k:v[0] for k,v in CIVIL_REFERENCE_ONLY.items()})
# Exact editorial intake exception, not a general permission for this host.
ODNI_2023_SOURCE="https://archive.dni.gov/index.php/newsroom/reports-publications/reports-publications-2023/3733-2023-consolidated-annual-report-on-unidentified-anomalous-phenomena"
ODNI_2023_PDF="https://archive.dni.gov/files/ODNI/documents/assessments/FY2023-Consolidated-Annual-Report-UAP-Oct2023.pdf"
ODNI_2023_SHA="b669b056cce3cd7687ea93b1daa6b3fe01555460c92cecd26ff21fc69a0c74ad"
ODNI_2024_SOURCE="https://archive.dni.gov/index.php/newsroom/reports-publications/reports-publications-2024/4020-uap-2024"
ODNI_2024_PDF="https://archive.dni.gov/files/ODNI/documents/assessments/DOD-AARO-Consolidated-Annual-Report-on-UAP-Nov2024.pdf"
ODNI_2024_SHA="f00f1be79d928812a0af9b3bad497e5e4675f4bca44750c22c016de951078aae"

def validate(data):
    if set(data)!={"schema","scope","sources"} or data["schema"]!="lf.archiva-publica.sources.v1" or not isinstance(data["sources"],list) or len(data["sources"])>100:
        raise ValueError("Invalid source registry")
    seen=set();urls=set()
    for x in data["sources"]:
        if set(x)!={"id","institution","country","kind","url","label","status","rights","checked_on"}:
            raise ValueError("Unexpected source fields")
        u=urlsplit(x["url"])
        if not re.fullmatch(r"[a-z0-9-]{1,60}",x["id"]) or x["id"] in seen or x["url"] in urls:
            raise ValueError("Duplicate or invalid source")
        if x["id"]=="odni-annual-announcement-2023":
            if (x["url"],x["country"],x["kind"])!=(ODNI_2023_SOURCE,"US","bibliographic-reference"):
                raise ValueError("Unexpected ODNI edition source")
        elif x["id"]=="odni-annual-announcement-2024":
            if (x["url"],x["country"],x["kind"])!=(ODNI_2024_SOURCE,"US","bibliographic-reference"):
                raise ValueError("Unexpected ODNI FY2024 edition source")
        elif x["id"] in COMMUNICATION_ONLY:
            expected=CIVIL_REFERENCE_ONLY.get(x["id"],(COMMUNICATION_ONLY[x["id"]],"US","access-guidance"))
            if (x["url"],x["country"],x["kind"])!=expected:
                raise ValueError("Institutional communication pointer only")
        elif u.hostname not in HOSTS.get(x["country"],set()) or not official_url(x["url"]) and x["url"]!="https://www.foia.gov/":
            raise ValueError("Unapproved institutional URL")
        if u.query or u.fragment or x["kind"] not in KINDS or x["status"]!="reference-only" or x["rights"]!="not-assessed":
            raise ValueError("Sources are references only")
        if not isinstance(x["institution"],str) or not x["institution"].strip() or set(x["label"])!={"fr","en"} or not all(isinstance(v,str) and v.strip() for v in x["label"].values()):
            raise ValueError("Missing label")
        date.fromisoformat(x["checked_on"])
        seen.add(x["id"]);urls.add(x["url"])
    return data
def publish(root,out):
    data=validate(json.loads((root/"data"/"archiva-publica-sources.json").read_text(encoding="utf-8")))
    (out/"archiva-publica-sources.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("ARCHIVA_PUBLICA:",len(data["sources"]),"reference-only sources")
    return data
def render(lang,data,d,local):
    from research_pages import filter_panel
    fr=lang=='fr'
    kinds={
        'catalogue':('Catalogue','Catalogue'),
        'bibliographic-reference':('Référence bibliographique','Bibliographic reference'),
        'access-guidance':('Modalités d’accès','Access guidance'),
        'reuse-guidance':('Conditions de réutilisation','Reuse guidance'),
    }
    items=[]
    for record in data['sources']:
        kind=record['kind']
        label=escape(record['label'][lang])
        institution=escape(record['institution'])
        href=escape(record['url'],quote=True)
        items.append(f'<article class="discovery-record" data-kind="{escape(kind,quote=True)}">'
                     f'<p><a rel="noopener noreferrer" href="{href}">{institution} · {label}</a></p></article>')
    title='Sources institutionnelles et bibliographiques' if fr else 'Institutional and bibliographic sources'
    description=('Ce répertoire indique où consulter les collections et les références. Les droits se vérifient document par document.' if fr else 'This directory shows where to find collections and references. Check the rights for each document.')
    filters=[(kind,labels[0 if fr else 1]) for kind,labels in kinds.items() if any(r['kind']==kind for r in data['sources'])]
    path=escape(local(d,'archiva-publica-sources.json'),quote=True)
    return (f'<section class="section" aria-labelledby="archive-sources"><h2 id="archive-sources">{title}</h2><p>{description}</p>'
            +filter_panel(lang,items,filters,'Type')+f'<p><a href="{path}">{"Répertoire JSON" if fr else "JSON directory"}</a></p></section>')
