"""Gera assets/banner-{claro,escuro}.svg: contribuições reais + um camaleão camuflado.

Uso: python gerar_banner.py            (baixa as contribuições públicas)
     python gerar_banner.py --em 9     (congela a animação em t=9s, em previa/)
"""
import datetime as dt
import re
import sys
import urllib.request
from pathlib import Path

USUARIO, ANOS = "revzera", (2024, 2025, 2026)
PASSO, LADO, MARGEM, T = 16, 13, 14, 20.0
COLS, LINHAS = 53, 7 * len(ANOS)

# B corpo, D listra, L barriga, W olho, P pupila
BICHO = """
.......................DDD......
.............DDDDD....DBBBD.....
..........DDDBBDBBDD.DBBBBBB....
........DDBBDBBBDBBBDBBWWWBBB...
.......DBBBDBBBDBBBDBBBWPWBBBB..
......DBBBDBBBDBBBDBBBBWWWBBBBB.
.....DBBBDBBBDBBBDBBBBBBBBBBBBBB
.....BBBBDBBBDBBBDBBBBBBDDDDDDD.
....BBBBBBBBBBBBBBBBBBBLLLLLLL..
....BBB.BBLLLLLLLLLLBBBLLLL.....
.BBBBB..BBB.LLLLLL..BBB.........
BB...BB..BB.........BB..........
B.BB..B.BBB.........BBB.........
B..B..B.BB...........BB.........
BB...BB.BBB.........BBB.........
.BBBBB..........................
""".strip().splitlines()
X0, BOCA = 6, 6  # coluna inicial e linha da boca

CORES = {"B": ("#E14B33", "#F4B53F", "#1E8F76"),
         "D": ("#A8301D", "#D08A1C", "#12614F"),
         "L": ("#F08A6E", "#FBD78A", "#5DBFA6")}
