"""Bilingual public craft introduction and legal information; no transaction processing."""
from html import escape as h
from urllib.parse import quote

EMAIL = 'lux.ferox.1989@gmail.com'
ROUTES = ('craft/whipmaking/atelier','legal','privacy','accessibility')

def tr(l,fr,en):
    return fr if l=='fr' else en

def link(l,d,local,route,label):
    return f'<a class="button ghost" href="{h(local(d,l+"/"+route))}">{h(label)}</a>'

def contact_actions(l,d,local):
    subject=tr(l,'Lux Ferox — demande de renseignements','Lux Ferox — enquiry')
    href='mailto:'+EMAIL+'?subject='+quote(subject)
    return (
        f'<div class="actions" data-email-contact>'
        f'<a class="button" href="{h(href)}">{tr(l,"Écrire à Lux Ferox","Email Lux Ferox")}</a>'
        f'<span data-email-address>{h(EMAIL)}</span>'
        f'<button type="button" class="button ghost" data-email-copy hidden>{tr(l,"Copier l’adresse","Copy email address")}</button>'
        '<span role="status" data-email-copy-status></span>'
        '<a href="https://www.instagram.com/luxferoxfounder/">Instagram · luxferoxfounder ↗</a></div>'
        f'<p class="muted">{tr(l,"Votre application de messagerie s’ouvre. Vous envoyez le message depuis celle-ci.","Your email app opens so you can send the message from there.")} '
        f'<a href="{h(local(d,l+"/privacy"))}">{tr(l,"Confidentialité","Privacy")}</a></p>'
    )

def availability(l):
    message=tr(l,'Je réponds aux questions sur mes réalisations, aux demandes documentaires et aux propositions culturelles. Je ne prends pas de commandes en ce moment et aucun stage n’est annoncé.','I welcome questions about my work, documentary enquiries and cultural proposals. I’m not taking commissions at the moment, and no workshops are currently scheduled.')
    return '<p class="scope-note" data-craft-availability>'+h(message)+'</p>'

def enquiry_routes(l,d,local):
    items=[
        ('documentary',tr(l,'Question documentaire','Documentary enquiry'),tr(l,'Indiquez le lien de la page, la référence ou la réalisation concernée.','Include the page link, reference or work concerned.')),
        ('research',tr(l,'Collaboration scientifique','Research collaboration'),tr(l,'Décrivez le sujet, les sources et la nature du travail proposé.','Describe the topic, the sources and the proposed work.')),
        ('press',tr(l,'Presse, entretien ou conférence','Press, interview or talk'),tr(l,'Précisez le média ou l’organisme, le sujet, le format et la date envisagée. Toute participation reste à confirmer.','Include the media outlet or organisation, topic, format and proposed date. Participation is subject to confirmation.')),
        ('rights',tr(l,'Droits, citation ou réutilisation','Rights, citation or reuse'),tr(l,'Identifiez le document et l’usage envisagé. Une référence publique ne constitue pas une autorisation de réutilisation.','Identify the document and intended use. A public reference is not permission to reuse it.')),
    ]
    blocks=[]
    action=tr(l,'Écrire par courriel','Send an email')
    for ident,title,desc in items:
        href='mailto:'+EMAIL+'?subject='+quote('Lux Ferox — '+title)
        blocks.append(
            f'<article class="card" id="{ident}" data-enquiry-kind="{ident}"><h3>{h(title)}</h3><p>{h(desc)}</p>'
            f'<a class="button ghost" href="{h(href)}" aria-label="{h(action+" · "+title)}">{h(action)}</a></article>'
        )
    heading=tr(l,'Choisir le motif de votre demande','Choose your enquiry type')
    return f'<section class="section" aria-labelledby="enquiry-title"><h2 id="enquiry-title">{h(heading)}</h2><div class="grid">{"".join(blocks)}</div></section>'

