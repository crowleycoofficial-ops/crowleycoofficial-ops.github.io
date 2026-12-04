import experimental_api
"""Static bilingual discovery layer for the public heritage corpus."""
from html import escape as h
import json
from urllib.parse import urlsplit
ROUTES={
 'convergence':('Convergence technologique','Technological convergence','Ontologie des compétences et liens documentaires.','Competency ontology and documentary links.'),
 'search':('Recherche documentaire','Document search','Rechercher dans les dossiers publics.','Search public dossiers.'),
 'bibliography':('Bibliographie','Bibliography','Sources et renvois aux articles.','Sources and article references.'),
 'collections':('Collections muséales','Museum collections','Notices patrimoniales et droits.','Heritage records and rights.'),
 'timeline':('Chronologie','Timeline','Repères historiques documentés.','Documented historical milestones.'),
 'atlas':('Atlas historique','Historical atlas','Lieux et régions des études de cas.','Places and regions in the case studies.'),
 'index':('Index des métiers et des artisans','Craft and artisan index','Profils documentaires et liens entre métiers.','Documentary profiles and craft relationships.')
}
# Each landmark refers to an existing section by a unique French title fragment.
LANDMARKS=[
 ('metalwork','Douroula',-750,'VIIIe s. av. n.è.','8th c. BCE','Douroula','Burkina Faso','Africa',12.6,-3.3),
 ('metalwork','Sheffield',1870,'1870','1870','Sheffield','Royaume-Uni / United Kingdom','Europe',53.38,-1.47),
 ('metalwork','Franche-Comté',1828,'1828','1828','Nans-sous-Sainte-Anne','France','Europe',46.97,6),
 ('whipmaking','Metylovice',2010,'2010','2010','Metylovice','Tchéquie / Czechia','Europe',49.61,18.34),
 ('whipmaking','XVI. Westfield :',1850,'XIXe siècle','19th century','Westfield','États-Unis / United States','Americas',42.12,-72.75),
 ('whipmaking','Sydney 2000',2000,'2000','2000','Sydney','Australie / Australia','Oceania',-33.87,151.21),
 ('whipmaking','Pérouse',1260,'1260','1260','Perugia','Italie / Italy','Europe',43.11,12.39),
 ('jewellery','Étrurie',-350,'IVe siècle av. n.è.','4th c. BCE','Étrurie / Etruria','Italie / Italy','Europe',42.8,11.3),
 ('jewellery','Inde moghole',1590,'Fin du XVIe siècle','Late 16th century','Jaipur / Mumbai','Inde / India','Asia',26.92,75.79),
 ('jewellery','Paris au XVIIIe',1733,'1733','1733','Paris','France','Europe',48.86,2.35),
 ('leatherwork','Archéologie des origines',-550,'700–400 av. n.è.','700–400 BCE','Yanghai / Turfan','Chine / China','Asia',42.9,89.2),
 ('leatherwork','Californie, vers',1855,'Vers 1855','Circa 1855','California','États-Unis / United States','Americas',37,-120),
 ('leatherwork','Le Haras du Pin',1715,'1715–1730','1715–1730','Le Pin-au-Haras','France','Europe',48.74,0.15),
 ('leatherwork','Peaux, cuir et archéologie',-3640,'3653–3627 av. n.è.','3653–3627 BCE','Areni','Arménie / Armenia','Asia',39.72,45.18),
 ('leatherwork','Londres médiéval',1280,'Fin du XIIIe siècle','Late 13th century','London','Royaume-Uni / United Kingdom','Europe',51.51,-0.13),
 ('leatherwork','Graulhet et Mazamet',None,'','', 'Graulhet / Mazamet','France','Europe',43.76,1.99),
 ('engraving','Dunhuang, 868',868,'868','868','Dunhuang','Chine / China','Asia',40.14,94.66),
 ('engraving','Dürer et Nuremberg',1504,'1504','1504','Nürnberg','Allemagne / Germany','Europe',49.45,11.08),
 ('engraving','Edo :',1765,'1765','1765','Edo / Tokyo','Japon / Japan','Asia',35.68,139.76),
 ('sculpture','Gandhara',5,'5–6 de n.è.','5–6 CE','Gandhara','Pakistan / Afghanistan','Asia',34.1,71.5),
 ('sculpture','Bénin : la corporation des fondeurs',2021,'2021 : restitution','2021: restitution','Benin City','Nigeria','Africa',6.34,5.62),
 ('sculpture','Madagascar :',2008,'2008 : inscription UNESCO','2008: UNESCO inscription','Hautes terres / Highlands','Madagascar','Africa',-20.5,47.3),
 ('sculpture','Camille Claudel',1884,'Vers 1884','Circa 1884','Paris','France','Europe',48.86,2.35),
 ('precision-machining','Londres : Maudslay',1800,'Vers 1800','Circa 1800','London','Royaume-Uni / United Kingdom','Europe',51.51,-0.13),
 ('electrical-electronics','Londres : Faraday',1821,'1821','1821','London','Royaume-Uni / United Kingdom','Europe',51.51,-0.13)
]
RELATIONS=[
 ('metalwork','jewellery','Métaux et histoire des ateliers','Metals and workshop history'),
 ('leatherwork','whipmaking','Patrimoine des métiers du cuir','Leatherworking heritage'),
 ('jewellery','engraving','Gravure, ciselure et décor métallique','Engraving, chasing and metal decoration'),
 ('metalwork','engraving','Ciselets, plasticité et formage des métaux','Chasing tools, plasticity and metal forming'),
 ('engraving','sculpture','Relief, ciselure de fonderie et auteur','Relief, bronze chasing and authorship'),
 ('sculpture','metalwork','Patrimoine des métiers du métal','Metalworking heritage'),
 ('leatherwork','metalwork','Métiers associés à la culture équestre','Trades linked to equestrian culture'),
 ('automata-robotics','metalwork','Mécanique et communautés artisanales','Mechanics and craft communities'),
 ('automata-robotics','engraving','Précision et acquisition du geste','Precision and skill acquisition'),
 ('automata-robotics','sculpture','Figures articulées et mouvement artificiel','Articulated figures and artificial motion'),
 ('automata-robotics','jewellery','Micromécanique et horlogerie','Micromechanics and horology'),
 ('glass-ceramics','sculpture','Verre sculpté et transformations céramiques','Glass sculpture and ceramic transformations'),
 ('glass-ceramics','jewellery','Émaux, verre et interfaces','Enamels, glass and interfaces'),
 ('glass-ceramics','automata-robotics','Réfractaires et protection thermique','Refractories and thermal protection'),
 ('glass-ceramics','metalwork','Fours, réfractaires et fonderie','Kilns, refractories and casting'),
 ('precision-machining','metalwork','Métallurgie, outils et usinabilité','Metallurgy, tools and machinability'),
 ('precision-machining','automata-robotics','Transmissions, guidages et commande','Transmissions, guides and control'),
 ('precision-machining','jewellery','Micromécanique et métrologie','Micromechanics and metrology'),
 ('precision-machining','glass-ceramics','Rectification et composants techniques','Grinding and technical components'),
 ('precision-machining','engraving','Géométrie, outils et surfaces','Geometry, tooling and surfaces'),
 ('electrical-electronics','precision-machining','Entraînements et commande numérique','Drives and numerical control'),
 ('electrical-electronics','automata-robotics','Capteurs, commande et calcul embarqué','Sensors, control and embedded computing'),
 ('electrical-electronics','glass-ceramics','Diélectriques, substrats et isolation','Dielectrics, substrates and insulation'),
 ('electrical-electronics','metalwork','Conducteurs, noyaux et matériaux magnétiques','Conductors, cores and magnetic materials'),
 ('electrical-electronics','jewellery','Microassemblage et contacts','Microassembly and contacts'),
 ('electrical-electronics','leatherwork','Enveloppes, ergonomie et supports souples','Covers, ergonomics and flexible substrates'),
 ('electrical-electronics','engraving','Marquage, motifs et microfabrication','Marking, patterns and microfabrication'),
 ('electrical-electronics','sculpture','Volumes, enveloppes et intégration des interfaces','Volumes, enclosures and interface integration'),
 ('electrical-electronics','whipmaking','Patrimoine des structures tressées et comparaison des matériaux souples','Heritage of braided structures and comparison of flexible materials')
]

# Convergence campaign I: editorial links, not verified compatibility or qualification.
CONVERGENCE_TYPES=[
  [
    "material",
    "Matière",
    "Material",
    "Composition, état et provenance.",
    "Composition, condition and provenance."
  ],
  [
    "process",
    "Procédé",
    "Process",
    "Transformation et résultat attendu.",
    "Transformation and expected outcome."
  ],
  [
    "measurement",
    "Mesure",
    "Measurement",
    "Grandeur, méthode, unité et incertitude.",
    "Quantity, method, unit and uncertainty."
  ],
  [
    "model",
    "Modèle",
    "Model",
    "Représentation avec hypothèses et domaine de validité.",
    "Representation with assumptions and validity domain."
  ],
  [
    "knowledge",
    "Connaissance",
    "Knowledge",
    "Définition, classification ou principe documenté.",
    "Documented definition, classification or principle."
  ],
  [
    "component",
    "Composant",
    "Component",
    "Fonction et interfaces documentées.",
    "Documented function and interfaces."
  ],
  [
    "maintenance",
    "Maintenance",
    "Maintenance",
    "Diagnostic, conservation, réparation et vérification.",
    "Diagnosis, conservation, repair and verification."
  ],
  [
    "validation",
    "Validation",
    "Validation",
    "Méthode et critères d'acceptation explicites.",
    "Explicit method and acceptance criteria."
  ]
]
CONVERGENCE_NODES=[
  [
    "material-characterisation",
    "metalwork",
    "materials",
    "material",
    "Caractérisation des métaux",
    "Metal characterization"
  ],
  [
    "textile-provenance",
    "whipmaking",
    "material-traceability",
    "material",
    "Traçabilité des matières souples",
    "Flexible material traceability"
  ],
  [
    "surface-finish",
    "jewellery",
    "tribology-finishing",
    "process",
    "Tribologie et finition",
    "Tribology and finishing"
  ],
  [
    "casting-measurement",
    "jewellery",
    "casting-metrology",
    "measurement",
    "Métrologie de fonderie",
    "Casting metrology"
  ],
  [
    "material-naming",
    "leatherwork",
    "material-nomenclature",
    "knowledge",
    "Nomenclature des matériaux",
    "Material nomenclature"
  ],
  [
    "repair-leather",
    "leatherwork",
    "leather-aging-repair",
    "maintenance",
    "Vieillissement et conservation",
    "Ageing and conservation"
  ],
  [
    "process-classification",
    "engraving",
    "engraving-process-taxonomy",
    "knowledge",
    "Classification des procédés de gravure",
    "Engraving process classification"
  ],
  [
    "surface-metrology",
    "engraving",
    "engraving-metrology",
    "measurement",
    "Métrologie des surfaces",
    "Surface metrology"
  ],
  [
    "shape-taxonomy",
    "sculpture",
    "sculpture-process-taxonomy",
    "process",
    "Transformations volumétriques",
    "Three-dimensional transformations"
  ],
  [
    "shape-model",
    "sculpture",
    "sculpture-mesh-geometry",
    "model",
    "Géométrie numérique",
    "Digital geometry"
  ],
  [
    "robot-calibration",
    "automata-robotics",
    "adaptive-calibration",
    "measurement",
    "Étalonnage adaptatif",
    "Adaptive calibration"
  ],
  [
    "robot-maintenance",
    "automata-robotics",
    "soft-repair",
    "maintenance",
    "Réparation des structures souples",
    "Flexible structure repair"
  ],
  [
    "ceramic-classification",
    "glass-ceramics",
    "glass-ceramics-taxonomy",
    "material",
    "Classification des verres et céramiques",
    "Glass and ceramic classification"
  ],
  [
    "thermal-transfer",
    "glass-ceramics",
    "glass-ceramics-thermal-transfer",
    "model",
    "Transfert thermique",
    "Heat transfer"
  ],
  [
    "dimensional-measurement",
    "precision-machining",
    "precision-machining-dimensional-metrology",
    "measurement",
    "Métrologie dimensionnelle",
    "Dimensional metrology"
  ],
  [
    "tolerance",
    "precision-machining",
    "precision-machining-tolerance-stack",
    "model",
    "Chaînes de tolérances",
    "Tolerance stacks"
  ],
  [
    "measurement-units",
    "electrical-electronics",
    "electrical-electronics-units",
    "knowledge",
    "Grandeurs et unités électriques",
    "Electrical quantities and units"
  ],
  [
    "sensors",
    "electrical-electronics",
    "electrical-electronics-viii-sensors",
    "component",
    "Capteurs et acquisition",
    "Sensors and acquisition"
  ],
  [
    "test-bench",
    "electrical-electronics",
    "electrical-electronics-viii-test",
    "validation",
    "Bancs de validation",
    "Validation benches"
  ],
  [
    "electronics-maintenance",
    "electrical-electronics",
    "electrical-electronics-viii-repair",
    "maintenance",
    "Maintenance électronique",
    "Electronic maintenance"
  ]
]
CONVERGENCE_EDGES=[
  [
    "material-characterisation",
    "surface-finish",
    "informs",
    "Les propriétés du substrat orientent le choix des finitions.",
    "Substrate properties inform finishing choices."
  ],
  [
    "material-naming",
    "textile-provenance",
    "informs",
    "La désignation exacte facilite la traçabilité documentaire.",
    "Accurate naming supports documentary traceability."
  ],
  [
    "textile-provenance",
    "repair-leather",
    "informs",
    "L'origine et la composition éclairent les choix de conservation.",
    "Origin and composition inform conservation choices."
  ],
  [
    "casting-measurement",
    "dimensional-measurement",
    "shares_method",
    "Les deux domaines utilisent des mesures dimensionnelles traçables.",
    "Both domains use traceable dimensional measurements."
  ],
  [
    "surface-finish",
    "surface-metrology",
    "evaluated_by",
    "Les états de surface exigent des critères mesurables.",
    "Surface finishes require measurable criteria."
  ],
  [
    "process-classification",
    "shape-taxonomy",
    "shares_method",
    "Les classifications séparent transformation, support et résultat.",
    "Both taxonomies separate transformation, substrate and result."
  ],
  [
    "shape-model",
    "dimensional-measurement",
    "evaluated_by",
    "La géométrie numérique peut être comparée aux mesures physiques.",
    "Digital geometry can be compared with physical measurements."
  ],
  [
    "tolerance",
    "dimensional-measurement",
    "evaluated_by",
    "La conformité dimensionnelle nécessite une méthode de mesure.",
    "Dimensional conformity requires a measurement method."
  ],
  [
    "ceramic-classification",
    "thermal-transfer",
    "informs",
    "Les propriétés thermiques dépendent de la matière et de sa structure.",
    "Thermal properties depend on material and structure."
  ],
  [
    "sensors",
    "measurement-units",
    "informs",
    "Les mesures doivent préciser grandeur, unité et conditions.",
    "Measurements must specify quantity, unit and conditions."
  ],
  [
    "robot-calibration",
    "sensors",
    "shares_method",
    "Les deux domaines mobilisent l'acquisition de mesures et leur interprétation.",
    "Both domains involve acquisition and interpretation of measurements."
  ],
  [
    "sensors",
    "test-bench",
    "evaluated_by",
    "Les performances d'acquisition peuvent être évaluées sur banc.",
    "Acquisition performance can be evaluated on a test bench."
  ],
  [
    "electronics-maintenance",
    "test-bench",
    "evaluated_by",
    "Une réparation demande une vérification fonctionnelle documentée.",
    "Repair requires documented functional verification."
  ],
  [
    "robot-maintenance",
    "repair-leather",
    "shares_method",
    "Les deux domaines distinguent diagnostic, conservation et réparation.",
    "Both domains distinguish diagnosis, conservation and repair."
  ]
]
CONVERGENCE_ROADMAP=[
  [
    "I",
    "Ontologie commune des compétences",
    "Common competency ontology"
  ],
  [
    "II",
    "Graphe des matières, procédés et équipements",
    "Materials, processes and equipment graph"
  ],
  [
    "III",
    "Dépendances et chaînes de fabrication",
    "Dependencies and manufacturing chains"
  ],
  [
    "IV",
    "Composants réutilisables et interfaces",
    "Reusable components and interfaces"
  ],
  [
    "V",
    "Simulation et validation expérimentale",
    "Simulation and experimental validation"
  ],
  [
    "VI",
    "Conception générative multidisciplinaire",
    "Multidisciplinary generative design"
  ],
  [
    "VII",
    "Automatisation et industrialisation",
    "Automation and industrialization"
  ],
  [
    "VIII",
    "Démonstrateurs intégrés",
    "Integrated demonstrators"
  ]
]


