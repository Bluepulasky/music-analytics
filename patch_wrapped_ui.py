#!/usr/bin/env python3
"""
Después de patch_tiles.py:
  - Top 6 artistas / Top 6 álbumes: la imagen ocupa la caja hasta los bordes, sin radius abajo
    (queda como divisor recto) y el texto va con padding
  - Top 10 canciones: imágenes circulares y texto centrado
  - Mobile (<= 760 px): el top 10 canciones se muestra como lista vertical simple, sin imágenes

Uso: python patch_tiles2.py [ruta/a/navidrome_dashboard.py]
"""
import re
import shutil
import sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else "navidrome_dashboard.py")
src = path.read_text(encoding="utf-8")
shutil.copy(path, path.with_suffix(".py.baktiles2"))


def sub(old, new):
    global src
    assert src.count(old) == 1, f"Ancla no encontrada o repetida ({src.count(old)}): {old[:70]!r}"
    src = src.replace(old, new)


assert "function tile(" in src, "Falta patch_tiles.py"

# --- JS: sección de canciones con versión tarjetas (desktop) + lista (mobile)
src, n = re.subn(r"\+ tiles\('Top 10 canciones',[^\n]*\);", "+ songsSection(B.songs);", src)
assert n == 1, f"No encontré la línea de Top 10 canciones (n={n})"

sub("let wInit = false;", """function slist(items){
  return '<ol class="wlist slist">'+items.map((x,i)=>'<li><b>'+(i+1)+'</b><div><div class="wl" title="'+esc(x.title)+'">'+esc(x.title)+'</div>'
    +'<div class="wa ar">'+esc(x.artist)+(x.year?' - '+x.year:'')+'</div></div><span class="r">'+fi(x.plays)+'<small>plays</small></span></li>').join('')+'</ol>';
}
function songsSection(items){
  if(!items || !items.length) return '';
  const cards = items.map(x=>tile(x, x.title, '<span class="ar">'+esc(x.artist)+'</span>'+(x.year?' - '+x.year:''), fi(x.plays), 'plays')).join('');
  return '<section class="tsec"><h3 class="th">Top 10 canciones</h3><div class="tiles c10 songs-d">'+cards+'</div><div class="songs-m">'+slist(items)+'</div></section>';
}
let wInit = false;""")

# --- CSS
sub("@media(max-width:1100px){.grid", """.tiles.c6 .tile{padding:0;overflow:hidden}
.tiles.c6 .tile img,.tiles.c6 .tile .ph{border-radius:0;margin-bottom:0}
.tiles.c6 .tile>:not(img):not(.ph){padding-left:12px;padding-right:12px}
.tiles.c6 .tile .t1{padding-top:12px}
.tiles.c6 .tile .t3{padding-bottom:14px}
.tiles.c10 .tile{text-align:center;padding:12px 8px}
.tiles.c10 .tile img,.tiles.c10 .tile .ph{border-radius:50%}
.songs-m{display:none}
@media(max-width:760px){.tiles.songs-d{display:none}.songs-m{display:block}}
@media(max-width:1100px){.grid""")

path.write_text(src, encoding="utf-8")