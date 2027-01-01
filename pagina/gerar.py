#!/usr/bin/env python3
"""Gera index.html e en.html a partir de modelo.html e dos textos em JSON.
Uso: python3 pagina/gerar.py"""
import datetime, html, json, re
from pathlib import Path
AQUI = Path(__file__).resolve().parent
SITE = 'https://pedrocandeias.github.io/abra/'
PAGINAS = (('pt-PT', 'index.html', 'PT', 'Português'), ('en-GB', 'en.html', 'EN', 'English'))

def txt(s):
    s = html.escape(s)
    s = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', s)
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
par = lambda ps: '\n'.join(f'<p>{txt(p)}</p>' for p in ps)
factos = lambda fs: ''.join(f'<div><dt>{txt(a)}</dt><dd>{txt(b)}</dd></div>' for a, b in fs)
passos = lambda ps: '\n'.join(f'<li><h3>{txt(a)}</h3><p>{txt(b)}</p></li>' for a, b in ps)

def barras(gr):
    topo = '<li class="topo-barras">' + ''.join(f'<span>{txt(c)}</span>' for c in gr['colunas']) + '</li>'
    return topo + ''.join(
        f'<li title="{html.escape(a)}: {p} %, {html.escape(lim)}"><span>{txt(a)}</span>'
        f'<span class="pista"><i style="width:{p}%"></i></span><b>{p} %</b><em>{txt(lim)}</em></li>'
        for a, p, lim in gr['linhas'])
def mapas(ms):
    return ''.join(
        f'<figure{" class=\"larga\"" if m.get("larga") else ""}><div class="quadro">'
        f'<img src="docs/fem/{m["ficheiro"]}" width="{m["largura"]}" height="{m["altura"]}" loading="lazy" alt="{html.escape(m["alt"])}"></div>'
        f'<figcaption><h3>{txt(m["titulo"])}</h3><p>{txt(m["texto"])}</p></figcaption></figure>' for m in ms)

for lingua, ficheiro, _, _ in PAGINAS:
    d = json.loads((AQUI / f'textos.{lingua}.json').read_text())
    v = {
        'versao': (AQUI.parent / 'VERSION').read_text().strip(), 'data': datetime.date.today().isoformat(),
        'site': SITE, 'canonico': SITE + ('' if ficheiro == 'index.html' else ficheiro),
        'idiomas': ''.join(f'<a href="{f}" lang="{l}" hreflang="{l}" aria-label="{n}"{" aria-current=\"page\"" if l == lingua else ""}>{s}</a>' for l, f, s, n in PAGINAS),
        'passos_abrir': passos(d['abrir']['passos']),
        'passos_construir': passos(d['construir']['passos']),
        'passos_mecanismo': passos(d['mecanismo']['passos']),
        'passos_prototipo': passos(d['prototipo']['afinar']),
        'barras_simulacao': barras(d['simulacao']['grafico']),
        'mapas_simulacao': mapas(d['simulacao']['mapas']),
        'factos_impressao': factos(d['impressao']['factos']),
        'factos_fechado': factos(d['medidas']['fechado']['factos']),
        'factos_aberto': factos(d['medidas']['aberto']['factos']),
        'ficheiros': ''.join(f'<li><a href="{f["url"]}">{txt(f["texto"])}</a></li>' for f in d['construir']['ficheiros']),
    }
    def valor(m):
        k = m[1]
        if k in v: return v[k]
        o = d
        if k.endswith('.p'):
            for x in k[:-2].split('.'): o = o[x]
            return par(o['paragrafos'])
        for x in k.split('.'): o = o[x]
        return html.escape(o) if re.search(r'alt|descricao|url|pagina|filme|ficheiro', k) else txt(o)
    (AQUI.parent / ficheiro).write_text(re.sub(r'\{\{([\w.]+)\}\}', valor, (AQUI / 'modelo.html').read_text()))
    print('gerado', ficheiro)