# Campaign II: contextual process graph. Values and inventory are deliberately unknown.
PHYSICAL_NODES=[
  [
    "metal-stock",
    "material",
    "Demi-produit métallique identifié",
    "Identified metal stock"
  ],
  [
    "flexible-sample",
    "material",
    "Échantillon fibreux de collection",
    "Collection fibre specimen"
  ],
  [
    "metal-surface",
    "material",
    "Surface métallique de bijouterie",
    "Jewellery metal surface"
  ],
  [
    "leather-sample",
    "material",
    "Échantillon de cuir animal",
    "Animal leather specimen"
  ],
  [
    "engraved-surface",
    "material",
    "Matrice ou surface gravée",
    "Engraved plate or surface"
  ],
  [
    "mould-medium",
    "material",
    "Matière de moulage compatible",
    "Compatible moulding medium"
  ],
  [
    "ceramic-body",
    "material",
    "Pâte céramique identifiée",
    "Identified ceramic body"
  ],
  [
    "machined-part",
    "material",
    "Pièce mécanique à contrôler",
    "Mechanical part for inspection"
  ],
  [
    "robot-axis",
    "component",
    "Axe robotique instrumentable",
    "Instrumentable robot axis"
  ],
  [
    "sensor-module",
    "component",
    "Module de mesure basse tension",
    "Low-voltage measurement module"
  ],
  [
    "inspection-bench",
    "equipment",
    "Poste de contrôle documentaire et visuel",
    "Documentary and visual inspection station"
  ],
  [
    "optical-inspection",
    "equipment",
    "Instrument optique de contrôle",
    "Optical inspection instrument"
  ],
  [
    "finishing-bench",
    "equipment",
    "Poste de finition adapté",
    "Suitable finishing station"
  ],
  [
    "surface-instrument",
    "equipment",
    "Instrument de caractérisation de surface",
    "Surface characterization instrument"
  ],
  [
    "mould-station",
    "equipment",
    "Poste de moulage",
    "Moulding station"
  ],
  [
    "forming-station",
    "equipment",
    "Poste de mise en forme céramique",
    "Ceramic forming station"
  ],
  [
    "dimensional-gauge",
    "equipment",
    "Instrument dimensionnel étalonné",
    "Calibrated dimensional instrument"
  ],
  [
    "robot-calibration-bench",
    "equipment",
    "Banc de calibration robotique",
    "Robot calibration bench"
  ],
  [
    "electrical-bench",
    "equipment",
    "Banc de mesure électronique",
    "Electronic measurement bench"
  ],
  [
    "human-mechanical",
    "energy",
    "Travail mécanique humain",
    "Human mechanical work"
  ],
  [
    "electrical",
    "energy",
    "Énergie électrique",
    "Electrical energy"
  ],
  [
    "mechanical",
    "energy",
    "Énergie mécanique",
    "Mechanical energy"
  ],
  [
    "metal-record",
    "output",
    "Fiche matière et provenance",
    "Material and provenance record"
  ],
  [
    "fibre-record",
    "output",
    "Notice d'identification fibreuse",
    "Fibre identification record"
  ],
  [
    "finished-surface",
    "output",
    "Surface finie à contrôler",
    "Finished surface for inspection"
  ],
  [
    "leather-record",
    "output",
    "Fiche de caractérisation du cuir",
    "Leather characterization record"
  ],
  [
    "surface-record",
    "output",
    "Relevé de surface gravée",
    "Engraved surface inspection record"
  ],
  [
    "mould",
    "output",
    "Moule ou empreinte documentée",
    "Documented mould or impression"
  ],
  [
    "calibration-record",
    "output",
    "Relevé de calibration",
    "Calibration record"
  ],
  [
    "green-body",
    "output",
    "Corps céramique cru",
    "Green ceramic body"
  ],
  [
    "dimension-record",
    "output",
    "Rapport de contrôle dimensionnel",
    "Dimensional inspection report"
  ],
  [
    "acquisition-record",
    "output",
    "Série de mesures documentée",
    "Documented measurement series"
  ]
]
PHYSICAL_QUANTITIES=[
  [
    "mass",
    "Masse",
    "Mass",
    "kg"
  ],
  [
    "length",
    "Longueur",
    "Length",
    "m"
  ],
  [
    "roughness",
    "Rugosité (paramètre Ra si applicable)",
    "Roughness (Ra where applicable)",
    "m"
  ],
  [
    "thickness",
    "Épaisseur",
    "Thickness",
    "m"
  ],
  [
    "angular-error",
    "Écart angulaire",
    "Angular error",
    "rad"
  ],
  [
    "voltage",
    "Tension électrique",
    "Voltage",
    "V"
  ],
  [
    "temperature",
    "Température thermodynamique",
    "Thermodynamic temperature",
    "K"
  ],
  [
    "energy",
    "Énergie consommée",
    "Energy consumed",
    "J"
  ],
  [
    "duration",
    "Durée",
    "Duration",
    "s"
  ]
]
PHYSICAL_PROCESSES=[
  [
    "identify-metal",
    "metalwork",
    "materials-industry",
    "Identification et traçabilité métallique",
    "Metal identification and traceability",
    [
      "metal-stock"
    ],
    [
      "inspection-bench"
    ],
    [
      "human-mechanical"
    ],
    [
      "metal-record"
    ],
    [
      "mass"
    ],
    "Nuance et état métallurgique à identifier; une fiche fournisseur ne remplace pas un contrôle adapté.",
    "Identify grade and metallurgical condition; a supplier record is not a substitute for suitable inspection."
  ],
  [
    "document-fibre",
    "whipmaking",
    "material-traceability",
    "Identification documentaire des fibres de collection",
    "Documentary identification of collection fibres",
    [
      "flexible-sample"
    ],
    [
      "inspection-bench",
      "optical-inspection"
    ],
    [
      "human-mechanical",
      "electrical"
    ],
    [
      "fibre-record"
    ],
    [
      "length"
    ],
    "Provenance, composition et état de conservation à établir; aucune aptitude mécanique déduite du nom de la fibre.",
    "Establish provenance, composition and condition; mechanical suitability cannot be inferred from fibre name."
  ],
  [
    "finish-jewellery",
    "jewellery",
    "tribology-finishing",
    "Finition d'une surface de bijouterie",
    "Jewellery surface finishing",
    [
      "metal-surface"
    ],
    [
      "finishing-bench",
      "surface-instrument"
    ],
    [
      "mechanical",
      "electrical"
    ],
    [
      "finished-surface"
    ],
    [
      "roughness"
    ],
    "Substrat, état initial, géométrie et critère de finition à spécifier; pertes de matière à documenter.",
    "Specify substrate, initial condition, geometry and finish criterion; document material loss."
  ],
  [
    "characterize-leather",
    "leatherwork",
    "leather-collagen",
    "Caractérisation d'un échantillon de cuir",
    "Leather specimen characterization",
    [
      "leather-sample"
    ],
    [
      "inspection-bench",
      "dimensional-gauge"
    ],
    [
      "human-mechanical"
    ],
    [
      "leather-record"
    ],
    [
      "thickness"
    ],
    "Espèce, zone de prélèvement, orientation et conditionnement à documenter; le cuir animal reste distinct des substituts.",
    "Document species, sampling region, orientation and conditioning; animal leather remains distinct from substitutes."
  ],
  [
    "inspect-engraving",
    "engraving",
    "engraving-metrology",
    "Contrôle métrologique d'une surface gravée",
    "Metrological inspection of an engraved surface",
    [
      "engraved-surface"
    ],
    [
      "optical-inspection",
      "surface-instrument"
    ],
    [
      "electrical"
    ],
    [
      "surface-record"
    ],
    [
      "roughness",
      "length"
    ],
    "Choisir le paramètre de surface et la résolution selon le relief et l'usage; contrôler l'incertitude.",
    "Select surface parameter and resolution for relief and application; account for uncertainty."
  ],
  [
    "mould-sculpture",
    "sculpture",
    "sculpture-moulds",
    "Moulage d'une forme sculpturale",
    "Moulding a sculptural form",
    [
      "mould-medium"
    ],
    [
      "mould-station",
      "dimensional-gauge"
    ],
    [
      "human-mechanical"
    ],
    [
      "mould"
    ],
    [
      "length"
    ],
    "Compatibilité chimique, retrait, réversibilité et géométrie à évaluer pour la matière et le modèle concernés.",
    "Assess chemical compatibility, shrinkage, reversibility and geometry for the selected medium and model."
  ],
  [
    "calibrate-robot",
    "automata-robotics",
    "adaptive-calibration",
    "Calibration d'un axe robotique civil",
    "Calibration of a civilian robot axis",
    [
      "robot-axis"
    ],
    [
      "robot-calibration-bench",
      "dimensional-gauge"
    ],
    [
      "electrical"
    ],
    [
      "calibration-record"
    ],
    [
      "angular-error",
      "length"
    ],
    "Référence indépendante, domaine de déplacement et incertitude à définir; aucune performance nominale présumée.",
    "Define independent reference, motion domain and uncertainty; assume no nominal performance."
  ],
  [
    "form-ceramic",
    "glass-ceramics",
    "glass-ceramics-ceramic-forming",
    "Mise en forme d'un corps céramique cru",
    "Forming a green ceramic body",
    [
      "ceramic-body"
    ],
    [
      "forming-station",
      "dimensional-gauge"
    ],
    [
      "human-mechanical",
      "mechanical"
    ],
    [
      "green-body"
    ],
    [
      "mass",
      "length"
    ],
    "Composition, humidité et retrait à documenter; la qualification de la cuisson reste une opération distincte.",
    "Document composition, moisture and shrinkage; firing qualification remains a separate operation."
  ],
  [
    "inspect-dimension",
    "precision-machining",
    "precision-machining-dimensional-metrology",
    "Contrôle dimensionnel d'une pièce",
    "Dimensional inspection of a part",
    [
      "machined-part"
    ],
    [
      "dimensional-gauge"
    ],
    [
      "human-mechanical"
    ],
    [
      "dimension-record"
    ],
    [
      "length",
      "temperature"
    ],
    "Références géométriques, température, résolution et incertitude à établir avant toute décision de conformité.",
    "Establish geometric references, temperature, resolution and uncertainty before any conformity decision."
  ],
  [
    "acquire-sensor",
    "electrical-electronics",
    "electrical-electronics-viii-sensors",
    "Acquisition instrumentée basse tension",
    "Low-voltage instrumented acquisition",
    [
      "sensor-module"
    ],
    [
      "electrical-bench"
    ],
    [
      "electrical"
    ],
    [
      "acquisition-record"
    ],
    [
      "voltage",
      "duration"
    ],
    "Grandeur d'entrée, étalonnage, plage, échantillonnage et incertitude à définir selon l'application.",
    "Define input quantity, calibration, range, sampling and uncertainty for the application."
  ]
]

def physical_graph(catalog):
    kinds={
        'material':{'fr':'Matière ou échantillon','en':'Material or specimen'},
        'component':{'fr':'Composant','en':'Component'},
        'equipment':{'fr':'Équipement','en':'Equipment'},
        'energy':{'fr':'Forme d’énergie candidate','en':'Candidate energy form'},
        'output':{'fr':'Résultat attendu','en':'Expected output'},
        'process':{'fr':'Opération','en':'Operation'},
        'quantity':{'fr':'Grandeur à mesurer','en':'Quantity to measure'},
    }
    nodes=[]; lookup={}; edges=[]; workflows=[]; edge_keys=set()
    def bilingual(fr,en):
        assert isinstance(fr,str) and isinstance(en,str) and fr.strip() and en.strip()
        return {'fr':fr,'en':en}
    def add(ident,kind,fr,en,**extra):
        assert ident not in lookup and kind in kinds
        n=dict(id=ident,kind=kind,title=bilingual(fr,en),**extra)
        lookup[ident]=kind
        nodes.append(n)
    for ident,kind,fr,en in PHYSICAL_NODES:
        extra={'availability':'unknown'} if kind in ('material','component','equipment','energy') else {}
        add(ident,kind,fr,en,**extra)
    for ident,fr,en,unit in PHYSICAL_QUANTITIES:
        assert unit
        add('quantity:'+ident,'quantity',fr,en,unit=unit)
    signatures={
        'has_input':('material','component'),
        'candidate_equipment':('equipment',),
        'candidate_energy_form':('energy',),
        'expected_output':('output',),
        'measurement_required':('quantity',),
    }
    for ident,trade,dossier,fr,en,ins,eq,energy,outs,qs,cf,ce in PHYSICAL_PROCESSES:
        pid='process:'+ident
        assert (trade,dossier) in catalog
        add(pid,'process',fr,en)
        ref=dict(trade=trade,dossier=dossier,route='craft/'+trade,anchor='workshop-'+dossier)
        sources=catalog[trade,dossier].get('sources',[])
        assert sources
        conditions=bilingual(cf,ce)
        # Shared quantity nodes describe dimensions only; values belong to the operation context.
        qlist=list(dict.fromkeys(qs+['energy','duration']))
        measurements=[]
        for q in qlist:
            matches=[x for x in nodes if x['id']=='quantity:'+q]
            assert len(matches)==1
            measurements.append(dict(quantity='quantity:'+q,unit=matches[0]['unit'],value=None,uncertainty=None,method=None,conditions=None,status='not_measured'))
        for relation,targets in [('has_input',ins),('candidate_equipment',eq),('candidate_energy_form',energy),('expected_output',outs),('measurement_required',['quantity:'+q for q in qlist])]:
            assert targets
            for target in targets:
                key=(pid,relation,target)
                assert key not in edge_keys and lookup.get(target) in signatures[relation],key
                edge_keys.add(key)
                edges.append(dict(source=pid,target=target,relation=relation,reference=ref,status='documentary_candidate'))
        workflows.append(dict(id=pid,reference=ref,sources=sources,conditions=conditions,inputs=ins,equipment_candidates=eq,energy_candidates=energy,expected_outputs=outs,measurements=measurements,acceptance_criteria=None,availability='unknown',status='documentary_not_validated'))
    assert {w['reference']['trade'] for w in workflows}=={t for t,d in catalog}
    assert all(lookup[e['source']]=='process' and e['target'] in lookup for e in edges)
    return dict(version='0.1.0',types=kinds,nodes=nodes,edges=edges,workflows=workflows,policy=bilingual('Les équipements et formes d’énergie sont des candidats documentaires, pas des exigences universelles ni un inventaire réel. Les résultats sont attendus, non observés. Les valeurs, les incertitudes et les critères manquants restent nuls; une absence de donnée ne vaut jamais zéro.','Equipment and energy forms are documentary candidates, not universal requirements or actual inventory. Outputs are expected, not observed. Missing values, uncertainties and criteria remain null; missing data never means zero.'))