def press_resources(l,d,local):
    short=tr(l,
        'François Mathieu est artisan, auteur et chercheur indépendant à Lyon. Il publie sous le nom Lux Ferox.',
        'François Mathieu is a craft practitioner, author and independent researcher based in Lyon. He publishes under the Lux Ferox name.')
    long=tr(l,
        'Son travail relie la forge, le cuir et le patrimoine des métiers d’art à l’écriture. Ses livres traitent de l’histoire du fouet, des institutions du renseignement, des enquêtes sur les UAP et de la confiance numérique.',
        'His work connects metalwork, leatherwork and craft heritage with writing. His books cover the history of the whip, intelligence institutions, UAP investigations and digital trust.')
    paths=[
        ('craft/profile', 'Parcours et références', 'Background and sources'),
        ('books', 'Livres et éditions', 'Books and editions'),
        ('craft/gallery', 'Photographies de l’atelier', 'Workshop photographs'),
        ('research/publications', 'Publications de recherche', 'Research publications'),
    ]
    reuse=tr(l,'Pour obtenir un visuel de presse ou une autorisation de reproduction, indiquez la photographie et l’usage envisagé dans votre demande.',
                 'For a press image or permission to reproduce a photograph, tell me which image you need and how you plan to use it.')
    return (f'<section class="section" id="press-resources"><h2>{tr(l,"Ressources pour la presse","Press resources")}</h2>'
            f'<p>{h(short)}</p><p>{h(long)}</p><div class="actions">'
            + ''.join(link(l,d,local,route,tr(l,fr,en)) for route,fr,en in paths)
            + f'</div><p>{h(reuse)}</p></section>')


def press_link(l,d,local):
    return '<p><a class="button ghost" href="'+h(local(d,l+'/craft/contact')+'#press')+'">'+h(tr(l,'Presse, entretiens et interventions','Press, interviews and talks'))+'</a></p>'

def dossier_link(l,d,local):
    return '<section class="section"><p>'+tr(l,'Vous consultez le corpus documentaire complet. Pour découvrir l’atelier et ses réalisations sans parcourir le dossier, utilisez la présentation courte.','You are viewing the full reference corpus. For a concise introduction to the workshop and its work, use the short overview.')+'</p>'+link(l,d,local,'craft/whipmaking/atelier',tr(l,'Fabrication de fouets à Lyon','Whipmaking in Lyon'))+'</section>'

