# French store + policy pages. Exec'd by make_legal.py after its own definitions (same namespace).
# PayPal locale for fr is already patched in legal_de.py.
LANGS = tuple(LANGS) + ("fr",) if "fr" not in LANGS else LANGS

T["fr"] = dict(
    dir="ltr", home="Accueil", back="Retour au guide gratuit", lang_name="Français",
    nav={"premium": "Platinum Pass", "terms": "Conditions générales", "privacy": "Politique de confidentialité", "refund": "Politique de remboursement", "contact": "Contact et réclamations"},
    updated="Dernière mise à jour", foot="Site de fans non officiel – non affilié à Rockstar Games ni à Take-Two Interactive, et non approuvé par eux.",
    seller="GTA Guide to Platinum est géré par un travailleur indépendant saoudien titulaire d'un document de travail indépendant saoudien (freelance.sa)",
)

_SVGFR = {"Next up": "Ensuite", "Finish before chapter ends": "À finir avant la fin du chapitre", "Missable: magazine": "Ratable : magazine",
          "Side mission nearby": "Mission annexe à proximité", "~14 h left": "~14 h restantes", "Platinum": "Platine", "Card sets": "Collections de cartes",
          "2 to go": "Encore 2", "3 missables left": "Encore 3 ratables", "Ch. 1": "Chap. 1", "Ch. 3": "Chap. 3", "Cards": "Cartes"}

def _svg_fr(fn):
    def g(L):
        out = fn("en")
        if L == "fr":
            for a, b in sorted(_SVGFR.items(), key=lambda kv: -len(kv[0])):
                out = out.replace(">%s<" % e(a), ">%s<" % e(b)).replace('aria-label="%s"' % e(a), 'aria-label="%s"' % e(b))
        return out
    return g

FEATS["fr"] = [
    ("Ton itinéraire vers le platine", "Une seule liste ordonnée : d'abord ce que tu peux encore rater dans ton chapitre actuel (éléments ratables et limités dans le temps en haut), puis les zones où il te reste le plus – touches-en une pour avoir sa liste.", _svg_fr(svg_next)),
    ("Radar des éléments ratables", "Tous les éléments ratables et limités dans le temps que tu n'as pas encore faits, du chapitre 1 jusqu'au tien, plus les objets à collectionner ratables – pour que rien ne t'échappe pour toujours.", _svg_fr(svg_radar)),
    ("Historique de progression et temps jusqu'au platine", "Ta progression dans chaque catégorie, un graphique de ce que tu as coché chaque jour, ton rythme et une estimation des jours restants jusqu'au 100 %.", _svg_fr(svg_stats)),
    ("Suivi des collections de cartes", "Les collections de cartes presque complètes passent en premier – avec exactement les cartes qu'il te manque dans chacune, où les trouver et la récompense de la collection terminée.", _svg_fr(svg_sets)),
]
FREE["fr"] = "Le guide par chapitre, la carte avec tes propres repères, le code de sauvegarde et toutes les listes restent gratuits. Le Pass ajoute seulement les quatre outils ci-dessus."

PT["fr"] = dict(
    email="Ton e-mail (pour le reçu et pour récupérer ton code)",
    agree="J'accepte les <a href=\"/fr/terms/\">conditions générales</a> et la <a href=\"/fr/refund/\">politique de remboursement</a>, et je comprends que le contenu numérique est fourni dès le paiement.",
    buy="Continuer vers PayPal", have="Tu as déjà un code ?", act="Activer sur cet appareil", wait="Un instant…",
    err={"bad_email": "Vérifie ton adresse e-mail.", "must_accept_terms": "Coche d'abord la case.", "country_blocked": "Désolé, les paiements ne sont pas disponibles dans ton pays.", "rate": "Trop de tentatives. Attends une minute.",
         "invalid_code": "Ce code n'est pas valide.", "device_limit": "Ce code est déjà actif sur 3 appareils. Contacte-nous pour le réinitialiser.", "bad_code": "Les codes ressemblent à ceci : PLAT-XXXX-XXXX-XXXX.", "not_paid": "Le paiement n'est pas encore arrivé. Attends une minute et recharge la page.", "default": "Un problème est survenu. Réessaie ou contacte-nous."},
    ok="Le Platinum Pass est actif sur cet appareil. Ouvre la checklist pour l'utiliser.", open="Ouvrir la checklist",
    done_t="Paiement reçu", done_d="Ton code d'activation du Platinum Pass", done_save="Garde ce code. Il débloque le Platinum Pass sur jusqu'à 3 de tes appareils.",
    done_wait="Vérification de ton paiement…", done_wait2="Confirmation de ton paiement avec PayPal – ça prend généralement quelques secondes…")

