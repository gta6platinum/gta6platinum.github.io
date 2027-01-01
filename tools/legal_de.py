# German store + policy pages. Exec'd by make_legal.py after its own definitions (same namespace).
LANGS = tuple(LANGS) + ("de",) if "de" not in LANGS else LANGS
PAY_JS = PAY_JS.replace("lang==='es'?'es_ES':", "lang==='es'?'es_ES':lang==='de'?'de_DE':lang==='fr'?'fr_FR':lang==='pt'?'pt_BR':", 1)

T["de"] = dict(
    dir="ltr", home="Start", back="Zurück zum kostenlosen Guide", lang_name="Deutsch",
    nav={"premium": "Platinum Pass", "terms": "AGB", "privacy": "Datenschutzerklärung", "refund": "Rückerstattungsrichtlinie", "contact": "Kontakt & Beschwerden"},
    updated="Zuletzt aktualisiert", foot="Inoffizielle Fanseite – nicht verbunden mit oder unterstützt von Rockstar Games oder Take-Two Interactive.",
    seller="GTA Guide to Platinum wird von einem saudischen Freiberufler mit einem saudischen Freiberufler-Dokument (freelance.sa) betrieben",
)

_SVGDE = {"Next up": "Als Nächstes", "Finish before chapter ends": "Vor Kapitelende erledigen", "Missable: magazine": "Verpassbar: Magazin",
          "Side mission nearby": "Nebenmission in der Nähe", "~14 h left": "~14 Std. übrig", "Platinum": "Platin", "Card sets": "Kartensets",
          "2 to go": "Noch 2", "3 missables left": "Noch 3 verpassbare", "Ch. 1": "Kap. 1", "Ch. 3": "Kap. 3", "Cards": "Karten"}

def _svg_de(fn):
    def g(L):
        out = fn("en")
        if L == "de":
            for a, b in sorted(_SVGDE.items(), key=lambda kv: -len(kv[0])):
                out = out.replace(">%s<" % e(a), ">%s<" % e(b)).replace('aria-label="%s"' % e(a), 'aria-label="%s"' % e(b))
        return out
    return g

FEATS["de"] = [
    ("Deine Platin-Route", "Eine sortierte Liste: erst, was du in deinem aktuellen Kapitel noch verpassen kannst (Verpassbares und zeitlich Begrenztes oben), dann die Gebiete, in denen für dich am meisten übrig ist – tippe auf eins und bekomm seine Liste.", _svg_de(svg_next)),
    ("Radar für Verpassbares", "Alles Verpassbare und zeitlich Begrenzte, das du noch nicht erledigt hast, von Kapitel 1 bis zu deinem, plus verpassbare Sammelobjekte – damit dir nichts für immer durchrutscht.", _svg_de(svg_radar)),
    ("Fortschrittsverlauf & Zeit bis zur Platin", "Dein Fortschritt in jeder Kategorie, ein Diagramm dessen, was du jeden Tag abgehakt hast, dein Tempo und eine Schätzung der Tage bis zu 100 %.", _svg_de(svg_stats)),
    ("Tracker für Kartensets", "Die Kartensets, die fast komplett sind, kommen zuerst – mit genau den Karten, die dir in jedem noch fehlen, wo du sie findest und der Belohnung für das fertige Set.", _svg_de(svg_sets)),
]
FREE["de"] = "Der Kapitel-Guide, die Karte mit deinen eigenen Markierungen, der Backup-Code und alle Listen bleiben kostenlos. Der Pass fügt nur die vier Tools oben hinzu."

PT["de"] = dict(
    email="Deine E-Mail (für die Quittung und um deinen Code wiederherzustellen)",
    agree="Ich stimme den <a href=\"/de/terms/\">AGB</a> und der <a href=\"/de/refund/\">Rückerstattungsrichtlinie</a> zu und verstehe, dass der digitale Inhalt direkt nach der Zahlung bereitgestellt wird.",
    buy="Weiter zu PayPal", have="Du hast schon einen Code?", act="Auf diesem Gerät aktivieren", wait="Einen Moment …",
    err={"bad_email": "Prüf deine E-Mail-Adresse.", "must_accept_terms": "Setz zuerst das Häkchen.", "country_blocked": "Leider sind Zahlungen in deinem Land nicht verfügbar.", "rate": "Zu viele Versuche. Warte eine Minute.",
         "invalid_code": "Dieser Code ist ungültig.", "device_limit": "Dieser Code ist schon auf 3 Geräten aktiv. Kontaktiere uns, um ihn zurückzusetzen.", "bad_code": "Codes sehen so aus: PLAT-XXXX-XXXX-XXXX.", "not_paid": "Die Zahlung ist noch nicht angekommen. Warte eine Minute und lade neu.", "default": "Etwas ist schiefgelaufen. Versuch es noch einmal oder kontaktiere uns."},
    ok="Platinum Pass ist auf diesem Gerät aktiv. Öffne die Checkliste, um ihn zu nutzen.", open="Checkliste öffnen",
    done_t="Zahlung erhalten", done_d="Dein Aktivierungscode für Platinum Pass", done_save="Speichere diesen Code. Damit schaltest du Platinum Pass auf bis zu 3 deiner Geräte frei.",
    done_wait="Deine Zahlung wird geprüft …", done_wait2="Deine Zahlung wird mit PayPal bestätigt – das dauert meist ein paar Sekunden …")

