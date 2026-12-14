import re,json,pathlib
b=pathlib.Path(__file__).parent
s=(b/'src.html').read_text()
def icon(m):
    svg=(b/'node_modules/lucide-static/icons'/(m.group(1)+'.svg')).read_text()
    svg=re.sub(r'<!--.*?-->','',svg,flags=re.S).strip()
    svg=re.sub(r'\s+',' ',svg).replace('class="lucide','class="lu')
    return svg
s=re.sub(r'\{\{icon:([a-z0-9-]+)\}\}',icon,s)
s=s.replace('{{FONTS}}',(b/'fonts/fonts.css').read_text())
s=s.replace('{{NOISE}}',(b/'noise.b64').read_text())
s=s.replace('{{SICILY}}',(b/'sicily.json').read_text())
(b/'index.html').write_text(s)
print('ok',len(s))