_f_premium, _f_terms, _f_privacy, _f_refund, _f_contact, _f_seller = premium, terms, privacy, refund, contact, seller

def seller(L):
    if L != "fr": return _f_seller(L)
    s = T[L]["seller"]
    if SELLER_DOC: s += ", document n° %s" % SELLER_DOC
    return s + "."

def premium(L):
    if L != "fr": return _f_premium(L)
    f = "".join('<div class="feat">%s<div><h3>%s</h3><p>%s</p></div></div>' % (fn(L), e(h), e(p)) for h, p, fn in FEATS[L]) + '<p class="muted">%s</p>' % e(FREE[L])
    pm = '<div class="pm">' + "".join("<span>%s</span>" % m for m in METHODS) + "</div>"
    btn = ("%s" if PAY_OPEN else '<span class="buy" aria-disabled="true">%s</span>')
    return ("Platinum Pass – outils en plus pour le guide GTA 6",
            "Un petit paiement unique débloque quatre outils en plus dans la checklist de GTA Guide to Platinum. Le guide lui-même reste 100 % gratuit.",
            '<p class="lead">La checklist complète, la carte et tous les guides restent gratuits pour tout le monde. Le Platinum Pass ajoute quatre outils et soutient le site.</p>'
            '<h2>Ce que tu obtiens</h2>' + f +
            '<div class="price"><b>%s $ US</b><span>Paiement unique · sans abonnement · sans renouvellement</span></div>' % PRICE_USD +
            (btn % (buy_form("fr") if PAY_OPEN else "Paiements bientôt disponibles")) +
            '<p class="muted">Le prix est le prix final en dollars américains. Paiement sécurisé via PayPal, avec ton compte PayPal ou par carte si PayPal le propose dans ton pays :</p>' + pm +
            '<h2>Comment ça marche</h2><ol><li>Touche le bouton et paie sur la page de paiement sécurisée.</li><li>Tu reçois immédiatement ton code d\'activation à l\'écran, et les outils se débloquent sur cet appareil. Garde le code. Tu l\'as perdu ? <a href="/fr/contact/">Écris-nous</a> depuis l\'adresse e-mail utilisée pour payer et on te le renverra.</li>'
            '<li>Avec le code, tu débloques les mêmes outils sur jusqu\'à 3 de tes appareils ou navigateurs.</li></ol>'
            '<h2>Bon à savoir</h2><ul><li>C\'est un produit numérique – rien n\'est expédié.</li><li>Ta progression reste enregistrée sur ton appareil ; le Pass ne demande pas de compte.</li>'
            '<li>Un problème de paiement ou d\'activation ? Consulte la <a href="/fr/refund/">politique de remboursement</a> ou <a href="/fr/contact/">contacte-nous</a>.</li></ul>')

