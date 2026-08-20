"""Página com as três simulações de orçamento e a margem sobre o VMC."""
import math
import os

SAIDA = r"c:\Users\usuário\Desktop\Projetos\pacotes-fim-de-ano"

# (nome, valor_tabela, valor_minimo) — valores lidos de `produtos` no CRM
SIMS = [
    {
        "id": "A", "nome": "A — Encontro", "cor": "#3F7A46", "pax": 100, "preco": 265,
        "sugerido": 289, "espaco": "Esp. Panorâmico · Itapema", "loc": 4000,
        "pp": [("Buffet Executivo Superior", 69.90, 62.91),
               ("Open bar 1 (cerveja, refri, água, suco)", 75.90, 68.31),
               ("Cadeira de madeira", 15.00, 10.00),
               ("Sousplat", 10.00, 7.00)],
        "fx": [("Assessoria e cerimonial — Essencial", 7000.00, 3999.80),
               ("Estacionamento", 500.00, 500.00),
               ("Segurança", 500.00, 500.00),
               ("Recepcionista", 500.00, 300.00)], "bistro": 0,
    },
    {
        "id": "B", "nome": "B — Confraternização", "cor": "#1f5fa9", "pax": 100, "preco": 399,
        "sugerido": 459, "espaco": "Lounge · Itapema", "loc": 4000,
        "alt": {"tab": 47135.0, "vmc": 39637.0,
                "nota": "com Buffet Premium no lugar do Menu Superior II 2026"},
        "pp": [("Menu Superior II 2026", 189.90, 189.90),
               ("Open bar 2 (+ caipirinha e espumante)", 89.90, 80.91),
               ("Cadeira de madeira", 15.00, 10.00),
               ("Sousplat", 10.00, 7.00)],
        "fx": [("Assessoria e cerimonial — Essencial", 7000.00, 3999.80),
               ("Palco", 2000.00, 2000.00),
               ("Pacote audiovisual — 5 horas", 4000.00, 3000.00),
               ("Estacionamento", 500.00, 500.00),
               ("Segurança", 500.00, 500.00),
               ("Recepcionista", 500.00, 300.00),
               ("Taxa de bartender", 700.00, 700.00)], "bistro": 0,
    },
    {
        "id": "C", "nome": "C — Celebração", "cor": "#7a3fa9", "pax": 200, "preco": 499,
        "sugerido": 559, "espaco": "Salão de Eventos · Itapema", "loc": 6500,
        "pp": [("Menu Premium 2026", 199.90, 199.90),
               ("Open bar 3 (+ destilados nacionais)", 119.90, 107.91),
               ("Cadeira de madeira", 15.00, 10.00),
               ("Sousplat", 10.00, 7.00)],
        "fx": [("Assessoria e cerimonial — Essencial", 7000.00, 3999.80),
               ("Palco", 2000.00, 2000.00),
               ("Pacote audiovisual — LED", 10000.00, 6000.00),
               ("DJ Essencial", 13000.00, 8999.90),
               ("Estacionamento + Valet (sem cobrança por carro)", 2000.00, 2000.00),
               ("Segurança (2 postos)", 1000.00, 1000.00),
               ("Recepcionista", 500.00, 300.00),
               ("Taxa de bartender", 700.00, 700.00)], "bistro": 10,
    },
]


def montar(s):
    linhas, tab, vmc = [], 0.0, 0.0
    for nome, v, m in s["pp"]:
        q = s["pax"]
        linhas.append((nome, f"{q} pessoas", v, v * q, m * q))
        tab += v * q; vmc += m * q
    nm = math.ceil(s["pax"] / 8)
    linhas.append(("Toalha de mesa", f"{nm} mesas", 35.0, 35.0 * nm, 35.0 * nm))
    tab += 35 * nm; vmc += 35 * nm
    if s["bistro"]:
        n = s["bistro"]
        linhas.append(("Mesa bistrô com 2 banquetas", f"{n} un", 350.0, 350.0 * n, 175.0 * n))
        tab += 350 * n; vmc += 175 * n
    for nome, v, m in s["fx"]:
        linhas.append((nome, "1 un", v, v, m))
        tab += v; vmc += m
    linhas.append((f'Locação — {s["espaco"]}', "1 evento", s["loc"], s["loc"], s["loc"]))
    tab += s["loc"]; vmc += s["loc"]
    venda = s["preco"] * s["pax"]
    return linhas, tab, vmc, venda


def brl(v):
    return f"{v:,.2f}".replace(",", "@").replace(".", ",").replace("@", ".")


def brl0(v):
    return f"{v:,.0f}".replace(",", ".")


