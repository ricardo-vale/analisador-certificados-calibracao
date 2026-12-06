# Gera pares FICTÍCIOS de calibrações consecutivas (v2 – critério de deriva En),
# os dados já extraídos (JSON) e o gabarito. Uso: python gerar_pares_deriva.py <pasta_saida>
# Critério (decisão do Rico, 30/11/2026; R1–R8 confirmadas em 06/12/2026):
#   En = (E_atual − E_anterior) / √(U_atual² + U_anterior²), com sinal, por ponto e por sentido
#   (crescente×crescente, decrescente×decrescente); |En| > 1 → alerta de estabilidade (separado do parecer).
import csv, json, math, os, sys
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(os.path.join(OUT, "certificados_pares"), exist_ok=True)

LAB = "Laboratório Delta de Metrologia (fictício)"
LAB_END = "Rua das Medições, 100 – Distrito Industrial – Cidade Exemplo/UF"
CLIENTE = "Laboratório de Calibração Ômega (fictício)"
CLI_END = "Av. dos Padrões, 2000 – Centro – Cidade Modelo/UF"
W, H = A4
NOM = [2, 4, 6, 8, 10]
TOL = 1e-9   # só para o erro numérico do computador (R8)

def pts(E, U=0.0015, k=2.0, nominais=NOM):
    """E: lista de (Ec, Ed) por ponto, ou um único par para todos. Padrão = nominal − E."""
    if isinstance(E, tuple): E = [E] * len(nominais)
    U = U if isinstance(U, list) else [U] * len(nominais)
    k = k if isinstance(k, list) else [k] * len(nominais)
    return [dict(nominal=n, cres=round(n - e[0], 6), dec=round(n - e[1], 6), U=u, k=kk)
            for n, e, u, kk in zip(nominais, E, U, k)]

def cert(num, serie, data, tabelas, ajuste="nao", nivel=95.0, nivel_txt="aproximadamente 95 %",
         unidade="MPa", faixa_max=10.0, res="0,0001 MPa"):
    return dict(cert=num, serie=serie, data=data, ajuste=ajuste, nivel=nivel, nivel_txt=nivel_txt,
                tipo="ref", faixa_min=0, faixa_max=faixa_max, unidade=unidade, res=res, tabelas=tabelas)

A_DATA, B_DATA = "2025-11-06", "2026-11-05"
PARES = []
def par(cod, caso, A, B): PARES.append(dict(par=cod, caso=caso, anterior=A, atual=B))

par("P1", "Estável",
    cert("DLT-P-2025/0901", "X50-7001", A_DATA, {"unico": pts((0.0010, 0.0020))}),
    cert("DLT-P-2026/0201", "X50-7001", B_DATA, {"unico": pts((0.0015, 0.0025))}))
par("P2", "Mudança plantada em 6 MPa; certificado atual dentro do critério",
    cert("DLT-P-2025/0902", "X50-7002", A_DATA, {"unico": pts((-0.0020, -0.0010))}),
    cert("DLT-P-2026/0202", "X50-7002", B_DATA, {"unico": pts([(-0.0020, -0.0010), (-0.0020, -0.0010), (0.0020, 0.0030), (-0.0020, -0.0010), (-0.0020, -0.0010)])}))
par("P3", "Inversão de sinal em 10 MPa (|E| igual nas duas calibrações)",
    cert("DLT-P-2025/0903", "X50-7003", A_DATA, {"unico": pts([(0.0010, 0.0010)] * 4 + [(-0.0040, -0.0040)])}),
    cert("DLT-P-2026/0203", "X50-7003", B_DATA, {"unico": pts([(0.0010, 0.0010)] * 4 + [(0.0040, 0.0040)])}))
par("P4", "Ajuste com como encontrado e como deixado separados; encontrado fora do limite em 8 MPa",
    cert("DLT-P-2025/0904", "X50-7004", A_DATA, {"unico": pts((0.0010, 0.0010))}),
    cert("DLT-P-2026/0204", "X50-7004", B_DATA,
         {"encontrado": pts([(0.0012, 0.0012)] * 3 + [(0.0070, 0.0065), (0.0012, 0.0012)]),
          "deixado": pts((0.0005, 0.0005))}, ajuste="sim"))
