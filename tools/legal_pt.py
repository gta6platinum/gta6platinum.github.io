# Brazilian Portuguese store + policy pages. Exec'd by make_legal.py after its own definitions (same namespace).
# PayPal locale for pt (pt_BR) is already patched in legal_de.py.
LANGS = tuple(LANGS) + ("pt",) if "pt" not in LANGS else LANGS

T["pt"] = dict(
    dir="ltr", home="Início", back="Voltar ao guia grátis", lang_name="Português",
    nav={"premium": "Platinum Pass", "terms": "Termos e condições", "privacy": "Política de privacidade", "refund": "Política de reembolso", "contact": "Contato e reclamações"},
    updated="Última atualização", foot="Site de fã não oficial – sem afiliação nem aprovação da Rockstar Games ou da Take-Two Interactive.",
    seller="O GTA Guide to Platinum é mantido por um profissional autônomo saudita com documento de trabalho autônomo saudita (freelance.sa)",
)

_SVGPT = {"Next up": "A seguir", "Finish before chapter ends": "Termine antes do fim do capítulo", "Missable: magazine": "Perdível: revista",
          "Side mission nearby": "Missão secundária por perto", "~14 h left": "~14 h restantes", "Platinum": "Platina", "Card sets": "Conjuntos de cartas",
          "2 to go": "Faltam 2", "3 missables left": "Faltam 3 perdíveis", "Ch. 1": "Cap. 1", "Ch. 3": "Cap. 3", "Cards": "Cartas"}

def _svg_pt(fn):
    def g(L):
        out = fn("en")
        if L == "pt":
            for a, b in sorted(_SVGPT.items(), key=lambda kv: -len(kv[0])):
                out = out.replace(">%s<" % e(a), ">%s<" % e(b)).replace('aria-label="%s"' % e(a), 'aria-label="%s"' % e(b))
        return out
    return g

FEATS["pt"] = [
    ("Sua rota para a Platina", "Uma única lista ordenada: primeiro o que você ainda pode perder no seu capítulo atual (perdíveis e coisas com tempo limitado no topo), depois as áreas onde mais coisas faltam para você – toque numa para ver a lista dela.", _svg_pt(svg_next)),
    ("Radar de perdíveis", "Todos os perdíveis e coisas com tempo limitado que você ainda não fez, do Capítulo 1 até o seu, mais os colecionáveis perdíveis – para nada escapar para sempre.", _svg_pt(svg_radar)),
    ("Histórico de progresso e tempo até a Platina", "Seu progresso em cada categoria, um gráfico do que você marcou a cada dia, seu ritmo e uma estimativa dos dias que faltam até os 100%.", _svg_pt(svg_stats)),
    ("Rastreador de conjuntos de cartas", "Os conjuntos de cartas mais perto de completar vêm primeiro – com exatamente as cartas que faltam em cada um, onde achá-las e a recompensa do conjunto completo.", _svg_pt(svg_sets)),
]
FREE["pt"] = "O guia por capítulo, o mapa com seus próprios marcadores, o código de backup e todas as listas continuam grátis. O Pass só adiciona as quatro ferramentas acima."

PT["pt"] = dict(
    email="Seu e-mail (para o recibo e para recuperar seu código)",
    agree="Aceito os <a href=\"/pt/terms/\">termos e condições</a> e a <a href=\"/pt/refund/\">política de reembolso</a>, e entendo que o conteúdo digital é entregue assim que o pagamento é feito.",
    buy="Continuar para o PayPal", have="Já tem um código?", act="Ativar neste dispositivo", wait="Um momento…",
    err={"bad_email": "Confira seu endereço de e-mail.", "must_accept_terms": "Marque a caixa antes.", "country_blocked": "Desculpe, os pagamentos não estão disponíveis no seu país.", "rate": "Tentativas demais. Espere um minuto.",
         "invalid_code": "Esse código não é válido.", "device_limit": "Esse código já está ativo em 3 dispositivos. Fale com a gente para redefini-lo.", "bad_code": "Os códigos são assim: PLAT-XXXX-XXXX-XXXX.", "not_paid": "O pagamento ainda não chegou. Espere um minuto e recarregue a página.", "default": "Algo deu errado. Tente de novo ou fale com a gente."},
    ok="O Platinum Pass está ativo neste dispositivo. Abra o checklist para usá-lo.", open="Abrir o checklist",
    done_t="Pagamento recebido", done_d="Seu código de ativação do Platinum Pass", done_save="Guarde este código. Ele desbloqueia o Platinum Pass em até 3 dos seus dispositivos.",
    done_wait="Verificando seu pagamento…", done_wait2="Confirmando seu pagamento com o PayPal – geralmente leva alguns segundos…")