_o_premium, _o_terms, _o_privacy, _o_refund, _o_contact, _o_seller = premium, terms, privacy, refund, contact, seller

def seller(L):
    if L != "de": return _o_seller(L)
    s = T[L]["seller"]
    if SELLER_DOC: s += ", Dokument-Nr. %s" % SELLER_DOC
    return s + "."

def premium(L):
    if L != "de": return _o_premium(L)
    f = "".join('<div class="feat">%s<div><h3>%s</h3><p>%s</p></div></div>' % (fn(L), e(h), e(p)) for h, p, fn in FEATS[L]) + '<p class="muted">%s</p>' % e(FREE[L])
    pm = '<div class="pm">' + "".join("<span>%s</span>" % m for m in METHODS) + "</div>"
    btn = ("%s" if PAY_OPEN else '<span class="buy" aria-disabled="true">%s</span>')
    return ("Platinum Pass – Extra-Tools für den GTA-6-Guide",
            "Eine kleine Einmalzahlung schaltet vier Extra-Tools in der Checkliste von GTA Guide to Platinum frei. Der Guide selbst bleibt zu 100 % kostenlos.",
            '<p class="lead">Die vollständige Checkliste, die Karte und alle Guides bleiben für alle kostenlos. Platinum Pass fügt vier Tools hinzu und unterstützt die Seite.</p>'
            '<h2>Was du bekommst</h2>' + f +
            '<div class="price"><b>%s US$</b><span>Einmalzahlung · kein Abo · keine Verlängerung</span></div>' % PRICE_USD +
            (btn % (buy_form("de") if PAY_OPEN else "Zahlungen bald möglich")) +
            '<p class="muted">Der Preis ist der Endpreis in US-Dollar. Sichere Zahlung über PayPal, mit deinem PayPal-Konto oder per Karte, wenn PayPal das in deinem Land anbietet:</p>' + pm +
            '<h2>So funktioniert es</h2><ol><li>Tippe auf den Button und zahle auf der sicheren Zahlungsseite.</li><li>Du bekommst deinen Aktivierungscode sofort auf dem Bildschirm, und die Tools werden auf diesem Gerät freigeschaltet. Speichere den Code. Verloren? <a href="/de/contact/">Schreib uns</a> von der E-Mail-Adresse, mit der du bezahlt hast, und wir schicken ihn dir.</li>'
            '<li>Mit dem Code schaltest du dieselben Tools auf bis zu 3 deiner Geräte oder Browser frei.</li></ol>'
            '<h2>Gut zu wissen</h2><ul><li>Es ist ein digitales Produkt – es wird nichts verschickt.</li><li>Dein Fortschritt wird weiter auf deinem Gerät gespeichert; der Pass braucht kein Konto.</li>'
            '<li>Problem mit einer Zahlung oder Aktivierung? Sieh dir die <a href="/de/refund/">Rückerstattungsrichtlinie</a> an oder <a href="/de/contact/">kontaktiere uns</a>.</li></ul>')

