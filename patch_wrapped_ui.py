#!/usr/bin/env python3
"""
Sexto parche: dos cajitas nuevas en el Wrapped
  - Duración de la biblioteca: horas añadidas en el año elegido y % relativo vs la biblioteca al 1 de enero
  - Artistas nuevos: artistas cuya primera canción se dio de alta ese año y % relativo vs los que ya había
Se calculan en el navegador con la fecha de alta ("created") de cada canción y siguen al dropdown de año.

Uso: python patch_wrapped_v6.py [ruta/a/navidrome_dashboard.py]
"""
import re
import shutil
import sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else "navidrome_dashboard.py")
src = path.read_text(encoding="utf-8")
shutil.copy(path, path.with_suffix(".py.bak6"))


def sub(old, new):
    global src
    assert src.count(old) == 1, f"Ancla no encontrada o repetida ({src.count(old)}): {old[:70]!r}"
    src = src.replace(old, new)


sub("const K = [['Reproducciones'", """const Y = +y, ys = new Date(Y,0,1), prevA = new Set();
  let secBefore = 0, secAdded = 0;
  for(const o of R){ if(o.created && o.created < ys){ secBefore += o.dur; if(o.artist) prevA.add(o.artist); } }
  const newA = new Set();
  for(const o of R){ if(o.created && o.created >= ys && o.created.getFullYear() === Y){ secAdded += o.dur; if(o.artist && !prevA.has(o.artist)) newA.add(o.artist); } }
  const rel = (a,b) => b>0 ? '<span class="ar">+'+f1(100*a/b)+'%</span> vs '+(Y-1) : 'sin base en '+(Y-1);
  const K = [['Reproducciones'""")

src, n = re.subn(
    r"(\['(?:Subgéneros|Géneros tier 2)',fi\(G\.tier2_count\),'subgéneros'\]),?\s*\];",
    lambda mt: mt.group(1) + """,
    ['Duración biblioteca','+'+fi(secAdded/3600)+' h',rel(secAdded,secBefore)],
    ['Artistas nuevos','+'+fi(newA.size),rel(newA.size,prevA.size)]];""",
    src,
)
assert n == 1, f"No encontré el final del array K del Wrapped (n={n})"

sub('<li id="meta"></li>', """<li id="meta"></li>
      <li>Wrapped, duración de la biblioteca y artistas nuevos: usan la fecha de alta de cada archivo (cuando Navidrome lo indexó). Duración = suma de las canciones dadas de alta en el año; el % es sobre la duración de la biblioteca al 1 de enero. Artista nuevo = su primera canción se dio de alta ese año; el % es sobre los artistas que ya existían. Si todo se indexó en el mismo año, el año anterior no tiene base y no hay %.</li>""")

path.write_text(src, encoding="utf-8")