def render_physical(l,data,local,d):
    fr=l=='fr'; graph=data['physical_graph']; nodes={n['id']:n for n in graph['nodes']}
    def label(ident):
        return h(nodes[ident]['title'][l])
    def joined(ids):
        return ' · '.join(label(x) for x in ids)
    records=[]
    for w in graph['workflows']:
        ref=w['reference']; href=h(local(d,l+'/'+ref['route'])+'#'+ref['anchor'])
        measures=' · '.join(label(m['quantity'])+' ['+h(m['unit'])+']' for m in w['measurements'])
        fields=[('Entrées' if fr else 'Inputs',joined(w['inputs'])),('Équipements candidats' if fr else 'Candidate equipment',joined(w['equipment_candidates'])),('Formes d’énergie candidates' if fr else 'Candidate energy forms',joined(w['energy_candidates'])),('Résultats attendus' if fr else 'Expected outputs',joined(w['expected_outputs'])),('Grandeurs à mesurer' if fr else 'Quantities to measure',measures)]
        dl=''.join(f'<dt><strong>{h(k)}</strong></dt><dd>{v}</dd>' for k,v in fields)
        records.append(f'<article class="discovery-record"><h3><a href="{href}">{label(w["id"])}</a></h3><dl>{dl}</dl><p>{h(w["conditions"][l])}</p><p class="muted">{"Disponibilité inconnue · aucune mesure ni qualification" if fr else "Availability unknown · no measurements or qualification"}</p></article>')
    return f'<section class="section"><h2>{"Graphe physique" if fr else "Physical graph"} · {len(graph["nodes"])} {"nœuds" if fr else "nodes"} / {len(graph["edges"])} {"relations" if fr else "relations"}</h2><p>{h(graph["policy"][l])}</p>{"".join(records)}</section>'


# Campaign III: candidate production planning, no executable fabrication recipe.
PRODUCTION_RESOURCES=[
  [
    "stock",
    "material",
    "Demi-produit métallique identifié",
    "Identified metal stock",
    "kg"
  ],
  [
    "fixture",
    "component",
    "Montage de contrôle dimensionnel",
    "Dimensional inspection fixture",
    "1"
  ],
  [
    "sensor",
    "component",
    "Module de capteur documenté",
    "Documented sensor module",
    "1"
  ],
  [
    "controller",
    "component",
    "Contrôleur basse tension documenté",
    "Documented low-voltage controller",
    "1"
  ],
  [
    "housing",
    "component",
    "Enveloppe de protection adaptée",
    "Suitable protective enclosure",
    "1"
  ],
  [
    "station",
    "component",
    "Station instrumentée d'atelier",
    "Instrumented workshop station",
    "1"
  ],
  [
    "ceramic-feed",
    "material",
    "Matière céramique identifiée",
    "Identified ceramic feedstock",
    "kg"
  ],
  [
    "green-sample",
    "component",
    "Éprouvette céramique crue",
    "Green ceramic specimen",
    "1"
  ],
  [
    "fired-sample",
    "component",
    "Éprouvette céramique cuite",
    "Fired ceramic specimen",
    "1"
  ],
  [
    "metal-scrap",
    "residue",
    "Résidus métalliques triés",
    "Sorted metal residues",
    "kg"
  ],
  [
    "ceramic-residue",
    "residue",
    "Résidus céramiques à caractériser",
    "Ceramic residues for characterization",
    "kg"
  ],
  [
    "recoverable-parts",
    "residue",
    "Composants déposés à évaluer",
    "Removed components for assessment",
    "1"
  ]
]
PRODUCTION_STEPS=[
  [
    "stock-accept",
    "metalwork",
    "civil-steel-supply",
    "Réception et identification du demi-produit",
    "Stock reception and identification",
    [
      "stock"
    ],
    [],
    [],
    [
      "process:identify-metal"
    ],
    [
      "material-characterisation"
    ],
    "Vérifier identité, lot et état; données fournisseur à confronter à la réception.",
    "Verify identity, batch and condition; compare supplier data with incoming inspection."
  ],
  [
    "fixture-design",
    "precision-machining",
    "precision-machining-tolerance-stack",
    "Définition fonctionnelle du montage de contrôle",
    "Functional definition of inspection fixture",
    [],
    [],
    [],
    [],
    [
      "tolerance"
    ],
    "Définir références, fonction et tolérances avant choix de fabrication.",
    "Define references, function and tolerances before selecting manufacturing."
  ],
  [
    "fixture-make",
    "precision-machining",
    "precision-machining-workholding",
    "Fabrication candidate du montage de contrôle",
    "Candidate inspection fixture manufacture",
    [
      "stock"
    ],
    [
      "fixture"
    ],
    [
      "metal-scrap"
    ],
    [],
    [
      "dimensional-measurement"
    ],
    "Procédé et équipement à sélectionner selon géométrie, matière, accès et exigences; aucune gamme chiffrée.",
    "Select process and equipment for geometry, material, access and requirements; no parameterized manufacturing instructions."
  ],
  [
    "fixture-check",
    "precision-machining",
    "precision-machining-dimensional-metrology",
    "Contrôle du montage et décision de conformité",
    "Fixture inspection and conformity decision",
    [
      "fixture"
    ],
    [],
    [],
    [
      "process:inspect-dimension"
    ],
    [
      "dimensional-measurement"
    ],
    "Critères, référence et incertitude à établir; conformité non acquise.",
    "Establish criteria, reference and uncertainty; conformity not established."
  ],
  [
    "station-spec",
    "electrical-electronics",
    "electrical-electronics-viii-demonstrator",
    "Spécification de la station instrumentée",
    "Instrumented station specification",
    [],
    [],
    [],
    [],
    [
      "sensors",
      "test-bench"
    ],
    "Fixer fonction, interfaces, environnement, réparabilité et critères d'acceptation.",
    "Define function, interfaces, environment, repairability and acceptance criteria."
  ],
  [
    "station-components",
    "electrical-electronics",
    "electrical-electronics-viii-replacement",
    "Sélection documentaire des composants",
    "Documentary component selection",
    [
      "sensor",
      "controller",
      "housing"
    ],
    [],
    [],
    [],
    [
      "sensors",
      "electronics-maintenance"
    ],
    "Vérifier fiches techniques, interfaces et disponibilité; substitution à qualifier.",
    "Verify datasheets, interfaces and availability; substitutions require qualification."
  ],
  [
    "station-assemble",
    "electrical-electronics",
    "electrical-electronics-viii-assembly",
    "Intégration candidate de la station",
    "Candidate station integration",
    [
      "sensor",
      "controller",
      "housing"
    ],
    [
      "station"
    ],
    [],
    [],
    [
      "sensors"
    ],
    "Conception et assemblage à définir dans un dossier de configuration; aucun montage réalisé.",
    "Design and assembly must be defined in a configuration record; no assembly performed."
  ],
  [
    "station-check",
    "electrical-electronics",
    "electrical-electronics-viii-test",
    "Qualification fonctionnelle de la station",
    "Functional qualification of the station",
    [
      "station",
      "fixture"
    ],
    [],
    [],
    [
      "process:acquire-sensor"
    ],
    [
      "test-bench",
      "measurement-units"
    ],
    "Préparer des essais et des références indépendantes; le montage de contrôle ne suffit pas à lui seul.",
    "Prepare tests and independent references; an inspection fixture alone is insufficient."
  ],
  [
    "station-service",
    "electrical-electronics",
    "electrical-electronics-viii-repair",
    "Maintenance et diagnostic en service",
    "In-service maintenance and diagnosis",
    [
      "station"
    ],
    [],
    [
      "recoverable-parts"
    ],
    [],
    [
      "electronics-maintenance"
    ],
    "Distinguer démontage, diagnostic, remplacement et contrôle après intervention.",
    "Distinguish disassembly, diagnosis, replacement and post-service verification."
  ],
  [
    "ceramic-spec",
    "glass-ceramics",
    "glass-ceramics-ceramic-metrology",
    "Définition de l'éprouvette et du plan de mesure",
    "Specimen definition and measurement plan",
    [
      "ceramic-feed"
    ],
    [],
    [],
    [],
    [
      "ceramic-classification"
    ],
    "Définir géométrie, matière, propriétés recherchées et méthodes de contrôle.",
    "Define geometry, material, target properties and inspection methods."
  ],
  [
    "ceramic-form",
    "glass-ceramics",
    "glass-ceramics-ceramic-forming",
    "Mise en forme candidate de l'éprouvette",
    "Candidate specimen forming",
    [
      "ceramic-feed"
    ],
    [
      "green-sample"
    ],
    [
      "ceramic-residue"
    ],
    [
      "process:form-ceramic"
    ],
    [
      "ceramic-classification"
    ],
    "Prévoir retrait, identification et traçabilité; conditions à établir.",
    "Account for shrinkage, identification and traceability; establish conditions."
  ],
  [
    "ceramic-fire",
    "glass-ceramics",
    "glass-ceramics-sintering",
    "Transformation thermique candidate",
    "Candidate thermal transformation",
    [
      "green-sample"
    ],
    [
      "fired-sample"
    ],
    [],
    [],
    [
      "thermal-transfer"
    ],
    "Cycle à déterminer et qualifier selon la matière et le four; aucune consigne universelle.",
    "Determine and qualify the cycle for the material and kiln; no universal settings."
  ],
  [
    "ceramic-check",
    "glass-ceramics",
    "glass-ceramics-ceramic-metrology",
    "Caractérisation de l'éprouvette transformée",
    "Characterization of transformed specimen",
    [
      "fired-sample"
    ],
    [],
    [],
    [],
    [
      "ceramic-classification",
      "dimensional-measurement"
    ],
    "Choisir mesures, références et critères selon l'usage; résultat inconnu.",
    "Select measurements, references and criteria for intended use; result unknown."
  ]
]
PRODUCTION_PRECEDENCE=[
  [
    "stock-accept",
    "fixture-make"
  ],
  [
    "fixture-design",
    "fixture-make"
  ],
  [
    "fixture-make",
    "fixture-check"
  ],
  [
    "station-spec",
    "station-components"
  ],
  [
    "station-components",
    "station-assemble"
  ],
  [
    "station-spec",
    "station-assemble"
  ],
  [
    "station-assemble",
    "station-check"
  ],
  [
    "fixture-check",
    "station-check"
  ],
  [
    "station-check",
    "station-service"
  ],
  [
    "ceramic-spec",
    "ceramic-form"
  ],
  [
    "ceramic-form",
    "ceramic-fire"
  ],
  [
    "ceramic-fire",
    "ceramic-check"
  ]
]
PRODUCTION_PROGRAMS=[
  [
    "fixture-program",
    "Montage de métrologie réutilisable",
    "Reusable metrology fixture",
    [
      "stock-accept",
      "fixture-design",
      "fixture-make",
      "fixture-check"
    ],
    [
      "stock"
    ],
    [
      "fixture"
    ]
  ],
  [
    "station-program",
    "Station instrumentée et réparable",
    "Repairable instrumented station",
    [
      "station-spec",
      "station-components",
      "station-assemble",
      "station-check",
      "station-service"
    ],
    [
      "sensor",
      "controller",
      "housing",
      "fixture"
    ],
    [
      "station"
    ]
  ],
  [
    "ceramic-program",
    "Éprouvette céramique instrumentable",
    "Instrumentable ceramic specimen",
    [
      "ceramic-spec",
      "ceramic-form",
      "ceramic-fire",
      "ceramic-check"
    ],
    [
      "ceramic-feed"
    ],
    [
      "fired-sample"
    ]
  ]
]
PRODUCTION_RECOVERY=[
  [
    "metal-loop",
    "fixture-make",
    "metal-scrap",
    "stock-accept",
    "stock",
    "metalwork",
    "circular-workshop",
    "Recyclage externe ou réemploi seulement après tri, identification et nouvelle réception; aucune équivalence supposée.",
    "External recycling or reuse only after sorting, identification and renewed acceptance; no equivalence assumed."
  ],
  [
    "parts-loop",
    "station-service",
    "recoverable-parts",
    "station-components",
    "sensor",
    "electrical-electronics",
    "electrical-electronics-viii-circularity",
    "Réemploi éventuel de modules identifiés après contrôle, compatibilité et qualification; aucun rendement supposé.",
    "Possible reuse of identified modules after inspection, compatibility and qualification; no assumed yield."
  ],
  [
    "ceramic-loop",
    "ceramic-form",
    "ceramic-residue",
    "ceramic-spec",
    "ceramic-feed",
    "glass-ceramics",
    "glass-ceramics-ceramic-forming",
    "Réintégration éventuelle de résidus crus identifiés et compatibles; exclure toute assimilation automatique aux résidus cuits.",
    "Possible reintegration of identified compatible unfired residues; do not automatically equate them with fired residues."
  ]
]

def production_order(ids,precedence):
    # Deterministic Kahn topological sort. Cycles in strict precedence are errors.
    remaining=set(ids); incoming={x:set() for x in remaining}
    for a,b in precedence:
        assert a in remaining and b in remaining and a!=b
        incoming[b].add(a)
    out=[]
    while remaining:
        ready=sorted(x for x in remaining if not incoming[x])
        if not ready:
            raise ValueError('cyclic production precedence: '+', '.join(sorted(remaining)))
        for x in ready:
            out.append(x); remaining.remove(x)
        for x in remaining:
            incoming[x].difference_update(ready)
    return out

