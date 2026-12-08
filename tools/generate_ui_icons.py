"""Build native SVG icon variants from Hub's existing geometric icon set."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
tree = ast.parse((ROOT / 'enigma_hub.py').read_text(encoding='utf-8'))
icons = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
             and any(isinstance(target, ast.Name) and target.id == 'ICONS' for target in node.targets))
colors = ('#D5D0C9', '#C2C2C2', '#F4CC0C', '#141414', '#171717', '#BCBCBC', '#BFBFBF', '#A3A3A3')
destination = ROOT / 'assets' / 'ui'
destination.mkdir(exist_ok=True)
for name, path in icons.items():
    for color in colors:
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
               f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.8" '
               'stroke-linecap="round" stroke-linejoin="round"/></svg>\n')
        if name == 'language':
            svg = (ROOT / 'assets' / 'language.svg').read_text(encoding='utf-8').replace('#E0DBD5', color)
        (destination / f'{name}-{color[1:].lower()}.svg').write_text(svg, encoding='utf-8')
print(f'Generated {len(icons) * len(colors)} resolution-independent icon variants')
