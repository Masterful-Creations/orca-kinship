"""Build the guide's native vector drawings and optional review images.

Coordinates use a 900 x 280 canvas. The app paints the same primitives at its
current display scale; the catalog contains no bitmaps or font files.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLASTIC = '#B9E3DE'
EDGE = '#28756F'
STEEL = '#8996A7'
METAL_EDGE = '#405066'
GOLD = '#EAC76D'
GOLD_EDGE = '#89621A'
INK = '#243447'
WHITE = '#FFFFFF'
MUTED = '#596B80'


def thread_levels(top, bottom):
    first = math.floor((top - 104) / 7) + 1
    last = math.ceil((bottom - 104) / 7)
    return [top] + [104 + 7 * i for i in range(first, last)] + [bottom]


class Drawing:
    def __init__(self, caption):
        self.caption = caption
        self.commands = []

    def rect(self, x, y, w, h, fill=PLASTIC, stroke=EDGE, width=2):
        self.commands.append(['rect', x, y, w, h, fill, stroke, width])

    def poly(self, points, fill, stroke=EDGE, width=2):
        self.commands.append(['poly', points, fill, stroke, width])

    def line(self, x1, y1, x2, y2, color=MUTED, width=2):
        self.commands.append(['line', x1, y1, x2, y2, color, width])

    def text(self, x, y, text, size=20, color=INK, align='start', bold=False):
        self.commands.append(['text', x, y, text, size, color, align, bold])

    def arrow(self, x1, y1, x2, y2, both=False, color=MUTED):
        self.line(x1, y1, x2, y2, color)
        angle = math.atan2(y2 - y1, x2 - x1)
        for x, y, direction in [(x2, y2, angle)] + ([(x1, y1, angle + math.pi)] if both else []):
            points = [[x, y]] + [[round(x - 9 * math.cos(direction + a), 2),
                                  round(y - 9 * math.sin(direction + a), 2)] for a in [-.4, .4]]
            self.poly(points, color, color, 1)

    def leader(self, x1, y1, x2, y2):
        self.arrow(x1, y1, x2, y2)

    def block(self, x, y, w, h, layers=False):
        self.rect(x, y, w, h)
        if layers:
            for level in range(int(y + 10), int(y + h), 10):
                self.line(x + 2, level, x + w - 2, level, '#91C8C2', 1)

    def bore(self, x, y, w, h):
        self.rect(x - w / 2, y, w, h, WHITE, EDGE)
        # The opening is at the surface, with no plastic line across the mouth.
        self.line(x - w / 2 + 1, y, x + w / 2 - 1, y, WHITE, 3)

    def threaded_bore(self, x, y, w, h):
        left, right = [], []
        for level in thread_levels(y, y + h):
            phase = ((level - 104) % 14) / 7
            inset = 6 * (phase if phase <= 1 else 2 - phase)
            left.append([x - w / 2 + inset, level])
            right.append([x + w / 2 - inset, level])
        self.poly(left + list(reversed(right)), WHITE)
        self.line(x - w / 2 + 1, y, x + w / 2 - 1, y, WHITE, 3)

    def screw(self, x, top, bottom, width=40, head_width=86, head_height=22):
        if head_height:
            self.rect(x - head_width / 2, top, head_width, head_height, STEEL, METAL_EDGE)
            self.line(x - 18, top + 7, x + 18, top + 7, METAL_EDGE, 3)
        shaft_top = top + head_height
        left, right = [], []
        for level in thread_levels(shaft_top, bottom - 4):
            phase = ((level - 104) % 14) / 7
            inset = 5 * (phase if phase <= 1 else 2 - phase)
            left.append([x - width / 2 + inset, level])
            right.append([x + width / 2 - inset, level])
        self.poly(left + [[x, bottom]] + list(reversed(right)), STEEL, METAL_EDGE, 1.5)

    def insert(self, x, y, w=70, h=65):
        self.rect(x - w / 2, y, w, h, GOLD, GOLD_EDGE)
        for level in range(int(y + 7), int(y + h - 3), 10):
            self.line(x - w / 2 + 3, level + 5, x - 15, level, GOLD_EDGE, 1.5)
            self.line(x + 15, level + 5, x + w / 2 - 3, level, GOLD_EDGE, 1.5)
        self.threaded_bore(x, y, 29, h)

    def legend(self):
        for x, name, fill, edge in [(195, 'Printed plastic', PLASTIC, EDGE),
                                     (430, 'Metal screw / nut', STEEL, METAL_EDGE),
                                     (690, 'Metal insert', GOLD, GOLD_EDGE)]:
            self.rect(x - 20, 258, 13, 13, fill, edge, 1)
            self.text(x, 254, name, 17)

    def data(self):
        return dict(width=900, height=280, caption=self.caption, commands=self.commands)


def build_drawings():
    diagrams = {}
    d = Drawing('Compare the connection: clearance leaves a gap, direct threads grip plastic, and an insert provides a separate metal thread.')
    for x, heading in [(160, 'Slides through'), (450, 'Grips plastic'), (740, 'Grips an insert')]:
        d.text(x, 8, heading, 22, align='center', bold=True)
        d.block(x - 100, 115, 200, 125)
    d.bore(160, 115, 64, 125)
    d.screw(160, 93, 233, 38)
    d.threaded_bore(450, 115, 45, 108)
    d.screw(450, 93, 218, 43)
    d.bore(740, 115, 70, 110)
    d.insert(740, 115)
    d.screw(740, 93, 210, 27)
    d.legend()
    diagrams['choose'] = d.data()

    d = Drawing('Side view: the screw has space around it in the printed part. Its threads tighten into the nut below, not into this clearance hole.')
    d.block(265, 104, 370, 78)
    d.bore(450, 104, 74, 78)
    d.poly([[409, 182], [491, 182], [503, 193], [503, 208], [491, 219], [409, 219], [397, 208], [397, 193]], STEEL, METAL_EDGE)
    d.threaded_bore(450, 182, 45, 37)
    d.screw(450, 82, 238, 43, 112)
    d.text(95, 35, 'Screw head', bold=True)
    d.leader(219, 61, 399, 88)
    d.text(670, 89, 'Clearance gap', bold=True)
    d.leader(668, 118, 482, 135)
    d.text(70, 157, 'Printed part')
    d.leader(209, 174, 290, 154)
    d.text(670, 195, 'Nut holds threads')
    d.leader(665, 214, 503, 200)
    d.legend()
    diagrams['clearance'] = d.data()

    d = Drawing('Before and after: a suitable self-tapping screw makes its own thread in the pilot hole. After installation, its threads engage the surrounding plastic.')
    d.text(235, 5, 'Before: smaller pilot hole', 22, align='center', bold=True)
    d.text(665, 5, 'After: threads grip plastic', 22, align='center', bold=True)
    d.block(80, 137, 310, 105)
    d.bore(235, 137, 30, 85)
    d.screw(235, 42, 115, 46)
    d.arrow(320, 79, 320, 128)
    d.text(80, 94, 'Pilot hole', 18)
    d.leader(168, 118, 219, 154)
    d.block(510, 104, 310, 138)
    d.threaded_bore(665, 104, 48, 111)
    d.screw(665, 82, 210, 46)
    d.text(763, 50, 'Plastic', 18, align='center')
    d.leader(765, 77, 689, 149)
    d.legend()
    diagrams['pilot'] = d.data()

    d = Drawing('A thread tap cuts the internal thread after printing. The screw then follows that prepared thread; it does not need to make its own.')
    d.text(235, 5, '1. Tap cuts the thread', 22, align='center', bold=True)
    d.text(665, 5, '2. Screw follows the thread', 22, align='center', bold=True)
    d.block(80, 137, 310, 105)
    d.threaded_bore(235, 137, 50, 84)
    d.screw(235, 53, 218, 48, 24, 0)
    d.rect(172, 46, 126, 12, STEEL, METAL_EDGE)
    for x in [229, 240]:
        d.line(x, 96, x, 190, WHITE, 3)
    d.arrow(330, 78, 330, 125)
    d.text(75, 78, 'Thread tap', 18)
    d.leader(164, 105, 223, 108)
    d.block(510, 104, 310, 138)
    d.threaded_bore(665, 104, 50, 119)
    d.screw(665, 82, 196, 48)
    d.text(766, 46, 'Cut thread', 18, align='center')
    d.leader(766, 75, 688, 211)
    d.legend()
    diagrams['tapped'] = d.data()

    d = Drawing('The thread grooves are part of the printed geometry. The matching screw fits those grooves; no tapping step is shown here.')
    d.text(235, 5, 'Thread geometry in the model', 22, align='center', bold=True)
    d.text(665, 5, 'Thread geometry in the print', 22, align='center', bold=True)
    d.block(80, 104, 310, 138)
    d.threaded_bore(235, 104, 70, 117)
    d.text(75, 47, 'Real grooves', 18)
    d.leader(184, 75, 206, 139)
    d.block(510, 104, 310, 138, layers=True)
    d.threaded_bore(665, 104, 70, 117)
    d.screw(665, 82, 198, 68, 105)
    d.text(780, 46, 'Print layers', 18, align='center')
    d.leader(781, 76, 792, 170)
    d.legend()
    diagrams['printed_threads'] = d.data()

    d = Drawing('Left: heat the insert and seat it in its specified pocket. Right: the cooled plastic holds the insert outside, and the screw grips its metal thread inside. Keep space below the screw tip.')
    d.text(235, 5, '1. Install the heated insert', 22, align='center', bold=True)
    d.text(665, 5, '2. Fit the screw after cooling', 22, align='center', bold=True)
    d.block(80, 145, 310, 97)
    d.bore(235, 145, 62, 78)
    d.insert(235, 54)
    d.arrow(328, 77, 328, 136)
    d.text(75, 45, 'Insert', 18)
    d.leader(132, 70, 200, 82)
    d.text(79, 116, 'Pocket', 18)
    d.leader(142, 137, 204, 176)
    d.block(510, 104, 310, 138)
    d.bore(665, 104, 70, 119)
    d.insert(665, 104)
    d.screw(665, 82, 198, 27, 100)
    d.text(785, 47, 'Metal thread', 18, align='center')
    d.leader(784, 74, 682, 130)
    d.text(777, 210, 'Tip space', 18, align='center')
    d.leader(733, 223, 666, 211)
    d.legend()
    diagrams['heat_set'] = d.data()

    d = Drawing('Left, top view: the nut and shaped pocket prevent rotation. Right, side view: an opening allows nut installation, and the screw reaches it through a clearance hole.')
    d.text(235, 5, 'Top view: shaped nut pocket', 22, align='center', bold=True)
    d.text(665, 5, 'Side view: screw into the nut', 22, align='center', bold=True)
    d.block(80, 75, 310, 166)
    hexagon = lambda radius: [[round(235 + radius * math.cos(i * math.pi / 3), 2), round(155 + radius * math.sin(i * math.pi / 3), 2)] for i in range(6)]
    d.poly(hexagon(76), WHITE)
    d.poly(hexagon(65), STEEL, METAL_EDGE)
    d.commands.append(['ellipse', 214, 134, 42, 42, WHITE, METAL_EDGE, 2])
    d.block(510, 104, 310, 138)
    d.bore(665, 104, 58, 90)
    d.rect(607, 173, 215, 49, WHITE, EDGE)
    d.line(821, 175, 821, 220, WHITE, 4)
    d.poly([[620, 177], [710, 177], [719, 185], [719, 211], [710, 219], [620, 219], [611, 211], [611, 185]], STEEL, METAL_EDGE)
    d.threaded_bore(665, 177, 38, 42)
    d.screw(665, 82, 229, 36, 100)
    d.text(799, 47, 'Side opening', 18, align='center')
    d.arrow(859, 195, 828, 195)
    d.leader(810, 74, 841, 175)
    d.legend()
    diagrams['captive_nut'] = d.data()

    d = Drawing('A countersink matches a conical flat-head screw. A counterbore has a flat shoulder for a suitable head. Both head recesses are separate from the fit of the smaller screw hole.')
    d.text(235, 5, 'Countersink: conical recess', 22, align='center', bold=True)
    d.text(665, 5, 'Counterbore: flat shoulder', 22, align='center', bold=True)
    for center in [235, 665]:
        d.block(center - 155, 104, 310, 138)
        d.bore(center, 104, 48, 138)
    d.poly([[167, 103], [303, 103], [259, 153], [211, 153]], WHITE)
    d.poly([[175, 104], [295, 104], [254, 150], [216, 150]], STEEL, METAL_EDGE)
    d.line(215, 112, 255, 112, METAL_EDGE, 3)
    d.screw(235, 150, 241, 35, 35, 0)
    d.rect(609, 103, 112, 70, WHITE, EDGE)
    d.line(610, 103, 720, 103, WHITE, 3)
    d.screw(665, 126, 241, 35, 96, 47)
    d.text(95, 48, 'Angled seat', 18)
    d.leader(193, 72, 193, 135)
    d.text(780, 50, 'Flat seat', 18, align='center')
    d.leader(779, 78, 714, 173)
    d.legend()
    diagrams['head_recess'] = d.data()

    d = Drawing('A blind hole stops inside the part. Its depth is measured from the opening to the bottom, and includes room beyond the screw tip. Leave printed material around and below it.')
    d.text(235, 5, 'Hole dimensions', 22, align='center', bold=True)
    d.text(665, 5, 'Assembled fit', 22, align='center', bold=True)
    d.block(95, 104, 280, 138)
    d.bore(235, 104, 86, 111)
    d.arrow(192, 76, 278, 76, both=True)
    d.text(235, 46, 'Diameter', 18, align='center')
    d.line(192, 88, 192, 102, MUTED, 1)
    d.line(278, 88, 278, 102, MUTED, 1)
    d.arrow(69, 104, 69, 215, both=True)
    d.text(15, 77, 'Depth', 18)
    d.line(74, 215, 191, 215, MUTED, 1)
    d.block(510, 104, 310, 138)
    d.bore(665, 104, 80, 111)
    d.screw(665, 82, 185, 40, 110)
    d.text(790, 46, 'Solid walls', 18, align='center')
    d.leader(786, 74, 785, 148)
    d.text(788, 200, 'Tip space', 18, align='center')
    d.leader(744, 217, 666, 201)
    d.legend()
    diagrams['print_check'] = d.data()
    return diagrams


def render_previews(diagrams, folder):
    from PIL import Image, ImageDraw, ImageFont
    folder.mkdir(parents=True, exist_ok=True)
    scale = 3
    previews = []
    for name, diagram in diagrams.items():
        image = Image.new('RGB', (900 * scale, 280 * scale), '#F5F7FA')
        draw = ImageDraw.Draw(image)
        for c in diagram['commands']:
            if c[0] in ('rect', 'ellipse'):
                _, x, y, w, h, fill, stroke, width = c
                bounds = [round(v * scale) for v in [x, y, x + w, y + h]]
                getattr(draw, 'rectangle' if c[0] == 'rect' else 'ellipse')(bounds, fill=fill, outline=stroke, width=max(1, round(width * scale)))
            elif c[0] == 'poly':
                _, points, fill, stroke, width = c
                points = [(round(x * scale), round(y * scale)) for x, y in points]
                draw.polygon(points, fill=fill)
                draw.line(points + [points[0]], fill=stroke, width=max(1, round(width * scale)), joint='curve')
            elif c[0] == 'line':
                _, x1, y1, x2, y2, stroke, width = c
                draw.line([round(v * scale) for v in [x1, y1, x2, y2]], fill=stroke, width=max(1, round(width * scale)))
            else:
                _, x, y, text, size, color, align, bold = c
                font = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf', round(size * scale))
                length = draw.textlength(text, font=font)
                x = x * scale - (length / 2 if align == 'center' else length if align == 'end' else 0)
                draw.text((round(x), round(y * scale)), text, fill=color, font=font, anchor='lt')
        image = image.resize((900, 280), Image.Resampling.LANCZOS)
        image.save(folder / (name + '.png'))
        previews.append((name, image))
    sheet = Image.new('RGB', (900, len(previews) * 310), 'white')
    draw = ImageDraw.Draw(sheet)
    for index, (name, preview) in enumerate(previews):
        draw.text((12, index * 310 + 4), name, fill=INK, font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 18))
        sheet.paste(preview, (0, index * 310 + 27))
    sheet.save(folder / 'all-topics.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview-dir', type=Path)
    args = parser.parse_args()
    diagrams = build_drawings()
    path = ROOT / 'orca_kinship/data/community_recommendations.json'
    text = path.read_text(encoding='utf-8')
    marker = '  "hardware_guide": '
    start = text.index(marker) + len(marker)
    guide, length = json.JSONDecoder().raw_decode(text[start:])
    assert {section['id'] for section in guide['sections']} == set(diagrams)
    for section in guide['sections']:
        section['diagram'] = diagrams[section['id']]
    guide['summary'] = 'Choose a topic to see how the screw and hole fit together. Diagrams are schematic, not to scale. All reference dimensions are in millimeters (mm).'
    serialized = json.dumps(guide, indent=2, ensure_ascii=False).replace('\n', '\n  ')
    path.write_text(text[:start] + serialized + text[start + length:], encoding='utf-8', newline='\n')
    if args.preview_dir:
        render_previews(diagrams, args.preview_dir)
    print(f'Built {len(diagrams)} native vector diagrams.')


if __name__ == '__main__':
    main()