def production_graph(catalog,physical,competency):
    def bilingual(fr,en):
        assert fr.strip() and en.strip()
        return dict(fr=fr,en=en)
    def reference(t,d):
        assert (t,d) in catalog and catalog[t,d].get('sources')
        return dict(trade=t,dossier=d,route='craft/'+t,anchor='workshop-'+d)
    resources={}; ops={}
    for ident,kind,fr,en,unit in PRODUCTION_RESOURCES:
        assert ident not in resources and kind in ('material','component','residue') and unit in ('kg','1')
        resources[ident]=dict(id=ident,kind=kind,title=bilingual(fr,en),unit=unit,availability='unknown',qualified=None)
    pids={n['id'] for n in physical['nodes'] if n['kind']=='process'}
    cids={n['id'] for n in competency}
    def items(ids):
        assert len(set(ids))==len(ids)
        return [dict(resource=x,quantity=None,unit=resources[x]['unit'],status='not_quantified') for x in ids]
    for ident,t,d,fr,en,ins,outs,waste,phys,comp,cf,ce in PRODUCTION_STEPS:
        assert ident not in ops and set(phys)<=pids and set(comp)<=cids
        assert all(x in resources for x in ins+outs+waste)
        assert all(resources[x]['kind']=='residue' for x in waste)
        ops[ident]=dict(id=ident,title=bilingual(fr,en),reference=reference(t,d),physical_processes=phys,competency_nodes=comp,inputs=items(ins),outputs=items(outs),residues=items(waste),conditions=bilingual(cf,ce),duration_s=None,energy_J=None,acceptance_criteria=None,qualification='not_validated',mass_balance=dict(unit='kg',input=None,product=None,recovered=None,discarded=None,unaccounted=None,status='not_measured'))
    pairs=[tuple(p) for p in PRODUCTION_PRECEDENCE]
    assert len(set(pairs))==len(pairs)
    order=production_order(ops,pairs)
    # Exercise cycle rejection without treating recovery as strict precedence.
    try:
        production_order(['a','b'],[('a','b'),('b','a')])
    except ValueError:
        pass
    else:
        raise AssertionError('cycle detector failed')
    programs=[]; seen=set()
    for ident,fr,en,step_ids,bom,outputs in PRODUCTION_PROGRAMS:
        assert ident not in seen and len(set(step_ids))==len(step_ids) and set(step_ids)<=set(ops)
        seen.add(ident)
        selected=set(step_ids)
        ext=sorted({a for a,b in pairs if b in selected and a not in selected})
        programs.append(dict(id=ident,title=bilingual(fr,en),steps=[x for x in order if x in selected],external_predecessors=ext,bom=items(bom),target_outputs=items(outputs),status='planned_not_executed'))
    recovery=[]; seen=set()
    for ident,a,residue,b,target,t,d,fr,en in PRODUCTION_RECOVERY:
        assert ident not in seen and a in ops and b in ops and resources[residue]['kind']=='residue'
        assert residue in {x['resource'] for x in ops[a]['residues']} and target in {x['resource'] for x in ops[b]['inputs']}
        seen.add(ident)
        recovery.append(dict(id=ident,source=a,residue=residue,target=b,candidate_substitute_for=target,reference=reference(t,d),conditions=bilingual(fr,en),yield_fraction=None,status='conditional_not_qualified'))
    return dict(version='0.1.0',resources=list(resources.values()),operations=list(ops.values()),precedence=[dict(source=a,target=b,relation='must_precede') for a,b in pairs],topological_order=order,programs=programs,recovery=recovery,policy=bilingual('Les précédences décrivent un scénario candidat, pas une gamme qualifiée. Les nomenclatures sont fonctionnelles, non chiffrées. Les boucles de réemploi sont conditionnelles et exclues de l’ordonnancement strict. Les bilans de masse exigent un périmètre et des mesures cohérents.','Precedence describes a candidate scenario, not a qualified routing. Bills of materials are functional and unquantified. Reuse loops are conditional and excluded from strict scheduling. Mass balances require consistent boundaries and measurements.'))

def render_production(l,data,local,d):
    fr=l=='fr'; g=data['production_graph']; ops={x['id']:x for x in g['operations']}; resources={x['id']:x for x in g['resources']}
    def label(o):
        return h(o['title'][l])
    def ref_link(ref):
        return h(local(d,l+'/'+ref['route'])+'#'+ref['anchor'])
    def bom(items):
        return ' · '.join(label(resources[x['resource']])+' ['+h(x['unit'])+']' for x in items)
    programs=[]
    for p in g['programs']:
        steps=''.join(f'<li><a href="#production-{h(x)}">{label(ops[x])}</a></li>' for x in p['steps'])
        external=' · '.join(f'<a href="#production-{h(x)}">{label(ops[x])}</a>' for x in p['external_predecessors'])
        programs.append(f'<article class="card"><h3>{label(p)}</h3><p>{"Nomenclature fonctionnelle" if fr else "Functional BOM"}: {bom(p["bom"])}</p><p>{"Quantités inconnues" if fr else "Quantities unknown"}</p><ol>{steps}</ol><p>{"Prérequis externes" if fr else "External prerequisites"}: {external or ("Aucun déclaré" if fr else "None declared")}</p></article>')
    rows=[]
    for ident in g['topological_order']:
        o=ops[ident]
        parents=[e['source'] for e in g['precedence'] if e['target']==ident]
        previous=' · '.join(f'<a href="#production-{h(x)}">{label(ops[x])}</a>' for x in parents)
        rows.append(f'<article class="discovery-record" id="production-{h(ident)}"><h3><a href="{ref_link(o["reference"])}">{label(o)}</a></h3><p>{"Entrées" if fr else "Inputs"}: {bom(o["inputs"]) or "—"}</p><p>{"Sorties attendues" if fr else "Expected outputs"}: {bom(o["outputs"]) or "—"}</p><p>{"Résidus candidats" if fr else "Candidate residues"}: {bom(o["residues"]) or "—"}</p><p>{"Précédences" if fr else "Precedence"}: {previous or "—"}</p><p>{h(o["conditions"][l])}</p><p class="muted">{"Masse, énergie, durée et qualification non établies" if fr else "Mass, energy, duration and qualification not established"}</p></article>')
    loops=''.join(f'<p>{label(ops[x["source"]])} → {label(resources[x["residue"]])} → {label(ops[x["target"]])} · {h(x["conditions"][l])} <a href="{ref_link(x["reference"])}">{"Dossier" if fr else "Dossier"}</a></p>' for x in g['recovery'])
    return f'<section class="section"><h2>{"Dépendances productives" if fr else "Production dependencies"}</h2><p>{h(g["policy"][l])}</p><div class="grid">{"".join(programs)}</div>{"".join(rows)}<h3>{"Boucles de récupération conditionnelles" if fr else "Conditional recovery loops"}</h3>{loops}</section>'


# Campaign IV: generic component families, interface contracts and documented candidates.
INTERFACE_TYPES=[
  [
    "geometry",
    "Géométrie et fixation",
    "Geometry and mounting",
    [
      [
        "datum",
        "Référence géométrique",
        "Datum",
        None
      ],
      [
        "mounting_pattern",
        "Motif de fixation",
        "Mounting pattern",
        None
      ],
      [
        "envelope_m",
        "Encombrement",
        "Envelope",
        "m"
      ],
      [
        "tolerance_m",
        "Tolérance",
        "Tolerance",
        "m"
      ]
    ]
  ],
  [
    "mechanical",
    "Transmission mécanique",
    "Mechanical transmission",
    [
      [
        "load_N",
        "Charge admissible",
        "Permissible load",
        "N"
      ],
      [
        "degrees_of_freedom",
        "Degrés de liberté",
        "Degrees of freedom",
        None
      ],
      [
        "service_environment",
        "Environnement de service",
        "Service environment",
        None
      ]
    ]
  ],
  [
    "electrical",
    "Électricité basse tension",
    "Low-voltage electrical",
    [
      [
        "voltage_range_V",
        "Plage de tension",
        "Voltage range",
        "V"
      ],
      [
        "current_A",
        "Courant",
        "Current",
        "A"
      ],
      [
        "connector",
        "Connecteur",
        "Connector",
        None
      ],
      [
        "pinout",
        "Brochage",
        "Pinout",
        None
      ]
    ]
  ],
  [
    "data",
    "Communication et données",
    "Communication and data",
    [
      [
        "protocol",
        "Protocole",
        "Protocol",
        None
      ],
      [
        "version",
        "Version",
        "Version",
        None
      ],
      [
        "encoding",
        "Encodage",
        "Encoding",
        None
      ],
      [
        "timing_s",
        "Contraintes temporelles",
        "Timing constraints",
        "s"
      ]
    ]
  ],
  [
    "thermal",
    "Interface thermique",
    "Thermal interface",
    [
      [
        "temperature_range_K",
        "Plage de température",
        "Temperature range",
        "K"
      ],
      [
        "thermal_resistance_K_W",
        "Résistance thermique",
        "Thermal resistance",
        "K/W"
      ],
      [
        "contact_condition",
        "Conditions de contact",
        "Contact conditions",
        None
      ]
    ]
  ],
  [
    "material",
    "Contact matière et environnement",
    "Material contact and environment",
    [
      [
        "composition",
        "Composition",
        "Composition",
        None
      ],
      [
        "surface_condition",
        "État de surface",
        "Surface condition",
        None
      ],
      [
        "environment",
        "Environnement",
        "Environment",
        None
      ]
    ]
  ],
  [
    "measurement",
    "Chaîne métrologique",
    "Measurement chain",
    [
      [
        "measurand",
        "Mesurande",
        "Measurand",
        None
      ],
      [
        "unit",
        "Unité",
        "Unit",
        None
      ],
      [
        "range",
        "Étendue de mesure",
        "Measurement range",
        None
      ],
      [
        "uncertainty",
        "Incertitude",
        "Uncertainty",
        None
      ],
      [
        "calibration_ref",
        "Référence d'étalonnage",
        "Calibration reference",
        None
      ]
    ]
  ],
  [
    "service",
    "Maintenance et remplacement",
    "Service and replacement",
    [
      [
        "access",
        "Accessibilité",
        "Accessibility",
        None
      ],
      [
        "replacement_ref",
        "Référence de remplacement",
        "Replacement reference",
        None
      ],
      [
        "inspection_method",
        "Méthode de contrôle",
        "Inspection method",
        None
      ]
    ]
  ]
]
COMPONENT_FAMILIES=[
  [
    "fixture",
    "Montage de contrôle",
    "Inspection fixture",
    "precision-machining",
    "precision-machining-workholding",
    [
      "geometry",
      "mechanical",
      "measurement",
      "service"
    ],
    "fixture"
  ],
  [
    "linear-guide",
    "Guidage linéaire",
    "Linear guide",
    "precision-machining",
    "precision-machining-linear-guides",
    [
      "geometry",
      "mechanical",
      "material",
      "service"
    ],
    None
  ],
  [
    "bearing",
    "Palier ou roulement",
    "Bearing",
    "automata-robotics",
    "horology-bearings",
    [
      "geometry",
      "mechanical",
      "material",
      "service"
    ],
    None
  ],
  [
    "mount",
    "Support démontable",
    "Detachable mounting bracket",
    "sculpture",
    "sculpture-foundry-joining",
    [
      "geometry",
      "mechanical",
      "material",
      "service"
    ],
    None
  ],
  [
    "enclosure",
    "Enveloppe de protection",
    "Protective enclosure",
    "electrical-electronics",
    "electrical-electronics-viii-demonstrator",
    [
      "geometry",
      "material",
      "thermal",
      "service"
    ],
    "housing"
  ],
  [
    "sensor",
    "Module capteur",
    "Sensor module",
    "electrical-electronics",
    "electrical-electronics-viii-sensors",
    [
      "geometry",
      "electrical",
      "data",
      "measurement",
      "thermal",
      "service"
    ],
    "sensor"
  ],
  [
    "controller",
    "Contrôleur embarqué",
    "Embedded controller",
    "electrical-electronics",
    "electrical-electronics-viii-mcu",
    [
      "geometry",
      "electrical",
      "data",
      "thermal",
      "service"
    ],
    "controller"
  ],
  [
    "interface-board",
    "Carte d'interconnexion",
    "Interconnect board",
    "electrical-electronics",
    "electrical-electronics-viii-pcb",
    [
      "geometry",
      "electrical",
      "data",
      "thermal",
      "service"
    ],
    None
  ],
  [
    "bus-interface",
    "Interface de communication industrielle",
    "Industrial communications interface",
    "electrical-electronics",
    "electrical-electronics-viii-bus",
    [
      "electrical",
      "data",
      "service"
    ],
    None
  ],
  [
    "ceramic-insulator",
    "Support isolant céramique",
    "Ceramic insulating support",
    "glass-ceramics",
    "glass-ceramics-robot-thermal-validation",
    [
      "geometry",
      "material",
      "thermal",
      "service"
    ],
    None
  ],
  [
    "thermal-interface",
    "Interface de transfert thermique",
    "Heat transfer interface",
    "glass-ceramics",
    "glass-ceramics-thermal-transfer",
    [
      "geometry",
      "material",
      "thermal"
    ],
    None
  ],
  [
    "reference-gauge",
    "Référence dimensionnelle",
    "Dimensional reference",
    "precision-machining",
    "precision-machining-dimensional-metrology",
    [
      "geometry",
      "measurement",
      "thermal",
      "service"
    ],
    None
  ],
  [
    "flexible-cover",
    "Enveloppe souple",
    "Flexible cover",
    "leatherwork",
    "polymer-textiles",
    [
      "geometry",
      "material",
      "service"
    ],
    None
  ],
  [
    "surface-coupon",
    "Témoin de finition métallique",
    "Metal surface finishing coupon",
    "jewellery",
    "tribology-finishing",
    [
      "geometry",
      "material",
      "measurement"
    ],
    None
  ],
  [
    "inspection-target",
    "Matrice témoin de surface",
    "Surface inspection reference plate",
    "engraving",
    "engraving-metrology",
    [
      "geometry",
      "material",
      "measurement"
    ],
    None
  ]
]
COMPONENT_PAIRS=[
  [
    "fixture",
    "reference-gauge",
    [
      "geometry",
      "measurement"
    ],
    "Références dimensionnelles et incertitude à confronter.",
    "Compare dimensional references and uncertainty."
  ],
  [
    "linear-guide",
    "mount",
    [
      "geometry",
      "mechanical",
      "material"
    ],
    "Ajustements, charges et conditions de contact à documenter.",
    "Document fits, loads and contact conditions."
  ],
  [
    "bearing",
    "mount",
    [
      "geometry",
      "mechanical",
      "material"
    ],
    "Interface et sollicitations à qualifier.",
    "Qualify interface and loads."
  ],
  [
    "sensor",
    "controller",
    [
      "electrical",
      "data"
    ],
    "Comparer plages, brochage, protocole et temporalité.",
    "Compare ranges, pinout, protocol and timing."
  ],
  [
    "interface-board",
    "controller",
    [
      "geometry",
      "electrical",
      "data",
      "thermal"
    ],
    "Vérifier configuration, interfaces et environnement.",
    "Verify configuration, interfaces and environment."
  ],
  [
    "bus-interface",
    "controller",
    [
      "electrical",
      "data"
    ],
    "Vérifier couches physiques et versions de protocole.",
    "Verify physical layers and protocol versions."
  ],
  [
    "sensor",
    "enclosure",
    [
      "geometry",
      "thermal",
      "service"
    ],
    "Vérifier encombrement, environnement et accès.",
    "Verify envelope, environment and access."
  ],
  [
    "controller",
    "enclosure",
    [
      "geometry",
      "thermal",
      "service"
    ],
    "Vérifier encombrement, dissipation et remplacement.",
    "Verify envelope, heat dissipation and replacement."
  ],
  [
    "ceramic-insulator",
    "thermal-interface",
    [
      "geometry",
      "material",
      "thermal"
    ],
    "Évaluer contacts, température et propriétés mesurées.",
    "Assess contact, temperature and measured properties."
  ],
  [
    "flexible-cover",
    "enclosure",
    [
      "geometry",
      "material",
      "service"
    ],
    "Contrôler compatibilité matière et démontabilité.",
    "Check material compatibility and removability."
  ],
  [
    "surface-coupon",
    "inspection-target",
    [
      "geometry",
      "material",
      "measurement"
    ],
    "Comparer les références et méthodes de contrôle, pas supposer l'équivalence.",
    "Compare references and inspection methods, not presumed equivalence."
  ]
]

