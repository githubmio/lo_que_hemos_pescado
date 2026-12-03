"""Inserta seed.json en index.template.html y genera ../index.html.
Uso:  python3 tools/build.py   (desde la raíz del repo)"""
import json, pathlib
here = pathlib.Path(__file__).parent
seed = json.loads((here / 'seed.json').read_text())
h = (here / 'index.template.html').read_text()
h = h.replace('/*__SEED__*/null', json.dumps(seed, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
(here.parent / 'index.html').write_text(h)
print('index.html generado')
