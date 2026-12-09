"""Bilingual public craft introduction and legal information; no transaction processing."""
from html import escape as h
from urllib.parse import quote

EMAIL = 'lux.ferox.1989@gmail.com'
ROUTES = ('craft/whipmaking/atelier','legal','privacy')

def tr(l,fr,en):
    return fr if l=='fr' else en

def link(l,d,local,route,label):
    return f'<a class="button ghost" href="{h(local(d,l+"/"+route))}">{h(label)} ↗</a>'

def contact_actions(l,d,local):
    subject=tr(l,'Lux Ferox — demande de renseignements','Lux Ferox — enquiry')
    href='mailto:'+EMAIL+'?subject='+quote(subject)
    return f'<div class="actions"><a class="button" href="https://www.instagram.com/luxferoxfounder/">Instagram · luxferoxfounder ↗</a> <a class="button ghost" href="{h(href)}">{tr(l,"Écrire à Lux Ferox","Email Lux Ferox")}</a> <span>{EMAIL}</span></div><p class="muted">{tr(l,"Votre messagerie s’ouvre ; aucun message n’est envoyé automatiquement.","Your email app opens; no message is sent automatically.")} <a href="{h(local(d,l+"/privacy"))}">{tr(l,"Confidentialité","Privacy")}</a></p>'

def availability(l):
    return '<p class="scope-note" data-craft-availability>'+h(tr(l,'Production artisanale pour clients actuellement inactive. Pas de prise de commande ni de stage annoncé. Les échanges documentaires et propositions culturelles restent possibles, sans engagement.','Commercial craft production for clients is currently inactive. No orders or training sessions are advertised. Documentary enquiries and cultural proposals are welcome, without commitment.'))+'</p>'

def enquiry_routes(l,d,local):
    items=[
        ('documentary',tr(l,'Question documentaire','Documentary enquiry'),tr(l,'Indiquez le lien de la page, la référence ou la réalisation concernée.','Include the page link, reference or work concerned.')),
        ('press',tr(l,'Presse, entretien ou conférence','Press, interview or talk'),tr(l,'Précisez le média ou l’organisme, le sujet, le format et la date envisagée. Toute participation reste à confirmer.','Include the media outlet or organisation, topic, format and proposed date. Participation is subject to confirmation.')),
        ('rights',tr(l,'Droits, citation ou réutilisation','Rights, citation or reuse'),tr(l,'Identifiez le document et l’usage envisagé. Une référence publique ne constitue pas une autorisation de réutilisation.','Identify the document and intended use. A public reference is not permission to reuse it.')),
    ]
    blocks=[]
    for ident,title,desc in items:
        href='mailto:'+EMAIL+'?subject='+quote('Lux Ferox — '+title)
        blocks.append(f'<article class="card" id="{ident}" data-enquiry-kind="{ident}"><h3>{h(title)}</h3><p>{h(desc)}</p><a class="button ghost" href="{h(href)}">{h(tr(l,"Écrire par courriel","Send an email"))} ↗</a></article>')
    return '<section class="section" aria-labelledby="enquiry-title"><h2 id="enquiry-title">'+h(tr(l,'Choisir le motif de votre demande','Choose your enquiry type'))+'</h2><div class="grid">'+"".join(blocks)+'</div><p class="muted">'+h(tr(l,'Aucun formulaire ni envoi automatique. Les liens ouvrent votre messagerie.','No form or automatic submission. Links open your email application.'))+'</p></section>'

def press_link(l,d,local):
    return '<p><a class="button ghost" href="'+h(local(d,l+'/craft/contact')+'#press')+'">'+h(tr(l,'Presse, entretiens et interventions','Press, interviews and talks'))+' ↗</a></p>'

def overview(l,d,local):
    return '<section class="section"><h2>'+tr(l,'L’atelier : réalisations et transmission','The workshop: works and education')+'</h2><p>'+tr(l,'Découvrez les réalisations originales, les savoir-faire et les expériences de transmission. La galerie est un patrimoine professionnel ; aucune production commerciale de pièces pour clients n’est actuellement annoncée. Les dossiers scientifiques et historiques constituent une collection distincte.','Explore original works, craftsmanship and educational experience. The portfolio documents professional heritage; no current commercial production of pieces for clients is advertised. Scientific and historical dossiers form a distinct collection.')+'</p><div class="actions">'+link(l,d,local,'craft/contact',tr(l,'Contacter l’atelier','Contact the workshop'))+link(l,d,local,'craft/whipmaking/atelier',tr(l,'Fabrication de fouets à Lyon','Whipmaking in Lyon'))+link(l,d,local,'craft/gallery',tr(l,'Galerie','Portfolio'))+'</div></section>'

