# Sestaví kopii koncept/ pro náhled mimo web (claude.ai Artifact, e-mail, USB):
# odkazy na zbytek webu (../…) nahradí prostým textem, ať v náhledu nevedou nikam.
# python3 tools/koncept/preview.py CÍLOVÁ_SLOŽKA
# Pak zveřejnit index.html z cílové složky (soubory koncept.css, koncept.js, podstránky, fonts/, img/ vedle).
import re, shutil, sys
from pathlib import Path

src = Path(__file__).resolve().parents[2] / 'koncept'
dst = Path(sys.argv[1]); dst.mkdir(parents=True, exist_ok=True)
for d in ('fonts', 'img'):
    shutil.copytree(src / d, dst / d, dirs_exist_ok=True)
shutil.copy(src / 'koncept.css', dst); shutil.copy(src / 'koncept.js', dst)
for f in ('index.html', 'pripadova-studie.html', 'venture-studio.html'):
    html = (src / f).read_text(encoding='utf-8')
    html = re.sub(r'<a ([^>]*?)href="\.\./[^"]*"([^>]*)>(.*?)</a>', r'<span \1\2>\3</span>', html, flags=re.S)
    (dst / f).write_text(html, encoding='utf-8')
print('náhled je v', dst)
