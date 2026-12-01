"""
Builds the Ottilia site: index.html (support), privacy.html and terms.html, each with
every language of content/<lang>.py one below the other; lang.js shows the one the link
(#de) or the browser asks for. Edit the content files, then:

    python3 build.py

The languages are the app's, in the app's order.
"""
import hashlib
import html
import json
import importlib.util
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
LANGS = ['cs', 'sk', 'pl', 'uk', 'ru', 'de', 'en', 'fr', 'es', 'it', 'pt', 'nl', 'sv', 'da',
         'nb', 'fi', 'hu', 'ro']
EMAIL = 'phtepic@gmail.com'


def load(lang):
    spec = importlib.util.spec_from_file_location(lang, os.path.join(ROOT, 'content', lang + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.T


T = {lang: load(lang) for lang in LANGS}
VERSION = {}  # file -> fingerprint, filled in by build()


def fill(text):
    mail = '<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL)
    return text.replace('{email}', mail)


def blocks(items):
    """Paragraphs (str), lists (('ul', [...])) and notices (('note', str))."""
    out = []
    for item in items:
        if isinstance(item, str):
            out.append('  <p>%s</p>' % fill(item))
        elif item[0] == 'ul':
            out.append('  <ul>\n' + '\n'.join('    <li>%s</li>' % fill(li) for li in item[1]) + '\n  </ul>')
        elif item[0] == 'note':
            out.append('  <div class="notice" role="note">%s</div>' % fill(item[1]))
    return '\n'.join(out)


def index_section(lang, t):
    i = t['index']
    rows = '\n'.join('      <tr><td>%s</td><td>%s</td></tr>' % g for g in i['gestures'])
    faq = '\n'.join('  <h3>%s</h3>\n  <p>%s</p>' % q for q in i['faq'])
    return f'''<section lang="{lang}">
  <h2>{i['what_h']}</h2>
{blocks(i['what'])}
  <h2>{i['controls_h']}</h2>
  <p>{i['controls_p']}</p>
  <table>
    <thead><tr><th scope="col">{i['gesture_col']}</th><th scope="col">{i['does_col']}</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  <p>{i['shortcuts']}</p>
  <h2>{i['req_h']}</h2>
  <p>{i['req']}</p>
  <h2>{i['faq_h']}</h2>
{faq}
  <div class="notice" role="note">{i['notice']}</div>
  <h2>{i['docs_h']}</h2>
  <ul>
    <li><a href="privacy.html#{lang}">{t['privacy']['title']}</a></li>
    <li><a href="terms.html#{lang}">{t['terms']['title']}</a></li>
  </ul>
  <h2>{i['contact_h']}</h2>
  <p>{fill(i['contact'])}</p>
</section>'''


def legal_section(lang, t, key):
    d = t[key]
    parts = [f'<section lang="{lang}">', f'  <h2>{d["title"]}</h2>',
             f'  <p class="meta">{fill(d["meta"])}</p>']
    for n, (head, items) in enumerate(d['sections'], 1):
        parts.append(f'  <h2>{n}. {head}</h2>')
        parts.append(blocks(items))
    parts.append('</section>')
    return '\n'.join(parts)


def page(name, key, title_key, sections, others):
    options = '\n'.join('      <option value="%s">%s</option>' % (l, html.escape(T[l]['name'])) for l in LANGS)
    nav = ''.join('<a href="%s" data-k="%s">%s</a>' % (href, k, label) for href, k, label in others)
    return f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ottilia — {title_key}</title>
<meta name="description" content="Ottilia: an aid for blind people on iPhone with LiDAR.">
<link rel="icon" href="icon.png">
<link rel="stylesheet" href="style.css?v={VERSION['style.css']}">
</head>
<body data-page="{key}">
<a class="skip" href="#content" data-k="skip">Skip to content</a>
<main>
<header>
  <div class="brand">
    <img src="icon.png" alt="">
    <h1>Ottilia</h1>
  </div>
  <p class="langs">
    <label for="lang"><span aria-hidden="true">🌐</span> <span data-k="language">Language</span></label>
    <select id="lang">
{options}
    </select>
  </p>
</header>

<div id="content">
{sections}
</div>

<footer>
  <p class="nav">{nav}</p>
  <p>Ottilia · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</footer>
</main>
<script src="frame.js?v={VERSION['frame.js']}"></script>
<script src="lang.js?v={VERSION['lang.js']}"></script>
</body>
</html>
'''


def build():
    pages = {
        'index.html': ('support', 'Support', lambda l: index_section(l, T[l]),
                       [('privacy.html', 'privacy', 'Privacy Policy'), ('terms.html', 'terms', 'Terms of Use')]),
        'privacy.html': ('privacy', 'Privacy Policy', lambda l: legal_section(l, T[l], 'privacy'),
                         [('index.html', 'support', 'Support'), ('terms.html', 'terms', 'Terms of Use')]),
        'terms.html': ('terms', 'Terms of Use', lambda l: legal_section(l, T[l], 'terms'),
                       [('index.html', 'support', 'Support'), ('privacy.html', 'privacy', 'Privacy Policy')]),
    }
    # The words the page frame needs in each language (label, skip link, footer links).
    frame = {l: {'language': T[l]['language'], 'skip': T[l]['skip'], 'support': T[l]['index']['support'],
                 'privacy': T[l]['privacy']['title'], 'terms': T[l]['terms']['title']} for l in LANGS}
    with open(os.path.join(ROOT, 'frame.js'), 'w') as f:
        f.write('// Generated by build.py: the page frame\'s words in each language.\n')
        f.write('window.FRAME = ' + json.dumps(frame, ensure_ascii=False, indent=1) + ';\n')
    # The pages ask for the scripts and styles by a fingerprint of their content (lang.js?v=…):
    # GitHub Pages lets browsers keep files for 10 minutes, and a stale lang.js once kept the
    # app's old name in the tab after the pages had changed.
    for asset in ('style.css', 'frame.js', 'lang.js'):
        with open(os.path.join(ROOT, asset), 'rb') as f:
            VERSION[asset] = hashlib.sha1(f.read()).hexdigest()[:10]
    for name, (key, title, section, others) in pages.items():
        body = '\n\n'.join(section(l) for l in LANGS)
        with open(os.path.join(ROOT, name), 'w') as f:
            f.write(page(name, key, title, body, others))
    print('built %d pages in %d languages' % (len(pages), len(LANGS)))


if __name__ == '__main__':
    build()