def render(l,s,d,local):
    if s=='craft/whipmaking/atelier':
        title=tr(l,'Fabrication artisanale de fouets à Lyon','Whipmaking in Lyon — craft heritage')
        desc=tr(l,'François Mathieu, artisan whipmaker à Lyon : patrimoine de la fabrication de fouets, photographies originales et ouvrage spécialisé.','François Mathieu, whipmaker in Lyon: craft heritage, original photographs and a specialist book.')
        description=tr(l,'Je présente ici mes réalisations et le patrimoine du tressage. La galerie montre mes pièces, tandis que le dossier historique et mon livre Du sang au spectacle retracent les usages du fouet dans le temps.','Here I share my work and the heritage of braiding. The portfolio shows my pieces, while the historical dossier and my book From Blood to Spectacle trace the uses of whips over time.')
        actions=[
            link(l,d,local,'craft/gallery/whipmaking',tr(l,'Voir les réalisations','Browse the portfolio')),
            link(l,d,local,'books/blood-to-spectacle',tr(l,'Découvrir le livre','Explore the book')),
            link(l,d,local,'craft/whipmaking',tr(l,'Lire le dossier historique','Read the historical dossier')),
            link(l,d,local,'craft/contact',tr(l,'Contact','Contact')),
        ]
        context=tr(l,'À Lyon, je documente les pièces de mon atelier et les traditions dont elles sont issues. Pour partir d’un objet, choisissez une photographie dans la galerie ; pour replacer le fouet dans l’histoire du travail, du spectacle et de l’artisanat, commencez par mon livre.', 'In Lyon, I document the pieces from my workshop and the traditions behind them. To start with an object, choose a photograph in the portfolio. For the history of the whip in work, performance and craft, start with my book.')
        body=f'<section class="section"><p>{h(description)}</p><p>{h(context)}</p><div class="actions">{"".join(actions)}</div>{availability(l)}{contact_actions(l,d,local)}</section>'
    elif s=='legal':
        title=tr(l,'Mentions légales','Legal notice')
        desc=tr(l,'Identification de l’éditeur, hébergement et droits de publication.','Publisher identification, hosting and publication rights.')
        body='<section class="section"><h2>'+tr(l,'Éditeur et responsable de publication','Publisher and publication director')+'</h2><p>François Mathieu — Lux Ferox. '+tr(l,'Portail indépendant consacré au patrimoine artisanal, aux ouvrages et à la recherche. Les commandes artisanales sont fermées.','Independent portal for craft heritage, books and research. Craft orders are closed.')+'</p>'+contact_actions(l,d,local)+'<p class="scope-note">'+tr(l,'Pour toute question sur l’édition du portail ou les droits de publication, adressez-vous au responsable de publication.','For questions about the site or publication rights, contact the publisher.')+'</p><h2>'+tr(l,'Hébergement','Hosting')+'</h2><p>GitHub Pages — GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA. +1 415 448 6673. <a href="https://support.github.com/">GitHub Support</a>.</p><h2>'+tr(l,'Contenus et propriété intellectuelle','Content and intellectual property')+'</h2><p>'+tr(l,'Les droits sont indiqués par œuvre lorsque disponibles. Les contenus tiers restent soumis aux droits de leurs titulaires ; la présence d’une référence ne constitue pas une licence. Les demandes de rectification ou de retrait peuvent être adressées à l’éditeur.','Rights are identified per work where available. Third-party material remains subject to its owners’ rights; a reference is not a licence. Correction or removal requests may be addressed to the publisher.')+'</p><h2>'+tr(l,'Livres et prestations','Books and services')+'</h2><p>'+tr(l,'Le portail présente des ouvrages distribués via Amazon et un portfolio artisanal. Il ne contient pas de panier ni de paiement. Les conditions des vendeurs externes s’appliquent aux achats effectués auprès d’eux. Aucune offre commerciale de production artisanale pour clients n’est actuellement annoncée sur le portail.','The portal presents books distributed through Amazon and a craft portfolio. It has no shopping cart or payment service. External sellers’ terms apply to purchases from them. No current commercial offer of craft production for clients is advertised on the portal.')+'</p>'+link(l,d,local,'privacy',tr(l,'Confidentialité','Privacy'))+'</section>'
    elif s=='accessibility':
        title=tr(l,'Accessibilité','Accessibility')
        desc=tr(l,'Utiliser le portail et signaler une difficulté d’accès.','Use the portal and report an accessibility issue.')
        contact=link(l,d,local,'craft/contact',tr(l,'Signaler un problème','Report an issue'))
        body=f'<section class="section"><h2>{tr(l,"Naviguer au clavier","Keyboard navigation")}</h2><p>{tr(l,"Le premier lien permet d’aller au contenu. Utilisez Tab pour vous déplacer, Entrée ou Espace pour ouvrir les volets, et Échap pour fermer la recherche, un sous-menu ou une photographie agrandie.","The first link skips to the main content. Press Tab to move, Enter or Space to open disclosures, and Escape to close search, a submenu or an enlarged photograph.")}</p></section>'
        body+=f'<section class="section"><h2>{tr(l,"Périmètre des vérifications","Scope of checks")}</h2><p>{tr(l,"Le portail vise les WCAG 2.2 niveau AA. Les vérifications portent sur un échantillon de pages et de parcours en français et en anglais. La conformité complète du portail, des documents PDF et des services externes reste à établir.","The portal targets WCAG 2.2 level AA. Checks cover a sample of pages and journeys in French and English. Full conformance of the portal, PDF documents and external services remains to be established.")}</p></section>'
        body+=f'<section class="section"><h2>{tr(l,"Signaler une difficulté","Report an accessibility issue")}</h2><p>{tr(l,"Indiquez l’adresse de la page, l’action souhaitée et le problème rencontré. Vous pouvez demander un format adapté pour un document.","Include the page address, the action you were attempting and the issue you encountered. You can request a document in an alternative format.")}</p>{contact}</section>'
    elif s=='privacy':
        title=tr(l,'Confidentialité et données personnelles','Privacy and personal data')
        desc=tr(l,'Informations sur la navigation, les services externes et la correspondance.','Information about browsing, external services and correspondence.')
        body='<section class="section"><h2>'+tr(l,'Responsable et contact','Controller and contact')+'</h2><p>François Mathieu — Lux Ferox. <a href="mailto:'+EMAIL+'">'+EMAIL+'</a>.</p><h2>'+tr(l,'Navigation et services tiers','Browsing and external services')+'</h2><p>'+tr(l,'GitHub Pages héberge le portail et journalise notamment les adresses IP à des fins de sécurité. Le portail héberge ses polices de caractères. Les images provenant de collections externes peuvent transmettre des données techniques à leurs hébergeurs. Les liens externes (Amazon, réseaux sociaux, archives) relèvent des politiques de leurs opérateurs. Certaines fonctions du portail peuvent utiliser le stockage local du navigateur. Les services tiers, leurs transferts internationaux et les traceurs nécessitent un inventaire complémentaire.','GitHub Pages hosts the portal and logs IP addresses for security. The portal hosts its typefaces. Images from external collections may transmit technical data to their hosts. External links (Amazon, social networks, archives) are governed by their operators’ policies. Some portal features may use browser-local storage. Third-party services, international transfers and trackers require a further inventory.')+'</p><p><a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy</a> · <a href="https://policies.google.com/privacy">Google Privacy</a></p><h2>'+tr(l,'OCULUS : traitements locaux et distant facultatif','OCULUS: local processing and optional remote mode')+'</h2><p>'+tr(l,'Les questions adressées au guide d’accueil et les extraits sélectionnés sont traités dans le navigateur. Le contexte conversationnel est temporaire ; le bouton d’effacement ou le rechargement de la page le réinitialise. La 3D et la similarité sémantique locale sont facultatives. Lorsque la similarité est disponible et que vous l’activez, le navigateur peut télécharger les fichiers du modèle depuis un service tiers (Hugging Face et ses services de distribution), qui reçoit les données techniques de cette requête. Le modèle peut être mis en cache dans le navigateur ; la recherche locale ne transmet pas les questions à une API de génération. Le mode neuronal distant, activé par un clic distinct, transmet la question à Cloudflare et Groq (GPT-OSS-120B) ; Turnstile et un pseudonyme réseau quotidien servent à protéger les quotas. Si vous activez la mémoire facultative du mode automatique, deux échanges précédents au maximum (600 caractères au total) peuvent aussi être transmis. Cette mémoire reste dans la RAM du navigateur, sans stockage persistant ; décocher l’option, effacer le contexte ou recharger la page la supprime. Consultez les politiques de Cloudflare et Groq pour leurs conditions de traitement. Les durées et garanties contractuelles applicables à cette intégration restent à confirmer. Effacer la mémoire locale ne supprime pas les données déjà transmises aux prestataires. Évitez les données confidentielles.','Questions to the home guide and selected excerpts are processed in the browser. Conversation context is temporary; the clear button or reloading the page resets it. 3D and local semantic similarity are optional. When similarity is available and you enable it, the browser may download model files from a third-party service (Hugging Face and its distribution services), which receives technical request data. Model files may be cached locally; local search does not send questions to a generation API. Remote neural mode, enabled by a separate click, sends the question to Cloudflare and Groq (GPT-OSS-120B); Turnstile and a daily network pseudonym protect quotas. If optional automatic-mode memory is enabled, up to two previous exchanges (600 characters total) may also be sent. This memory stays in browser RAM without persistent storage; unchecking the option, clearing context or reloading the page erases it. Provider retention terms and periods must be verified separately. Clearing local memory does not delete data already sent to providers. Avoid confidential data.')+'</p><p><a href="https://www.cloudflare.com/privacypolicy/">Cloudflare</a> · <a href="https://console.groq.com/docs/your-data">Groq</a> · <a href="https://huggingface.co/privacy">Hugging Face</a></p><h2>'+tr(l,'Correspondance','Correspondence')+'</h2><p>'+tr(l,'Les messages envoyés volontairement par courriel peuvent contenir votre adresse, votre nom et les renseignements relatifs à votre demande. Ils servent à répondre aux demandes documentaires et aux échanges relatifs au portail (intérêt légitime), sous réserve des obligations légales applicables. La messagerie Gmail intervient dans leur acheminement et leur stockage. La durée de conservation dépend du traitement de la demande et des obligations applicables ; le calendrier précis reste à établir.','Voluntary emails may contain your address, name and enquiry details. They are used to answer documentary enquiries and correspondence about the portal (legitimate interest), subject to applicable legal obligations. Gmail handles transmission and storage. Retention depends on the enquiry and applicable obligations; a precise schedule remains to be established.')+'</p><h2>'+tr(l,'Vos droits','Your rights')+'</h2><p>'+tr(l,'Vous pouvez demander l’accès, la rectification, l’effacement, la limitation, et selon les conditions applicables la portabilité ou l’opposition, en écrivant à l’adresse ci-dessus. Vous pouvez saisir la CNIL.','You may request access, correction, deletion, restriction and, where applicable, portability or objection, by writing to the address above. You may lodge a complaint with the CNIL.')+' <a href="https://www.cnil.fr/">CNIL</a>.</p><p class="scope-note">'+tr(l,'Information provisoire : inventaire technique et règles de conservation à finaliser ; aucune certification de conformité RGPD n’est revendiquée.','Interim information: technical inventory and retention rules remain to be completed; no GDPR compliance certification is claimed.')+'</p></section>'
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
        assert all(f'data-enquiry-kind="{kind}"' in contact for kind in ('documentary','research','press','rights'))
        assert 'id="press"' in contact and 'data-email-copy' in contact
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