par("P5", "Ajuste declarado sem separar como encontrado e como deixado",
    cert("DLT-P-2025/0905", "X50-7005", A_DATA, {"unico": pts((0.0010, 0.0010))}),
    cert("DLT-P-2026/0205", "X50-7005", B_DATA, {"unico": pts((0.0010, 0.0010))}, ajuste="sim"))
par("P6a", "k divergente em 2 MPa (2,10 × 2,00), k ausente no anterior em 4 MPa; 2 = 2,00 nos demais",
    cert("DLT-P-2025/0906", "X50-7006", A_DATA, {"unico": pts((0.0010, 0.0010), k=[2.0, None, 2.0, 2.0, 2.0])}),
    cert("DLT-P-2026/0206", "X50-7006", B_DATA, {"unico": pts((0.0012, 0.0012), k=[2.1, 2.0, 2.0, 2.0, 2.0])}))
par("P6b", "Nível de confiança divergente (95 % × 95,45 %)",
    cert("DLT-P-2025/0907", "X50-7007", A_DATA, {"unico": pts((0.0010, 0.0010))}),
    cert("DLT-P-2026/0207", "X50-7007", B_DATA, {"unico": pts((0.0012, 0.0012))}, nivel=95.45, nivel_txt="95,45 %"))
par("P7a", "Pontos parcialmente comuns (só 10 MPa em comum)",
    cert("DLT-P-2025/0908", "X50-7008", A_DATA, {"unico": pts((0.0010, 0.0010))}),
    cert("DLT-P-2026/0208", "X50-7008", B_DATA, {"unico": pts((0.0012, 0.0012), nominais=[2.5, 5, 7.5, 10])}))
par("P7b", "Nenhum ponto comum (anterior em kPa, atual em MPa; sem conversão na v2)",
    cert("DLT-P-2025/0909", "X50-7009", A_DATA, {"unico": pts((1.0, 1.0), U=1.5, nominais=[2000, 4000, 6000, 8000, 10000])},
         unidade="kPa", faixa_max=10000.0, res="0,1 kPa"),
    cert("DLT-P-2026/0209", "X50-7009", B_DATA, {"unico": pts((0.0012, 0.0012))}))
par("P8a", "Número de série diferente",
    cert("DLT-P-2025/0910", "X50-7010", A_DATA, {"unico": pts((0.0010, 0.0010))}),
    cert("DLT-P-2026/0210", "X50-7099", B_DATA, {"unico": pts((0.0012, 0.0012))}))
par("P8b", "Data do anterior posterior à do atual (ordem invertida)",
    cert("DLT-P-2026/0911", "X50-7011", "2026-11-20", {"unico": pts((0.0010, 0.0010))}),
    cert("DLT-P-2026/0211", "X50-7011", B_DATA, {"unico": pts((0.0012, 0.0012))}))
par("P9", "|En| = 1 exato em 2 MPa (sem alerta) e 1,1 em 4 MPa (alerta)",
    cert("DLT-P-2025/0912", "X50-7012", A_DATA, {"unico": pts((0.0010, 0.0010), U=0.0006)}),
    cert("DLT-P-2026/0212", "X50-7012", B_DATA, {"unico": pts([(0.0020, 0.0020), (0.0021, 0.0021)] + [(0.0010, 0.0010)] * 3, U=0.0008)}))
par("P10", "Ajuste não informado no certificado atual (calcula, com aviso)",
    cert("DLT-P-2025/0913", "X50-7013", A_DATA, {"unico": pts((0.0010, 0.0010))}),
    cert("DLT-P-2026/0213", "X50-7013", B_DATA, {"unico": pts((0.0012, 0.0012))}, ajuste="nao_informado"))

# ---------------- cálculo de referência (independente da página) ----------------
def tabela_uso(c):     # tabela que vale para o parecer (R2: como deixado)
    t = c["tabelas"]; return t.get("deixado") or t.get("unico")

