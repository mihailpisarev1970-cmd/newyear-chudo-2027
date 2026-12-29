import os
import html
from pathlib import Path

from dotenv import load_dotenv
from nicegui import app, ui

from .countdown import countdown, new_year_target

load_dotenv(Path(__file__).resolve().parent.parent / '.env')
TARGET = new_year_target(os.getenv('COUNTDOWN_TIME_ZONE', 'Europe/Moscow'))
STATIC_DIR = Path(__file__).resolve().parent.parent / 'static'
CONGRATULATIONS_FILE = Path(__file__).resolve().parent / 'congratulations.txt'
BACKGROUND_VERSION = 'mobile-fast-v1'
# Nginx и Django отдают папку static/ по /static/; NiceGUI дополнительно
# публикует ту же папку по /assets (для локального запуска без Django).
app.add_static_files('/assets', STATIC_DIR)
PHOTO_URL = '/static/Mikle.webp?v=20261216'
PHOTO_FALLBACK_URL = '/assets/Mikle.webp?v=20261216'

ui.add_head_html('''<style>
body { background: radial-gradient(circle at top, #194d53, #081a35 70%); color: #f8f5e8; }
.hero { max-width: 1050px; margin: auto; padding: 2rem 1rem 4rem; }
.tree { font-size: clamp(9rem, 30vw, 19rem); line-height: 1.1; text-shadow: 0 0 28px #caa95788; animation: glow 3s ease-in-out infinite alternate; }
.star { color: #ffdf80; font-size: 3rem; animation: glow 2s ease-in-out infinite alternate; }
.title { font-size: clamp(2.2rem, 6vw, 4rem); line-height: 1.1; font-weight: 800; color: #ffdf80; }
.countdown { font-size: clamp(1.2rem, 4vw, 2rem); font-weight: 600; }
.nav-link { color: #fff5d5; }
.nav-link:focus-visible, button:focus-visible { outline: 3px solid #ffdf80; outline-offset: 3px; }
@keyframes glow { from { filter: brightness(.9); } to { filter: brightness(1.25); } }
@media (prefers-reduced-motion: reduce) { .tree, .star { animation: none; } }
</style>''', shared=True)

ui.add_head_html('''<style>
body { background: radial-gradient(ellipse at 50% 40%, #205b50, #0b2838 48%, #061724 100%); font-family: Georgia, serif; }
body:before { content:""; position:fixed; inset:0; pointer-events:none; opacity:.65; background-image:radial-gradient(2px 2px at 10% 17%,#fff 98%,transparent),radial-gradient(2px 2px at 75% 40%,#fff 98%,transparent); background-size:310px 250px,370px 290px; }
.hero { position:relative; padding-top: 1.5rem; }
.title { font-weight:normal; text-shadow:0 3px 30px #e4be6366; }
.subtitle { font:18px/1.6 Arial,sans-serif; color:#e5eee8; text-align:center; }
.tree-art { width:min(78vw,340px); height:auto; filter:drop-shadow(0 15px 35px #0008); }
.tree-lights { animation:twinkle 2.4s infinite alternate ease-in-out; }
.tree-star { animation:shine 2.5s infinite alternate ease-in-out; }
@keyframes twinkle { from{opacity:.55} to{opacity:1;filter:brightness(1.5)} }
@keyframes shine { from{filter:drop-shadow(0 0 3px #ffd976)} to{filter:drop-shadow(0 0 12px #ffe6a2)} }
.countdown { border:1px solid #e8cd8a88; border-radius:12px; background:#071c28aa; padding:15px 24px; }
.cta { display:inline-block; border-radius:8px; padding:14px 24px; background:linear-gradient(135deg,#ffe7a6,#d6ac58); color:#18332f!important; text-decoration:none; font:700 14px Arial,sans-serif; }
.cta-secondary { background:transparent; color:#f6e6c3!important; border:1px solid #d7c08b88; }
@media(max-width:600px){ .hero{padding-top:1rem}.tree-art{width:min(65vw,260px)} }
@media(prefers-reduced-motion:reduce){ .tree-lights,.tree-star{animation:none!important} }
</style>''', shared=True)