def component_library(catalog,production):
    def bilingual(fr,en):
        assert fr.strip() and en.strip()
        return dict(fr=fr,en=en)
    contracts={}; components={}
    resource_ids={r['id'] for r in production['resources']}
    for ident,fr,en,fields in INTERFACE_TYPES:
        assert ident not in contracts and len({f[0] for f in fields})==len(fields)
        contracts[ident]=dict(id=ident,title=bilingual(fr,en),fields=[dict(id=k,title=bilingual(f,e),unit=u) for k,f,e,u in fields])
    for ident,fr,en,trade,dossier,kinds,resource in COMPONENT_FAMILIES:
        assert ident not in components and len(set(kinds))==len(kinds) and set(kinds)<=set(contracts)
        assert (trade,dossier) in catalog and catalog[trade,dossier].get('sources')
        assert resource is None or resource in resource_ids
        ports=[dict(id=kind,contract=kind,values={f['id']:None for f in contracts[kind]['fields']},evidence=None,status='unspecified') for kind in kinds]
        components[ident]=dict(id=ident,title=bilingual(fr,en),reference=dict(trade=trade,dossier=dossier,route='craft/'+trade,anchor='workshop-'+dossier),production_resource=resource,interfaces=ports,manufacturer=None,part_number=None,revision=None,availability='unknown',qualification='not_validated',cad=dict(format=None,uri=None,sha256=None,license=None,unit=None,coordinate_system=None,parameters=[],status='not_supplied'))
    pairs=[]; seen=set()
    for a,b,kinds,fr,en in COMPONENT_PAIRS:
        key=tuple(sorted((a,b)))
        assert a!=b and key not in seen and a in components and b in components
        seen.add(key)
        assessments=[]
        for kind in kinds:
            pa=next(p for p in components[a]['interfaces'] if p['contract']==kind)
            pb=next(p for p in components[b]['interfaces'] if p['contract']==kind)
            # Matching field names or values alone cannot establish compatibility.
            missing=sorted(k for k in pa['values'] if pa['values'][k] is None or pb['values'][k] is None)
            assessments.append(dict(contract=kind,missing_fields=missing,status='unknown' if missing else 'requires_review',evidence=None))
        pairs.append(dict(source=a,target=b,interfaces=assessments,conditions=bilingual(fr,en),status='not_assessed',substitution_approved=False))
    return dict(version='0.1.0',contracts=list(contracts.values()),components=list(components.values()),candidate_pairs=pairs,policy=bilingual('Les familles sont des modèles documentaires, non des références commerciales qualifiées. La présence d’un contrat commun n’établit pas une compatibilité. Les valeurs et fichiers CAO manquants restent nuls. Toute substitution exige des critères, des données vérifiées et une validation adaptée.','Families are documentary models, not qualified commercial parts. Sharing a contract does not establish compatibility. Missing values and CAD files remain null. Substitution requires criteria, verified data and appropriate validation.'))

def render_components(l,data,local,d):
    fr=l=='fr'; lib=data['component_library']; contracts={x['id']:x for x in lib['contracts']}; components={x['id']:x for x in lib['components']}
    def label(x):
        return h(x['title'][l])
    schemas=[]
    for contract in contracts.values():
        fields=' · '.join(label(f)+(' ['+h(f['unit'])+']' if f['unit'] else '') for f in contract['fields'])
        schemas.append(f'<article class="card"><h3>{label(contract)}</h3><p>{fields}</p></article>')
    rows=[]
    for part in components.values():
        ref=part['reference']; href=h(local(d,l+'/'+ref['route'])+'#'+ref['anchor'])
        ports=' · '.join(label(contracts[p['contract']]) for p in part['interfaces'])
        rows.append(f'<article class="discovery-record" id="component-{h(part["id"])}"><h3><a href="{href}">{label(part)}</a></h3><p>{ports}</p><p class="muted">{"Référence réelle, CAO, disponibilité et qualification non établies" if fr else "Actual part reference, CAD, availability and qualification not established"}</p></article>')
    pairs=[]
    for p in lib['candidate_pairs']:
        a=components[p['source']]; b=components[p['target']]
        checks=' · '.join(label(contracts[x['contract']])+' ('+str(len(x['missing_fields']))+(' champs inconnus' if fr else ' unknown fields')+')' for x in p['interfaces'])
        pairs.append(f'<article class="discovery-record"><h3><a href="#component-{h(a["id"])}">{label(a)}</a> ↔ <a href="#component-{h(b["id"])}">{label(b)}</a></h3><p>{checks}</p><p>{h(p["conditions"][l])}</p><p class="muted">{"Compatibilité non évaluée" if fr else "Compatibility not assessed"}</p></article>')
    return f'<section class="section"><h2>{"Bibliothèque de composants" if fr else "Component library"}</h2><p>{h(lib["policy"][l])}</p><h3>{"Contrats d’interface" if fr else "Interface contracts"}</h3><div class="grid">{"".join(schemas)}</div><h3>{"Familles de composants" if fr else "Component families"}</h3>{"".join(rows)}<h3>{"Associations candidates" if fr else "Candidate pairings"}</h3>{"".join(pairs)}</section>'


# Campaign V: model registry and executable synthetic numerical verification.
SIMULATION_MODELS=[
  [
    "solid",
    "Mécanique des solides",
    "Solid mechanics",
    "leatherwork",
    "leather-finite-elements",
    [
      "linear-guide",
      "mount"
    ],
    "Équilibre, loi constitutive et conditions aux limites.",
    "Equilibrium, constitutive law and boundary conditions.",
    "Déplacements, déformations, réactions.",
    "Displacements, strains, reactions.",
    "Essais indépendants et convergence du maillage.",
    "Independent tests and mesh convergence."
  ],
  [
    "heat",
    "Transfert thermique",
    "Heat transfer",
    "glass-ceramics",
    "glass-ceramics-thermal-transfer",
    [
      "thermal-interface",
      "ceramic-insulator"
    ],
    "Conduction, convection et rayonnement selon les hypothèses.",
    "Conduction, convection and radiation subject to assumptions.",
    "Température et flux thermique.",
    "Temperature and heat flux.",
    "Mesures de température et bilan énergétique.",
    "Temperature measurements and energy balance."
  ],
  [
    "fluid",
    "Mécanique des fluides",
    "Fluid mechanics",
    "automata-robotics",
    "fluid-dynamics",
    [],
    "Conservation de masse et de quantité de mouvement.",
    "Mass and momentum conservation.",
    "Pression, débit, vitesse.",
    "Pressure, flow rate, velocity.",
    "Mesures de débit et pression; régime et maillage.",
    "Flow and pressure measurements; regime and mesh."
  ],
  [
    "em",
    "Électromagnétisme",
    "Electromagnetism",
    "electrical-electronics",
    "electrical-electronics-fields",
    [
      "interface-board"
    ],
    "Équations de Maxwell et approximation adaptée au régime.",
    "Maxwell equations and regime-appropriate approximation.",
    "Champs et grandeurs électriques.",
    "Fields and electrical quantities.",
    "Conditions aux limites, conservation et mesures de référence.",
    "Boundary conditions, conservation and reference measurements."
  ],
  [
    "circuits",
    "Circuits et signaux",
    "Circuits and signals",
    "electrical-electronics",
    "electrical-electronics-viii-simulation",
    [
      "sensor",
      "controller",
      "interface-board"
    ],
    "Lois de Kirchhoff et modèles de composants.",
    "Kirchhoff laws and component models.",
    "Tension, courant et réponse temporelle.",
    "Voltage, current and time response.",
    "Comparaison à une solution analytique et au banc de mesure.",
    "Compare analytical solution and measurement bench."
  ],
  [
    "robot",
    "Cinématique et dynamique robotique",
    "Robot kinematics and dynamics",
    "automata-robotics",
    "kinematic-inverse",
    [
      "linear-guide",
      "bearing"
    ],
    "Contraintes cinématiques, référentiels et dynamique selon le modèle.",
    "Kinematic constraints, frames and model-dependent dynamics.",
    "Position, trajectoire et erreur.",
    "Position, trajectory and error.",
    "Références indépendantes et mesures répétées.",
    "Independent references and repeated measurements."
  ],
  [
    "constitutive",
    "Comportement des matériaux",
    "Material constitutive behavior",
    "glass-ceramics",
    "glass-ceramics-thermal-fatigue",
    [
      "ceramic-insulator",
      "surface-coupon"
    ],
    "Propriétés dépendantes de la matière, du temps et de la température.",
    "Material-, time- and temperature-dependent properties.",
    "Déformation et évolution des propriétés.",
    "Strain and property evolution.",
    "Éprouvettes, historique et domaine de validité.",
    "Specimens, history and validity domain."
  ],
  [
    "numerical",
    "Convergence et incertitude numériques",
    "Numerical convergence and uncertainty",
    "sculpture",
    "sculpture-simulation-validation",
    [],
    "Discrétisation, erreur et sensibilité aux hypothèses.",
    "Discretization, error and assumption sensitivity.",
    "Résidus, variation avec résolution et écarts.",
    "Residuals, resolution variation and discrepancies.",
    "Raffinement, solutions de référence et reproductibilité.",
    "Refinement, reference solutions and reproducibility."
  ],
  [
    "twin",
    "Jumeau numérique instrumenté",
    "Instrumented digital twin",
    "electrical-electronics",
    "electrical-electronics-viii-sensors",
    [
      "sensor",
      "controller"
    ],
    "Association d'un modèle à des observations datées et identifiées.",
    "Link a model to dated, identified observations.",
    "Écart modèle-mesure et état estimé.",
    "Model-observation discrepancy and estimated state.",
    "Synchronisation, étalonnage et données indépendantes.",
    "Synchronization, calibration and independent data."
  ],
  [
    "validation",
    "Validation expérimentale",
    "Experimental validation",
    "precision-machining",
    "precision-machining-error-budget",
    [
      "fixture",
      "reference-gauge"
    ],
    "Budget d'erreur, protocole, répétabilité et critères préalables.",
    "Error budget, protocol, repeatability and prior criteria.",
    "Écarts et incertitudes.",
    "Discrepancies and uncertainties.",
    "Préenregistrer critères et mesurer indépendamment.",
    "Pre-register criteria and measure independently."
  ]
]

def numerical_benchmarks():
    import math
    # Three dimensionless, synthetic decay problems with known exact solutions.
    # No measured parameters, hardware settings or claims of physical validation.
    specs=[
        ('thermal-decay','heat',1.0,1.0),
        ('rc-decay','circuits',2.0,1.0),
        ('relaxation-decay','solid',0.5,1.0),
    ]
    results=[]
    for ident,model,k,t in specs:
        exact=math.exp(-k*t)
        runs=[]
        for n in (10,20,40,80):
            dt=t/n; x=1.0
            for _ in range(n):
                x-=dt*k*x
            runs.append(dict(steps=n,dt=dt,result=x,absolute_error=abs(x-exact)))
        errors=[r['absolute_error'] for r in runs]
        assert all(math.isfinite(e) and e>0 for e in errors)
        assert all(a>b for a,b in zip(errors,errors[1:])),ident
        orders=[math.log(a/b,2) for a,b in zip(errors,errors[1:])]
        assert 0.9<orders[-1]<1.1 and errors[-1]<0.004,(ident,orders,errors)
        results.append(dict(id=ident,model=model,method='forward_euler',equation='dx/dt=-k*x; x(0)=1',parameters=dict(k=k,t_end=t,unit='dimensionless'),reference=exact,runs=runs,observed_orders=orders,status='synthetic_verification_passed',physical_validation='not_performed'))
    return results

def simulation_registry(catalog,library):
    components={p['id'] for p in library['components']}
    models=[]; ids=set()
    def bi(fr,en):
        assert fr.strip() and en.strip()
        return dict(fr=fr,en=en)
    for ident,fr,en,t,d,parts,e_f,e_e,o_f,o_e,v_f,v_e in SIMULATION_MODELS:
        assert ident not in ids and (t,d) in catalog and catalog[t,d].get('sources')
        assert set(parts)<=components
        ids.add(ident)
        models.append(dict(id=ident,title=bi(fr,en),reference=dict(trade=t,dossier=d,route='craft/'+t,anchor='workshop-'+d),components=parts,governing_model=bi(e_f,e_e),observables=bi(o_f,o_e),validation_plan=bi(v_f,v_e),geometry=None,material_parameters=None,initial_conditions=None,boundary_conditions=None,solver=None,solver_version=None,discretization=None,measurement_dataset=None,uncertainty=None,acceptance_criteria=None,physical_validation='not_performed',status='documentary_model_plan'))
    benchmarks=numerical_benchmarks()
    assert all(b['model'] in ids for b in benchmarks)
    return dict(version='0.1.0',models=models,benchmarks=benchmarks,policy=bi('Les modèles sont des plans documentaires. Les trois tests numériques sont des problèmes synthétiques sans dimension, résolus par le même schéma d’Euler explicite et comparés à une solution analytique. Ils ne constituent ni une simulation multiphysique couplée ni une validation physique.','Models are documentary plans. The three numerical tests are dimensionless synthetic problems using the same forward Euler scheme and an analytical reference. They are neither coupled multiphysics simulations nor physical validation.'))

def render_simulation(l,data,local,d):
    fr=l=='fr'; registry=data['simulation_registry']; rows=[]
    for m in registry['models']:
        ref=m['reference']; href=h(local(d,l+'/'+ref['route'])+'#'+ref['anchor'])
        rows.append(f'<article class="discovery-record" id="model-{h(m["id"])}"><h3><a href="{href}">{h(m["title"][l])}</a></h3><p>{h(m["governing_model"][l])}</p><p><strong>{"Observables" if fr else "Observables"}:</strong> {h(m["observables"][l])}</p><p><strong>{"Validation prévue" if fr else "Planned validation"}:</strong> {h(m["validation_plan"][l])}</p><p class="muted">{"Modèle documentaire; paramètres et validation physique non fournis" if fr else "Documentary model; parameters and physical validation not supplied"}</p></article>')
    cases=[]
    for b in registry['benchmarks']:
        r=b['runs'][-1]
        cases.append(f'<article class="card"><h3>{h(b["id"])}</h3><p>Euler · {r["steps"]} {"pas" if fr else "steps"}</p><p>{"Erreur absolue" if fr else "Absolute error"}: {r["absolute_error"]:.6g}</p><p>{"Ordre observé" if fr else "Observed order"}: {b["observed_orders"][-1]:.4f}</p><p>{"Test synthétique réussi" if fr else "Synthetic test passed"}</p></article>')
    return f'<section class="section"><h2>{"Simulation et validation" if fr else "Simulation and validation"}</h2><p>{h(registry["policy"][l])}</p>{"".join(rows)}<h3>{"Vérification numérique synthétique" if fr else "Synthetic numerical verification"}</h3><div class="grid">{"".join(cases)}</div></section>'