def parecer(c):
    fe = c["faixa_max"] - c["faixa_min"]; limE, limU = 0.0005 * fe, 0.0002 * fe
    t = tabela_uso(c)
    Emax = max(max(abs(p["nominal"] - p["cres"]), abs(p["nominal"] - p["dec"])) for p in t)
    Umax = max(p["U"] for p in t)
    return ("APROVADO" if Emax <= limE + TOL and Umax <= limU + TOL else "REPROVADO"), Emax, Umax, limE

def deriva(A, B):
    avisos = []
    if A["serie"] != B["serie"]:
        return dict(status="NÃO AVALIADO", motivo="número de série diferente", linhas=[], avisos=avisos)
    if not A["data"] < B["data"]:
        return dict(status="NÃO AVALIADO", motivo="data do certificado anterior não é anterior à do atual", linhas=[], avisos=avisos)
    for nome, c in (("anterior", A), ("atual", B)):
        if c["ajuste"] == "sim" and "unico" in c["tabelas"]:
            return dict(status="NÃO AVALIADO", motivo=f"ajuste no certificado {nome} sem separar como encontrado e como deixado", linhas=[], avisos=avisos)
        if c["ajuste"] == "nao_informado":
            avisos.append(f"ajuste não informado no certificado {nome}")
    tA = A["tabelas"].get("deixado") or A["tabelas"]["unico"]
    tB = B["tabelas"].get("encontrado") or B["tabelas"]["unico"]
    if "encontrado" in B["tabelas"]:
        fe = B["faixa_max"] - B["faixa_min"]; limE = 0.0005 * fe
        fora = [p["nominal"] for p in tB if max(abs(p["nominal"] - p["cres"]), abs(p["nominal"] - p["dec"])) > limE + TOL]
        if fora: avisos.append("como encontrado fora do limite de erro em " + ", ".join(g(x) for x in fora) + f" {B['unidade']}: avaliar impacto nas calibrações feitas com o padrão")
    if A["nivel"] is None or B["nivel"] is None or abs(A["nivel"] - B["nivel"]) > TOL:
        return dict(status="NÃO AVALIADO", motivo="nível de confiança divergente ou ausente", linhas=[], avisos=avisos)
    mA = {(p["nominal"], A["unidade"]): p for p in tA}
    mB = {(p["nominal"], B["unidade"]): p for p in tB}
    comuns = sorted(set(mA) & set(mB))
    exclA = sorted(n for (n, u) in mA if (n, u) not in mB); exclB = sorted(n for (n, u) in mB if (n, u) not in mA)
    linhas = []
    for key in comuns:
        a, b = mA[key], mB[key]; n = key[0]
        if a["k"] is None or b["k"] is None:
            linhas.append(dict(nominal=n, calc=False, motivo="k ausente")); continue
        if abs(a["k"] - b["k"]) > TOL:
            linhas.append(dict(nominal=n, calc=False, motivo="k divergente")); continue
        den = math.sqrt(a["U"] ** 2 + b["U"] ** 2)
        Ec_a, Ed_a = n - a["cres"], n - a["dec"]; Ec_b, Ed_b = n - b["cres"], n - b["dec"]
        enc, end = (Ec_b - Ec_a) / den, (Ed_b - Ed_a) / den
        linhas.append(dict(nominal=n, calc=True, Enc=enc, End=end, alerta=max(abs(enc), abs(end)) > 1 + TOL))
    calc = [l for l in linhas if l["calc"]]
    if not comuns:
        status, motivo = "NÃO AVALIADO", ("nenhum ponto comum (mesma indicação e mesma unidade)" if A["unidade"] == B["unidade"]
                                          else "nenhum ponto comum (unidades diferentes; sem conversão nesta versão)")
    elif not calc:
        status, motivo = "NÃO AVALIADO", "nenhum ponto comum calculável"
    else:
        status = "ALERTA DE ESTABILIDADE" if any(l["alerta"] for l in calc) else "SEM ALERTA"; motivo = ""
    return dict(status=status, motivo=motivo, linhas=linhas, avisos=avisos, exclA=exclA, exclB=exclB)