ui.add_head_html('''<style>
.fire-video { position:fixed; inset:0; width:100%; height:100%; object-fit:cover; z-index:-1; pointer-events:none; background:radial-gradient(ellipse at 50% 35%,#2a6a5a,#0b2838 55%,#061724 100%); }
body:before, body:after { content:""; position:fixed; inset:0; z-index:0; pointer-events:none; background-repeat:repeat; }
body:before { opacity:.55; background-image:radial-gradient(circle at 13% 23%,#fff 0 1px,transparent 2px), radial-gradient(circle at 68% 65%,#ffedbd 0 1px,transparent 2.5px), radial-gradient(circle at 84% 18%,#fff 0 1px,transparent 2px); background-size:310px 290px,410px 340px,370px 320px; animation:stars-soft 4.8s ease-in-out infinite alternate; }
body:after { opacity:.35; background-image:radial-gradient(circle at 35% 36%,#fff 0 1px,transparent 2px), radial-gradient(circle at 76% 72%,#ffe4a1 0 1px,transparent 2.5px); background-size:280px 340px,420px 360px; animation:stars-soft 6.1s ease-in-out infinite alternate-reverse; }
@keyframes stars-soft { 0%,25% { opacity:.15; } 65% { opacity:.45; } 100% { opacity:.72; } }
.hero { min-height:calc(100vh - 80px); justify-content:center; text-shadow:0 2px 10px #06182c,0 1px 3px #06182c; }
.hero .title { color:#fff7dd; }
.subtitle { font-weight:600; }
@media(max-width:600px) { body { background-position:center center; background-attachment:scroll; } .hero { min-height:calc(100vh - 80px); } }
@media(prefers-reduced-motion:reduce) { body:before,body:after { animation:none!important; opacity:.35; } }
.sparkle-field { position:fixed; inset:0; z-index:1; overflow:hidden; pointer-events:none; }
.sparkle { position:absolute; width:7px; height:7px; border-radius:50%; background:#fff; box-shadow:0 0 7px 3px #fff5cc,0 0 18px 6px #ffd36dcc; opacity:0; animation:sparkle-flash 4.8s ease-in-out infinite; }
.sparkle:nth-child(2n) { width:5px; height:5px; animation-duration:5.6s; }
.sparkle:nth-child(3n) { animation-duration:6.7s; }
.sparkle:nth-child(1){left:11%;top:22%;animation-delay:-.8s}.sparkle:nth-child(2){left:23%;top:46%;animation-delay:-3s}.sparkle:nth-child(3){left:35%;top:18%;animation-delay:-1.7s}.sparkle:nth-child(4){left:44%;top:57%;animation-delay:-4s}.sparkle:nth-child(5){left:53%;top:32%;animation-delay:-2.5s}.sparkle:nth-child(6){left:65%;top:68%;animation-delay:-5s}.sparkle:nth-child(7){left:72%;top:24%;animation-delay:-3.6s}.sparkle:nth-child(8){left:84%;top:48%;animation-delay:-1.1s}.sparkle:nth-child(9){left:92%;top:17%;animation-delay:-4.4s}.sparkle:nth-child(10){left:17%;top:74%;animation-delay:-2.2s}.sparkle:nth-child(11){left:39%;top:80%;animation-delay:-5.4s}.sparkle:nth-child(12){left:78%;top:82%;animation-delay:-.4s}
@keyframes sparkle-flash { 0%,34%,100%{opacity:0;transform:scale(.4)} 45%,50%{opacity:1;transform:scale(1.2)} 56%{opacity:.3;transform:scale(.75)} 63%,67%{opacity:.95;transform:scale(1.05)} 77%{opacity:0;transform:scale(.4)} }
.neon-title { position:relative; display:inline-block; padding:.18em .55em .24em; border-radius:18px; background:radial-gradient(ellipse at center,#07131cba,#07131c66 58%,transparent 82%); color:#fff8dc; letter-spacing:.04em; font-family:Georgia,'Times New Roman',serif; font-weight:700; text-shadow:0 0 4px #fff,0 0 10px #ffd77a,0 0 22px #ffae42,0 0 42px #ff7b00,0 3px 3px #000; -webkit-text-stroke:1px #fff2bd; }
.neon-title .glint { position:absolute; width:5px; height:5px; border-radius:50%; background:#fff; box-shadow:0 0 6px #fff,0 0 14px #ffd36d; pointer-events:none; animation:neon-glint 3.2s ease-in-out infinite; }
.neon-title .glint:nth-child(1){top:18%;left:11%;animation-delay:-.8s}.neon-title .glint:nth-child(2){top:34%;left:30%;animation-delay:-2.2s}.neon-title .glint:nth-child(3){top:62%;left:48%;animation-delay:-1.4s}.neon-title .glint:nth-child(4){top:25%;left:67%;animation-delay:-3s}.neon-title .glint:nth-child(5){top:70%;left:82%;animation-delay:-.5s}.neon-title .glint:nth-child(6){top:43%;left:93%;animation-delay:-2.6s}
@keyframes neon-glint { 0%,72%,100%{opacity:0;transform:scale(.3)} 80%,88%{opacity:1;transform:scale(1.15)} 94%{opacity:.2;transform:scale(.6)} }
.neon-subtitle{display:inline-block;padding:.15em .6em .2em;border-radius:14px;background:radial-gradient(ellipse at center,#031a1ad9,#031a1a88 60%,transparent 85%);color:#f6fffb;font:700 clamp(1.1rem,2.5vw,1.5rem) Georgia,'Times New Roman',serif;text-align:center;text-shadow:0 0 4px #fff,0 0 10px #64f0d4,0 0 20px #21bfa8,0 0 34px #129e94,0 2px 3px #000;-webkit-text-stroke:.5px #d9fff5;animation:neon-subtitle-breathe 3.4s ease-in-out infinite alternate}@keyframes neon-subtitle-breathe{from{text-shadow:0 0 4px #fff,0 0 9px #64f0d4,0 0 18px #21bfa8,0 0 30px #129e94,0 2px 3px #000}to{text-shadow:0 0 5px #fff,0 0 13px #8affe9,0 0 26px #37d9c0,0 0 44px #10b0a5,0 2px 3px #000}}
.neon-footer{display:inline-block;padding:.1em .5em;border-radius:12px;background:radial-gradient(ellipse at center,#041615c4,#04161566 62%,transparent 88%);color:#eafff9;font:600 clamp(.85rem,1.8vw,1.05rem) Georgia,'Times New Roman',serif;text-align:center;text-shadow:0 0 3px #fff,0 0 8px #5ce4cf,0 0 16px #1bb3a6,0 2px 3px #000;-webkit-text-stroke:.35px #c9fff2;animation:neon-footer-breathe 4.2s ease-in-out infinite alternate}@keyframes neon-footer-breathe{from{opacity:.82;text-shadow:0 0 3px #fff,0 0 7px #5ce4cf,0 0 14px #1bb3a6,0 2px 3px #000}to{opacity:1;text-shadow:0 0 4px #fff,0 0 10px #80f4e1,0 0 20px #25c9b8,0 2px 3px #000}}
@media(prefers-reduced-motion:reduce) { .sparkle { animation:none!important; opacity:.3; } }
@media(prefers-reduced-motion:reduce) { .neon-title .glint { animation:none!important; opacity:.55; } }
@media(prefers-reduced-motion:reduce) { .neon-subtitle,.neon-footer { animation:none!important; } }
.about-layout{width:min(1180px,100%);display:grid;grid-template-columns:minmax(230px,330px) minmax(0,1fr);gap:28px;align-items:start}
.about-photo{width:100%;border-radius:24px;border:1px solid #edcf8a88;box-shadow:0 24px 60px #0009;display:block}
.about-frame{padding:clamp(20px,3vw,34px);border-radius:24px;border:1px solid #edcf8a88;background:linear-gradient(145deg,#0d2532e8,#111b29e8);box-shadow:0 20px 55px #0009;backdrop-filter:blur(8px);max-height:70vh;overflow:auto}
.about-frame h2{font:normal clamp(1.7rem,3vw,2.5rem) Georgia,serif;color:#fff0ca;margin:0 0 18px;text-align:center}
.about-frame p{font:17px/1.75 Georgia,serif;color:#f2ead9;margin:0 0 14px}
.about-frame p:first-letter{color:#ffe2a0}
.about-panel{margin-top:24px;width:min(100%,960px);padding:20px;border-radius:18px;background:#ffffff33;border:1px solid #ffffff55;backdrop-filter:blur(4px)}
@media(max-width:760px){.about-layout{grid-template-columns:1fr}.about-photo{max-width:330px;margin:0 auto}.about-frame{max-height:none}}
.about-panel a{display:inline-block;margin:6px;padding:12px 18px;border-radius:10px;background:linear-gradient(135deg,#ffe6a4,#d5a851);color:#17342f;font:700 14px Arial,sans-serif;text-decoration:none}
</style>'''.replace('BACKGROUND_VERSION', BACKGROUND_VERSION), shared=True)

