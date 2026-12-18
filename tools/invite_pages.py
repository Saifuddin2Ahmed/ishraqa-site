"""Invite landing pages for links the app shares (R178, 2026-12-18).

Builds, in Arabic and English:
  /s/            space invite      ?s=<slug>&c=<code>
  /community/    community page    ?id=<uuid>
  /team-invite/  team invitation   #<token>
Without them these links were 404 for anyone without the app.

Each page: real name and image from the public API where it is public,
an "open in the app" button (Android intent / ishraqa:// scheme) and the
store for the visitor's device, with the other stores underneath.
Run:  python tools/invite_pages.py   (from the site repo root)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = 'https://jytbowsfvuzdnsmhmsly.supabase.co'
KEY = 'sb_publishable_cm8SXt2NPRY5RY7dclZsLw_4ng3Q0TD'
PLAY = 'https://play.google.com/store/apps/details?id=com.taeziz.ishraqa'
APPLE = 'https://apps.apple.com/app/id6826877682'
MS = 'https://apps.microsoft.com/detail/9nr3bxwzrdxs'

T = {
    'ar': dict(
        dir='rtl', site='إشراقة يومية', open='افتح في التطبيق', get='حمّل إشراقة يومية',
        other='متاح أيضًا على', members1='عضو واحد', members2='عضوان', membersN='{n} عضوًا',
        s_small='لديك دعوة إلى مساحة', s_title='مساحة على إشراقة يومية',
        s_desc='مساحة لجامعتك أو معهدك أو فريقك: نواديها وفعالياتها وقراؤها في مكان واحد.',
        s_code='إن طُلب منك، رمز الدعوة:',
        c_small='مجتمع على إشراقة يومية', c_title='مجتمع القرّاء',
        c_desc='قرّاء مدينتك أو مدرستك: ما يقرؤونه هذا الشهر، ونواديهم وفعالياتهم.',
        t_small='دعوة للانضمام', t_title='انضم إلى فريق إشراقة',
        t_desc='افتح الدعوة في التطبيق وسجّل الدخول بحسابك لتقبلها. الدعوة لك وحدك، وتنتهي بعد مدة قصيرة.',
        t_missing='الدعوة غير مكتملة. اطلب من صاحبها إرسال الرابط من جديد.',
    ),
    'en': dict(
        dir='ltr', site='Ishraqa Daily', open='Open in the app', get='Get Ishraqa Daily',
        other='Also on', members1='1 member', members2='2 members', membersN='{n} members',
        s_small='You are invited to a space', s_title='A space on Ishraqa Daily',
        s_desc='A home for your university, institute or team: its clubs, events and readers in one place.',
        s_code='If asked, the invite code:',
        c_small='A community on Ishraqa Daily', c_title='Readers community',
        c_desc='Readers of your city or school: what they read this month, their clubs and events.',
        t_small='An invitation', t_title='Join the Ishraqa team',
        t_desc='Open the invitation in the app and sign in to accept it. It is for you only and expires soon.',
        t_missing='This invitation link is incomplete. Ask the sender to share it again.',
    ),
}

CSS = """
:root{--night:#2A1B5E;--plum:#8E3A8C;--sun:#F07A4A;--ink:#2A1B5E;--muted:#5E5770;--card:#FFFFFF;--line:#EEE7F6}
@media (prefers-color-scheme:dark){:root{--ink:#F3EEFB;--muted:#B8B0C9;--card:#1E1830;--line:#2E2645}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;font-family:Cairo,Tahoma,sans-serif;background:linear-gradient(160deg,var(--night) 0%,var(--plum) 60%,var(--sun) 100%);color:var(--ink);line-height:1.8;display:flex;align-items:center;justify-content:center;padding:24px 16px}
.card{width:100%;max-width:440px;background:var(--card);border-radius:28px;padding:32px 24px;text-align:center;box-shadow:0 30px 70px rgba(0,0,0,.35)}
.cover{width:96px;height:96px;border-radius:26px;margin:0 auto;object-fit:cover;display:block;background:linear-gradient(140deg,var(--night),var(--plum),var(--sun));box-shadow:0 10px 26px rgba(42,27,94,.25)}
.cover.mark{display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:800;color:#fff}
.small{margin:16px 0 0;font-size:14px;color:var(--muted)}
h1{font-size:26px;line-height:1.5;margin:4px 0 6px;font-weight:800}
.desc{color:var(--muted);margin:0 0 6px}
.members{color:var(--muted);font-size:14px;margin:0 0 18px;min-height:1px}
.btn{display:block;text-decoration:none;font-weight:700;font-size:17px;border-radius:999px;padding:14px 20px;margin-top:10px}
.primary{background:var(--night);color:#fff}
.secondary{border:1.5px solid var(--line);color:var(--ink)}
.stores{margin-top:18px;font-size:13px;color:var(--muted)}
.stores a{color:var(--ink);margin:0 6px;font-weight:700;text-decoration:none}
.code{margin-top:14px;font-size:13px;color:var(--muted)}
.code b{direction:ltr;display:inline-block;letter-spacing:1px;color:var(--ink)}
.hide{display:none}
"""

# Shared: device store, Android intent, members wording
JS_COMMON = """
var L=%(L)s;
var ua=navigator.userAgent, ios=/iPhone|iPad|iPod/.test(ua)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1),
    mac=/Macintosh/.test(ua)&&!ios, win=/Windows NT/.test(ua), android=/Android/.test(ua);
var store=(ios||mac)?'%(APPLE)s':win?'%(MS)s':'%(PLAY)s';
function $(i){return document.getElementById(i);}
function stores(){
  $('get').href=store;
  var all=[['Google Play','%(PLAY)s'],['App Store','%(APPLE)s'],['Microsoft Store','%(MS)s']];
  var s=$('stores'); s.innerHTML=L.other+' ';
  all.forEach(function(x){ if(x[1]===store)return; var a=document.createElement('a'); a.href=x[1]; a.textContent=x[0]; a.rel='noopener'; s.appendChild(a); });
}
function members(n){ return !n?'':n===1?L.members1:n===2?L.members2:L.membersN.replace('{n}',n); }
function openWith(httpsPath, scheme){
  // Android: open the app by its verified link, else the store; elsewhere the app scheme
  if(android){ $('open').href='intent://ishraqa.app'+httpsPath+'#Intent;scheme=https;package=com.taeziz.ishraqa;S.browser_fallback_url='+encodeURIComponent(store)+';end'; }
  else if(scheme){ $('open').href=scheme; }
  else { $('open').classList.add('hide'); }
}
function api(path){ return fetch('%(API)s/rest/v1/'+path,{headers:{apikey:'%(KEY)s',Authorization:'Bearer %(KEY)s'}}).then(function(r){return r.ok?r.json():[];}); }
function cover(url, name){
  var cv=$('cover');
  if(url){ var img=document.createElement('img'); img.src=url; img.alt=''; img.className='cover'; cv.replaceWith(img); }

}
stores();
"""

JS = {
    's': """
var p=new URLSearchParams(location.search), slug=(p.get('s')||'').toLowerCase().replace(/[^a-z0-9-]/g,'').slice(0,41),
    code=(p.get('c')||'').replace(/[^A-Za-z0-9]/g,'').slice(0,16);
openWith('/s/?s='+slug+(code?'&c='+code:''), null);
if(code){ $('code').textContent=code; $('codeLine').classList.remove('hide'); }
if(slug) api('spaces?select=name,tagline,logo_url,cover_url,member_count&status=eq.approved&slug=eq.'+slug).then(function(r){
  var s=r&&r[0]; if(!s)return;
  $('name').textContent=s.name; document.title=s.name+' · '+L.site;
  if(s.tagline)$('desc').textContent=s.tagline;
  $('members').textContent=members(s.member_count);
  cover(s.logo_url||s.cover_url, s.name);
}).catch(function(){});
""",
    'community': """
var id=(new URLSearchParams(location.search).get('id')||'').toLowerCase();
if(!/^[0-9a-f-]{36}$/.test(id)) id='';
openWith('/community/?id='+id, id?'ishraqa://community/'+id:null);
if(id) api('communities?select=name&status=eq.approved&id=eq.'+id).then(function(r){
  var c=r&&r[0]; if(!c)return;
  $('name').textContent=c.name; document.title=c.name+' · '+L.site; 
}).catch(function(){});
""",
    'team-invite': """
var tok=(location.hash||'').replace(/^#/,'').replace(/[^A-Za-z0-9_-]/g,'').slice(0,128);
if(!tok){ $('desc').textContent=L.t_missing; $('open').classList.add('hide'); }
else { $('open').href='ishraqa://team-invite/'+tok; }
""",
}

PAGES = {
    's': ('s_small', 's_title', 's_desc'),
    'community': ('c_small', 'c_title', 'c_desc'),
    'team-invite': ('t_small', 't_title', 't_desc'),
}


def page(kind: str, lang: str) -> str:
    t = T[lang]
    small, title, desc = (t[k] for k in PAGES[kind])
    path = f'/{kind}/' if lang == 'ar' else f'/en/{kind}/'
    alt = f'/en/{kind}/' if lang == 'ar' else f'/{kind}/'
    code_line = (f'<p class="code hide" id="codeLine">{t["s_code"]} <b id="code"></b></p>'
                 if kind == 's' else '')
    common = JS_COMMON % dict(L=__import__('json').dumps(t, ensure_ascii=False), APPLE=APPLE, MS=MS, PLAY=PLAY,
                              API=API, KEY=KEY)
    return f"""<!doctype html>
<html lang="{lang}" dir="{t['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {t['site']}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#2A1B5E">
<link rel="icon" type="image/png" href="/img/icon-192.png">
<link rel="alternate" hreflang="{'en' if lang == 'ar' else 'ar'}" href="https://ishraqa.app{alt}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{t['site']}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://ishraqa.app{path}">
<meta property="og:image" content="https://ishraqa.app/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<main class="card">
  <img class="cover" id="cover" src="/img/icon-192.png" alt="">
  <p class="small">{small}</p>
  <h1 id="name">{title}</h1>
  <p class="desc" id="desc">{desc}</p>
  <p class="members" id="members"></p>
  <a class="btn primary" id="open" href="{PLAY}">{t['open']}</a>
  <a class="btn secondary" id="get" href="{PLAY}">{t['get']}</a>
  {code_line}
  <p class="stores" id="stores"></p>
</main>
<script>
(function(){{{common}{JS[kind]}}})();
</script>
</body>
</html>
"""


def main():
    for kind in PAGES:
        for lang in ('ar', 'en'):
            d = ROOT / (kind if lang == 'ar' else f'en/{kind}')
            d.mkdir(parents=True, exist_ok=True)
            (d / 'index.html').write_text(page(kind, lang), encoding='utf-8', newline='\n')
            print('wrote', d.relative_to(ROOT) / 'index.html')


if __name__ == '__main__':
    main()