# ---------------- PDF ----------------
def br(x, nd): return f"{x:.{nd}f}".replace(".", ",")
def dbr(iso): y, m, d = iso.split("-"); return f"{d}/{m}/{y}"

def gerar_pdf(c, arq):
    p = canvas.Canvas(os.path.join(OUT, "certificados_pares", arq), pagesize=A4)
    total = 2; un = c["unidade"]; nd = 4 if un == "MPa" else 1
    def marca(pag):
        p.saveState(); p.setFont("Helvetica-Bold", 38); p.setFillGray(0.88)
        p.translate(W / 2, H / 2); p.rotate(40); p.drawCentredString(0, 0, "FICTÍCIO – USO DIDÁTICO"); p.restoreState()
        p.setFont("Helvetica-Bold", 11); p.drawString(20 * mm, H - 20 * mm, LAB)
        p.setFont("Helvetica", 8); p.drawString(20 * mm, H - 25 * mm, LAB_END + " – Acreditação nº CAL-0000 (fictícia)")
        p.drawRightString(W - 20 * mm, H - 20 * mm, f"Certificado nº {c['cert']}")
        p.drawRightString(W - 20 * mm, H - 25 * mm, f"Página {pag}/{total}")
        p.line(20 * mm, H - 28 * mm, W - 20 * mm, H - 28 * mm)
    marca(1); y = H - 40 * mm
    p.setFont("Helvetica-Bold", 14); p.drawCentredString(W / 2, y, "CERTIFICADO DE CALIBRAÇÃO"); y -= 12 * mm
    def linha(rot, txt):
        nonlocal y
        p.setFont("Helvetica-Bold", 9); p.drawString(20 * mm, y, rot)
        p.setFont("Helvetica", 9); p.drawString(62 * mm, y, txt); y -= 5.5 * mm
    linha("Cliente:", CLIENTE); linha("Endereço:", CLI_END); y -= 3 * mm
    linha("Item:", "Manômetro digital – padrão de referência"); linha("Fabricante / Modelo:", "Fabricante X / PX-500")
    linha("Nº de série / Tag:", f"{c['serie']} / PAD-REF-{c['serie'][-2:]}")
    linha("Faixa nominal:", f"(0 a {c['faixa_max']:g}) {un}"); linha("Resolução:", c["res"]); y -= 3 * mm
    linha("Procedimento:", "PT-PRE-01, revisão 3 – calibração por comparação")
    linha("Local da calibração:", "Instalações permanentes do laboratório")
    linha("Data da calibração:", dbr(c["data"]))
    linha("Padrão utilizado:", "Transmissor de pressão PDL-TP-01 – Cert. nº LAB-R-2026/551 – validade 03/2027")
    linha("Rastreabilidade:", "Padrão rastreável ao SI via RBC (Cert. nº LAB-R-2026/551, laboratório acreditado).")
    linha("Condições ambientais:", "Temperatura (20,0 ± 1,0) °C; umidade relativa (50 ± 10) %")
    if c["ajuste"] == "nao": linha("Ajuste:", "Não foi realizado ajuste no instrumento.")
    elif c["ajuste"] == "sim":
        linha("Ajuste:", "O instrumento foi ajustado durante a calibração."
              + (" Resultados antes e após o ajuste na página 2." if "encontrado" in c["tabelas"] else ""))
    y -= 3 * mm; p.setFont("Helvetica", 8.5)
    for t in ["A incerteza expandida U é a incerteza padrão combinada multiplicada pelo fator de abrangência k,",
              f"para uma probabilidade de abrangência de {c['nivel_txt']}.",
              "Os resultados referem-se somente ao item calibrado. Indicação do padrão: média de 3 séries."]:
        p.drawString(20 * mm, y, t); y -= 4.5 * mm
    p.showPage(); marca(2); y = H - 40 * mm
    titulos = {"unico": "RESULTADOS", "encontrado": "RESULTADOS – COMO ENCONTRADO (antes do ajuste)",
               "deixado": "RESULTADOS – COMO DEIXADO (após o ajuste)"}
    xs = [20, 55, 92, 132, 160]
    for nome in ("encontrado", "deixado", "unico"):
        if nome not in c["tabelas"]: continue
        p.setFont("Helvetica-Bold", 11); p.drawString(20 * mm, y, titulos[nome]); y -= 8 * mm
        p.setFont("Helvetica-Bold", 8.5)
        for x, t in zip(xs, [f"Instrumento ({un})", f"Padrão cresc. ({un})", f"Padrão decresc. ({un})", f"U ({un})", "k"]):
            p.drawString(x * mm, y, t)
        y -= 2 * mm; p.line(20 * mm, y, W - 20 * mm, y); y -= 5 * mm; p.setFont("Helvetica", 9)
        for q in c["tabelas"][nome]:
            vals = [br(q["nominal"], nd), br(q["cres"], nd), br(q["dec"], nd), br(q["U"], nd), "-" if q["k"] is None else br(q["k"], 2)]
            for x, t in zip(xs, vals): p.drawString(x * mm, y, t)
            y -= 5.5 * mm
        y -= 8 * mm
    y -= 7 * mm; p.setFont("Helvetica", 9)
    p.drawString(20 * mm, y, "Ana Exemplo da Silva (fictícia)"); y -= 4.5 * mm
    p.drawString(20 * mm, y, "Signatária Autorizada"); y -= 10 * mm
    p.setFont("Helvetica-Oblique", 8); p.drawString(20 * mm, y, "Fim do certificado.")
    p.showPage(); p.save()