TREE = '''<svg class="tree-art" viewBox="0 0 360 350" role="img" aria-label="Украшенная новогодняя ёлка">
<defs><linearGradient id="pine" x2="1" y2="1"><stop stop-color="#459976"/><stop offset="1" stop-color="#0a453a"/></linearGradient><radialGradient id="halo"><stop stop-color="#f6d77a" stop-opacity=".4"/><stop offset="1" stop-color="#f6d77a" stop-opacity="0"/></radialGradient></defs>
<circle cx="180" cy="175" r="170" fill="url(#halo)"/><ellipse cx="180" cy="329" rx="140" ry="15" fill="#d8f2e9" opacity=".2"/><rect x="165" y="281" width="30" height="44" rx="4" fill="#76513b"/>
<path d="M180 43 L123 128 L145 125 L91 194 L119 190 L53 280 Q180 316 307 280 L241 190 L269 194 L215 125 L237 128 Z" fill="url(#pine)" stroke="#66a585" stroke-width="2"/>
<path d="M128 132 Q180 159 231 132 M105 190 Q180 226 255 190 M75 258 Q180 300 285 258" fill="none" stroke="#e8c778" stroke-width="2" opacity=".8"/>
<g class="tree-lights" fill="#ffe6a3"><circle cx="139" cy="139" r="3"/><circle cx="167" cy="149" r="3"/><circle cx="201" cy="149" r="3"/><circle cx="225" cy="138" r="3"/><circle cx="116" cy="198" r="3"/><circle cx="146" cy="211" r="3"/><circle cx="180" cy="217" r="3"/><circle cx="217" cy="210" r="3"/><circle cx="244" cy="198" r="3"/><circle cx="91" cy="265" r="3"/><circle cx="133" cy="279" r="3"/><circle cx="180" cy="286" r="3"/><circle cx="226" cy="278" r="3"/><circle cx="269" cy="265" r="3"/></g>
<g stroke="#f4daa2"><circle cx="180" cy="105" r="7" fill="#bb514b"/><circle cx="148" cy="178" r="8" fill="#d5aa59"/><circle cx="211" cy="176" r="8" fill="#b84d4c"/><circle cx="122" cy="239" r="8" fill="#b54a49"/><circle cx="180" cy="242" r="9" fill="#d5aa59"/><circle cx="238" cy="239" r="8" fill="#bb514b"/></g>
<path class="tree-star" d="M180 8 L185 22 L200 22 L188 31 L192 46 L180 37 L168 46 L172 31 L160 22 L175 22 Z" fill="#ffe3a0"/><g><rect x="88" y="295" width="48" height="31" rx="3" fill="#ad4c48"/><path d="M112 295v31 M88 306h48" stroke="#f2cf85" stroke-width="5"/><rect x="223" y="303" width="42" height="25" rx="3" fill="#d1ad69"/><path d="M244 303v25 M223 311h42" stroke="#a64b48" stroke-width="4"/></g></svg>'''