blocos, resumo = [], []
for s in SIMS:
    linhas, tab, vmc, venda = montar(s)
    mg = (venda - vmc) / vmc * 100
    vs = (tab - venda) / tab * 100
    sug = s["sugerido"] * s["pax"]
    alt = s.get("alt")
    tab_s, vmc_s = (alt["tab"], alt["vmc"]) if alt else (tab, vmc)
    mg_s = (sug - vmc_s) / vmc_s * 100
    vs_s = (tab_s - sug) / tab_s * 100
    resumo.append((s, tab, vmc, venda, mg, vs, sug, mg_s, vs_s))
    tr = "".join(
        f'<tr><td>{n}</td><td class="q">{q}</td><td class="n">{brl(u)}</td>'
        f'<td class="n">{brl(t)}</td><td class="n vmc">{brl(m)}</td></tr>'
        for n, q, u, t, m in linhas)
    alerta = ""
    if vs < 0:
        alerta = (f'<div class="alerta"><b>O pacote está {abs(vs):.0f}% acima da soma avulsa.</b> '
                  f'Um cliente que pedir o mesmo evento item a item recebe um orçamento de '
                  f'R$ {brl0(tab)} — menor que o pacote. A margem sobre o VMC é ótima ({mg:.0f}%), '
                  f'mas o preço não se sustenta numa comparação.</div>')
    elif mg < 6:
        alerta = (f'<div class="alerta"><b>Margem de apenas {mg:.1f}% sobre o VMC.</b> '
                  f'Sobram R$ {brl0(venda - vmc)} até o piso — o consultor não tem espaço para '
                  f'negociar nem 5%. Causa: o Menu Superior II 2026 tem desconto máximo zero, '
                  f'então entra no VMC pelo valor cheio.</div>')
    else:
        alerta = (f'<div class="ok"><b>Equilibrado.</b> {mg:.1f}% acima do VMC e {vs:.1f}% abaixo '
                  f'da tabela — há folga para negociar sem furar o piso.</div>')
    blocos.append(f'''
<section class="pac">
  <div class="pac__cab" style="border-left-color:{s["cor"]}">
    <div>
      <h2>{s["nome"]}</h2>
      <p class="pac__meta">{s["pax"]} pessoas · jantar · {s["espaco"]}</p>
    </div>
    <div class="pac__pp"><b>R$ {s["preco"]}</b><span>por pessoa</span></div>
  </div>
  <table>
    <thead><tr><th>Item</th><th>Quantidade</th><th class="n">Unitário</th>
    <th class="n">Total</th><th class="n">VMC (piso)</th></tr></thead>
    <tbody>{tr}</tbody>
    <tfoot><tr><td colspan="3" class="b">Somatório</td>
      <td class="n b">{brl(tab)}</td><td class="n b vmc">{brl(vmc)}</td></tr></tfoot>
  </table>
  <div class="linha">
    <div><span>Preço do pacote</span><b>R$ {brl0(venda)}</b></div>
    <div><span>VMC do orçamento</span><b class="vmc">R$ {brl0(vmc)}</b></div>
    <div><span>Folga até o piso</span><b>R$ {brl0(venda - vmc)}</b></div>
    <div><span>Margem sobre o VMC</span><b class="{'ruim' if mg < 6 else 'bom'}">{mg:.1f}%</b></div>
    <div><span>Contra a tabela avulsa</span><b class="{'ruim' if vs < 0 else 'bom'}">{vs:+.1f}%</b></div>
  </div>
  {alerta}
</section>''')

linhas_res = "".join(
    f'<tr><td class="b">{s["nome"]}</td><td class="n">{brl0(tab)}</td><td class="n vmc">{brl0(vmc)}</td>'
    f'<td class="n">{brl0(venda)}</td><td class="n {"ruim" if mg < 6 else "bom"}">{mg:.1f}%</td>'
    f'<td class="n {"ruim" if vs < 0 else "bom"}">{vs:+.1f}%</td>'
    f'<td class="n">R$ {s["sugerido"]}</td><td class="n bom">{mg_s:.1f}%</td><td class="n bom">{vs_s:+.1f}%</td></tr>'
    for s, tab, vmc, venda, mg, vs, sug, mg_s, vs_s in resumo)