def f3(x): return br(x, 3)
def g(x): return f"{x:g}".replace(".", ",")
rows = []
for P in PARES:
    A, B = P["anterior"], P["atual"]
    P["arq_anterior"] = f"{P['par']}_anterior.pdf"; P["arq_atual"] = f"{P['par']}_atual.pdf"
    gerar_pdf(A, P["arq_anterior"]); gerar_pdf(B, P["arq_atual"])
    d = deriva(A, B); par_, Emax, Umax, limE = parecer(B)
    calc = [l for l in d["linhas"] if l["calc"]]
    rows.append(dict(
        par=P["par"], caso=P["caso"], status_deriva=d["status"],
        pontos_alerta=" ".join(g(l['nominal']) for l in calc if l["alerta"]) or "nenhum",
        En_max=f3(max((max(abs(l["Enc"]), abs(l["End"])) for l in calc), default=float("nan"))) if calc else "–",
        pontos_calculados=" ".join(g(l['nominal']) for l in calc) or "nenhum",
        pontos_nao_calculados="; ".join(g(l['nominal']) + " (" + f"{l['motivo']})" for l in d["linhas"] if not l["calc"]) or "nenhum",
        pontos_excluidos=("anterior: " + (" ".join(g(x) for x in d.get("exclA", [])) or "nenhum")
                          + " | atual: " + (" ".join(g(x) for x in d.get("exclB", [])) or "nenhum")) if "exclA" in d else "–",
        motivo=d["motivo"] or "–", avisos="; ".join(d["avisos"]) or "nenhum", parecer_atual=par_))
    P["detalhe"] = [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in l.items()} for l in d["linhas"]]

with open(os.path.join(OUT, "gabarito_deriva.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys(), delimiter=";"); w.writeheader(); w.writerows(rows)
with open(os.path.join(OUT, "pares_deriva.json"), "w", encoding="utf-8") as f:
    json.dump(PARES, f, ensure_ascii=False, indent=1)
for r in rows: print(r["par"], "|", r["status_deriva"], "|", r["pontos_alerta"], "|", r["En_max"], "|", r["pontos_nao_calculados"], "|", r["pontos_excluidos"], "|", r["motivo"], "|", r["avisos"], "|", r["parecer_atual"])
for P in PARES:
    print(P["par"], [(l["nominal"], round(l.get("Enc", 0), 4), round(l.get("End", 0), 4)) for l in P["detalhe"] if l["calc"]])
