import json, re, datetime, pathlib, html as H
ROOT=pathlib.Path('.')
Q=ROOT/'content/queue.json'
queue=json.loads(Q.read_text(encoding='utf-8'))
today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).date().isoformat()
template=(ROOT/'guides/kerf.html').read_text(encoding='utf-8')
base='https://ksarion-ya.github.io/merka-tools/guides/'
published=[]
for item in queue:
    if item['status']!='pending' or item['date']>today: continue
    body=(ROOT/'content'/f"{item['slug']}.html").read_text(encoding='utf-8').strip()
    page=template
    page=re.sub(r'<title>.*?</title>',f"<title>{H.escape(item['title'])}</title>",page,count=1,flags=re.S)
    page=re.sub(r'<link rel="canonical"[^>]*>',f'<link rel="canonical" href="{base}{item["slug"]}.html">',page,count=1)
    page=re.sub(r'<meta name="description"[^>]*>',f'<meta name="description" content="{H.escape(item["desc"],quote=True)}">',page,count=1)
    page=re.sub(r'<meta property="og:title"[^>]*>',f'<meta property="og:title" content="{H.escape(item["title"],quote=True)}">',page,count=1)
    page=re.sub(r'<meta property="og:description"[^>]*>',f'<meta property="og:description" content="{H.escape(item["desc"],quote=True)}">',page,count=1)
    crumbs=f'<p class="crumbs"><a href="../index.html">Мерка</a> / <a href="index.html">Статьи</a> / {H.escape(item["title"])}</p>'
    cta=f'<a class="cta" href="../{item["cta"]}">{H.escape(item["cta_text"])}</a>'
    article=f'<article class="article">\n{crumbs}\n{body}\n{cta}\n</article>'
    page=re.sub(r'<article class="article">.*?</article>',lambda m:article,page,count=1,flags=re.S)
    (ROOT/'guides'/f"{item['slug']}.html").write_text(page,encoding='utf-8')
    idx=(ROOT/'guides/index.html').read_text(encoding='utf-8')
    if f'href="{item["slug"]}.html"' not in idx:
        idx=idx.replace('</div>',f'<a href="{item["slug"]}.html">{H.escape(item["title"])}</a></div>',1)
        (ROOT/'guides/index.html').write_text(idx,encoding='utf-8')
    sm=(ROOT/'sitemap.xml').read_text(encoding='utf-8')
    if f'{base}{item["slug"]}.html' not in sm:
        sm=sm.replace('</urlset>',f'  <url><loc>{base}{item["slug"]}.html</loc></url>\n</urlset>')
        (ROOT/'sitemap.xml').write_text(sm,encoding='utf-8')
    item['status']='published'; item['published_at']=today
    published.append(item['slug'])
Q.write_text(json.dumps(queue,ensure_ascii=False,indent=1),encoding='utf-8')
print('published:',published or 'none', 'today', today)
