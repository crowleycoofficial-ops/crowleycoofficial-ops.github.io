"""Derive public Schema.org nodes from the existing author, portal and research registers."""
from copy import deepcopy

def person(base,author):
    node={"@type":"Person","@id":base+"#author","name":author["name"],"url":base+"fr/about/",
          "description":author["bio"]["fr"],"mainEntityOfPage":{"@id":base+"fr/about/#page"},
          "knowsAbout":["Blacksmithing","Saddlery","Jewellery polishing","Heritage interpretation","Numismatics","Independent AI research"]}
    links=[p["url"] for p in author["links"] if p.get("sameAs") is True and p.get("identity_verification")=="verified" and p.get("identity_subject","person")=="person"]
    # The canonical ORCID and GitHub account identify the person, not a publication or community.
    links.extend(["https://orcid.org/0009-0008-9301-9793", "https://github.com/crowleycoofficial-ops"])
    if links:node["sameAs"]=list(dict.fromkeys(links))
    return node

def organization(base,author,config):
    # Founder-confirmed official brand profiles are not personal identity claims.
    links=[p["url"] for p in author["links"] if p.get("identity_subject")=="organization"
           and p.get("sameAs") is True and p.get("identity_verification")=="founder_confirmed"]
    node={"@type":"Organization","@id":base+"#organization","name":config["identity"]["brand"],
          "url":base,"description":config["identity"]["description"]["fr"],"founder":{"@id":base+"#author"},"brand":{"@id":base+"#lux-ferox-brand"}}
    if links:node["sameAs"]=list(dict.fromkeys(links))
    return node

def website(base,author,config,org):
    return {"@type":"WebSite","@id":base+"#website","name":config["identity"]["brand"],"url":base,
            "inLanguage":["fr","en"],"author":{"@id":author["@id"]},"publisher":{"@id":org["@id"]}}

def identity_nodes(base,config):
    i=config["identity"]
    return [{"@type":"Brand","@id":base+"#lux-ferox-brand","name":i["brand"],"url":base,"description":i["description"]["fr"]},
            {"@type":"Thing","@id":base+"#craft-identity","name":i["craft_identity"],"url":base+"fr/craft/profile/","description":i["craft_description"]["fr"]},
            *[{"@type":"Thing","@id":base+"#research-label-"+str(n),"name":v,"description":i["research_description"]["fr"],"url":base+"fr/research/"} for n,v in enumerate(i["research_labels"],1)]]

def gateway_graph(base,author,config,org):
    return [deepcopy(author),deepcopy(org),website(base,author,config,org),*identity_nodes(base,config)]

def document_nodes(base,entries):
    """Describe only originals emitted by the archive admission pipeline."""
    nodes=[]
    for entry in entries:
        records=entry["records"]
        if not records:continue
        digest=entry["sha256"]
        url=base+"technical-library/"+digest+"/original.pdf"
        node={"@type":"DigitalDocument","@id":url+"#document","url":url,
              "name":records[0]["title"],"encodingFormat":"application/pdf"}
        if records[0].get("language"):node["inLanguage"]=records[0]["language"]
        if records[0].get("rights_class")=="author-owned" and records[0].get("author")=="François Mathieu":
            node["author"]={"@id":base+"#author"}
        nodes.append(node)
    return nodes

def research_node(base,p,author,lang):
    ccw=p["id"]=="civilizational-cognitive-war"
    node={"@type":"ScholarlyArticle" if ccw else "CreativeWork",
          "@id":base+"fr/research/publications/#"+p["id"],
          "name":p["title"],"version":p["version"],
          "url":base+"fr/research/"+("civilizational-cognitive-war/" if ccw else "publications/#"+p["id"])}
    # Bibliographic authorship corroborated independently of file/version integrity.
    if ccw or p.get("external_notice"):
        node["author"]={"@id":author["@id"]}
    if ccw:
        node["inLanguage"]="en"
        node["identifier"]={"@type":"PropertyValue","propertyID":"DOI","value":p["doi"]}
        node["description"]=p["description"][lang]
    else:
        node["description"]=("Référence bibliographique déclarée par l’auteur ; version du manuscrit et évaluation indépendante non établies." if lang=="fr" else "Author-reported bibliographic reference; manuscript version and independent evaluation not established.")
    # Container DOI, candidate DOI and unverified concept DOI are not manuscript identifiers.
    return node

def page_graph(base,lang,route,title,desc,schema,author,config,research,org,library_entries=()):
    graph=deepcopy(schema)
    page_url=base+lang+"/"+(route+"/" if route else "")
    # One canonical website and organization per generated page.
    graph=[n for n in graph if n.get("@type")!="WebSite"]
    if not any(n.get("@id")==author["@id"] for n in graph):
        graph.append(deepcopy(author))
    graph.extend([deepcopy(org),website(base,author,config,org),*identity_nodes(base,config)])
    for n in graph:
        if n.get("@type")=="ProfilePage":
            n.setdefault("@id",page_url+"#page")
            n.setdefault("name",title)
    if route=="about":
        graph.append({"@type":"ProfilePage","@id":page_url+"#page","url":page_url,
                      "name":title,"description":desc,"inLanguage":lang,
                      "mainEntity":{"@id":author["@id"]},"isPartOf":{"@id":base+"#website"}})
    if route=="research/publications":
        nodes=[research_node(base,p,author,lang) for p in research["publications"]+research.get("index_only_references",[])]
        graph.extend(nodes)
        graph.append({"@type":"CollectionPage","@id":page_url+"#page","name":title,"description":desc,
                      "inLanguage":lang,"url":page_url,"mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i,"item":{"@id":n["@id"]}} for i,n in enumerate(nodes,1)]}})
    elif route=="research/civilizational-cognitive-war":
        graph.append(research_node(base,next(p for p in research["publications"] if p["id"]=="civilizational-cognitive-war"),author,lang))
    elif route=="library":
        nodes=document_nodes(base,library_entries)
        graph.extend(nodes)
        graph.append({"@type":"CollectionPage","@id":page_url+"#page","name":title,"description":desc,
                      "inLanguage":lang,"url":page_url,"isPartOf":{"@id":base+"#website"},
                      "mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i,"item":{"@id":n["@id"]}} for i,n in enumerate(nodes,1)]}})
    elif route=="ai/assistant":
        p=config["identity"]["oculus"]
        graph.append({"@type":"SoftwareApplication","@id":base+"#oculus","name":p["name"],
                      "description":p["description"][lang],"url":base+"fr/"+p["route"]+"/",
                      "applicationCategory":"ReferenceApplication","inLanguage":["fr","en"],"author":{"@id":author["@id"]}})
    elif route.startswith("technology/"):
        p=next((x for x in research["projects"] if route=="technology/"+x["id"]),None)
        if p and p["id"]!="daemon":
            graph.append({"@type":"CreativeWork","@id":base+"#project-"+p["id"],"name":p["name"],"description":p["description"][lang],
                          "url":base+"fr/"+route+"/","author":{"@id":author["@id"]}})
    return graph
