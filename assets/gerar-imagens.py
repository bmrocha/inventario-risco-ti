#!/usr/bin/env python3
"""Gera assets/capa.png e assets/arquitetura.png com Pillow.

Direção visual (ver DESIGN.md): papel quente, tinta quase preta, um único
acento terracota, grade editorial com fios finos, tipografia forte e o
relatório real do projeto como elemento visual. Sem gradiente, sem robô,
sem cérebro, sem pílula, sem emoji e sem ícone genérico.

Uso:  python3 assets/gerar-imagens.py
Requer Pillow apenas para gerar as imagens; o projeto em si usa só a
biblioteca padrão do Python.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent

PAPEL = (250, 246, 238)
PAPEL_PAINEL = (255, 253, 248)
TINTA = (38, 32, 25)
SUAVE = (112, 100, 84)
FIO = (203, 191, 168)
ACENTO = (180, 74, 43)
VERMELHO = (159, 29, 29)
AMBAR = (180, 83, 9)
VERDE = (63, 105, 63)

FONTES = {
    "serif_bold": [
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    "sans_bold": [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "sans_medium": [
        "/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    "mono": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ],
    "mono_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ],
}


def fonte(nome: str, tamanho: int) -> ImageFont.FreeTypeFont:
    for caminho in FONTES[nome]:
        if Path(caminho).exists():
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default(size=tamanho)


def largura_texto(draw: ImageDraw.ImageDraw, texto: str, f: ImageFont.FreeTypeFont) -> float:
    caixa = draw.textbbox((0, 0), texto, font=f)
    return caixa[2] - caixa[0]


def texto_espacado(draw, xy, texto, f, cor, espacamento=4):
    """Desenha texto com tracking, para os rótulos editoriais em caixa alta."""
    x, y = xy
    for caractere in texto:
        draw.text((x, y), caractere, font=f, fill=cor)
        x += largura_texto(draw, caractere, f) + espacamento
    return x - espacamento


def quebrar(draw, texto, f, largura_max):
    linhas, atual = [], ""
    for palavra in texto.split():
        tentativa = f"{atual} {palavra}".strip()
        if largura_texto(draw, tentativa, f) <= largura_max or not atual:
            atual = tentativa
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def grade_editorial(draw, largura, altura, margem=96):
    """Fios verticais discretos de coluna, como numa página impressa."""
    for i in range(1, 6):
        x = margem + i * (largura - 2 * margem) / 6
        draw.line([(x, 0), (x, altura)], fill=(238, 230, 215), width=2)


def capa() -> Image.Image:
    largura, altura = 1600, 900
    img = Image.new("RGB", (largura, altura), PAPEL)
    d = ImageDraw.Draw(img)
    grade_editorial(d, largura, altura)
    margem = 96

    # Fio superior com trecho em acento
    d.line([(margem, 72), (largura - margem, 72)], fill=TINTA, width=3)
    d.line([(margem, 72), (margem + 180, 72)], fill=ACENTO, width=9)

    texto_espacado(
        d, (margem, 108), "PORTFÓLIO · DEZEMBRO DE 2026", fonte("mono_bold", 30), ACENTO, 5
    )

    titulo = fonte("serif_bold", 122)
    d.text((margem - 4, 168), "Inventário", font=titulo, fill=TINTA)
    d.text((margem - 4, 300), "e risco de TI", font=titulo, fill=TINTA)

    subtitulo = fonte("sans", 45)
    y = 472
    for linha in quebrar(
        d,
        "Automação em Python que transforma a lista de equipamentos numa fila de correção priorizada e explicável.",
        subtitulo,
        740,
    ):
        d.text((margem, y), linha, font=subtitulo, fill=(74, 64, 50))
        y += 62

    d.line([(margem, 736), (margem + 740, 736)], fill=FIO, width=2)
    d.text((margem, 758), "Bruno Martins Rocha", font=fonte("sans_bold", 40), fill=TINTA)
    d.text(
        (margem, 810),
        "Python · regras claras · base fictícia",
        font=fonte("sans", 36),
        fill=SUAVE,
    )

    # Painel com trecho real do relatório gerado pela base fictícia
    px, py, pw, ph = 928, 140, 576, 650
    d.rectangle([px, py, px + pw, py + ph], fill=PAPEL_PAINEL, outline=FIO, width=2)
    d.rectangle([px, py, px + pw, py + 10], fill=ACENTO)
    texto_espacado(d, (px + 40, py + 42), "RELATÓRIO GERADO", fonte("mono_bold", 27), SUAVE, 4)
    d.text((px + 40, py + 88), "Base fictícia", font=fonte("serif_bold", 52), fill=TINTA)
    d.text(
        (px + 40, py + 156),
        "12 equipamentos · média 32,9",
        font=fonte("sans", 33),
        fill=SUAVE,
    )
    d.line([(px + 40, py + 222), (px + pw - 40, py + 222)], fill=FIO, width=2)

    linhas = [
        ("PC-FICTICIO-004", "100", "Crítico", VERMELHO),
        ("PC-FICTICIO-008", "78", "Crítico", VERMELHO),
        ("NB-FICTICIO-003", "56", "Crítico", VERMELHO),
        ("PC-FICTICIO-002", "30", "Alto", AMBAR),
        ("PC-FICTICIO-001", "0", "Baixo", VERDE),
    ]
    y = py + 252
    for host, score, classe, cor in linhas:
        d.text((px + 40, y), host, font=fonte("mono", 31), fill=TINTA)
        larg_score = largura_texto(d, score, fonte("sans_bold", 44))
        d.text((px + pw - 40 - larg_score, y - 8), score, font=fonte("sans_bold", 44), fill=cor)
        # barra de score proporcional, fio fino
        barra_x, barra_w = px + 40, pw - 285
        d.line([(barra_x, y + 52), (barra_x + barra_w, y + 52)], fill=(232, 223, 205), width=7)
        preenchido = barra_w * int(score) / 100
        if preenchido > 0:
            d.line([(barra_x, y + 52), (barra_x + preenchido, y + 52)], fill=cor, width=7)
        d.text((px + pw - 215, y + 34), classe, font=fonte("sans", 28), fill=SUAVE)
        y += 72

    return img


def arquitetura() -> Image.Image:
    largura, altura = 1600, 1140
    img = Image.new("RGB", (largura, altura), PAPEL)
    d = ImageDraw.Draw(img)
    margem = 72
    grade_editorial(d, largura, altura, margem=margem)

    d.line([(margem, 72), (largura - margem, 72)], fill=TINTA, width=3)
    d.line([(margem, 72), (margem + 180, 72)], fill=ACENTO, width=9)
    texto_espacado(d, (margem, 108), "ARQUITETURA", fonte("mono_bold", 30), ACENTO, 6)
    d.text((margem - 3, 156), "Da planilha ao relatório", font=fonte("serif_bold", 84), fill=TINTA)
    y_sub = 268
    for linha in quebrar(
        d,
        "Quatro etapas, nenhuma caixa-preta. Cada score mostra a regra, a evidência e a correção.",
        fonte("sans", 38),
        largura - 2 * margem,
    ):
        d.text((margem, y_sub), linha, font=fonte("sans", 38), fill=(74, 64, 50))
        y_sub += 52

    etapas = [
        ("1", "Importação", "CSV ou JSON, limite de tamanho e erro por linha sem travar o lote."),
        ("2", "Normalização", "Datas e percentuais padronizados. Duplicado: vale a coleta nova."),
        ("3", "Regras", "Seis regras claras: sistema, antivírus, backup, admin local, disco e responsável."),
        ("4", "Relatório", "Markdown, HTML ou JSON, ordenado por prioridade de correção."),
    ]
    topo, caixa_h = 404, 432
    caixa_w = (largura - 2 * margem - 3 * 28) / 4
    for i, (numero, titulo_etapa, descricao) in enumerate(etapas):
        x = margem + i * (caixa_w + 28)
        d.rectangle([x, topo, x + caixa_w, topo + caixa_h], fill=PAPEL_PAINEL, outline=FIO, width=2)
        d.text((x + 30, topo + 26), numero, font=fonte("serif_bold", 76), fill=ACENTO)
        d.line([(x + 30, topo + 128), (x + caixa_w - 30, topo + 128)], fill=FIO, width=2)
        y = topo + 148
        for linha in quebrar(d, titulo_etapa, fonte("sans_bold", 40), caixa_w - 56):
            d.text((x + 30, y), linha, font=fonte("sans_bold", 40), fill=TINTA)
            y += 50
        y += 8
        for linha in quebrar(d, descricao, fonte("sans", 29), caixa_w - 56):
            d.text((x + 30, y), linha, font=fonte("sans", 29), fill=(74, 64, 50))
            y += 39
        if i < 3:
            seta_x = x + caixa_w + 2
            seta_y = topo + caixa_h / 2
            d.line([(seta_x, seta_y), (seta_x + 16, seta_y)], fill=TINTA, width=4)
            d.polygon(
                [(seta_x + 16, seta_y - 9), (seta_x + 16, seta_y + 9), (seta_x + 26, seta_y)],
                fill=TINTA,
            )

    # Faixa inferior com o score explicável
    faixa_y = 902
    d.line([(margem, faixa_y), (largura - margem, faixa_y)], fill=TINTA, width=3)
    d.text((margem, faixa_y + 34), "Score explicável", font=fonte("serif_bold", 52), fill=TINTA)
    d.text(
        (margem, faixa_y + 108),
        "Soma dos pontos das regras que dispararam, teto de 100.",
        font=fonte("sans", 38),
        fill=(74, 64, 50),
    )
    direita = "Só biblioteca padrão · sem rede · 35 testes"
    f_dir = fonte("mono_bold", 30)
    d.text(
        (largura - margem - largura_texto(d, direita, f_dir), faixa_y + 52),
        direita,
        font=f_dir,
        fill=ACENTO,
    )
    d.text(
        (margem, faixa_y + 168),
        "Projeto de portfólio, dezembro de 2026, com base fictícia.",
        font=fonte("sans", 33),
        fill=SUAVE,
    )
    return img


def main() -> None:
    for nome, imagem in (("capa.png", capa()), ("arquitetura.png", arquitetura())):
        destino = AQUI / nome
        imagem.save(destino, optimize=True)
        print(f"{destino} {imagem.size[0]}x{imagem.size[1]}")


if __name__ == "__main__":
    main()