def terms(L):
    if L != "de": return _o_terms(L)
    S = seller(L)
    return ("Allgemeine Geschäftsbedingungen", "Die Bedingungen für die Nutzung von gta6platinum.com und den Kauf von Platinum Pass.",
        "<p>%s Mit der Nutzung von gta6platinum.com stimmst du diesen Bedingungen zu.</p>" % S +
        "<h2>1. Der kostenlose Guide</h2><p>Der Guide, die Checkliste, die Karte und die Fundortseiten sind kostenlos. Sie beruhen auf Spieler-Guides und eigener Recherche und können Fehler oder Lücken enthalten. Die Nutzung erfolgt nach eigenem Ermessen; wir haften nicht für verlorenen Fortschritt oder verpasste Sammelobjekte oder Trophäen in deinem Spiel.</p>"
        "<h2>2. Inoffizielle Fanseite</h2><p>Diese Seite ist nicht mit Rockstar Games oder Take-Two Interactive verbunden und wird nicht von ihnen unterstützt. Grand Theft Auto und GTA sind ihre Marken. Kartendaten und Fotos werden ihren Quellen zugeschrieben.</p>"
        "<h2>3. Platinum Pass</h2><ul><li>Platinum Pass ist ein einmaliger digitaler Kauf (%s US$), der Extra-Tools auf dieser Seite freischaltet. Es gibt kein Abo und keine automatische Verlängerung.</li>"
        "<li>Der angezeigte Preis ist der Endpreis. Die Zahlung wird von PayPal abgewickelt; wir sehen oder speichern niemals deine Karten- oder PayPal-Zugangsdaten.</li>"
        "<li>Der Pass ist eine persönliche Lizenz für bis zu 3 deiner Geräte oder Browser. Er darf nicht weiterverkauft oder öffentlich geteilt werden.</li>"
        "<li>Der Zugang wird nach erfolgreicher Zahlung sofort bereitgestellt, mit einem Aktivierungscode auf dem Bildschirm.</li>"
        "<li>Der Pass gibt Zugang zu den auf der Seite Platinum Pass beschriebenen Tools, solange wir sie auf dieser Seite anbieten. Ein Zugang für einen festen Zeitraum wird nicht garantiert. Sollten wir Platinum Pass einstellen, kündigen wir das mindestens 30 Tage vorher auf der Seite an.</li></ul>" % PRICE_USD +
        "<h2>4. Rückerstattungen</h2><p>Siehe die <a href=\"/de/refund/\">Rückerstattungsrichtlinie</a>.</p>"
        "<h2>5. Zulässige Nutzung</h2><p>Versuche nicht, die Seite, ihre Zahlungen oder Schutzmaßnahmen zu beschädigen, zu überlasten oder zu umgehen, und sende über das Vorschlagsformular keinen Spam oder schädlichen Inhalt.</p>"
        "<h2>6. Änderungen</h2><p>Wir können diese Bedingungen aktualisieren. Das Datum unten zeigt die neueste Fassung. Änderungen gelten ab dem angegebenen Datum und betreffen keine Käufe, die unter der vorherigen Fassung bereits abgeschlossen wurden.</p>"
        "<h2>7. Anwendbares Recht</h2><p>Diese Bedingungen unterliegen dem Recht des Königreichs Saudi-Arabien.</p>"
        "<h2>8. Kontakt</h2><p><a href=\"mailto:%s\">%s</a> – siehe <a href=\"/de/contact/\">Kontakt & Beschwerden</a>.</p>" % (EMAIL, EMAIL))

def privacy(L):
    if L != "de": return _o_privacy(L)
    return ("Datenschutzerklärung", "Was gta6platinum.com über dich speichert – und was nicht.",
        "<p>%s Wir erheben so wenig wie möglich.</p>" % seller(L) +
        "<h2>Was auf deinem Gerät bleibt</h2><p>Dein Checklisten-Fortschritt, deine Sprache und dein Kapitel werden im lokalen Speicher deines Browsers gespeichert. Sie werden nicht an uns gesendet. Wenn du deine Browserdaten löschst, sind sie weg.</p>"
        "<h2>Was wir erhalten</h2><ul><li><b>Vorschläge:</b> Wenn du das Formular nutzt, erhalten wir den Text und den Link, den du eingibst. Gib keine persönlichen Daten ein.</li>"
        "<li><b>Käufe von Platinum Pass:</b> deine E-Mail-Adresse, die Zahlungsreferenz, Betrag und Datum sowie deinen Aktivierungsstatus (einschließlich der Zahl aktivierter Geräte). Wir nutzen diese Daten nur, um deinen Pass bereitzustellen und wiederherzustellen, Rückerstattungen zu bearbeiten und gesetzliche Aufbewahrungspflichten zu erfüllen.</li>"
        "<li><b>Kartendaten:</b> werden nur im Bezahlvorgang von PayPal eingegeben. Wir sehen oder speichern niemals Kartennummern oder PayPal-Zugangsdaten.</li></ul>"
        "<h2>Dienste, die wir nutzen</h2><p>Die Seite wird auf GitHub Pages gehostet und nutzt Google Fonts, daher können diese Dienste beim Laden einer Seite deine IP-Adresse sehen. Zahlungen laufen über PayPal und unterliegen der Datenschutzerklärung von PayPal. Links zu Discord, YouTube oder anderen Seiten unterliegen deren eigenen Richtlinien.</p>"
        "<h2>Keine Werbung, kein Tracking</h2><p>Wir schalten keine Werbung und nutzen keine Analyse-Tracker oder Werbe-Cookies, und wir verkaufen deine Daten niemals.</p>"
        "<h2>Speicherdauer</h2><p>Kaufdaten werden so lange aufbewahrt, wie es das Gesetz für Finanzunterlagen verlangt; Vorschläge werden nach der Bearbeitung gelöscht.</p>"
        "<h2>Deine Rechte</h2><p>Nach dem saudischen Gesetz zum Schutz personenbezogener Daten kannst du Auskunft darüber verlangen, was wir über dich speichern, es berichtigen oder löschen lassen (außer Unterlagen, die wir gesetzlich aufbewahren müssen). Schreib an <a href=\"mailto:%s\">%s</a>.</p>" % (EMAIL, EMAIL))