TEMAS = {"claro": ("#ffffff", ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]),
         "escuro": ("#0d1117", ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"])}


def niveis():
    grade = [[0] * COLS for _ in range(LINHAS)]
    for i, ano in enumerate(ANOS):
        url = f"https://github.com/users/{USUARIO}/contributions?from={ano}-01-01&to={ano}-12-31"
        html = urllib.request.urlopen(url).read().decode()
        inicio = dt.date(ano, 1, 1)
        desloc = (inicio.weekday() + 1) % 7  # semana começa no domingo
        for td in re.findall(r"<td[^>]*data-date[^>]*>", html):
            dia = dt.date.fromisoformat(re.search(r'data-date="([^"]+)"', td)[1])
            n = (dia - inicio).days + desloc
            if dia.year == ano and n // 7 < COLS:
                grade[i * 7 + n % 7][n // 7] = int(re.search(r'data-level="(\d)"', td)[1])
    return grade


def alvo(grade):
    """Commit de verdade à direita da boca; o bicho se posiciona na altura dele."""
    opcoes = [(abs(c - 46) + abs(l - 10), l, c)
              for l in range(BOCA + 1, LINHAS - len(BICHO) + BOCA + 1)
              for c in range(42, 51) if grade[l][c]]
    return min(opcoes)[1:]


def svg(tema, grade, em=None):
    fundo, verdes = TEMAS[tema]
    la, ca = alvo(grade)
    y0 = la - BOCA
    boca = X0 + len(BICHO[BOCA])
    w, h = COLS * PASSO + 2 * MARGEM, LINHAS * PASSO + 2 * MARGEM

    def quadro(l, c, cor, classe="", atraso=0.0):
        d = atraso - (em or 0)
        est = f' style="animation-delay:{d:.2f}s"' if classe and (d or em) else ""
        cl = f' class="{classe}"' if classe else ""
        return (f'<rect x="{MARGEM + c * PASSO}" y="{MARGEM + l * PASSO}" width="{LADO}" '
                f'height="{LADO}" rx="2.5" fill="{cor}"{cl}{est}/>')

    p = lambda s: f"{100 * s / T:.2f}%"
    css = [f"rect{{animation-duration:{T:g}s;animation-iteration-count:infinite;"
           f"animation-fill-mode:both;animation-timing-function:linear"
           + (";animation-play-state:paused" if em is not None else "") + "}"]
    some = f"0%,{p(3)}{{opacity:0}}{p(3.6)},{p(16)}{{opacity:1}}{p(16.6)},100%{{opacity:0}}"
    for k, (a, b, c) in CORES.items():
        css.append(f"@keyframes {k}{{0%,{p(3)}{{opacity:0;fill:{a}}}{p(3.6)},{p(6.5)}{{opacity:1;fill:{a}}}"
                   f"{p(7.5)},{p(11.5)}{{opacity:1;fill:{b}}}{p(12.5)},{p(16)}{{opacity:1;fill:{c}}}"
                   f"{p(16.6)},100%{{opacity:0;fill:{c}}}}}.{k}{{animation-name:{k}}}")
    # o olho abre antes do corpo e fecha por último
    css.append(f"@keyframes W{{0%,{p(1.2)}{{opacity:0}}{p(1.5)},{p(18.3)}{{opacity:1}}{p(18.7)},100%{{opacity:0}}}}.W{{animation-name:W}}")
    s = PASSO
    css.append(f"@keyframes P{{0%,{p(1.2)}{{opacity:0;transform:translate(0,0)}}{p(1.5)},{p(1.9)}{{opacity:1;transform:translate(0,0)}}"
               f"{p(2)},{p(2.6)}{{opacity:1;transform:translate(-{s}px,0)}}{p(2.7)},{p(7.6)}{{opacity:1;transform:translate(0,0)}}"
               f"{p(7.7)},{p(10.6)}{{opacity:1;transform:translate({s}px,0)}}{p(10.7)},{p(13)}{{opacity:1;transform:translate(0,0)}}"
               f"{p(13.1)},{p(14.2)}{{opacity:1;transform:translate(0,-{s}px)}}{p(14.3)},{p(18.3)}{{opacity:1;transform:translate(0,0)}}"
               f"{p(18.7)},100%{{opacity:0;transform:translate(0,0)}}}}.P{{animation-name:P}}")
    # língua: cada quadradinho acende na ida e apaga na volta
    n = ca - boca
    lingua = []
    for i in range(n + 1):
        ida, volta = 9 + i * 0.035, 9.95 - i * 0.035
        css.append(f"@keyframes t{i}{{0%,{p(ida)}{{opacity:0}}{p(ida + .01)},{p(volta)}{{opacity:1}}{p(volta + .01)},100%{{opacity:0}}}}.t{i}{{animation-name:t{i}}}")
        lingua.append(quadro(la, boca + i, "#E87A9A", f"t{i}"))
    css.append(f"@keyframes c{{0%,{p(9.5)}{{opacity:1}}{p(9.55)},{p(18.8)}{{opacity:0}}{p(19.6)},100%{{opacity:1}}}}.c{{animation-name:c}}")
    css.append("@media (prefers-reduced-motion:reduce){rect{animation:none}.c{opacity:1}"
               + ",".join(f".t{i}" for i in range(n + 1)) + "{opacity:0}}")

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
           "<title>Um camaleão camuflado no gráfico de contribuições</title>",
           "<style>" + "".join(css) + "</style>", f'<rect width="{w}" height="{h}" fill="{fundo}"/>']
    for l in range(LINHAS):
        for c in range(COLS):
            if (l, c) == (la, ca):
                out += [quadro(l, c, verdes[0]), quadro(l, c, verdes[grade[l][c]], "c")]
            else:
                out.append(quadro(l, c, verdes[grade[l][c]]))
    larg = len(BICHO[0])
    for i, linha in enumerate(BICHO):
        for j, k in enumerate(linha):
            if k in "BDL":
                out.append(quadro(y0 + i, X0 + j, CORES[k][0], k, (larg - j) * 0.045))
            elif k in "WP":
                out.append(quadro(y0 + i, X0 + j, "#F6EDDC", "W"))
    for i, linha in enumerate(BICHO):
        if "P" in linha:
            out.append(quadro(y0 + i, X0 + linha.index("P"), "#211B14", "P"))
    return "\n".join(out + lingua + ["</svg>"]) + "\n"


if __name__ == "__main__":
    em = float(sys.argv[2]) if sys.argv[1:2] == ["--em"] else None
    grade = niveis()
    pasta = Path(__file__).parent / ("assets" if em is None else "previa")
    pasta.mkdir(exist_ok=True)
    for tema in TEMAS:
        nome = f"banner-{tema}" + ("" if em is None else f"-{em:g}s")
        (pasta / f"{nome}.svg").write_text(svg(tema, grade, em), encoding="utf-8")