# Campaign VI: design methods and a reproducible synthetic Pareto benchmark.
DESIGN_METHODS=[
  [
    "parametric",
    "Conception paramétrique",
    "Parametric design",
    "leatherwork",
    "parametric-leather-patterns",
    [
      "solid"
    ],
    "Variables géométriques, unités, domaine admissible et contraintes.",
    "Geometric variables, units, admissible domain and constraints."
  ],
  [
    "topology",
    "Optimisation topologique",
    "Topology optimization",
    "jewellery",
    "topology-generative",
    [
      "solid",
      "numerical"
    ],
    "Fonction objectif, contraintes physiques, discrétisation et fabricabilité.",
    "Objective, physical constraints, discretization and manufacturability."
  ],
  [
    "evolutionary",
    "Algorithmes évolutionnaires",
    "Evolutionary algorithms",
    "electrical-electronics",
    "electrical-electronics-viii-simulation",
    [
      "numerical"
    ],
    "Population, opérateurs, budget de calcul et reproductibilité.",
    "Population, operators, compute budget and reproducibility."
  ],
  [
    "bayesian",
    "Optimisation bayésienne",
    "Bayesian optimization",
    "electrical-electronics",
    "electrical-electronics-viii-simulation",
    [
      "numerical",
      "validation"
    ],
    "Modèle de substitution, incertitude et sélection des évaluations.",
    "Surrogate model, uncertainty and selection of evaluations."
  ],
  [
    "pareto",
    "Optimisation multicritère et Pareto",
    "Multiobjective and Pareto optimization",
    "sculpture",
    "sculpture-generative-topology",
    [
      "solid",
      "numerical"
    ],
    "Objectifs distincts, dominance et compromis explicites.",
    "Separate objectives, dominance and explicit trade-offs."
  ],
  [
    "constraints",
    "Satisfaction de contraintes",
    "Constraint satisfaction",
    "precision-machining",
    "precision-machining-tolerance-stack",
    [
      "validation"
    ],
    "Contraintes dures séparées des préférences; données inconnues non validées.",
    "Hard constraints separate from preferences; unknown data not validated."
  ],
  [
    "biomimetic",
    "Biomimétisme fonctionnel",
    "Functional biomimetics",
    "leatherwork",
    "biomimetic-generative-design",
    [
      "solid",
      "constitutive"
    ],
    "Abstraction du mécanisme, comparaison et essais indépendants.",
    "Mechanism abstraction, comparison and independent tests."
  ],
  [
    "metamaterials",
    "Métamatériaux et structures cellulaires",
    "Metamaterials and cellular structures",
    "glass-ceramics",
    "glass-ceramics-mechanical-metamaterials",
    [
      "solid",
      "constitutive"
    ],
    "Propriétés effectives, échelle, fabricabilité et qualification.",
    "Effective properties, scale, manufacturability and qualification."
  ],
  [
    "codesign",
    "Co-optimisation morphologie–commande",
    "Morphology and control co-design",
    "automata-robotics",
    "soft-codesign",
    [
      "robot",
      "solid"
    ],
    "Variables mécaniques et de commande évaluées conjointement.",
    "Mechanical and control variables evaluated jointly."
  ],
  [
    "inverse",
    "Conception inverse de surfaces",
    "Inverse surface design",
    "engraving",
    "inverse-generative-surface-design",
    [
      "constitutive",
      "numerical"
    ],
    "Propriété cible, modèle direct, contraintes et vérification expérimentale.",
    "Target property, forward model, constraints and experimental verification."
  ]
]

def pareto_dominates(a,b):
    # All objectives are minimized; equal objective vectors do not dominate.
    assert len(a)==len(b) and a
    return all(x<=y for x,y in zip(a,b)) and any(x<y for x,y in zip(a,b))