def refund(L):
    if L != "de": return _o_refund(L)
    return ("Rückerstattungsrichtlinie", "Wann und wie du die Zahlung für Platinum Pass zurückbekommst.",
        "<p>Platinum Pass ist ein digitales Produkt, das sofort bereitgestellt wird, deshalb funktionieren Rückerstattungen etwas anders als bei physischen Waren.</p>"
        "<h2>Du bekommst eine volle Rückerstattung, wenn innerhalb von 7 Tagen nach dem Kauf:</h2><ul><li>der Pass nicht freigeschaltet wurde und wir das nicht innerhalb von 3 Werktagen nach deiner Nachricht beheben können;</li>"
        "<li>dir doppelt oder ein falscher Betrag berechnet wurde (doppelte Abbuchungen werden immer erstattet);</li><li>die Tools nicht wie auf der <a href=\"/de/premium/\">Seite Platinum Pass</a> beschrieben funktionieren und wir das nicht beheben können.</li></ul>"
        "<h2>Wann wir nicht erstatten können</h2><p>Wenn der Pass aktiviert wurde und die Tools wie beschrieben funktionieren, erstatten wir nicht bei bloßer Meinungsänderung, da der digitale Inhalt im Moment des Kaufs vollständig bereitgestellt wurde. Dem stimmst du beim Bezahlen zu.</p>"
        "<h2>So beantragst du sie</h2><ol><li>Schreib an <a href=\"mailto:%s\">%s</a> von der E-Mail-Adresse, mit der du bezahlt hast, mit der Zahlungsreferenz (sie steht in deiner Quittung).</li>"
        "<li>Wir antworten innerhalb von 2 Werktagen.</li><li>Genehmigte Rückerstattungen gehen über PayPal an das Konto oder die Karte zurück, mit dem bzw. der du bezahlt hast. PayPal zeigt sie meist innerhalb weniger Tage an; bei einer Karte kann es je nach Bank länger dauern.</li></ol>"
        "<p>Bei einer Rückerstattung wird der Pass auf allen Geräten deaktiviert.</p>" % (EMAIL, EMAIL))

def contact(L):
    if L != "de": return _o_contact(L)
    return ("Kontakt & Beschwerden", "So erreichst du GTA Guide to Platinum bei Fragen, Zahlungsproblemen, Beschwerden und Vorschlägen.",
        "<p>%s</p>" % seller(L) +
        "<h2>E-Mail</h2><p><a href=\"mailto:%s\">%s</a> – für Fragen, Probleme mit Platinum Pass, Rückerstattungen und Beschwerden. Wir antworten innerhalb von 2 Werktagen.</p>" % (EMAIL, EMAIL) +
        "<h2>Beschwerden und Vorschläge</h2><ul><li>Schick deine Beschwerde per E-Mail mit so vielen Details wie möglich (und der Zahlungsreferenz, wenn es um einen Kauf geht). Wir bestätigen den Eingang und antworten innerhalb von 2 Werktagen.</li>"
        "<li>Einen falschen Fundort oder etwas Fehlendes im Guide gefunden? Nutz den Button unten in der <a href=\"/\">Checkliste</a> – keine E-Mail nötig.</li>"
        "<li>Community und schnelle Fragen: <a href=\"https://discord.gg/abvaz7gcze\" rel=\"noopener\">unser Discord</a>.</li></ul>"
        "<h2>Wenn du nicht zufrieden bist</h2><p>Kunden in Saudi-Arabien können sich auch an das Handelsministerium wenden (Anruf unter 1900 oder über seine offizielle Beschwerde-App).</p>")
