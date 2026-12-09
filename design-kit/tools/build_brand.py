"""Rebuild geometric SVG masters and delivery variants. Python stdlib only.

Typography is retained from the original outlined Manrope master, not auto-traced.
Editable SVGs retain a stroked page; production assets use an equivalent filled contour.
"""
from pathlib import Path
import math, re
ROOT=Path(__file__).resolve().parents[1]
BRAND=ROOT/'assets/brand'
def lens(cx,cy,r,width,end):
    # Unite the ring and rounded handle in one outer contour, with one inner hole.
    half=width/2;theta=math.pi/4;delta=math.asin(half/r)
    ux,uy=cx+r*math.cos(theta-delta),cy+r*math.sin(theta-delta)
    lx,ly=cx+r*math.cos(theta+delta),cy+r*math.sin(theta+delta)
    n=half/math.sqrt(2);ex,ey=end;inner=r-width
    return (f'M{ux:.6f} {uy:.6f} A{r} {r} 0 1 0 {lx:.6f} {ly:.6f} '
            f'L{ex-n:.6f} {ey+n:.6f} A{half} {half} 0 0 0 {ex+n:.6f} {ey-n:.6f} Z '
            f'M{cx+inner} {cy} A{inner} {inner} 0 1 0 {cx-inner} {cy} '
            f'A{inner} {inner} 0 1 0 {cx+inner} {cy} Z')
PAGE='M22 45H19A1 1 0 0 1 18 44V18A1 1 0 0 1 19 17H28.171573L35.585786 24.414214A2 2 0 0 0 38.414214 21.585786L30.414214 13.585786A2 2 0 0 0 29 13H19A5 5 0 0 0 14 18V44A5 5 0 0 0 19 49H22A2 2 0 0 0 22 45Z'
LENS=lens(38,39,12,4,(50,51))
SMALL_PAGE='M3 3H9V5H5V12H3Z'
SMALL_LENS=lens(9,9,3.25,1.75,(12.25,12.25))
def symbol(ink='white',tile='#234DE1',small=False,editable=False):
    size=16 if small else 64
    bg=f'<rect width="{size}" height="{size}" rx="{3.5 if small else 14}" fill="{tile}"/>' if tile else ''
    if editable and not small:
        page=f'<path id="page-centerline" d="M22 47H19A3 3 0 0 1 16 44V18A3 3 0 0 1 19 15H29L37 23" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    else:page=f'<path id="page" d="{SMALL_PAGE if small else PAGE}" fill="{ink}"/>'
    return bg+page+f'<path id="optic" d="{SMALL_LENS if small else LENS}" fill="{ink}" fill-rule="evenodd"/>'
def svg(content,view='0 0 64 64',label='DocLens'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" aria-label="{label}">\n{content}\n</svg>\n'
def save(name,content):(BRAND/name).write_text(content,encoding='utf-8')
for name,ink,tile in [('primary','#FFFFFF','#234DE1'),('mono-dark','#19263B',None),('mono-light','#FFFFFF',None)]:
    save(f'mark-{name}.svg',svg(symbol(ink,tile)))
    save(f'editable/mark-{name}.svg',svg(symbol(ink,tile,editable=True)))
save('favicon.svg',svg(symbol(small=True),'0 0 16 16'))
save('mark-small.svg',svg(symbol(small=True),'0 0 16 16'))
save('editable/mark-small.svg',svg(symbol(small=True),'0 0 16 16'))
word=(BRAND/'wordmark-primary.svg').read_text(encoding='utf-8')
word=re.search(r'<g[^>]*>(.*)</g>',word,re.S).group(1)
for name,color in [('primary','#19263B'),('reversed','#FFFFFF')]:
    save(f'lockup-{name}.svg',svg(symbol()+f'<g transform="translate(80 0)" fill="{color}">{word}</g>','0 0 300 64'))
    save(f'wordmark-{name}.svg',svg(f'<g fill="{color}">{word}</g>','0 0 220 64'))
save('lockup-stacked.svg',svg(f'<g transform="translate(88 8)">{symbol()}</g><g transform="translate(12 94)" fill="#19263B">{word}</g>','0 0 240 160'))
save('lockup-stacked-reversed.svg',svg(f'<g transform="translate(88 8)">{symbol()}</g><g transform="translate(12 94)" fill="#FFFFFF">{word}</g>','0 0 240 160'))
save('og-card.svg',svg(f'<rect width="1200" height="630" fill="#101827"/><g transform="translate(72 64)">{symbol()}</g><g transform="translate(155 72)" fill="#EFF3FB">{word}</g><g fill="#EFF3FB" font-family="Georgia,serif" font-size="90"><text x="72" y="320">Answers deserve</text><text x="72" y="420">a source.</text></g><text x="76" y="545" fill="#B2BED0" font-family="system-ui,sans-serif" font-size="24">A local documentation workspace.</text>','0 0 1200 630'))
print('Brand SVG variants rebuilt from exact geometry')