def dossier_link(l,d,local):
    return '<section class="section"><p>'+tr(l,'Vous consultez le corpus documentaire complet. Pour découvrir l’atelier et ses réalisations sans parcourir le dossier, utilisez la présentation courte.','You are viewing the full reference corpus. For a concise introduction to the workshop and its work, use the short overview.')+'</p>'+link(l,d,local,'craft/whipmaking/atelier',tr(l,'Fabrication de fouets à Lyon','Whipmaking in Lyon'))+'</section>'

def render(l,s,d,local):
    if s=='craft/whipmaking/atelier':
        title=tr(l,'Fabrication artisanale de fouets à Lyon','Whipmaking in Lyon — craft heritage')
        desc=tr(l,'François Mathieu, artisan whipmaker à Lyon : patrimoine de la fabrication de fouets, photographies originales et ouvrage spécialisé.','François Mathieu, whipmaker in Lyon: craft heritage, original photographs and a specialist book.')
        body='<section class="section"><h2>'+tr(l,'Réalisations et savoir-faire','Works and craftsmanship')+'</h2><p>'+tr(l,'À Lyon, François Mathieu présente sous le nom Lux Ferox son parcours dans la fabrication artisanale de fouets, les arts du cuir et le patrimoine du tressage. Les photographies originales de la galerie documentent des réalisations antérieures. Le dossier historique et l’ouvrage Du sang au spectacle : Le fouet, de la domination à l’artisanat permettent de replacer ce savoir-faire dans son contexte culturel. Cette présentation est patrimoniale et documentaire : elle ne constitue pas un catalogue de vente.','In Lyon, François Mathieu presents his background in whipmaking, leather arts and braiding heritage under the Lux Ferox name. The original portfolio photographs document past works. The historical dossier and the book From Blood to Spectacle: The Whip, from Domination to Craft place this craft in its cultural context. This is a heritage and documentary presentation, not a sales catalogue.')+'</p>'+availability(l)+contact_actions(l,d,local)+'<div class="actions">'+link(l,d,local,'craft/gallery/whipmaking',tr(l,'Galerie des réalisations','Portfolio'))+link(l,d,local,'craft/contact',tr(l,'Ateliers et contact','Workshops and contact'))+link(l,d,local,'craft/whipmaking',tr(l,'Corpus historique et scientifique intégral','Full historical and scientific corpus'))+link(l,d,local,'books/blood-to-spectacle',tr(l,'Ouvrage de référence','Reference book'))+'</div></section>'
    elif s=='legal':
        title=tr(l,'Mentions légales','Legal notice')
        desc=tr(l,'Identification de l’éditeur, hébergement et droits de publication.','Publisher identification, hosting and publication rights.')
        body='<section class="section"><h2>'+tr(l,'Éditeur et responsable de publication','Publisher and publication director')+'</h2><p>François Mathieu — Lux Ferox. '+tr(l,'Portail indépendant consacré au patrimoine artisanal, aux ouvrages et à la recherche. La production artisanale commerciale pour clients est actuellement inactive selon l’éditeur. Aucun accueil du public au domicile.','Independent portal for craft heritage, books and research. Commercial craft production for clients is currently inactive according to the publisher. No public reception at the home address.')+'</p>'+contact_actions(l,d,local)+'<p class="scope-note">'+tr(l,'Notice partielle : qualification juridique de l’édition du portail et mentions éventuellement requises à vérifier. Aucune immatriculation d’entreprise ni conformité juridique intégrale n’est revendiquée.','Partial notice: the legal classification of the portal’s publishing activity and any mandatory disclosures remain to be checked. No business registration or full legal compliance is asserted.')+'</p><h2>'+tr(l,'Hébergement','Hosting')+'</h2><p>GitHub Pages — GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA. +1 415 448 6673. <a href="https://support.github.com/">GitHub Support</a>.</p><h2>'+tr(l,'Contenus et propriété intellectuelle','Content and intellectual property')+'</h2><p>'+tr(l,'Les droits sont indiqués par œuvre lorsque disponibles. Les contenus tiers restent soumis aux droits de leurs titulaires ; la présence d’une référence ne constitue pas une licence. Les demandes de rectification ou de retrait peuvent être adressées à l’éditeur.','Rights are identified per work where available. Third-party material remains subject to its owners’ rights; a reference is not a licence. Correction or removal requests may be addressed to the publisher.')+'</p><h2>'+tr(l,'Livres et prestations','Books and services')+'</h2><p>'+tr(l,'Le portail présente des ouvrages distribués via Amazon et un portfolio artisanal. Il ne contient pas de panier ni de paiement. Les conditions des vendeurs externes s’appliquent aux achats effectués auprès d’eux. Aucune offre commerciale de production artisanale pour clients n’est actuellement annoncée sur le portail.','The portal presents books distributed through Amazon and a craft portfolio. It has no shopping cart or payment service. External sellers’ terms apply to purchases from them. No current commercial offer of craft production for clients is advertised on the portal.')+'</p>'+link(l,d,local,'privacy',tr(l,'Confidentialité','Privacy'))+'</section>'
    elif s=='privacy':
        title=tr(l,'Confidentialité et données personnelles','Privacy and personal data')
        desc=tr(l,'Informations sur la navigation, les services externes et la correspondance.','Information about browsing, external services and correspondence.')
        body='<section class="section"><h2>'+tr(l,'Responsable et contact','Controller and contact')+'</h2><p>François Mathieu — Lux Ferox. <a href="mailto:'+EMAIL+'">'+EMAIL+'</a>.</p><h2>'+tr(l,'Navigation et services tiers','Browsing and external services')+'</h2><p>'+tr(l,'GitHub Pages héberge le portail et journalise notamment les adresses IP à des fins de sécurité. Les pages peuvent demander des polices Google Fonts et des images provenant de collections externes ; ces requêtes transmettent des données techniques aux prestataires. Les liens externes (Amazon, réseaux sociaux, archives) relèvent des politiques de leurs opérateurs. Certaines fonctions du portail peuvent utiliser le stockage local du navigateur. Les services tiers, leurs transferts internationaux et les traceurs nécessitent un inventaire complémentaire.','GitHub Pages hosts the portal and logs IP addresses for security. Pages may request Google Fonts and images from external collections; these requests transmit technical data to providers. External links (Amazon, social networks, archives) are governed by their operators’ policies. Some portal features may use browser-local storage. Third-party services, international transfers and trackers require a further inventory.')+'</p><p><a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy</a> · <a href="https://policies.google.com/privacy">Google Privacy</a></p><h2>'+tr(l,'OCULUS : traitements locaux facultatifs','OCULUS: optional local processing')+'</h2><p>'+tr(l,'Les questions adressées au guide d’accueil et les extraits sélectionnés sont traités dans le navigateur. Le contexte conversationnel est temporaire ; le bouton d’effacement ou le rechargement de la page le réinitialise. La 3D et la synthèse IA sont facultatives. Si la synthèse est activée, le navigateur télécharge les fichiers du modèle depuis un service tiers (Hugging Face et ses services de distribution), qui reçoit les données techniques de cette requête. Le modèle peut être mis en cache dans le navigateur ; la recherche locale ne transmet pas les questions à une API de génération. Le mode neuronal distant, activé par un clic distinct, transmet la question à Cloudflare et Groq (GPT-OSS-120B) ; Turnstile et un pseudonyme réseau quotidien servent à protéger les quotas. Si vous activez la mémoire facultative du mode automatique, deux échanges précédents au maximum (600 caractères au total) peuvent aussi être transmis. Cette mémoire reste dans la RAM du navigateur, sans stockage persistant ; décocher l’option, effacer le contexte ou recharger la page la supprime. Le serveur OCULUS ne conserve pas les conversations. Les conditions et durées de conservation des prestataires doivent être vérifiées séparément. Effacer la mémoire locale ne supprime pas les données déjà transmises aux prestataires. Évitez les données confidentielles.','Questions to the home guide and selected excerpts are processed in the browser. Conversation context is temporary; the clear button or reloading the page resets it. 3D and AI synthesis are optional. If synthesis is activated, the browser downloads model files from a third-party service (Hugging Face and its distribution services), which receives technical request data. Model files may be cached locally; local search does not send questions to a generation API. Remote neural mode, enabled by a separate click, sends the question to Cloudflare and Groq (GPT-OSS-120B); Turnstile and a daily network pseudonym protect quotas. If optional automatic-mode memory is enabled, up to two previous exchanges (600 characters total) may also be sent. This memory stays in browser RAM without persistent storage; unchecking the option, clearing context or reloading the page erases it. The OCULUS server does not retain conversations. Provider retention terms and periods must be verified separately. Clearing local memory does not delete data already sent to providers. Avoid confidential data.')+'</p><h2>'+tr(l,'Correspondance','Correspondence')+'</h2><p>'+tr(l,'Les messages envoyés volontairement par courriel peuvent contenir votre adresse, votre nom et les renseignements relatifs à votre demande. Ils servent à répondre aux demandes documentaires et aux échanges relatifs au portail (intérêt légitime), sous réserve des obligations légales applicables. La messagerie Gmail intervient dans leur acheminement et leur stockage. La durée de conservation dépend du traitement de la demande et des obligations applicables ; le calendrier précis reste à établir.','Voluntary emails may contain your address, name and enquiry details. They are used to answer documentary enquiries and correspondence about the portal (legitimate interest), subject to applicable legal obligations. Gmail handles transmission and storage. Retention depends on the enquiry and applicable obligations; a precise schedule remains to be established.')+'</p><h2>'+tr(l,'Vos droits','Your rights')+'</h2><p>'+tr(l,'Vous pouvez demander l’accès, la rectification, l’effacement, la limitation, et selon les conditions applicables la portabilité ou l’opposition, en écrivant à l’adresse ci-dessus. Vous pouvez saisir la CNIL.','You may request access, correction, deletion, restriction and, where applicable, portability or objection, by writing to the address above. You may lodge a complaint with the CNIL.')+' <a href="https://www.cnil.fr/">CNIL</a>.</p><p class="scope-note">'+tr(l,'Information provisoire : inventaire technique et règles de conservation à finaliser ; aucune certification de conformité RGPD n’est revendiquée.','Interim information: technical inventory and retention rules remain to be completed; no GDPR compliance certification is claimed.')+'</p></section>'
    else:
        raise ValueError(s)
    return title,desc,body