def design_benchmark():
    # Abstract integer allocation exercise, not a physical acquisition model.
    # Both objectives and budget are synthetic scores without physical units.
    rows=[]
    for n in (4,8,12,16,20,24):
        for g in (1,2,3,4,6,8):
            violations=[]
            if n%g:violations.append('divisibility')
            if n+3*g>40:violations.append('budget')
            scores=[n+2*g,240//n+24//g]
            rows.append(dict(id=f'n{n}-g{g}',variables=dict(n=n,g=g),budget=n+3*g,objectives=scores,violations=violations,feasible=not violations))
    feasible=[r for r in rows if r['feasible']]
    front=sorted((r for r in feasible if not any(pareto_dominates(q['objectives'],r['objectives']) for q in feasible)),key=lambda r:(r['objectives'],r['variables']['n'],r['variables']['g']))
    assert len(rows)==36 and feasible and front
    assert not pareto_dominates([1,2],[1,2])
    assert pareto_dominates([1,2],[1,3]) and not pareto_dominates([1,3],[2,2])
    # Independent two-dimensional sweep verifies the exhaustive dominance filter.
    best=None; sweep=[]
    for x in sorted({r['objectives'][0] for r in feasible}):
        group=[r for r in feasible if r['objectives'][0]==x]
        low=min(r['objectives'][1] for r in group)
        if best is None or low<best:
            sweep.extend(r['id'] for r in group if r['objectives'][1]==low)
            best=low
    assert set(sweep)=={r['id'] for r in front}
    assert all(r['feasible'] for r in front)
    return dict(id='synthetic-allocation',method='exhaustive_discrete_search',variables={'n':[4,8,12,16,20,24],'g':[1,2,3,4,6,8]},constraints=['n modulo g = 0','n + 3*g <= 40'],objective_definitions=['n + 2*g','240/n + 24/g'],objective_direction='minimize',units='dimensionless_synthetic_scores',candidates=rows,feasible_count=len(feasible),rejected_count=len(rows)-len(feasible),pareto_ids=[r['id'] for r in front],front=front,status='synthetic_verification_passed',physical_validation='not_performed')

def design_registry(catalog,simulation):
    models={m['id'] for m in simulation['models']}
    methods=[]; seen=set()
    for ident,fr,en,t,d,refs,df,de in DESIGN_METHODS:
        assert ident not in seen and (t,d) in catalog and catalog[t,d].get('sources')
        assert set(refs)<=models and fr.strip() and en.strip() and df.strip() and de.strip()
        seen.add(ident)
        methods.append(dict(id=ident,title={'fr':fr,'en':en},reference=dict(trade=t,dossier=d,route='craft/'+t,anchor='workshop-'+d),simulation_models=refs,description={'fr':df,'en':de},status='documentary_method',physical_validation='not_performed'))
    return dict(version='0.1.0',methods=methods,benchmark=design_benchmark(),policy={'fr':'Le banc utilise des scores entiers synthétiques et une recherche exhaustive. Les autres méthodes restent documentaires. Une solution non dominée ne démontre ni fabricabilité ni performance réelle. Les contraintes inconnues ne sont pas déclarées satisfaites.','en':'The benchmark uses synthetic integer scores and exhaustive search. Other methods remain documentary. Nondominance establishes neither manufacturability nor actual performance. Unknown constraints are not declared satisfied.'})

def render_design(l,data,local,d):
    fr=l=='fr'; registry=data['design_registry']; b=registry['benchmark']; rows=[]
    for m in registry['methods']:
        ref=m['reference']; href=h(local(d,l+'/'+ref['route'])+'#'+ref['anchor'])
        rows.append(f'<article class="discovery-record"><h3><a href="{href}">{h(m["title"][l])}</a></h3><p>{h(m["description"][l])}</p><p class="muted">{"Méthode documentée" if fr else "Documented method"}</p></article>')
    cells=''.join(f'<tr><td>{r["variables"]["n"]}</td><td>{r["variables"]["g"]}</td><td>{r["objectives"][0]}</td><td>{r["objectives"][1]}</td><td>{r["budget"]}</td></tr>' for r in b['front'])
    table=f'<table><thead><tr><th>n</th><th>g</th><th>F1</th><th>F2</th><th>{"Budget" if fr else "Budget"}</th></tr></thead><tbody>{cells}</tbody></table>'
    return f'<section class="section"><h2>{"Conception générative" if fr else "Generative design"}</h2><p>{h(registry["policy"][l])}</p>{"".join(rows)}<h3>{"Banc synthétique de Pareto" if fr else "Synthetic Pareto benchmark"}</h3><p>{len(b["candidates"])} {"configurations" if fr else "configurations"} · {b["feasible_count"]} {"admissibles" if fr else "feasible"} · {len(b["front"])} {"non dominées" if fr else "nondominated"}</p><p>F1 = n + 2g; F2 = 240/n + 24/g; n + 3g ≤ 40.</p>{table}</section>'


# Campaign VII: industrial planning registry and bounded, synthetic scheduling benchmark.
INDUSTRIAL_AXES=[
  [
    "procurement",
    "Approvisionnement et qualification des fournisseurs",
    "Procurement and supplier qualification",
    "metalwork",
    "civil-steel-supply",
    "Identifier provenance, spécification, délai, qualification et alternatives; ne pas confondre catalogue et stock.",
    "Identify provenance, specification, lead time, qualification and alternatives; distinguish catalogue from inventory."
  ],
  [
    "inventory",
    "Stocks, lots et consommation",
    "Inventory, batches and consumption",
    "electrical-electronics",
    "electrical-electronics-viii-traceability",
    "Séparer quantité physique, quantité réservée, état qualité et réception prévue.",
    "Separate physical quantity, reserved quantity, quality status and planned receipts."
  ],
  [
    "planning",
    "Planification et capacité productive",
    "Planning and production capacity",
    "electrical-electronics",
    "electrical-electronics-viii-scale",
    "Décrire ressources limitées, précédences, calendriers, durées et incertitudes.",
    "Describe limited resources, precedence, calendars, durations and uncertainties."
  ],
  [
    "automation",
    "Robotisation et contrôle des opérations",
    "Robotics and operation control",
    "electrical-electronics",
    "electrical-electronics-viii-production",
    "Documenter interfaces, état machine, supervision, contrôle et validation avant déploiement.",
    "Document interfaces, machine state, supervision, inspection and validation before deployment."
  ],
  [
    "energy",
    "Disponibilité et budget énergétique",
    "Energy availability and budget",
    "glass-ceramics",
    "glass-ceramics-supply-dependencies",
    "Distinguer puissance disponible, énergie totale, profils temporels et mesures.",
    "Distinguish available power, total energy, time profiles and measurements."
  ],
  [
    "maintenance",
    "Maintenance et disponibilité machine",
    "Maintenance and equipment availability",
    "glass-ceramics",
    "glass-ceramics-predictive-maintenance",
    "Représenter indisponibilité, intervention, pièces de remplacement et contrôle après maintenance.",
    "Represent downtime, intervention, spare parts and post-maintenance verification."
  ],
  [
    "economics",
    "Coûts, financement et industrialisation",
    "Costs, funding and industrialization",
    "metalwork",
    "workshop-economics",
    "Séparer coûts fixes et variables, investissements, fonds de roulement et hypothèses; prévoir une analyse de sensibilité.",
    "Separate fixed and variable costs, capital expenditure, working capital and assumptions; plan sensitivity analysis."
  ],
  [
    "quality",
    "Qualité et traçabilité",
    "Quality and traceability",
    "glass-ceramics",
    "glass-ceramics-automated-quality",
    "Associer lot, configuration, critères de réception, mesures et décision de conformité.",
    "Associate batch, configuration, acceptance criteria, measurements and conformity decision."
  ],
  [
    "logistics",
    "Logistique et dépendances externes",
    "Logistics and external dependencies",
    "jewellery",
    "industry-network",
    "Modéliser délais, transport, sous-traitance, qualification et alternatives sans supposer disponibilité.",
    "Model lead times, transport, outsourcing, qualification and alternatives without assuming availability."
  ],
  [
    "resilience",
    "Réemploi et continuité productive",
    "Reuse and production continuity",
    "electrical-electronics",
    "electrical-electronics-viii-circularity",
    "Distinguer récupération possible, réemploi qualifié, déchets et dépendance résiduelle.",
    "Distinguish possible recovery, qualified reuse, waste and residual dependency."
  ],
  [
    "obsolescence",
    "Obsolescence et substitutions",
    "Obsolescence and substitution",
    "electrical-electronics",
    "electrical-electronics-viii-obsolescence",
    "Suivre références, révisions et risque d'arrêt; soumettre chaque remplacement aux contrats d'interface.",
    "Track references, revisions and discontinuation risk; evaluate replacements against interface contracts."
  ]
]
INDUSTRIAL_JOBS=[
  [
    "prepare-a",
    "prep",
    2,
    2,
    2,
    3,
    []
  ],
  [
    "prepare-b",
    "prep",
    3,
    2,
    3,
    4,
    []
  ],
  [
    "inspect-a",
    "test",
    2,
    0,
    2,
    2,
    [
      "prepare-a"
    ]
  ],
  [
    "inspect-b",
    "test",
    2,
    0,
    2,
    2,
    [
      "prepare-b"
    ]
  ],
  [
    "review",
    "test",
    1,
    0,
    1,
    1,
    [
      "inspect-a",
      "inspect-b"
    ]
  ]
]
INDUSTRIAL_SCENARIOS=[
  [
    "nominal",
    3,
    2,
    10,
    12
  ],
  [
    "delayed",
    6,
    2,
    10,
    12
  ],
  [
    "shortage",
    3,
    1,
    10,
    12
  ],
  [
    "energy-limit",
    3,
    2,
    9,
    12
  ]
]

def industrial_benchmark():
    # Abstract workshop preparation/inspection jobs. All time, stock, energy and
    # cost quantities are integer synthetic units, not operating specifications.
    horizon=14
    windows={'prep':[(4,5)],'test':[(6,7)]}
    initial_stock=2
    jobs=INDUSTRIAL_JOBS
    total_energy=sum(j[4] for j in jobs)
    total_cost=sum(j[5] for j in jobs)
    def overlaps(a,b,c,d):
        return a<d and c<b
    def solve(scenario):
        sid,arrival,quantity,energy_limit,cost_limit=scenario
        count=0; best=None; best_key=None
        def search(schedule):
            nonlocal count,best,best_key
            if len(schedule)==len(jobs):
                count+=1
                key=(max(r['end'] for r in schedule),sum(r['start'] for r in schedule),tuple(r['start'] for r in schedule))
                if best_key is None or key<best_key:
                    best_key=key; best=list(schedule)
                return
            ident,machine,duration,stock,energy,cost,parents=jobs[len(schedule)]
            by_id={r['id']:r for r in schedule}
            earliest=max([0]+[by_id[p]['end'] for p in parents])
            for start in range(earliest,horizon-duration+1):
                end=start+duration
                if any(overlaps(start,end,a,b) for a,b in windows[machine]):continue
                if any(r['machine']==machine and overlaps(start,end,r['start'],r['end']) for r in schedule):continue
                next_schedule=schedule+[dict(id=ident,machine=machine,start=start,end=end,stock=stock)]
                if any(sum(r['stock'] for r in next_schedule if r['start']<=x['start'])>initial_stock+(quantity if x['start']>=arrival else 0) for x in next_schedule):continue
                search(next_schedule)
        if total_energy<=energy_limit and total_cost<=cost_limit:
            search([])
        # Independent time-slot validation of the selected schedule.
        if best is not None:
            by_id={r['id']:r for r in best}
            assert len(by_id)==len(jobs)
            for ident,machine,duration,stock,energy,cost,parents in jobs:
                r=by_id[ident]
                assert r['machine']==machine and r['stock']==stock and r['end']-r['start']==duration
                assert 0<=r['start']<r['end']<=horizon
                assert all(by_id[p]['end']<=r['start'] for p in parents)
            for tick in range(horizon+1):
                for machine,maintenance in windows.items():
                    active=sum(r['machine']==machine and r['start']<=tick<r['end'] for r in best)
                    assert active<=1 and not (active and any(a<=tick<b for a,b in maintenance))
                remaining=initial_stock+(quantity if tick>=arrival else 0)-sum(r['stock'] for r in best if r['start']<=tick)
                assert remaining>=0
            assert total_energy<=energy_limit and total_cost<=cost_limit
        return dict(id=sid,receipt_time=arrival,receipt_quantity=quantity,energy_budget=energy_limit,cost_budget=cost_limit,required_energy=total_energy,required_cost=total_cost,feasible_schedules=count,makespan=best_key[0] if best_key is not None else None,schedule=best,status='feasible_within_model' if best is not None else 'infeasible_within_model')
    results=[solve(s) for s in INDUSTRIAL_SCENARIOS]
    assert results[0]['feasible_schedules']>0 and results[1]['feasible_schedules']>0
    assert results[1]['makespan']>=results[0]['makespan']
    assert results[2]['feasible_schedules']==0 and results[3]['feasible_schedules']==0
    return dict(id='bounded-workshop-scheduling',method='exhaustive_integer_start_time_search',units='synthetic_integer_units',horizon=horizon,initial_stock=initial_stock,machine_capacity={'prep':1,'test':1},maintenance=windows,jobs=[dict(id=i,machine=m,duration=d,stock=s,energy=e,cost=c,predecessors=p) for i,m,d,s,e,c,p in jobs],results=results,status='synthetic_verification_passed',physical_validation='not_performed')

def industrial_registry(catalog,production,library):
    rows=[]; seen=set()
    for ident,fr,en,t,d,df,de in INDUSTRIAL_AXES:
        assert ident not in seen and (t,d) in catalog and catalog[t,d].get('sources')
        assert fr.strip() and en.strip() and df.strip() and de.strip()
        seen.add(ident)
        rows.append(dict(id=ident,title={'fr':fr,'en':en},reference=dict(trade=t,dossier=d,route='craft/'+t,anchor='workshop-'+d),description={'fr':df,'en':de},status='documentary_plan'))
    inventory=[dict(resource=r['id'],unit=r['unit'],physical_quantity=None,reserved_quantity=None,available_quantity=None,lot=None,location=None,quality_status='unknown',supplier=None,lead_time=None,receipt_date=None,unit_cost=None,currency=None,status='unknown') for r in production['resources']]
    equipment=[dict(component=p['id'],availability='unknown',capacity=None,calendar=None,maintenance_plan=None,qualification='not_validated') for p in library['components']]
    return dict(version='0.1.0',axes=rows,inventory=inventory,equipment_candidates=equipment,finance=dict(currency=None,fixed_cost=None,variable_cost=None,capital_expenditure=None,working_capital=None,funding_status='unknown',revenue=None),benchmark=industrial_benchmark(),policy={'fr':'L’inventaire et les capacités réels restent inconnus. Le banc d’ordonnancement est exhaustif sur un horizon discret fini et des valeurs synthétiques; il ne représente ni un atelier réel ni un devis. Aucune commande, acquisition, transaction ou commande machine n’est déclenchée.','en':'Actual inventory and capacities remain unknown. The scheduling benchmark is exhaustive over a finite discrete horizon with synthetic values; it represents neither a real workshop nor a quotation. No purchase, acquisition, transaction or machine control is triggered.'})

def render_industrial(l,data,local,d):
    fr=l=='fr'; registry=data['industrial_registry']; b=registry['benchmark']; rows=[]
    for a in registry['axes']:
        ref=a['reference']; href=h(local(d,l+'/'+ref['route'])+'#'+ref['anchor'])
        rows.append(f'<article class="discovery-record"><h3><a href="{href}">{h(a["title"][l])}</a></h3><p>{h(a["description"][l])}</p></article>')
    labels={'nominal':('Nominal','Nominal'),'delayed':('Livraison retardée','Delayed delivery'),'shortage':('Stock insuffisant','Insufficient stock'),'energy-limit':('Budget énergétique insuffisant','Insufficient energy budget')}
    cells=[]
    for r in b['results']:
        label=labels[r['id']][0 if fr else 1]
        duration=str(r['makespan']) if r['makespan'] is not None else '—'
        cells.append(f'<tr><td>{h(label)}</td><td>{r["feasible_schedules"]}</td><td>{duration}</td></tr>')
    table=f'<table><thead><tr><th>{"Scénario" if fr else "Scenario"}</th><th>{"Plans admissibles" if fr else "Feasible plans"}</th><th>{"Durée minimale" if fr else "Minimum makespan"}</th></tr></thead><tbody>{"".join(cells)}</tbody></table>'
    return f'<section class="section"><h2>{"Industrialisation et continuité productive" if fr else "Industrialization and production continuity"}</h2><p>{h(registry["policy"][l])}</p>{"".join(rows)}<p>{len(registry["inventory"])} {"fiches de stock" if fr else "inventory records"} · {len(registry["equipment_candidates"])} {"familles de ressources candidates" if fr else "candidate resource families"}</p><h3>{"Banc synthétique d’ordonnancement" if fr else "Synthetic scheduling benchmark"}</h3>{table}</section>'


# Campaign VIII: documentary integration and synthetic orchestration.
INTEGRATED_DEMONSTRATORS=[
  [
    "instrumented-workshop",
    "Atelier instrumenté",
    "Instrumented workshop",
    [
      "sensors",
      "measurement-units"
    ],
    [
      "process:acquire-sensor",
      "process:inspect-dimension"
    ],
    [
      "fixture-program",
      "station-program"
    ],
    [
      "sensor",
      "controller",
      "reference-gauge"
    ],
    [
      "twin",
      "validation"
    ],
    [
      "constraints"
    ],
    [
      "quality",
      "maintenance"
    ]
  ],
  [
    "repairable-station",
    "Station modulaire réparable",
    "Repairable modular station",
    [
      "electronics-maintenance",
      "test-bench"
    ],
    [
      "process:acquire-sensor"
    ],
    [
      "station-program"
    ],
    [
      "sensor",
      "controller",
      "enclosure",
      "interface-board"
    ],
    [
      "circuits",
      "validation"
    ],
    [
      "constraints",
      "pareto"
    ],
    [
      "maintenance",
      "obsolescence"
    ]
  ],
  [
    "multiphysics-bench",
    "Banc de comparaison multiphysique",
    "Multiphysics comparison bench",
    [
      "thermal-transfer",
      "ceramic-classification"
    ],
    [
      "process:form-ceramic"
    ],
    [
      "ceramic-program"
    ],
    [
      "ceramic-insulator",
      "thermal-interface"
    ],
    [
      "heat",
      "constitutive",
      "numerical"
    ],
    [
      "parametric",
      "metamaterials"
    ],
    [
      "energy",
      "quality"
    ]
  ],
  [
    "virtual-cell",
    "Cellule robotisée virtuelle",
    "Virtual robotic cell",
    [
      "robot-calibration",
      "dimensional-measurement"
    ],
    [
      "process:calibrate-robot"
    ],
    [
      "fixture-program"
    ],
    [
      "linear-guide",
      "bearing",
      "mount"
    ],
    [
      "robot",
      "solid"
    ],
    [
      "codesign"
    ],
    [
      "automation",
      "planning"
    ]
  ],
  [
    "resource-manager",
    "Gestionnaire de ressources",
    "Resource manager",
    [
      "material-characterisation",
      "material-naming"
    ],
    [
      "process:identify-metal"
    ],
    [
      "fixture-program",
      "ceramic-program"
    ],
    [
      "fixture",
      "ceramic-insulator"
    ],
    [
      "validation"
    ],
    [
      "constraints"
    ],
    [
      "procurement",
      "inventory",
      "resilience"
    ]
  ],
  [
    "production-planner",
    "Planificateur industriel",
    "Industrial planner",
    [
      "dimensional-measurement",
      "test-bench"
    ],
    [
      "process:inspect-dimension"
    ],
    [
      "fixture-program",
      "station-program",
      "ceramic-program"
    ],
    [
      "fixture",
      "reference-gauge"
    ],
    [
      "numerical",
      "validation"
    ],
    [
      "pareto",
      "constraints"
    ],
    [
      "planning",
      "logistics",
      "economics"
    ]
  ],
  [
    "generative-loop",
    "Boucle de conception générative",
    "Generative design loop",
    [
      "shape-model",
      "tolerance"
    ],
    [
      "process:inspect-dimension"
    ],
    [
      "fixture-program"
    ],
    [
      "fixture",
      "mount"
    ],
    [
      "solid",
      "numerical",
      "validation"
    ],
    [
      "parametric",
      "topology",
      "pareto"
    ],
    [
      "quality",
      "planning"
    ]
  ],
  [
    "unified-architecture",
    "Architecture unifiée Lux Ferox",
    "Unified Lux Ferox architecture",
    [
      "material-characterisation",
      "sensors",
      "thermal-transfer",
      "dimensional-measurement"
    ],
    [
      "process:identify-metal",
      "process:acquire-sensor",
      "process:form-ceramic"
    ],
    [
      "fixture-program",
      "station-program",
      "ceramic-program"
    ],
    [
      "fixture",
      "sensor",
      "controller",
      "ceramic-insulator"
    ],
    [
      "heat",
      "circuits",
      "twin",
      "validation"
    ],
    [
      "pareto",
      "constraints"
    ],
    [
      "procurement",
      "inventory",
      "energy",
      "planning",
      "quality",
      "maintenance"
    ]
  ]
]

def integration_decision(gates):
    if any(v=='failed' for v in gates.values()):
        return 'blocked'
    if any(v!='passed' for v in gates.values()):
        return 'evidence_required'
    return 'review_required'

def integration_registry(competencies,physical,production,library,simulation,design,industrial):
    indexes={
        'competencies':{x['id'] for x in competencies},
        'physical_processes':{x['id'] for x in physical['nodes'] if x['kind']=='process'},
        'production_programs':{x['id'] for x in production['programs']},
        'components':{x['id'] for x in library['components']},
        'simulation_models':{x['id'] for x in simulation['models']},
        'design_methods':{x['id'] for x in design['methods']},
        'industrial_axes':{x['id'] for x in industrial['axes']},
    }
    demos=[]; seen=set()
    for ident,fr,en,*groups in INTEGRATED_DEMONSTRATORS:
        assert ident not in seen and fr.strip() and en.strip()
        assert len(groups)==len(indexes)
        seen.add(ident)
        links=dict(zip(indexes,groups))
        for key,refs in links.items():
            assert refs and len(refs)==len(set(refs)) and set(refs)<=indexes[key],(ident,key,refs)
        gates=dict(documentary_traceability='passed',verified_specification='unknown',qualified_interfaces='unknown',physical_inventory='unknown',validated_model='unknown',experimental_evidence='unknown',regulatory_review='unknown',operational_approval='unknown')
        demos.append(dict(id=ident,title={'fr':fr,'en':en},links=links,gates=gates,decision=integration_decision(gates),status='documentary_integration',physical_validation='not_performed'))
    bench=simulation['benchmarks']
    pareto=design['benchmark']['front']
    schedules={r['id']:r for r in industrial['benchmark']['results']}
    cases=[
        ('baseline','nominal',24,32,0.004),
        ('delayed','delayed',24,32,0.004),
        ('stock-shortage','shortage',24,32,0.004),
        ('energy-shortage','energy-limit',24,32,0.004),
        ('incompatible-objectives','nominal',6,16,0.004),
        ('verification-threshold','nominal',24,32,0.0001),
        ('missing-criterion','nominal',24,32,None),
    ]
    results=[]
    for ident,scenario,max_f1,max_f2,max_error in cases:
        candidates=[r for r in pareto if r['objectives'][0]<=max_f1 and r['objectives'][1]<=max_f2]
        selected=min(candidates,key=lambda r:(r['budget'],r['objectives'],r['id'])) if candidates else None
        schedule=schedules[scenario]
        measured_error=max(b['runs'][-1]['absolute_error'] for b in bench)
        gates=dict(numerical_verification='unknown' if max_error is None else ('passed' if measured_error<=max_error else 'failed'),synthetic_design='passed' if selected is not None else 'failed',synthetic_schedule='passed' if schedule['feasible_schedules']>0 else 'failed')
        results.append(dict(id=ident,scenario=scenario,thresholds=dict(f1=max_f1,f2=max_f2,absolute_error=max_error),selected_design=selected['id'] if selected else None,observed_max_synthetic_error=measured_error,makespan=schedule['makespan'],gates=gates,decision=integration_decision(gates),execution_authorized=False))
    assert [r['decision'] for r in results]==['review_required','review_required','blocked','blocked','blocked','blocked','evidence_required']
    assert all(not r['execution_authorized'] for r in results)
    assert all(d['decision']=='evidence_required' for d in demos)
    assert integration_decision({'a':'passed','b':'unknown'})=='evidence_required'
    assert integration_decision({'a':'failed','b':'unknown'})=='blocked'
    return dict(version='0.1.0',demonstrators=demos,layer_counts={key:len(ids) for key,ids in indexes.items()},benchmark=dict(id='cross-layer-synthetic-orchestration',results=results,status='synthetic_verification_passed',physical_validation='not_performed'),policy={'fr':'L’intégration vérifie les références des sept couches et compose les sorties des bancs synthétiques existants. Elle ne constitue ni une simulation couplée, ni une cellule opérationnelle, ni une autorisation de fabrication. Les données physiques absentes empêchent la qualification.','en':'Integration checks references across the seven layers and combines outputs of existing synthetic benchmarks. It is not a coupled simulation, operational cell or manufacturing authorization. Missing physical data prevent qualification.'})

def render_integration(l,data,local,d):
    fr=l=='fr'; registry=data['integration_registry']; rows=[]
    for demo in registry['demonstrators']:
        link_count=sum(len(refs) for refs in demo['links'].values())
        unknown=sum(v=='unknown' for v in demo['gates'].values())
        rows.append(f'<article class="card"><h3>{h(demo["title"][l])}</h3><p>{link_count} {"renvois inter-couches" if fr else "cross-layer references"}</p><p>{unknown} {"conditions de qualification inconnues" if fr else "unknown qualification conditions"}</p><p class="muted">{"Intégration documentaire uniquement" if fr else "Documentary integration only"}</p></article>')
    labels={'baseline':('Nominal','Baseline'),'delayed':('Retard de livraison','Delayed receipt'),'stock-shortage':('Pénurie de stock','Stock shortage'),'energy-shortage':('Pénurie énergétique','Energy shortage'),'incompatible-objectives':('Objectifs incompatibles','Incompatible objectives'),'verification-threshold':('Seuil numérique non atteint','Numerical threshold missed'),'missing-criterion':('Critère absent','Missing criterion')}
    decisions={'review_required':('Revue requise','Review required'),'blocked':('Bloqué','Blocked'),'evidence_required':('Données requises','Evidence required')}
    cells=[]
    for r in registry['benchmark']['results']:
        lab=labels[r['id']][0 if fr else 1]
        decision=decisions[r['decision']][0 if fr else 1]
        cells.append(f'<tr><td>{h(lab)}</td><td>{h(decision)}</td><td>{h(r["selected_design"] or "—")}</td><td>{r["makespan"] if r["makespan"] is not None else "—"}</td></tr>')
    table=f'<table><thead><tr><th>{"Scénario" if fr else "Scenario"}</th><th>{"Décision" if fr else "Decision"}</th><th>{"Configuration" if fr else "Configuration"}</th><th>{"Durée synthétique" if fr else "Synthetic makespan"}</th></tr></thead><tbody>{"".join(cells)}</tbody></table>'
    return f'<section class="section"><h2>{"Démonstrateurs intégrés" if fr else "Integrated demonstrators"}</h2><p>{h(registry["policy"][l])}</p><div class="grid">{"".join(rows)}</div><h3>{"Vérification inter-couches" if fr else "Cross-layer verification"}</h3>{table}</section>'

def convergence(craft):
    catalog={(t['slug'],p['id']):p for t in craft['trades'] for p in t.get('workshop',[])}
    kinds={k:dict(title={'fr':f,'en':e},definition={'fr':df,'en':de}) for k,f,e,df,de in CONVERGENCE_TYPES}
    nodes=[]
    ids=set()
    for ident,trade,dossier,kind,fr,en in CONVERGENCE_NODES:
        assert ident not in ids and kind in kinds and (trade,dossier) in catalog,(ident,trade,dossier)
        assert fr.strip() and en.strip()
        ids.add(ident)
        nodes.append(dict(id=ident,kind=kind,title={'fr':fr,'en':en},status='documented',reference=dict(trade=trade,dossier=dossier,route='craft/'+trade,anchor='workshop-'+dossier),source_count=len(catalog[trade,dossier].get('sources',[]))))
    assert {n['reference']['trade'] for n in nodes}=={t['slug'] for t in craft['trades']}
    edges=[]; seen=set()
    for a,b,relation,fr,en in CONVERGENCE_EDGES:
        assert a in ids and b in ids and a!=b and (a,b,relation) not in seen
        assert relation in ('informs','shares_method','evaluated_by') and fr.strip() and en.strip()
        seen.add((a,b,relation))
        edges.append(dict(source=a,target=b,relation=relation,rationale={'fr':fr,'en':en},status='editorial_hypothesis'))
    physical=physical_graph(catalog)
    production=production_graph(catalog,physical,nodes)
    library=component_library(catalog,production)
    simulation=simulation_registry(catalog,library)
    design=design_registry(catalog,simulation)
    industrial=industrial_registry(catalog,production,library)
    return dict(version='1.0.0',corpus_version=craft['version'],physical_graph=physical,production_graph=production,component_library=library,simulation_registry=simulation,design_registry=design,industrial_registry=industrial,integration_registry=integration_registry(nodes,physical,production,library,simulation,design,industrial),types=kinds,nodes=nodes,edges=edges,roadmap=[dict(campaign=i,title={'fr':f,'en':e},status='documented' if i in ('I','II','III','IV','V','VI','VII','VIII') else 'planned') for i,f,e in CONVERGENCE_ROADMAP],evidence_policy={'fr':'Un dossier documenté ne constitue ni une compétence démontrée ni une compatibilité qualifiée. Les liens sont des rapprochements éditoriaux à évaluer dans un contexte précis.','en':'A documented dossier is neither demonstrated competency nor qualified compatibility. Links are editorial associations to be evaluated in a specific context.'})

def render_convergence(l,craft,idx,local,d):
    fr=l=='fr'; data=idx['convergence']; names={n['id']:n['title'][l] for n in data['nodes']}
    kinds=data['types']; trades={t['slug']:t['title'][l] for t in craft['trades']}
    types=''.join(f'<article class="card"><h3>{h(v["title"][l])}</h3><p>{h(v["definition"][l])}</p></article>' for v in kinds.values())
    rows=[]
    for n in data['nodes']:
        ref=n['reference']; href=h(local(d,l+'/'+ref['route'])+'#'+ref['anchor'])
        rows.append(f'<article class="discovery-record" id="competency-{h(n["id"])}"><span class="kicker">{h(trades[ref["trade"]])} · {h(kinds[n["kind"]]["title"][l])}</span><h3><a href="{href}">{h(n["title"][l])}</a></h3><p>{n["source_count"]} {"références dans le dossier" if fr else "references in the dossier"} · {"documenté, non qualifié" if fr else "documented, not qualified"}</p></article>')
    rels=''.join(f'<p><a href="#competency-{h(e["source"])}">{h(names[e["source"]])}</a> → <a href="#competency-{h(e["target"])}">{h(names[e["target"]])}</a> · {h(e["rationale"][l])}</p>' for e in data['edges'])
    plan=''.join(f'<li>{h(p["campaign"])} · {h(p["title"][l])} · {("documenté" if fr else "documented") if p["status"]=="documented" else ("prévu" if fr else "planned")}</li>' for p in data['roadmap'])
    return hub(l,local,d)+f'<section class="section"><p>{h(data["evidence_policy"][l])}</p><p><a href="{h(local(d,"discovery.json"))}">JSON · convergence v{h(data["version"])}</a> · <a href="{h(local(d,"api/v1/index.json"))}">{"API expérimentale" if fr else "Experimental API"} v1</a></p><h2>{"Classes de compétences" if fr else "Competency classes"}</h2><div class="grid">{types}</div><h2>{"Compétences documentées" if fr else "Documented competencies"} ({len(rows)})</h2>{"".join(rows)}<h2>{"Relations à évaluer" if fr else "Relationships to evaluate"} ({len(data["edges"])})</h2>{rels}<h2>{"Programme des campagnes" if fr else "Campaign roadmap"}</h2><ol>{plan}</ol></section>'+render_physical(l,data,local,d)+render_production(l,data,local,d)+render_components(l,data,local,d)+render_simulation(l,data,local,d)+render_design(l,data,local,d)+render_industrial(l,data,local,d)+render_integration(l,data,local,d)

def records(craft,history):
    result=[]
    for t in craft['trades']:
        slug=t['slug']; dossier=history['trades'][slug]
        for i,p in enumerate(dossier['sections'],1):
            result.append(dict(kind='article',trade=slug,title=p['title'],body=p['body'],anchor=f'history-{slug}-{i}',refs=p['refs']))
        for i,p in enumerate(dossier['sources'],1):
            result.append(dict(kind='reference',trade=slug,title=p['title'],url=p['url'],anchor=f'history-{slug}-ref-{i}'))
        for p in t['heritage']:
            result.append(dict(kind='museum',trade=slug,**p))
        for p in t['artisans']:
            # Existing public cultural profiles, not a commercial sourcing directory.
            if slug=='whipmaking' and p['status']!='historical': continue
            result.append(dict(kind='artisan',trade=slug,**p))
    return result
def landmarks(history):
    out=[]
    for slug,needle,year,fr,en,place,country,region,lat,lon in LANDMARKS:
        hits=[(i,p) for i,p in enumerate(history['trades'][slug]['sections'],1) if needle in p['title']['fr']]
        assert len(hits)==1,(slug,needle,len(hits))
        i,p=hits[0]
        out.append(dict(trade=slug,anchor=f'history-{slug}-{i}',title=p['title'],date={'fr':fr,'en':en},sort_year=year,place=place,country=country,region=region,lat=lat,lon=lon,precision='approximate regional marker'))
    return out
def write_index(out,craft,history):
    payload=dict(version='0.16.0',corpus_version=history['version'],convergence=convergence(craft),records=records(craft,history),landmarks=landmarks(history),relations=[dict(a=a,b=b,label={'fr':fr,'en':en}) for a,b,fr,en in RELATIONS])
    (out/'discovery.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    experimental_api.write_bundle(out,payload)
    return payload
def hub(l,local,d):
    return '<nav class="discovery-nav" aria-label="Documentation">'+''.join(f'<a href="{h(local(d,l+"/craft/"+slug))}"'+(' aria-current="page"' if d.name==slug else '')+f'>{h(v[0 if l=="fr" else 1])}</a>' for slug,v in ROUTES.items())+'</nav>'
def graph(l,names,link,relations):
    import math
    fr=l=='fr'; keys=list(names); pos={}
    for i,k in enumerate(keys):
        angle=-math.pi/2+2*math.pi*i/len(keys)
        pos[k]=(400+265*math.cos(angle),210+145*math.sin(angle))
    lines=[]
    for a,b,f,e in relations:
        x,y=pos[a]; xx,yy=pos[b]
        lines.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{xx:.1f}" y2="{yy:.1f}"><title>{h(f if fr else e)}</title></line>')
    short={'metalwork':('Forge','Metalwork'),'whipmaking':('Whipmaking','Whipmaking'),'jewellery':('Joaillerie','Jewellery'),'leatherwork':('Métiers du cuir','Leather crafts'),'engraving':('Gravure','Engraving'),'sculpture':('Sculpture','Sculpture'),'automata-robotics':('Automates','Automata'),'glass-ceramics':('Verre/céramique','Glass/ceramics'),'precision-machining':('Mécanique','Precision engineering'),'electrical-electronics':('Électronique','Electronics')}
    nodes=[]
    for k,(x,y) in pos.items():
        nodes.append(f'<a href="{link(k)}" aria-label="{h(names[k])}"><title>{h(names[k])}</title><rect x="{x-82:.1f}" y="{y-22:.1f}" width="164" height="44" rx="3"/><text x="{x:.1f}" y="{y+5:.1f}">{h(short[k][0 if fr else 1])}</text></a>')
    return f'<svg class="knowledge-graph" viewBox="0 0 800 420" role="group" aria-label="{"Relations entre les métiers" if fr else "Relationships among crafts"}"><g class="graph-edges">{"".join(lines)}</g><text class="graph-center" x="400" y="215">LUX FEROX</text><g class="graph-nodes">{"".join(nodes)}</g></svg>'

def render(l,slug,craft,idx,local,d):
    if slug=='convergence':return render_convergence(l,craft,idx,local,d)
    fr=l=='fr'; names={t['slug']:t['title'][l] for t in craft['trades']}
    def link(t,anchor=''):
        return h(local(d,l+'/craft/'+t)+('#'+anchor if anchor else ''))
    def title(p):
        return p['title'][l] if isinstance(p['title'],dict) else p['title']
    def row(t,heading,body,region='',ident=''):
        return f'<article class="discovery-record" data-trade="{h(t)}" data-region="{h(region)}"'+(f' id="{h(ident)}"' if ident else '')+f'><span class="kicker">{h(names[t])}</span><h2>{heading}</h2>{body}</article>'
    items=[]; extra=''
    if slug=='search':
        for p in idx['records']:
            if p['kind']!='article':continue
            items.append(row(p['trade'],f'<a href="{link(p["trade"],p["anchor"])}">{h(title(p))}</a>',f'<p>{h(p["body"][l])}</p>'))
    elif slug=='bibliography':
        groups={}
        for p in idx['records']:
            if p['kind']=='reference':groups.setdefault(p['url'],[]).append(p)
        for url,ps in groups.items():
            p=ps[0];links=' · '.join(f'<a href="{link(q["trade"],q["anchor"])}">{h(names[q["trade"]])}</a>' for q in ps)
            # One entry per source and discipline, to keep filters faithful.
            for q in ps:
                items.append(row(q['trade'],f'<a href="{h(url)}">{h(title(q))}</a>',f'<p>{links}</p>'))
    elif slug=='collections':
        for p in idx['records']:
            if p['kind']!='museum':continue
            image=f'<a href="{h(p["url"])}"><img class="collection-image" src="{h(p["image"])}" alt="{h(title(p))}" loading="lazy" decoding="async" referrerpolicy="no-referrer"></a>' if p.get('image') else ''
            items.append(row(p['trade'],f'<a href="{h(p["url"])}">{h(title(p))}</a>',image+f'<p>{h(p["creator"])} · {h(p["date"] or ("Date à confirmer" if fr else "Date pending"))}</p><p>{h(p["institution"])} · {h(p["inventory"])}</p><p>{h(p["rights"])}</p>'))
        extra='<p class="muted">'+('Catalogue initial des notices enregistrées. Les droits concernent chaque reproduction et restent à confirmer lorsque signalé.' if fr else 'Initial catalogue of registered records. Image rights are specific to each reproduction and remain unconfirmed where indicated.')+'</p>'
    elif slug in ('timeline','atlas'):
        marks=idx['landmarks']
        if slug=='timeline':marks=sorted((p for p in marks if p['sort_year'] is not None),key=lambda p:p['sort_year'])
        else:
            marks=sorted(marks,key=lambda p:(p['region'],p['place']))
            extra='<p class="muted">'+('Repères régionaux approximatifs, non des coordonnées de fouille. Le filtre géographique utilise les régions actuelles, non les frontières historiques.' if fr else 'Approximate regional markers, not excavation coordinates. Geographic filters use present-day regions, not historical borders.')+'</p>'
            dots=[]
            for n,p in enumerate(marks,1):
                x=(p['lon']+180)*2;y=(90-p['lat'])*2
                dots.append(f'<a href="#place-{n}" data-place="place-{n}" data-trade="{h(p["trade"])}" aria-label="{h(p["place"])}"><circle cx="{x:.2f}" cy="{y:.2f}" r="5"><title>{h(p["place"])}</title></circle></a>')
            grid=''.join(f'<path d="M{x} 0V360"/>' for x in range(0,721,60))+''.join(f'<path d="M0 {y}H720"/>' for y in range(0,361,60))
            extra+=f'<svg class="atlas-grid" viewBox="0 0 720 360" role="group" aria-label="{"Grille géographique" if fr else "Geographic grid"}"><image href="{h(local(d,"atlas-land.svg"))}" width="720" height="360"/><g class="graticule">{grid}</g><g class="atlas-points">{"".join(dots)}</g></svg><p class="map-credit">Made with <a href="https://www.naturalearthdata.com/about/terms-of-use/">Natural Earth</a> · 1:110m</p>'
        for n,p in enumerate(marks,1):
            date=p['date'][l];heading=f'<a href="{link(p["trade"],p["anchor"])}">{h(title(p))}</a>'
            items.append(row(p['trade'],heading,f'<p><strong>{h(date)}</strong> {h(p["place"])} · {h(p["country"])}</p>',p['region'],f'place-{n}'))
    elif slug=='index':
        for p in idx['records']:
            if p['kind']!='artisan':continue
            items.append(row(p['trade'],h(p['name']),f'<p>{h(p["country"][l])} · {h(p["specialty"][l])}</p><p>{h(p["evidence"][l])}</p><a href="{link(p["trade"])}">{"Dossier métier" if fr else "Craft dossier"}</a>'))
        extra=graph(l,names,link,RELATIONS)+'<section class="relations"><h2>'+('Relations documentaires' if fr else 'Documentary relationships')+'</h2>'+''.join(f'<p><a href="{link(a)}">{h(names[a])}</a> ↔ <a href="{link(b)}">{h(names[b])}</a> · {h(f if fr else e)}</p>' for a,b,f,e in RELATIONS)+'</section>'
    opts='<option value="">'+('Tous les métiers' if fr else 'All crafts')+'</option>'+''.join(f'<option value="{h(t)}">{h(n)}</option>' for t,n in names.items())
    regions=''
    if slug in ('atlas','timeline'):
        regions='<label>'+('Région' if fr else 'Region')+'<select data-region-filter><option value="">'+('Toutes' if fr else 'All')+'</option>'+''.join(f'<option value="{k}">{v}</option>' for k,v in [('Africa','Afrique' if fr else 'Africa'),('Asia','Asie' if fr else 'Asia'),('Europe','Europe'),('Americas','Amériques' if fr else 'Americas'),('Oceania','Océanie' if fr else 'Oceania')])+'</select></label>'
    return hub(l,local,d)+extra+f'<section class="section discovery discovery-{h(slug)}" data-discovery><div class="discovery-controls"><label>{"Recherche" if fr else "Search"}<input type="search" data-query></label><label>{"Métier" if fr else "Craft"}<select data-trade-filter>{opts}</select></label>{regions}<button type="button" class="button ghost" data-reset>{"Réinitialiser" if fr else "Reset"}</button></div><p aria-live="polite" data-count>{len(items)} {"résultats" if fr else "results"}</p><div>{"".join(items)}</div></section>'