_p_premium, _p_terms, _p_privacy, _p_refund, _p_contact, _p_seller = premium, terms, privacy, refund, contact, seller

def seller(L):
    if L != "pt": return _p_seller(L)
    s = T[L]["seller"]
    if SELLER_DOC: s += ", documento nº %s" % SELLER_DOC
    return s + "."

def premium(L):
    if L != "pt": return _p_premium(L)
    f = "".join('<div class="feat">%s<div><h3>%s</h3><p>%s</p></div></div>' % (fn(L), e(h), e(p)) for h, p, fn in FEATS[L]) + '<p class="muted">%s</p>' % e(FREE[L])
    pm = '<div class="pm">' + "".join("<span>%s</span>" % m for m in METHODS) + "</div>"
    btn = ("%s" if PAY_OPEN else '<span class="buy" aria-disabled="true">%s</span>')
    return ("Platinum Pass – ferramentas extras para o guia de GTA 6",
            "Um pequeno pagamento único desbloqueia quatro ferramentas extras no checklist do GTA Guide to Platinum. O guia em si continua 100% grátis.",
            '<p class="lead">O checklist completo, o mapa e todos os guias continuam grátis para todo mundo. O Platinum Pass adiciona quatro ferramentas e apoia o site.</p>'
            '<h2>O que você recebe</h2>' + f +
            '<div class="price"><b>US$ %s</b><span>Pagamento único · sem assinatura · sem renovação</span></div>' % PRICE_USD +
            (btn % (buy_form("pt") if PAY_OPEN else "Pagamentos disponíveis em breve")) +
            '<p class="muted">O preço é o valor final em dólares americanos. Pagamento seguro pelo PayPal, com sua conta PayPal ou com cartão, se o PayPal oferecer isso no seu país:</p>' + pm +
            '<h2>Como funciona</h2><ol><li>Toque no botão e pague na página de pagamento segura.</li><li>Você recebe na hora seu código de ativação na tela, e as ferramentas são desbloqueadas neste dispositivo. Guarde o código. Perdeu? <a href="/pt/contact/">Escreva para a gente</a> do e-mail usado no pagamento e nós o enviamos de novo.</li>'
            '<li>Com o código, você desbloqueia as mesmas ferramentas em até 3 dos seus dispositivos ou navegadores.</li></ol>'
            '<h2>Bom saber</h2><ul><li>É um produto digital – nada é enviado pelo correio.</li><li>Seu progresso continua salvo no seu dispositivo; o Pass não precisa de conta.</li>'
            '<li>Problema no pagamento ou na ativação? Veja a <a href="/pt/refund/">política de reembolso</a> ou <a href="/pt/contact/">fale com a gente</a>.</li></ul>')

