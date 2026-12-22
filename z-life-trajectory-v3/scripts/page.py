"""把一张或几张长图包成一个网页：手机上打开就能点，电脑上能复制进公众号（lifeline.py page 调用）

网页里同一时间只放一张图，切换或点「重来一遍」会换上全新的一份，动画从头算。
"""
import html
import os
import re

HEAD = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{{color-scheme:light;--ink:#1E2430;--paper:#F7F3EA;--yellow:#F2B705}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--ink);color:var(--paper);font:16px/1.7 'Source Han Serif SC','Noto Serif SC','Songti SC',serif;overflow-x:clip}}
header{{position:sticky;top:0;z-index:1;display:flex;gap:8px;align-items:center;padding:6px 16px;background:var(--ink)}}
h1,p{{display:none;margin:0}}
nav{{display:flex;gap:8px;flex:1;overflow-x:auto}}
div{{display:flex;gap:8px;flex:none}}
button{{flex:none;min-height:44px;padding:0 16px;border:2px solid var(--yellow);border-radius:22px;background:var(--yellow);color:var(--ink);font-family:inherit;font-size:16px;font-weight:700;line-height:1;cursor:pointer}}
nav button{{background:none;border-color:#5A6276;color:var(--paper)}}
nav button[aria-pressed=true]{{background:var(--paper);border-color:var(--paper);color:var(--ink)}}
button:focus-visible{{outline:3px solid #fff;outline-offset:2px}}
#copy{{display:none}}
main{{max-width:750px;margin:0 auto;background:var(--paper)}}
@media(min-width:900px){{
body{{display:grid;grid-template-columns:minmax(0,360px) minmax(0,480px);justify-content:center;gap:0 min(8vw,96px)}}
header{{height:100vh;flex-direction:column;align-items:flex-start;justify-content:center;gap:20px;padding:24px 0 24px 24px}}
h1,p{{display:block}}
h1{{font-size:44px;line-height:1.15}}
nav{{flex:none;flex-wrap:wrap}}
#copy{{display:block}}
main{{width:100%}}
}}
</style>
</head>
<body>
<header>
<h1>{title}</h1>
<p>看到黄色就点一下。你的年龄、每次选择和每枚印章，都会记在最后那张车票上。</p>
{nav}<div><button id="again">重来一遍</button><button id="copy">复制到公众号</button></div>
<p id="tip">复制后，在公众号后台的正文里粘贴，再发预览到手机上点一遍。</p>
</header>
<main id="box">
'''

TAIL = '''
</main>
{rest}<script>
{{
const box=document.getElementById('box'),tabs=[...document.querySelectorAll('nav button')],copy=document.getElementById('copy');
const svg={{}},ids={ids};
svg[ids[0]]=box.innerHTML.trim();
for(const id of ids.slice(1))svg[id]=document.getElementById('svg-'+id).textContent.trim();
let now=ids[0];
const show=id=>{{now=id;box.innerHTML=svg[id];tabs.forEach(b=>b.setAttribute('aria-pressed',b.value===id));scrollTo(0,0)}};
const from=()=>{{const id=location.hash.slice(1);if(ids.includes(id)&&id!==now)show(id)}};
tabs.forEach(b=>b.onclick=()=>{{show(b.value);try{{history.replaceState(null,'','#'+b.value)}}catch(e){{}}}});
document.getElementById('again').onclick=()=>show(now);
copy.onclick=()=>{{
let ok=false;
const put=e=>{{e.clipboardData.setData('text/html','<section>'+svg[now]+'</section>');e.preventDefault();ok=true}};
document.addEventListener('copy',put);
try{{document.execCommand('copy')}}catch(e){{}}
document.removeEventListener('copy',put);
copy.textContent=ok?'已复制，去后台粘贴':'这里不让复制，换个浏览器试试';
setTimeout(()=>copy.textContent='复制到公众号',3000);
}};
addEventListener('hashchange',from);from();
}}
</script>
</body>
</html>
'''


def page(svgs, names, ids=None, title=None):
    """svgs 是几张 SVG 的源码，names 是标签上的名字，返回整页 HTML"""
    ids = ids or [f'p{i + 1}' for i in range(len(svgs))]
    title = title or f'{"、".join(names)}的人生轨迹'
    tabs = ''.join(f'<button value="{i}" aria-pressed="{str(k == 0).lower()}">{html.escape(n)}</button>' for k, (i, n) in enumerate(zip(ids, names)))
    nav = f'<nav>{tabs}</nav>\n' if len(svgs) > 1 else '<nav></nav>\n'
    rest = ''.join(f'<script type="text/plain" id="svg-{i}">\n{s.strip()}\n</script>\n' for i, s in list(zip(ids, svgs))[1:])
    return HEAD.format(title=html.escape(title), nav=nav) + svgs[0].strip() + TAIL.format(rest=rest, ids=str(ids).replace("'", '"'))


def page_ids(paths):
    """网址里 # 后面的名字：文件名是英文就用文件名，否则用 p1、p2"""
    out = []
    for k, p in enumerate(paths):
        s = os.path.splitext(os.path.basename(p))[0]
        out.append(s if re.fullmatch(r'[A-Za-z][A-Za-z0-9-]*', s) and s not in out else f'p{k + 1}')
    return out