def layout() -> None:
    ui.html(f'''<video class="fire-video" src="/assets/fire-small.mp4?v=20261210b" autoplay loop muted playsinline preload="metadata" aria-hidden="true"></video>''')
    ui.html('<div class="sparkle-field" aria-hidden="true">' + '<i class="sparkle"></i>' * 12 + '</div>')
    with ui.header().classes('items-center justify-between bg-transparent'):
        pass


@ui.page('/')
def home() -> None:
    layout()
    with ui.column().classes('hero w-full items-center text-center gap-4'):
        ui.html('<h1 class="title neon-title">Новогоднее чудо 2027'
                '<i class="glint"></i><i class="glint"></i><i class="glint"></i>'
                '<i class="glint"></i><i class="glint"></i><i class="glint"></i></h1>')
        ui.html('<p class="neon-subtitle">Зарегистрируйтесь, чтобы окунуться в сказку!</p>')
        label = ui.label().classes('countdown').props('aria-live=off')

        def update_countdown() -> None:
            remaining = countdown(TARGET)
            label.text = ('С Новым 2027 годом!' if remaining is None else
                          f'До Нового года: {remaining[0]} д. {remaining[1]:02} ч. '
                          f'{remaining[2]:02} мин. {remaining[3]:02} сек.')

        update_countdown()
        ui.timer(1.0, update_countdown)
        with ui.row().classes('items-center gap-4'):
            ui.link('Зарегистрироваться', '/accounts/register/').classes('cta')
            ui.link('Войти', '/accounts/login/').classes('cta cta-secondary')
            ui.link('Об авторе', '/about').classes('cta cta-secondary')
        ui.html('<p class="neon-footer">Викторины, квесты и игры для всей семьи — бесплатно.</p>')