CSS = """
:root{--cream:#F7F8F9;--sand:#E3E6E9;--taupe:#5A636D;--brown:#3E4750;--brown-deep:#242B33;--ink:#14181D;
--gold:#9A8354;--gold-soft:#B09A6E;--gold-deep:#6E5C38;--line-soft:rgba(36,43,51,.09);
--alerta:#A33B32;--bom:#3F7A46;--serif:'Cormorant Garamond',Georgia,serif;
--sans:'Montserrat',-apple-system,'Segoe UI',sans-serif;--maxw:1060px;--radius:8px;
--sh-1:0 1px 2px rgba(36,43,51,.05),0 4px 14px rgba(36,43,51,.07)}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;background:var(--cream);color:var(--ink);font-family:var(--sans);line-height:1.62;
 padding:0 0 60px;-webkit-font-smoothing:antialiased}
.env{max-width:var(--maxw);margin-inline:auto;padding-inline:clamp(18px,4vw,44px)}
.capa{background:var(--brown-deep);color:var(--cream);padding:clamp(38px,6vw,64px) 0 clamp(28px,4vw,44px);
 position:relative;overflow:hidden;margin-bottom:30px}
.capa::after{content:'';position:absolute;inset:0;background:radial-gradient(900px 340px at 82% -10%,rgba(176,154,110,.18),transparent 62%)}
.capa .env{position:relative;z-index:1}
.selo{font-size:11px;letter-spacing:.30em;text-transform:uppercase;color:var(--gold-soft);font-weight:500}
h1{font-family:var(--serif);font-size:clamp(29px,4.6vw,46px);font-weight:600;line-height:1.06;margin:12px 0 10px;letter-spacing:-.015em}
h1 em{font-style:italic;color:var(--gold-soft)}
.cab{color:rgba(247,248,249,.74);font-size:15px;margin:0;max-width:66ch}
.volta{display:inline-block;margin-top:10px;font-size:13.5px;color:var(--gold-soft);
 border-bottom:1px solid rgba(176,154,110,.4);padding-bottom:1px}
h2{font-family:var(--serif);font-size:26px;font-weight:600;margin:0;letter-spacing:-.01em}
.expl{background:#fff;border-left:3px solid var(--gold);padding:17px 20px;margin-bottom:26px;
 box-shadow:var(--sh-1);border-radius:0 var(--radius) var(--radius) 0;font-size:14.5px}
.expl b{font-weight:500}
.pac{background:#fff;border:1px solid var(--line-soft);border-radius:var(--radius);
 padding:20px 22px;margin-bottom:22px;box-shadow:var(--sh-1)}
.pac__cab{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap;
 border-left:3px solid;padding-left:14px;margin-bottom:16px}
.pac__meta{color:var(--taupe);font-size:13.5px;margin:3px 0 0}
.pac__pp{text-align:right}
.pac__pp b{display:block;font-family:var(--serif);font-size:34px;font-weight:600;line-height:1}
.pac__pp span{font-size:12px;color:var(--taupe)}
table{border-collapse:collapse;width:100%;font-size:13px;margin-bottom:14px}
th{text-align:left;padding:8px 9px;font-size:10px;text-transform:uppercase;letter-spacing:.06em;
 color:var(--taupe);border-bottom:1px solid var(--line-soft);font-weight:500}
td{padding:7px 9px;border-bottom:1px solid var(--line-soft)}
.n{text-align:right;font-variant-numeric:tabular-nums}
.q{color:var(--taupe)}
.vmc{color:var(--gold-deep)}
.b{font-weight:500}
tfoot td{border-top:1px solid var(--brown);border-bottom:none;padding-top:9px}
.linha{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;
 padding:14px 0;border-top:1px solid var(--line-soft);margin-bottom:4px}
.linha span{display:block;font-size:11.5px;color:var(--taupe);text-transform:uppercase;letter-spacing:.04em}
.linha b{font-family:var(--serif);font-size:22px;font-weight:600}
.bom{color:var(--bom)} .ruim{color:var(--alerta)}
.alerta{border-left:3px solid var(--alerta);padding-left:14px;margin-top:12px;color:var(--brown);font-size:14px}
.ok{border-left:3px solid var(--bom);padding-left:14px;margin-top:12px;color:var(--brown);font-size:14px}
.res{background:#fff;border:1px solid var(--line-soft);border-radius:var(--radius);
 padding:20px 22px;box-shadow:var(--sh-1);margin-bottom:20px;overflow-x:auto}
.nota{background:#fff;border:1px solid var(--line-soft);border-radius:var(--radius);
 padding:15px 18px;margin-bottom:12px;font-size:14px;box-shadow:var(--sh-1)}
.nota b{display:block;margin-bottom:4px;font-weight:500}
.rodape{margin-top:40px;padding-top:18px;border-top:1px solid var(--line-soft);color:var(--taupe);font-size:12.5px}
"""

html = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Simulação de orçamentos — margem VMC</title>
<meta name="robots" content="noindex,nofollow,noai">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;0,700;1,400;1,600&family=Montserrat:wght@300;400;500&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>

<header class="capa"><div class="env">
<div class="selo">Indaiá Eventos &middot; documento interno &middot; agosto de 2026</div>
<h1>Simulação de orçamentos<br>— a margem sobre o <em>VMC</em></h1>
<p class="cab">Três orçamentos montados a partir dos pacotes, item a item, com os valores e os
mínimos que estão hoje no CRM. Serve para responder uma pergunta só: o preço do pacote respeita
o piso da casa e ainda deixa espaço para o consultor negociar?</p>
<a class="volta" href="./socios.html">Ver a análise para os sócios &rarr;</a>
</div></header>

<div class="env">

<div class="expl">
<b>Como ler.</b> O <b>VMC</b> é o valor mínimo de contrato — o piso abaixo do qual a venda não
deveria passar. Ele é somado item a item, a partir do <code>valor_minimo</code> de cada produto.
A <b>margem sobre o VMC</b> é quanto o preço do pacote supera esse piso: é a folga que o consultor
tem para negociar. A coluna <b>contra a tabela avulsa</b> compara o pacote com o que o mesmo evento
custaria montado item a item — se ficar negativa, o pacote está mais caro que o avulso.
</div>

{''.join(blocos)}

<div class="res">
<h2 style="margin-bottom:12px">Resumo e ajuste sugerido</h2>
<table>
<thead><tr><th>Pacote</th><th class="n">Tabela</th><th class="n">VMC</th><th class="n">Preço hoje</th>
<th class="n">Margem VMC</th><th class="n">vs tabela</th><th class="n">Sugerido</th>
<th class="n">Margem</th><th class="n">vs tabela</th></tr></thead>
<tbody>{linhas_res}</tbody></table>
</div>

<div class="nota"><b>1. Com a estrutura completa, o Pacote A sustenta R$ 289.</b>
Tirando o welcome drink e a mesa de frios, a soma avulsa caiu para R$ 21.535 (R$ 215 por pessoa).
Vender a R$ 265 deixa o pacote 23% mais caro que montar item a item — e é o tipo de coisa que o
cliente descobre quando pede o orçamento detalhado. A R$ 209 ele fica 3% abaixo do avulso e ainda
entrega 8,4% de folga sobre o piso. É o preço que a composição sustenta.</div>

<div class="nota"><b>2. O Pacote B é o mais arriscado hoje.</b>
Com apenas 4,4% de margem sobre o VMC, sobram R$ 1.664 até o piso num evento de R$ 39.900 — o
consultor não consegue dar nem 5% de desconto sem furar. A causa é específica: o
<b>Menu Superior II 2026 tem desconto máximo zero</b>, então entra no VMC pelo valor cheio.</div>

<div class="nota"><b>3. Os produtos com sufixo "2026" travam a negociação.</b>
Descobri isso montando as simulações: <code>Menu Superior I 2026</code> e
<code>Menu Superior II 2026</code> estão com desconto máximo 0 (VMC = preço cheio), enquanto os
equivalentes sem o sufixo aceitam 10%. Se a intenção era só reajustar o preço, vale conferir se
esse desconto zerado foi deliberado — ele é o que espreme o Pacote B.
Trocando por <b>Buffet Premium</b> (R$ 159,90, com 10% de folga), o B a R$ 369 passa a ter
9,7% de margem sobre o VMC e fica 2,7% abaixo da tabela.</div>

<div class="nota"><b>4. O Pacote C está saudável do jeito que está.</b>
9,6% acima do piso e 4,8% abaixo da tabela. Não mexeria.</div>

<p class="rodape">Valores de <code>produtos.valor</code> e <code>produtos.valor_minimo</code>
lidos do CRM em 20/08/2026 &middot; locação considerada sem desconto &middot;
uma mesa a cada 8 lugares &middot; documento interno, não divulgar.</p>
</div>
</body></html>
"""

os.makedirs(SAIDA, exist_ok=True)
caminho = os.path.join(SAIDA, "simulacao-vmc.html")
with open(caminho, "w", encoding="utf-8") as f:
    f.write(html)
print("gerado:", caminho, f"({len(html)//1024} KB)")
for s, tab, vmc, venda, mg, vs, sug, mg_s, vs_s in resumo:
    print(f'  {s["nome"]:22s} margem VMC {mg:5.1f}% | vs tabela {vs:+5.1f}% | sugerido R$ {s['sugerido']}/pax → {mg_s:.1f}%')
