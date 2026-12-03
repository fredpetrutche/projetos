# -*- coding: utf-8 -*-
"""Cartaz do sorteio de Natal — Holy Cook Paulínia. Prêmio: Papai Noel de decoração.

Mesma arte do cartaz da torta (sorteio-condominios/cartaz/gerar-cartaz-torta.py):
fundo rosa, marrom, pílula creme, Lilita One. Sem foto (decisão do Fred,
03/12/2026): o espaço da foto vira o texto do prêmio, maior.

Uso: python3 gerar-cartaz-natal.py  → gera A4, 10x15 e A6 nesta pasta.
"""
import os
import segno
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
URL = "https://fredpetrutche.github.io/projetos/acoes-de-loja/sorteio-natal-paulinia/cadastro/"

ROSA    = HexColor("#FBD4D9")
MARROM  = HexColor("#4A2B20")
CREME   = HexColor("#FDE6C9")
VERMELHO = HexColor("#C0392B")
BRANCO  = HexColor("#FFFFFF")

pdfmetrics.registerFont(TTFont("Lilita", os.path.join(AQUI, "fontes", "LilitaOne-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Poppins-Med", os.path.join(AQUI, "fontes", "Poppins-Medium.ttf")))

MATRIX = [list(r) for r in segno.make(URL, error="H", boost_error=False).matrix]
N = len(MATRIX)

LOGO = os.path.join(AQUI, "holy-cook-logo.png")
_logo = Image.open(LOGO)
LOGO_RAZAO = _logo.width / _logo.height

# As linhas do topo, de cima pra baixo: (texto, peso relativo ao título, cor).
LINHAS = [
    ("SORTEIO DE NATAL", 0.42, VERMELHO),
    ("CONCORRA A UM",    0.42, MARROM),
    ("PAPAI NOEL",       1.00, MARROM),
    ("DE DECORAÇÃO",     0.50, MARROM),
]
TITULO = "PAPAI NOEL"


def cap(fonte, tam):
    """Altura de caixa alta — o que conta para empilhar títulos."""
    return pdfmetrics.getAscent(fonte) / 1000.0 * tam * 0.72


def tamanho_para_largura(texto, fonte, largura):
    return 100.0 * largura / pdfmetrics.stringWidth(texto, fonte, 100)


def desenha_qr(c, x, y, lado):
    m = lado / N
    c.setFillColor(MARROM)
    for r, linha in enumerate(MATRIX):
        col = 0
        while col < N:
            if linha[col]:
                ini = col
                while col < N and linha[col]:
                    col += 1
                c.rect(x + ini * m, y + lado - (r + 1) * m, (col - ini) * m, m, stroke=0, fill=1)
            else:
                col += 1


def cartaz(arquivo, larg_mm, alt_mm):
    W, H = larg_mm * mm, alt_mm * mm
    s = larg_mm / 210.0
    margem = 0.08 * W
    cw = W - 2 * margem
    c = canvas.Canvas(arquivo, pagesize=(W, H))
    c.setTitle("Sorteio de Natal — Holy Cook Paulínia")
    c.setFillColor(ROSA)
    c.rect(0, 0, W, H, stroke=0, fill=1)

    # O título manda pela largura; nenhuma linha menor pode passar da largura também.
    h1 = tamanho_para_largura(TITULO, "Lilita", cw)
    tamanhos = []
    for texto, peso, _ in LINHAS:
        t = min(h1 * peso, tamanho_para_largura(texto, "Lilita", cw))
        tamanhos.append(t)
    alturas = [cap("Lilita", t) for t in tamanhos]
    gaps = [0.45 * a for a in alturas]           # espaço abaixo de cada linha
    gaps[0] = 0.9 * alturas[0]                    # "Sorteio de Natal" respira mais

    f_pilula = h1 * 0.16
    alt_pilula = f_pilula * 2.05
    g_pilula = 9.0 * mm * s
    g_card = 6.0 * mm * s
    g_logo = 7.0 * mm * s
    alt_logo = 0.12 * W
    pad_card = 5.0 * mm * s

    texto_h = sum(alturas) + sum(gaps[:-1])
    fixo = texto_h + g_pilula + alt_pilula + g_card + g_logo + alt_logo
    disponivel = H - 2 * (0.07 * H) - fixo
    lado_card = max(0.42 * W, min(disponivel, 0.70 * W))
    qr_lado = lado_card - 2 * pad_card

    bloco = fixo + lado_card
    y = H - (H - bloco) * 0.48

    for (texto, _, cor), t, a, g in zip(LINHAS, tamanhos, alturas, gaps):
        y -= a
        c.setFont("Lilita", t); c.setFillColor(cor)
        c.drawCentredString(W / 2, y, texto)
        y -= g
    y += gaps[-1]

    texto_pilula = "Leia o QR Code para participar"
    larg_pilula = pdfmetrics.stringWidth(texto_pilula, "Poppins-Med", f_pilula) + 2 * (f_pilula * 1.1)
    y -= g_pilula + alt_pilula
    c.setFillColor(CREME)
    c.roundRect((W - larg_pilula) / 2, y, larg_pilula, alt_pilula, alt_pilula / 2, stroke=0, fill=1)
    c.setFillColor(MARROM); c.setFont("Poppins-Med", f_pilula)
    c.drawCentredString(W / 2, y + alt_pilula / 2 - f_pilula * 0.35, texto_pilula)

    y -= g_card + lado_card
    c.setFillColor(BRANCO)
    c.roundRect((W - lado_card) / 2, y, lado_card, lado_card, 5.5 * mm * s, stroke=0, fill=1)
    desenha_qr(c, (W - qr_lado) / 2, y + pad_card, qr_lado)

    y -= g_logo + alt_logo
    c.drawImage(ImageReader(LOGO), (W - alt_logo * LOGO_RAZAO) / 2, y,
                alt_logo * LOGO_RAZAO, alt_logo, mask="auto")

    c.showPage(); c.save()
    print(f"ok {os.path.basename(arquivo)} | QR {qr_lado/mm:.0f}mm | sobra embaixo {y/mm:.1f}mm")


if __name__ == "__main__":
    cartaz(os.path.join(AQUI, "cartaz-natal-a4.pdf"), 210, 297)
    cartaz(os.path.join(AQUI, "cartaz-natal-10x15.pdf"), 100, 150)
    cartaz(os.path.join(AQUI, "cartaz-natal-a6.pdf"), 105, 148)