def terms(L):
    if L != "fr": return _f_terms(L)
    S = seller(L)
    return ("Conditions générales", "Les conditions d'utilisation de gta6platinum.com et d'achat du Platinum Pass.",
        "<p>%s En utilisant gta6platinum.com, tu acceptes ces conditions.</p>" % S +
        "<h2>1. Le guide gratuit</h2><p>Le guide, la checklist, la carte et les pages d'emplacements sont gratuits. Ils reposent sur des guides de joueurs et nos propres recherches, et peuvent contenir des erreurs ou des lacunes. Tu les utilises à ta propre discrétion ; nous ne sommes pas responsables d'une progression perdue ni d'objets à collectionner ou de trophées ratés dans ta partie.</p>"
        "<h2>2. Site de fans non officiel</h2><p>Ce site n'est ni affilié à Rockstar Games ou Take-Two Interactive, ni approuvé par eux. Grand Theft Auto et GTA sont leurs marques. Les données de carte et les photos sont attribuées à leurs sources.</p>"
        "<h2>3. Platinum Pass</h2><ul><li>Le Platinum Pass est un achat numérique unique (%s $ US) qui débloque des outils en plus sur ce site. Il n'y a ni abonnement ni renouvellement automatique.</li>"
        "<li>Le prix affiché est le prix final. Le paiement est traité par PayPal ; nous ne voyons ni ne conservons jamais tes données de carte ou tes identifiants PayPal.</li>"
        "<li>Le Pass est une licence personnelle pour jusqu'à 3 de tes appareils ou navigateurs. Il ne peut pas être revendu ni partagé publiquement.</li>"
        "<li>L'accès est fourni immédiatement après un paiement réussi, avec un code d'activation à l'écran.</li>"
        "<li>Le Pass donne accès aux outils décrits sur la page Platinum Pass tant que nous les proposons sur ce site. Un accès pour une durée déterminée n'est pas garanti. Si nous arrêtons le Platinum Pass, nous l'annoncerons sur le site au moins 30 jours à l'avance.</li></ul>" % PRICE_USD +
        "<h2>4. Remboursements</h2><p>Voir la <a href=\"/fr/refund/\">politique de remboursement</a>.</p>"
        "<h2>5. Utilisation autorisée</h2><p>N'essaie pas d'endommager, de surcharger ou de contourner le site, ses paiements ou ses protections, et n'envoie pas de spam ni de contenu malveillant via le formulaire de suggestions.</p>"
        "<h2>6. Modifications</h2><p>Nous pouvons mettre à jour ces conditions. La date ci-dessous indique la version la plus récente. Les modifications s'appliquent à partir de la date indiquée et ne concernent pas les achats déjà effectués sous la version précédente.</p>"
        "<h2>7. Droit applicable</h2><p>Ces conditions sont régies par le droit du Royaume d'Arabie saoudite.</p>"
        "<h2>8. Contact</h2><p><a href=\"mailto:%s\">%s</a> – voir <a href=\"/fr/contact/\">Contact et réclamations</a>.</p>" % (EMAIL, EMAIL))

def privacy(L):
    if L != "fr": return _f_privacy(L)
    return ("Politique de confidentialité", "Ce que gta6platinum.com conserve sur toi – et ce qu'il ne conserve pas.",
        "<p>%s Nous collectons le moins possible.</p>" % seller(L) +
        "<h2>Ce qui reste sur ton appareil</h2><p>Ta progression dans la checklist, ta langue et ton chapitre sont enregistrés dans le stockage local de ton navigateur. Ils ne nous sont pas envoyés. Si tu effaces les données de ton navigateur, ils disparaissent.</p>"
        "<h2>Ce que nous recevons</h2><ul><li><b>Suggestions :</b> si tu utilises le formulaire, nous recevons le texte et le lien que tu saisis. N'y mets pas de données personnelles.</li>"
        "<li><b>Achats du Platinum Pass :</b> ton adresse e-mail, la référence du paiement, le montant et la date, ainsi que ton statut d'activation (y compris le nombre d'appareils activés). Nous utilisons ces données uniquement pour fournir et récupérer ton Pass, traiter les remboursements et respecter les obligations légales de conservation.</li>"
        "<li><b>Données de carte :</b> elles ne sont saisies que dans le paiement PayPal. Nous ne voyons ni ne conservons jamais de numéros de carte ou d'identifiants PayPal.</li></ul>"
        "<h2>Services que nous utilisons</h2><p>Le site est hébergé sur GitHub Pages et utilise Google Fonts, ces services peuvent donc voir ton adresse IP quand une page se charge. Les paiements passent par PayPal et sont soumis à la politique de confidentialité de PayPal. Les liens vers Discord, YouTube ou d'autres sites sont soumis à leurs propres politiques.</p>"
        "<h2>Pas de publicité, pas de suivi</h2><p>Nous n'affichons pas de publicité et n'utilisons ni traceurs d'analyse ni cookies publicitaires, et nous ne vendons jamais tes données.</p>"
        "<h2>Durée de conservation</h2><p>Les données d'achat sont conservées aussi longtemps que la loi l'exige pour les documents financiers ; les suggestions sont supprimées une fois traitées.</p>"
        "<h2>Tes droits</h2><p>En vertu de la loi saoudienne sur la protection des données personnelles, tu peux demander à savoir ce que nous conservons sur toi, le faire corriger ou le faire supprimer (sauf les documents que nous devons conserver légalement). Écris à <a href=\"mailto:%s\">%s</a>.</p>" % (EMAIL, EMAIL))