def terms(L):
    if L != "pt": return _p_terms(L)
    S = seller(L)
    return ("Termos e condições", "Os termos de uso do gta6platinum.com e de compra do Platinum Pass.",
        "<p>%s Ao usar o gta6platinum.com, você aceita estes termos.</p>" % S +
        "<h2>1. O guia grátis</h2><p>O guia, o checklist, o mapa e as páginas de locais são grátis. Eles se baseiam em guias de jogadores e em nossa própria pesquisa, e podem conter erros ou lacunas. Você os usa por sua conta; não somos responsáveis por progresso perdido nem por colecionáveis ou troféus perdidos no seu jogo.</p>"
        "<h2>2. Site de fã não oficial</h2><p>Este site não é afiliado nem aprovado pela Rockstar Games ou pela Take-Two Interactive. Grand Theft Auto e GTA são marcas delas. Os dados do mapa e as fotos são creditados às suas fontes.</p>"
        "<h2>3. Platinum Pass</h2><ul><li>O Platinum Pass é uma compra digital única (US$ %s) que desbloqueia ferramentas extras neste site. Não há assinatura nem renovação automática.</li>"
        "<li>O preço mostrado é o preço final. O pagamento é processado pelo PayPal; nunca vemos nem guardamos os dados do seu cartão ou suas credenciais do PayPal.</li>"
        "<li>O Pass é uma licença pessoal para até 3 dos seus dispositivos ou navegadores. Ele não pode ser revendido nem compartilhado publicamente.</li>"
        "<li>O acesso é liberado imediatamente após um pagamento bem-sucedido, com um código de ativação na tela.</li>"
        "<li>O Pass dá acesso às ferramentas descritas na página do Platinum Pass enquanto as oferecermos neste site. Não há garantia de acesso por um prazo determinado. Se encerrarmos o Platinum Pass, vamos avisar no site com pelo menos 30 dias de antecedência.</li></ul>" % PRICE_USD +
        "<h2>4. Reembolsos</h2><p>Veja a <a href=\"/pt/refund/\">política de reembolso</a>.</p>"
        "<h2>5. Uso permitido</h2><p>Não tente danificar, sobrecarregar ou burlar o site, os pagamentos ou as proteções dele, e não envie spam nem conteúdo malicioso pelo formulário de sugestões.</p>"
        "<h2>6. Alterações</h2><p>Podemos atualizar estes termos. A data abaixo mostra a versão mais recente. As alterações valem a partir da data indicada e não afetam compras já feitas sob a versão anterior.</p>"
        "<h2>7. Lei aplicável</h2><p>Estes termos são regidos pelas leis do Reino da Arábia Saudita.</p>"
        "<h2>8. Contato</h2><p><a href=\"mailto:%s\">%s</a> – veja <a href=\"/pt/contact/\">Contato e reclamações</a>.</p>" % (EMAIL, EMAIL))

def privacy(L):
    if L != "pt": return _p_privacy(L)
    return ("Política de privacidade", "O que o gta6platinum.com guarda sobre você – e o que não guarda.",
        "<p>%s Coletamos o mínimo possível.</p>" % seller(L) +
        "<h2>O que fica no seu dispositivo</h2><p>Seu progresso no checklist, seu idioma e seu capítulo ficam salvos no armazenamento local do seu navegador. Eles não são enviados para nós. Se você apagar os dados do navegador, eles somem.</p>"
        "<h2>O que recebemos</h2><ul><li><b>Sugestões:</b> se você usar o formulário, recebemos o texto e o link que você digitar. Não coloque dados pessoais.</li>"
        "<li><b>Compras do Platinum Pass:</b> seu endereço de e-mail, a referência do pagamento, o valor e a data, e o status da ativação (incluindo quantos dispositivos estão ativados). Usamos esses dados só para entregar e recuperar seu Pass, processar reembolsos e cumprir obrigações legais de guarda de registros.</li>"
        "<li><b>Dados do cartão:</b> são digitados somente no pagamento do PayPal. Nunca vemos nem guardamos números de cartão ou credenciais do PayPal.</li></ul>"
        "<h2>Serviços que usamos</h2><p>O site é hospedado no GitHub Pages e usa o Google Fonts, então esses serviços podem ver seu endereço IP quando uma página carrega. Os pagamentos passam pelo PayPal e seguem a política de privacidade do PayPal. Links para o Discord, o YouTube ou outros sites seguem as políticas deles.</p>"
        "<h2>Sem anúncios, sem rastreamento</h2><p>Não exibimos anúncios e não usamos rastreadores de análise nem cookies de publicidade, e nunca vendemos seus dados.</p>"
        "<h2>Por quanto tempo guardamos</h2><p>Os dados de compra são guardados pelo tempo que a lei exige para registros financeiros; as sugestões são apagadas depois de tratadas.</p>"
        "<h2>Seus direitos</h2><p>Pela lei saudita de proteção de dados pessoais, você pode pedir para saber o que guardamos sobre você, corrigir ou apagar esses dados (exceto os registros que somos obrigados por lei a manter). Escreva para <a href=\"mailto:%s\">%s</a>.</p>" % (EMAIL, EMAIL))