@ui.page('/about')
def about() -> None:
    layout()
    paragraphs = [line.strip() for line in CONGRATULATIONS_FILE.read_text(encoding='utf-8').splitlines() if line.strip()]
    greeting_html = ''.join(f'<p>{html.escape(line)}</p>' for line in paragraphs)
    with ui.column().classes('hero w-full gap-4 items-center'):
        ui.html(f'''<div class="about-layout">
            <img class="about-photo" src="{PHOTO_URL}" alt="Михаил Писарев — автор проекта"
                 onerror="this.onerror=null;this.src='{PHOTO_FALLBACK_URL}'">
            <section class="about-frame">
                {greeting_html}
            </section>
        </div>''')
        with ui.row().classes('items-center gap-4 justify-center'):
            ui.link('Зарегистрироваться', '/accounts/register/').classes('cta')
            ui.link('Войти', '/accounts/login/').classes('cta cta-secondary')
            ui.link('Назад', '/').classes('cta cta-secondary')
        ui.html('''<div class="about-panel">
            <a href="https://t.me/pisarev_pro_digital" target="_blank" rel="noopener noreferrer">Телеграм</a>
            <a href="https://max.ru/u/f9LHodD0cOLBi4BIKZqqeBi1Vgh26aWXbtk6ViIPdWdU78XHBCS8DZ41uzA" target="_blank" rel="noopener noreferrer">Макс</a>
            <a href="https://vk.ru/pisarev_pro" target="_blank" rel="noopener noreferrer">ВКонтакте</a>
        </div>''')


if __name__ == '__main__':
    ui.run(host=os.getenv('FRONTEND_HOST', '127.0.0.1'), port=int(os.getenv('FRONTEND_PORT', '8080')), reload=False, show=False)