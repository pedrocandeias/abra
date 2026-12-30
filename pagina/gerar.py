#!/usr/bin/env python3
"""Gera index.html e en.html a partir de modelo.html e dos textos em JSON.
Uso: python3 pagina/gerar.py"""
import html, json, re
from pathlib import Path
AQUI = Path(__file__).resolve().parent
SITE = 'https://pedrocandeias.github.io/abra/'
PAGINAS = (('pt-PT', 'index.html', 'PT', 'Português'), ('en-GB', 'en.html', 'EN', 'English'))

def txt(s):
    s = html.escape(s)
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
par = lambda ps: '\n'.join(f'<p>{txt(p)}</p>' for p in ps)
factos = lambda fs: ''.join(f'<div><dt>{txt(a)}</dt><dd>{txt(b)}</dd></div>' for a, b in fs)
passos = lambda ps: '\n'.join(f'<li><h3>{txt(a)}</h3><p>{txt(b)}</p></li>' for a, b in ps)

for lingua, ficheiro, _, _ in PAGINAS:
    d = json.loads((AQUI / f'textos.{lingua}.json').read_text())
    v = {
        'site': SITE, 'canonico': SITE + ('' if ficheiro == 'index.html' else ficheiro),
        'idiomas': ''.join(f'<a href="{f}" lang="{l}" hreflang="{l}" aria-label="{n}"{" aria-current=\"page\"" if l == lingua else ""}>{s}</a>' for l, f, s, n in PAGINAS),
        'passos_abrir': passos(d['abrir']['passos']),
        'passos_construir': passos(d['construir']['passos']),
        'passos_mecanismo': passos(d['mecanismo']['passos']),
        'factos_impressao': factos(d['impressao']['factos']),
        'factos_medidas': factos(d['medidas']['factos']),
        'tabela_cabecalho': ''.join(f'<th scope="col">{txt(c)}</th>' for c in d['resistencia']['cabecalho']),
        'tabela_linhas': ''.join('<tr>' + ''.join(f'<td>{txt(c)}</td>' for c in l) + '</tr>' for l in d['resistencia']['linhas']),
        'ficheiros': ''.join(f'<li><a href="{f["url"]}">{txt(f["texto"])}</a></li>' for f in d['construir']['ficheiros']),
    }
    def valor(m):
        k = m[1]
        if k in v: return v[k]
        if k.endswith('.p'): return par(d[k[:-2]]['paragrafos'])
        o = d
        for x in k.split('.'): o = o[x]
        return html.escape(o) if re.search(r'alt|descricao|url|pagina|filme', k) else txt(o)
    (AQUI.parent / ficheiro).write_text(re.sub(r'\{\{([\w.]+)\}\}', valor, (AQUI / 'modelo.html').read_text()))
    print('gerado', ficheiro)