def refund(L):
    if L != "fr": return _f_refund(L)
    return ("Politique de remboursement", "Quand et comment récupérer le paiement du Platinum Pass.",
        "<p>Le Platinum Pass est un produit numérique fourni immédiatement, c'est pourquoi les remboursements fonctionnent un peu différemment des biens physiques.</p>"
        "<h2>Tu obtiens un remboursement complet si, dans les 7 jours suivant l'achat :</h2><ul><li>le Pass ne s'est pas débloqué et nous ne pouvons pas le corriger dans les 3 jours ouvrés suivant ton message ;</li>"
        "<li>tu as été débité deux fois ou d'un montant incorrect (les doubles débits sont toujours remboursés) ;</li><li>les outils ne fonctionnent pas comme décrit sur la <a href=\"/fr/premium/\">page Platinum Pass</a> et nous ne pouvons pas le corriger.</li></ul>"
        "<h2>Quand nous ne pouvons pas rembourser</h2><p>Si le Pass a été activé et que les outils fonctionnent comme décrit, nous ne remboursons pas pour un simple changement d'avis, car le contenu numérique a été entièrement fourni au moment de l'achat. Tu l'acceptes au moment de payer.</p>"
        "<h2>Comment le demander</h2><ol><li>Écris à <a href=\"mailto:%s\">%s</a> depuis l'adresse e-mail utilisée pour payer, avec la référence du paiement (elle figure sur ton reçu).</li>"
        "<li>Nous répondons sous 2 jours ouvrés.</li><li>Les remboursements acceptés reviennent via PayPal sur le compte ou la carte utilisés pour payer. PayPal les affiche généralement en quelques jours ; pour une carte, cela peut prendre plus longtemps selon ta banque.</li></ol>"
        "<p>En cas de remboursement, le Pass est désactivé sur tous les appareils.</p>" % (EMAIL, EMAIL))

def contact(L):
    if L != "fr": return _f_contact(L)
    return ("Contact et réclamations", "Comment joindre GTA Guide to Platinum pour des questions, des problèmes de paiement, des réclamations et des suggestions.",
        "<p>%s</p>" % seller(L) +
        "<h2>E-mail</h2><p><a href=\"mailto:%s\">%s</a> – pour les questions, les problèmes avec le Platinum Pass, les remboursements et les réclamations. Nous répondons sous 2 jours ouvrés.</p>" % (EMAIL, EMAIL) +
        "<h2>Réclamations et suggestions</h2><ul><li>Envoie ta réclamation par e-mail avec le plus de détails possible (et la référence du paiement s'il s'agit d'un achat). Nous en accusons réception et répondons sous 2 jours ouvrés.</li>"
        "<li>Tu as trouvé un emplacement erroné ou quelque chose qui manque dans le guide ? Utilise le bouton en bas de la <a href=\"/\">checklist</a> – pas besoin d'e-mail.</li>"
        "<li>Communauté et questions rapides : <a href=\"https://discord.gg/abvaz7gcze\" rel=\"noopener\">notre Discord</a>.</li></ul>"
        "<h2>Si tu n'es pas satisfait</h2><p>Les clients en Arabie saoudite peuvent aussi contacter le ministère du Commerce (par téléphone au 1900 ou via son application officielle de réclamations).</p>")