def audit(out,urls,base,books=None):
    for l in ('fr','en'):
        for route in ROUTES:
            target=out/l/route/'index.html'
            assert target.is_file() and base+l+'/'+route+'/' in urls
        contact=(out/l/'craft/contact/index.html').read_text(encoding='utf-8')
        assert 'mailto:'+EMAIL in contact
        assert contact.index('data-craft-availability') < contact.index('mailto:'+EMAIL), (l,'availability before contact')
        assert all(f'data-enquiry-kind="{kind}"' in contact for kind in ('documentary','press','rights'))
        assert 'id="press"' in contact
        for route in ('about','research'):
            page=(out/l/route/'index.html').read_text(encoding='utf-8')
            assert 'craft/contact/#press' in page or 'craft/contact#press' in page,(l,route,'press access')
        for book in books or []:
            page=(out/l/'books'/book['slug']/'index.html').read_text(encoding='utf-8')
            urls_expected=[e['amazon'] for entry in book['editions'].values() for e in [entry,*entry.get('additional_formats',[])] if e.get('amazon')]
            urls_expected.extend(a['url'] for a in book.get('unassigned_amazon',[]))
            assert 'id="editions"' in page
            assert ('data-book-purchase' in page)==bool(urls_expected)
            if urls_expected:
                assert 'href="#editions"' in page
                assert all(h(u) in page for u in urls_expected), (l,book['slug'],'existing edition links preserved')
        short=(out/l/'craft/whipmaking/atelier/index.html').read_text(encoding='utf-8')
        long=(out/l/'craft/whipmaking/index.html').read_text(encoding='utf-8')
        assert len(short)<len(long)/2 and 'mailto:'+EMAIL in short
        expected=tr(l,'Fabrication artisanale de fouets à Lyon','Whipmaking in Lyon — craft heritage')
        assert expected in short and 'data-craft-availability' in short,(l,'local heritage title and scope')
        from html.parser import HTMLParser
        from urllib.parse import urljoin
        class Links(HTMLParser):
            def __init__(self): super().__init__(); self.hrefs=[]
            def handle_starttag(self,tag,attrs):
                if tag=='a' and dict(attrs).get('href'): self.hrefs.append(dict(attrs)['href'])
        target=base+l+'/craft/whipmaking/atelier/'
        for route in ('','craft/','craft/profile/','craft/gallery/whipmaking/','craft/whipmaking/'):
            parser=Links(); parser.feed((out/l/route/'index.html').read_text(encoding='utf-8'))
            assert target in {urljoin(base+l+'/'+route,a) for a in parser.hrefs},(l,route,'missing local heritage link')
        assert 'whipmaking/atelier' in (out/l/'craft/index.html').read_text(encoding='utf-8')
    print('LOCAL_HERITAGE_PASS: bilingual titles, availability and 10 internal entry links')
    print('PASS: bilingual COMMERCIA overview, email, legal and privacy routes.')