def refund(L):
    if L != "pt": return _p_refund(L)
    return ("Política de reembolso", "Quando e como receber de volta o pagamento do Platinum Pass.",
        "<p>O Platinum Pass é um produto digital entregue na hora, por isso os reembolsos funcionam um pouco diferente dos produtos físicos.</p>"
        "<h2>Você recebe o reembolso total se, em até 7 dias após a compra:</h2><ul><li>o Pass não foi desbloqueado e não conseguimos resolver em até 3 dias úteis depois da sua mensagem;</li>"
        "<li>você foi cobrado duas vezes ou com um valor errado (cobranças duplicadas são sempre reembolsadas);</li><li>as ferramentas não funcionam como descrito na <a href=\"/pt/premium/\">página do Platinum Pass</a> e não conseguimos resolver.</li></ul>"
        "<h2>Quando não podemos reembolsar</h2><p>Se o Pass foi ativado e as ferramentas funcionam como descrito, não reembolsamos por simples arrependimento, porque o conteúdo digital foi totalmente entregue no momento da compra. Você concorda com isso ao pagar.</p>"
        "<h2>Como pedir</h2><ol><li>Escreva para <a href=\"mailto:%s\">%s</a> do e-mail usado no pagamento, com a referência do pagamento (ela está no seu recibo).</li>"
        "<li>Respondemos em até 2 dias úteis.</li><li>Os reembolsos aprovados voltam pelo PayPal para a conta ou o cartão usados no pagamento. O PayPal geralmente os mostra em poucos dias; no cartão, pode levar mais tempo, dependendo do seu banco.</li></ol>"
        "<p>Em caso de reembolso, o Pass é desativado em todos os dispositivos.</p>" % (EMAIL, EMAIL))

def contact(L):
    if L != "pt": return _p_contact(L)
    return ("Contato e reclamações", "Como falar com o GTA Guide to Platinum sobre dúvidas, problemas de pagamento, reclamações e sugestões.",
        "<p>%s</p>" % seller(L) +
        "<h2>E-mail</h2><p><a href=\"mailto:%s\">%s</a> – para dúvidas, problemas com o Platinum Pass, reembolsos e reclamações. Respondemos em até 2 dias úteis.</p>" % (EMAIL, EMAIL) +
        "<h2>Reclamações e sugestões</h2><ul><li>Mande sua reclamação por e-mail com o máximo de detalhes possível (e a referência do pagamento, se for sobre uma compra). Confirmamos o recebimento e respondemos em até 2 dias úteis.</li>"
        "<li>Achou um local errado ou algo faltando no guia? Use o botão no fim do <a href=\"/\">checklist</a> – não precisa de e-mail.</li>"
        "<li>Comunidade e dúvidas rápidas: <a href=\"https://discord.gg/abvaz7gcze\" rel=\"noopener\">nosso Discord</a>.</li></ul>"
        "<h2>Se você não ficar satisfeito</h2><p>Clientes na Arábia Saudita também podem procurar o Ministério do Comércio (pelo telefone 1900 ou pelo aplicativo oficial de reclamações).</p>")
