#!/usr/bin/env python3
"""Composer le livre de poche Porto, la part du passage.

Depuis la racine du dépôt, avec les dépendances disponibles localement :

    python examples/portugal_norte/00_method/render_traversees.py Porto.pdf
    python examples/portugal_norte/00_method/render_traversees.py Porto.pdf --fonts-dir /chemin/fontes

Le script lit les cinq fichiers A.json à E.json de
09_output/porto_traversees/parties, relativement à ce projet. L’ordre A–E et
les cinq schémas sont propres à cette édition. Si les sujets changent, revoir
les légendes dans plate(). La sortie PDF seule est créée ou remplacée.

Environnement de référence pour reproduire le tirage de 58 pages :
    Python 3.12.16 et reportlab==4.4.10 (uniquement pour ce rendu)
    TrueType statiques sous le répertoire --fonts-dir :
        lora/Lora_*          version 3.008
        dm-sans/DMSans_*     version 4.004 (gftools 0.9.30)
        fraunces/Fraunces_*  version 1.000 (b76b70a41)
    Pour chaque famille, remplacer * par 400Regular.ttf, 400Regular_Italic.ttf
    et 700Bold.ttf. Polices sous SIL OFL 1.1, non redistribuées ici.

Aucun téléchargement. L’aide et la lecture du module utilisent la bibliothèque
standard. Les tests du dépôt ne dépendent ni de ReportLab ni des fontes.
"""

import argparse
from functools import lru_cache
import json
import math
from pathlib import Path
import random
import re


PARTS = Path(__file__).resolve().parents[1] / "09_output/porto_traversees/parties"
DEFAULT_FONTS = Path("/usr/share/fonts/truetype/artifacts")
SOURCE_URL = (
    "https://github.com/achard-arnaud/tourisme-etude-historico-geographique/"
    "blob/main/examples/portugal_norte/09_output/porto_traversees/"
)


def read_acts():
    acts = []
    for letter in "ABCDE":
        path = PARTS / f"{letter}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        if not data.get("chapters"):
            raise ValueError(f"{path} ne contient aucun chapitre.")
        for chapter in data["chapters"]:
            if not chapter.get("paragraphs") or any(
                not p["text"].strip() for p in chapter["paragraphs"]
            ):
                raise ValueError(f"{path} contient un chapitre ou un paragraphe vide.")
        acts.append(data)
    return acts


def font_files(root):
    families = [("L", "lora", "Lora"), ("S", "dm-sans", "DMSans"), ("F", "fraunces", "Fraunces")]
    styles = [("", "400Regular"), ("i", "400Regular_Italic"), ("b", "700Bold")]
    for key, folder, family in families:
        for style, name in styles:
            path = root / folder / f"{family}_{name}.ttf"
            if not path.is_file():
                raise FileNotFoundError(f"Fonte absente : {path}. Vérifier --fonts-dir.")
            yield key + style, path


def render(acts, output, fonts):
    """Mettre en pages les cinq actes dans un même contexte de dessin."""
    from reportlab.lib.colors import HexColor as col
    from reportlab.pdfbase import pdfmetrics as fm
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas

    for key, path in font_files(fonts):
        fm.registerFont(TTFont(key, str(path)))

    # Toutes les ordonnées sont exprimées en points depuis le haut de page.
    W, H, M = (416, 676, 32)
    DX = W - 2 * M
    cream = '#FFFCF5'
    ink = '#103442'
    ocean = '#124F5A'
    blue = '#226E79'
    light = '#DBE9E3'
    teal = '#44918C'
    rust = '#A64224'
    clay = '#D46138'
    salmon = '#FFA77C'
    gold = '#F9CF82'
    grey = '#435F64'
    N = ['I', 'II', 'III', 'IV', 'V']
    C = canvas.Canvas(str(output), pagesize=(W, H), pageCompression=1, invariant=1)
    C.setTitle('Porto, la part du passage')
    C.setSubject('Du bâton de Rio de Onor aux quais du Douro')
    C.setAuthor('Portugal du Nord')
    C.setCreator('Traversées de Porto')

    @lru_cache(maxsize=40000)
    def width(s, f, z):
        return fm.stringWidth(s, f, z)

    def txt(x, y, s, f='S', size=10, c=ink, align='l', limit=None):
        if limit and width(s, f, size) > limit:
            size *= limit / width(s, f, size)
        C.setFillColor(col(c))
        C.setFont(f, size)
        {'l': C.drawString, 'c': C.drawCentredString, 'r': C.drawRightString}[align](x, H - y, s)

    def path(pts, co, stroke=False, w=0.7):
        p = C.beginPath()
        p.moveTo(pts[0][0], H - pts[0][1])
        for x, y in pts[1:]:
            p.lineTo(x, H - y)
        if stroke:
            C.setLineWidth(w)
            C.setStrokeColor(col(co))
            C.drawPath(p, stroke=1, fill=0)
        else:
            p.close()
            C.setFillColor(col(co))
            C.drawPath(p, stroke=0, fill=1)

    def line(x, y, x1, y1, co=teal, w=0.7):
        path([(x, y), (x1, y1)], co, True, w)

    def rect(x, y, w, h, co):
        C.setFillColor(col(co))
        C.rect(x, H - y - h, w, h, fill=1, stroke=0)

    def dot(x, y, r, co):
        C.setFillColor(col(co))
        C.circle(x, H - y, r, fill=1, stroke=0)

    def link(x, t, w, h, anchor):
        rr = (x, H - t - h, x + w, H - t)
        if anchor.startswith('https:'):
            C.linkURL(anchor, rr, relative=0, thickness=0)
        else:
            C.linkRect('', anchor, rr, relative=0, thickness=0)

    def arrow(x, y, x1, co=blue):
        d = 1 if x1 > x else -1
        line(x, y, x1, y, co, 1.5)
        path([(x1, y), (x1 - d * 6, y - 3.5), (x1 - d * 6, y + 3.5)], co)

    def bookmark(label, k, lev=0):
        C.bookmarkPage(k)
        C.addOutlineEntry(label, k, level=lev, closed=False)

    def plain(s, keep_italics=False):
        s = s.replace('_', '')
        if not keep_italics:
            s = s.replace('*', '')
        return s.replace('ᵉʳ', 'er').replace('ᵉ', 'e').replace('ʳ', 'r').replace('‑', '-').replace('\u202f', '\xa0')

    def wordify(s):
        return re.sub('(?<=\\d) (?=\\d{3}\\b)| (?=[?%»!:;])|(?<=«) ', '\xa0', s.replace('\u202f', '\xa0')).split(' ')

    def wrap(s, f, z, w):
        out = []
        for a in wordify(plain(s)):
            if out and width(out[-1] + ' ' + a, f, z) <= w:
                out[-1] += ' ' + a
            else:
                out.append(a)
        return out

    def block(x, y, s, f, z, w, co, dy):
        for l in wrap(s, f, z, w):
            txt(x, y, l, f, z, co, limit=w)
            y += dy
        return y

    def flow(y, co, l=0, r=W, h=8):
        for j in range(5):
            path([(i, y + h * math.sin(i / 43 + j * 0.15) + j * 5) for i in range(l, r + 1, 2)], co, True, 0.55)

    def stem(x, y, h=12, c=salmon):
        for i in range(5):
            line(x + i * 4, y, x + i * 4, y + h * (1 if i in (0, 4) else 0.55), c, 1.3)
        line(x - 1, y + h - 1, x + 18, y + 1, c, 1)

    def footer(dark=False):
        a = light if dark else blue
        line(M, H - 42, W - M, H - 42, teal if dark else '#A8C6C1')
        txt(M, H - 22, 'SOMMAIRE', 'Sb', 8.4, a)
        link(M - 4, H - 41, 84, 38, 'toc')
        txt(W - M, H - 22, str(C.getPageNumber()), 'Fb', 11, a, 'r')

    def mast(s, t, co=blue):
        txt(M, 31, s, 'Sb', 8.6, co, limit=110)
        txt(W - M, 31, plain(t), 'S', 9, co, 'r', DX - 115)
        line(M, 40, W - M, 40, '#A8C6C1')

    def cover():
        """Dessiner le pont et les quais avec une graine fixe pour reproduire la gravure."""
        bookmark('Porto, la part du passage', 'cover')
        rect(0, 0, W, H, cream)
        txt(M, 49, 'PORTUGAL DU NORD', 'Sb', 10, blue)
        stem(W - M - 17, 38, 12, rust)
        txt(M - 2, 128, 'Porto,', 'Fb', 62, ink)
        txt(M - 1, 183, 'la part du passage', 'Fi', 42, ink, limit=DX)
        txt(M, 223, 'Du bâton de Rio de Onor aux quais du Douro', 'S', 14, blue, limit=DX)
        dot(292, 355, 72, '#F89157')
        for j in range(2):
            pts = [(x, 370 + 30 * j + 33 * math.sin(x / 110 + j * 0.84) - 0.19 * abs(x - 202)) for x in range(-1, W + 4, 2)]
            path(pts + [(W, 538), (0, 538)], ['#BBD9CF', '#84B9B0'][j])
        r = random.Random(44)
        for k in range(3):
            x = -9
            while x < W:
                w = r.randrange(15, 35)
                basey = 448 + 45 * k - 0.42 * abs(x - 217)
                y = basey - r.randint(30, 90)
                co = r.choice([['#93BDB7', '#E8CFAB', '#92B2A5'], ['#DD805C', '#EBBC7F', '#FFF1D1'], ['#367977', '#1D6369', '#CF6A4D']][k])
                rect(x, y, w, 554 - y, co)
                path([(x - 2, y), (x + w * 0.57, y - 9), (x + w + 2, y)], ocean)
                for wy in range(int(y + 6), int(basey), 13):
                    for wx in range(int(x + 4), int(x + w - 4), 9):
                        if r.random() > 0.2:
                            rect(wx, wy, 4, 7, r.choice([ink, ocean, gold]))
                x += w
        rect(0, 524, W, 156, blue)
        for j in range(122):
            x = r.randrange(W)
            y = r.randrange(531, H)
            line(x, y, x + r.randint(4, 45), y, r.choice([teal, light, gold if abs(x - 284) < 60 else teal]), 0.6)
        for side in [0, 1]:
            path([(abs(side * W - x), y) for x, y in [(0, 390), (41, 400), (69, 461), (95, 501), (94, 541), (0, 575)]], ink)

        def ar(x):
            return 392 + 132 * ((x - 208) / 147) ** 2
        for x in range(60, 354, 12):
            line(x, 378, x, ar(x), ink, 1.2)
            line(x, ar(x), x + 12, ar(x + 12) + 10, ink, 1.1)
            line(x, ar(x) + 10, x + 12, ar(x + 12), ink, 1.1)
        for h in [0, 10]:
            path([(x, ar(x) + h) for x in range(60, 358, 2)], ink, True, 3)
        rect(0, 375, W, 6, ink)
        rect(0, 496, W, 5, ink)
        for x in range(0, W, 7):
            line(x, 369, x, 375, ink, 0.8)
        line(0, 369, W, 369, ink, 1.1)
        path([(99, 593), (190, 593), (172, 604), (113, 604)], ink)
        path([(148, 550), (148, 588), (107, 588)], cream)
        line(151, 544, 151, 595, ink, 1.5)
        path([(154, 553), (154, 587), (173, 587)], salmon)
        C.showPage()

    def lines_body(s, z):
        """Mesurer chaque mot avec sa chasse réelle, italiques comprises."""
        tokens = []
        current = 'L'
        s = plain(s, keep_italics=True)
        for word in wordify(s):
            pieces = []
            for i, v in enumerate(word.split('*')):
                if i:
                    current = 'Li' if current == 'L' else 'L'
                if v:
                    pieces.append((v, current))
            if pieces:
                tokens.append((sum((width(v, f, z) for v, f in pieces)), pieces))
        out = []
        row = []
        used = 0
        sp = width(' ', 'L', z)
        for count, pieces in tokens:
            if row and used + sp + count > DX:
                out.append(row)
                row = []
                used = 0
            used += count + (sp if row else 0)
            row.append((count, pieces))
        if row:
            out.append(row)
        if len(out) > 1 and len(out[-1]) == 1 and (len(out[-2]) > 2):
            out[-1].insert(0, out[-2].pop())
        return out

    def paginate(ch):
        """Répartir les lignes en évitant les veuves, les orphelines et les fins de chapitre trop courtes."""
        hd = wrap(ch['title'], 'Fb', 23, DX)
        first = 104 + 27 * len(hd)
        for z in [11.75, 11.55, 11.3]:
            lead = z * 1.398
            ln = []
            ends = set()
            for p in ch['paragraphs']:
                a = lines_body(p['text'], z)
                ln.extend(((i == 0, i == len(a) - 1, l) for i, l in enumerate(a)))
                ends.add(len(ln))
            m = len(ln)

            @lru_cache(None)
            def rec(i):
                """Minimiser le coût de toutes les pages à compter de la ligne i."""
                top = first if i == 0 else 68
                best = (1000000000000.0, None)
                y = top
                ys = []
                for j in range(i, m):
                    if j > i:
                        y += lead + (7.6 if ln[j][0] else 0)
                    if y > H - 62:
                        break
                    ys.append(y)
                    if j + 1 < m and (ln[j][0] or ln[j + 1][1]):
                        continue
                    if j + 1 < m and m - j <= 4:
                        continue
                    q, ps = (0, []) if j == m - 1 else rec(j + 1)
                    if ps is None:
                        continue
                    space = H - 62 - y
                    cost = 70000 + q + space ** 2 * (0.22 if j == m - 1 else 0.55) + (0 if j + 1 in ends else 740)
                    if cost < best[0]:
                        best = (cost, [list(zip(ys, ln[i:j + 1]))] + ps)
                return best
            cost, pages = rec(0)
            if z == 11.75:
                chosen = (hd, z, pages)
            elif len(pages) < len(chosen[2]):
                chosen = (hd, z, pages)
            if len(chosen[2][-1]) >= 14:
                break
        return chosen

    def para(y, data, z):
        """Justifier la ligne tant que les espaces restent lisibles."""
        start, end, row = data
        size = sum((t[0] for t in row))
        x = M
        sp = width(' ', 'L', z)
        if not end and len(row) > 1:
            gap = (DX - size) / (len(row) - 1)
            if gap < sp * 1.64:
                sp = gap
        for _, pieces in row:
            for t, f in pieces:
                txt(x, y, t, f, z)
                x += width(t, f, z)
            x += sp

    def chapter(a, i, c, lab, dest, plan):
        hd, z, pages = plan
        det = c['kind'] == 'detour'
        co = rust if det else blue
        bookmark(lab + '   ' + c['title'], dest, 1)
        for pi, rows in enumerate(pages):
            rect(0, 0, W, H, '#FCF5E9' if det else cream)
            if det:
                rect(0, 0, 6, H, clay)
            mast('ACTE ' + N[i] if not det or pi == 0 else 'DÉTOUR   /   ' + N[i], a['title'] if pi == 0 else c['title'], co)
            if pi == 0:
                txt(M, 65, lab, 'Sb', 9.5, co)
                for n, l in enumerate(hd):
                    txt(M - 1, 92 + 27 * n, l, 'Fb', 23, rust if det else ink, limit=DX)
            for y, data in rows:
                para(y, data, z)
            if pi == len(pages) - 1 and rows[-1][0] < H - 95:
                dot(W / 2, rows[-1][0] + 24, 2.1, co)
                line(W / 2 - 24, rows[-1][0] + 24, W / 2 - 7, rows[-1][0] + 24, co)
                line(W / 2 + 7, rows[-1][0] + 24, W / 2 + 24, rows[-1][0] + 24, co)
            footer()
            C.showPage()

    def plate(i, a):
        """Présenter un mécanisme de chaque acte à partir de ses exemples documentés."""
        bookmark('Acte ' + N[i] + '   ' + a['title'], 'a' + str(i))
        rect(0, 0, W, H, cream)
        rect(0, 0, W, 255, ink)
        txt(M, 48, 'ACTE   ' + N[i], 'Sb', 11, gold)
        stem(W - M - 17, 37)
        z = 31
        while len(wrap(a['title'], 'Fb', z, DX)) > 2:
            z -= 1
        if width(a['title'], 'Fb', 27.5) < DX:
            z = min(z, DX / width(a['title'], 'Fb', 1))
        cy = block(M - 1, 104, a['title'], 'Fb', z, DX, cream, z * 1.09)
        z = 14.1
        while cy + 7 + (len(wrap(a['question'], 'Li', z, DX)) - 1) * z * 1.37 > 224:
            z -= 0.25
        block(M, cy + 7, a['question'], 'Li', z, DX, light, z * 1.37)
        flow(238, teal, h=4)
        words = ' '.join((p['text'] for c in a['chapters'] for p in c['paragraphs']))

        def cap(s):
            txt(M, 295, s, 'Sb', 10, rust, limit=DX)

        def row(y, l, r, inv=False):
            txt(M, y, l, 'Fb', 14, ink, limit=126)
            txt(W - M, y, r, 'Fb', 14, ink, 'r', 129)
            x = M + min(126, width(l, 'Fb', 14)) + 11
            z = W - M - min(129, width(r, 'Fb', 14)) - 11
            if inv:
                arrow(z, y - 5, x, rust)
            else:
                arrow(x, y - 5, z, blue)

        def sub(y, s):
            txt(M, y, s, 'S', 11.4, grey, limit=DX)

        def sumup(s):
            line(M, 531, W - M, 531, teal, 0.8)
            block(M, 561, s, 'Li', 13, DX, ink, 17.4)
        if i == 0:
            cap('COMPOSTELLE     /     TROIS VOIES D’APPROCHE')
            routes = [
                (332, 'Quintanilha', 'Segirei', 'Par Vinhais, au nord-est de Porto'),
                (395, 'Porto', 'Tui', 'Par Barcelos et Ponte de Lima'),
                (458, 'Ports anglais', 'Galice', 'Par mer, sans passer par le Portugal'),
            ]
            for y, s, t, n in routes:
                row(y, s, t)
                sub(y + 21, n)
            if 'dix en 1521' in words:
                sumup(
                    'Chez les cordonniers de Porto, deux lits en 1307, dix en 1521. Combien de '
                    'nuits chacun a-t-il servi ?')
            else:
                sumup(
                    'À Porto, les cordonniers entretiennent la maison des pèlerins. Les licences '
                    'anglaises comptent des places sur des navires.')
        elif i == 1:
            cap('SÃO FRANCISCO     /     QUI PAIE LE SECOURS ?')
            txt(M, 336, '1686', 'Fb', 20, ink)
            txt(M + 78, 334, 'Le refuge', 'Fb', 16, ink)
            for k in range(9):
                dot(M + 9 + 18 * k, 366, 5.6, rust if k < 5 else blue)
            arrow(M + 174, 366, M + 215)
            txt(M + 225, 354, 'COÛT DU CHANTIER', 'Sb', 8.4, blue)
            txt(M + 225, 371, '250 000 réis', 'Fb', 16, ink)
            sub(393, 'Cinq veuves et quatre femmes mariées s’engagent à payer.')
            line(M, 414, W - M, 414, '#C6DCD4')
            txt(M, 451, '1731', 'Fb', 20, ink)
            txt(M + 78, 449, 'Les soins à domicile', 'Fb', 16, ink)
            for j, t in enumerate(('Être membre', 'Vivre intra-muros', 'Prouver sa pauvreté')):
                x = M + [0, 107, 230][j]
                dot(x + 4, 480, 3, blue)
                txt(x + 13, 484, t, 'Sb', 10, ink)
            sub(509, 'Une demande recevable peut échouer faute de fonds.')
            sumup(
                'Le refuge est bâti. Qui nourrira les pensionnaires ? Les neuf donatrices '
                'proposent de se relayer chaque mois.')
        elif i == 2:
            cap('NÉGOCE     /     TROIS CIRCUITS À DISTINGUER')
            row(333, 'Flandre', 'Lisbonne')
            sub(356, 'En 1520, João Bonita reçoit le cuivre destiné à la Casa da Índia.')
            row(403, 'Inde', 'Anvers')
            sub(426, 'En 1504, la maison Höchstetter y achète des épices.')
            row(473, 'Brésil', 'Douro')
            sub(496, 'Des navires flamands et hollandais y attendent le sucre.')
            sumup(
                'Les contrats de Simão Vaz livrent le calcul du marchand. Qui raconte le voyage'
                ' de celles et ceux qu’il a fait embarquer de force ?')
        elif i == 3:
            cap('SUR LE DOURO     /     LE VOYAGE DES FÛTS')
            for j in range(7):
                path([(x, 391 + 3.3 * j + 6 * math.sin(x / 44 + j / 6)) for x in range(M, W - M)], '#8DC3BB', True, 0.82)
            row(336, 'Quais de Porto', 'Amont', True)
            sub(360, 'Descente chargée, le patron manœuvre à la rame.')
            row(451, 'Quais de Porto', 'Amont')
            sub(476, 'Remontée à vide, parfois à la corde depuis la rive.')
            sub(498, 'À Barqueiros, le rocher entame le câble de halage.')
            sumup(
                'En 1757, le règlement limite à trois heures consécutives l’arrêt volontaire du'
                ' batelier qui rapporte les fûts vides.')
        else:
            cap('SOLIDARITÉS     /     TROIS DÉCISIONS À PORTO')
            line(M + 12, 329, M + 12, 494, teal, 1.3)
            rows = [
                ('1899', 'Secours', 'Les catholiques appuient les associations ouvrières.'),
                ('1903', 'Recours', 'Le Cercle catholique recommande un recours à l’État.'),
                ('1909', 'Grève', 'Les orfèvres s’opposent à la onzième heure.'),
            ]
            for j, (d, t, l) in enumerate(rows):
                y = 337 + j * 76
                dot(M + 12, y - 5, 6.6, cream)
                dot(M + 12, y - 5, 4.2, rust if j == 2 else blue)
                txt(M + 34, y, d, 'Fb', 16, blue)
                txt(M + 105, y, t, 'Fb', 16, ink)
                txt(M + 34, y + 22, l, 'S', 11.4, grey, limit=DX - 34)
            sumup(
                'L’association des orfèvres réserve 30 % de ses recettes à une caisse de '
                'secours. Les grévistes ont-ils pu y puiser ?')
        footer()
        C.showPage()

    def contents(rows):
        bookmark('Au fil des cinq actes', 'toc')
        rect(0, 0, W, H, cream)
        txt(M, 43, 'PORTO     /     SOMMAIRE', 'Sb', 9.4, blue)
        txt(M, 85, 'Au fil des cinq actes', 'Fb', 26, ink)
        step = min(19.2, (H - 159 - 5 * 11) / len(rows))
        y = 104
        for lev, dest, n, title, pn in rows:
            major = lev == 0
            if major:
                y += 11
                line(M, y + step * 0.1, W - M, y + step * 0.1, '#A9C6C1')
            y += step
            txt(M, y, n, 'Sb', 10 if major else 8.6, rust if major or n == 'D' else blue)
            txt(M + 28, y, plain(title), 'Fb' if major else 'S', 13.5 if major else 11.1, ink, 'l', DX - 54)
            txt(W - M, y, str(pn), 'Sb', 10, blue, 'r')
            link(M - 5, y - step * 0.75, DX + 10, step, dest)
        txt(M, H - 23, 'D     DÉTOUR', 'Sb', 8.5, rust)
        txt(W - M, H - 23, 'Les titres ouvrent les chapitres.', 'S', 9, grey, 'r')
        C.showPage()

    def end():
        bookmark('Notes et sources', 'sources')
        rect(0, 0, W, H, cream)
        mast('PORTO', 'La part du passage')
        txt(M, 112, 'Retour aux sources', 'Fb', 27, ink)
        block(M, 160,
            'Pour retrouver une pièce, un nom ou une date, les notes indiquent le passage '
            'retenu et les limites de ce qu’il permet d’établir.', 'L', 13.5, DX, ink, 20)
        for i, (l, u) in enumerate([('Consulter les notes et les sources', 'notes.md'), ('Lire le récit sur GitHub', 'recit.md')]):
            y = 271 + i * 63
            line(M, y - 29, W - M, y - 29, teal, 0.7)
            txt(M, y + 5, l, 'Sb', 14, blue, limit=DX - 50)
            arrow(W - M - 28, y, W - M, blue)
            link(M, y - 25, DX, 59, SOURCE_URL + u)
        line(M, 368, W - M, 368, teal, 0.7)
        txt(M, 427, 'POUR SE REPÉRER', 'Sb', 9.5, rust)
        block(M, 459,
            'Les schémas qui ouvrent chaque acte montrent le sens des circulations, la '
            'place des acteurs ou la succession des décisions. Les distances et les volumes'
            ' n’y sont pas représentés à l’échelle.', 'L', 12.4, DX, ink, 18.3)
        flow(566, teal, M, W - M, 4)
        footer()
        C.showPage()

    # Calculer la pagination avant de dessiner le sommaire cliquable.
    plans = []
    rows = []
    num = 0
    pg = 3
    for i, a in enumerate(acts):
        rows.append((0, 'a' + str(i), N[i], a['title'], pg))
        pg += 1
        for n, c in enumerate(a['chapters']):
            pl = paginate(c)
            dest = 'c%d_%d' % (i, n)
            if c['kind'] == 'detour':
                label = 'DÉTOUR'
                sig = 'D'
            else:
                num += 1
                label = 'CHAPITRE   %02d' % num
                sig = '%02d' % num
            rows.append((1, dest, sig, c['title'], pg))
            plans.append((a, i, c, label, dest, pl))
            pg += len(pl[2])
    rows.append((0, 'sources', '+', 'Notes et sources', pg))

    # Les signets sont placés à la première page de chaque partie.
    cover()
    contents(rows)
    for i, a in enumerate(acts):
        plate(i, a)
        for plan in plans:
            if plan[1] == i:
                chapter(*plan)
    end()
    C.save()
    return pg


def main():
    parser = argparse.ArgumentParser(
        description="Composer le PDF de Porto, la part du passage, à partir des cinq actes.",
        epilog=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("output", type=Path, help="Fichier PDF à écrire.")
    parser.add_argument(
        "--fonts-dir", "--font-dir", "--fonts", type=Path, default=DEFAULT_FONTS,
        help="Racine des dossiers lora, dm-sans et fraunces (par défaut %(default)s).",
    )
    args = parser.parse_args()
    if args.output.suffix.lower() != ".pdf":
        parser.error("Le chemin de sortie doit se terminer par .pdf.")
    try:
        acts = read_acts()
        pages = render(acts, args.output, args.fonts_dir)
    except ImportError as exc:
        parser.error(f"Installer reportlab==4.4.10 pour produire le PDF ({exc}).")
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(f"{args.output} — {pages} pages")


if __name__ == "__main__":
    main()
