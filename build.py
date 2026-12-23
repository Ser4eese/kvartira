"""Собирает index.html. Список покупок берётся из Obsidian.
Запуск: python3 build.py"""
import html, os, re, datetime

VAULT = "/Users/denis/Desktop/projects/Vault/🏠Дом"
HERE = os.path.dirname(os.path.abspath(__file__))
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")


def inline(s):
    """markdown-ссылки и ~~зачёркивание~~ → html, остальное экранируем."""
    out, pos = [], 0
    for m in LINK.finditer(s):
        out.append(html.escape(s[pos:m.start()]))
        out.append(f'<a href="{html.escape(m.group(2))}" target="_blank" rel="noopener">{html.escape(m.group(1))}</a>')
        pos = m.end()
    out.append(html.escape(s[pos:]))
    return re.sub(r"~~(.+?)~~", r"<s>\1</s>", "".join(out))


def shopping():
    sections, cur = [], None
    for line in open(os.path.join(VAULT, "Список покупок.md"), encoding="utf-8"):
        line = line.rstrip()
        if line.startswith("## "):
            cur = (line[3:], []); sections.append(cur)
        elif cur and line.startswith("- ["):
            done = line[3] == "x"
            text = re.sub(r"ссылка:\s*", "", line[6:])
            name, _, rest = (text + " ").partition(" — ")
            name, rest = name.strip(), rest.strip()
            alt = ""
            if " · альт: " in rest:
                rest, _, alt = rest.partition(" · альт: ")
            cur[1].append((done, name, rest, alt))
    parts = []
    for title, items in sections:
        lis = []
        for done, name, rest, alt in items:
            cls = ' class="have"' if done else "" if rest else ' class="todo"'
            alt_html = f'<span class="alt">Запасной вариант: {inline(alt)}</span>' if alt else ""
            lis.append(f'<li{cls}><span class="what">{inline(name)}</span>'
                       f'<span class="pick">{inline(rest) or "подбирается"}</span>{alt_html}</li>')
        parts.append(f'<details><summary>{html.escape(title)} <span class="count">{sum(bool(r) or d for d, _, r, _ in items)} из {len(items)} выбрано</span></summary>'
                     f'<ul class="buy">{"".join(lis)}</ul></details>')
    return "\n".join(parts)


# цвет, название, где — реальные отделки из проекта
SW = {
    "olive": ("#73755F", "Олива"), "wall": ("#E9E2D8", "Светлый грейдж"), "terra": ("#C3A48C", "Терракот"),
    "white": ("#F4F2EE", "Белая матовая"), "walnut": ("#6B4E3B", "Орех"), "oak": ("#CDBDA6", "Светлый дуб"),
    "taupe": ("#A8967F", "Тауп"), "rust": ("#9C5B40", "Ржавый"), "sofa": ("#747C66", "Шалфей"), "graphite": ("#4A4D50", "Графит"),
    "black": ("#26272A", "Чёрный металл"), "cream": ("#E9E1D3", "Кремовая плитка"), "concrete": ("#B9B1A6", "Плитка под бетон"),
    "green": ("#6C7358", "Оливковая плитка"),
}
ROOMS = [
    ("bed", "Спальня", "13,9 м²", ["bed-1", "bed-3", "bed-2"],
     [("olive", "стена, шкаф и дверь"), ("white", "стена под проектор"), ("taupe", "изголовье, шторы"), ("walnut", "кровать, тумбочки"),
      ("rust", "плед"), ("oak", "пол")],
     "Тёмная и уютная, как маленький кинозал. Проектор стоит на полочке над изголовьем и показывает на белую стену напротив. "
     "Шкаф и дверь одного цвета со стеной, поэтому их почти не видно. По верху мягкого изголовья идёт подсветка. "
     "У окна — кресло с торшером и полочки с книгами. Шторы плотные, открываются сами утром."),
    ("living", "Гостиная", "27,1 м² вместе с кухней", ["living-1", "living-2"],
     [("wall", "стены"), ("olive", "стена с телевизором"), ("terra", "стена у рабочего стола"), ("sofa", "диван"),
      ("walnut", "тумба, рейки, полки"), ("oak", "пол")],
     "Место для игр и кино. В тумбе открытая ниша для приставок, по бокам телевизора колонки. "
     "Кухню отделяют рейки, а в них — полки с книгами. Над диваном полка, где можно менять постеры и обложки. "
     "Журнальный стол поднимается и становится обеденным. Рабочее место у окна выделено цветом стены."),
    ("kitchen", "Кухня", "", ["kitchen"],
     [("graphite", "нижние шкафы"), ("wall", "верхние шкафы"), ("cream", "фартук"), ("walnut", "открытая полка"), ("black", "мойка, смеситель")],
     "Всё по порядку: духовка, плита, место для готовки, мойка, холодильник. Посудомойка рядом с мойкой. "
     "Духовка на уровне пояса, чтобы не наклоняться с горячим. Плита индукционная. Холодильник спрятан за фасадом."),
    ("hall", "Прихожая", "", ["hall-1", "hall-2"],
     [("wall", "стены и шкаф"), ("terra", "раздевалка"), ("olive", "входная дверь"), ("walnut", "скамья, ниша"), ("concrete", "пол у входа")],
     "У входа плитка, чтобы не бояться мокрой обуви. Скамья с полками для обуви, крючки и полка для шапок. "
     "Рядом ниша для ключей и мелочей. Шкаф до потолка в цвет стен, большое зеркало с подсветкой. "
     "Складные стулья для гостей висят на стене."),
    ("bath", "Санузел", "6,3 м²", ["bath-1", "bath-2"],
     [("concrete", "стены и пол"), ("green", "стена в душе"), ("walnut", "тумба, шкафы"), ("black", "смесители, профиль душа")],
     "Душ без поддона — слив прямо в полу, стеклянная перегородка. Зеркальный шкаф с тёплой подсветкой. "
     "Стирает и сушит одна машина, над ней полка и шкаф. Бойлер спрятан в шкаф над унитазом. "
     "Пол с подогревом, полотенцесушитель, робот-мойщик полов со своей станцией."),
]

PLANS = [("plan-1", "План с размерами"), ("plan-2", "Розетки"), ("plan-3", "Свет и выключатели"),
         ("plan-4", "Вода и канализация"), ("plan-5", "Климат и умный дом"),
         ("plan-6", "Как идут провода"), ("plan-7", "Как идут свет и интернет"), ("plan-8", "Как идут трубы"), ("plan-9", "Гости: где кто спит")]

HOW = [
    ("Тёплый пол", "Электрический мат под плиткой в санузле. Регулятор с Wi-Fi у двери: можно включить с телефона "
     "или по расписанию — например, утром на час."),
    ("Если протечёт", "На полу под стиралкой, раковиной, мойкой и у душа лежат датчики. Если намокнет — краны на входе "
     "воды закроются сами, на телефон придёт сообщение. Соседей не зальёт."),
    ("Свет и шторы", "Всё слушается Алису. В прихожей и санузле свет включается сам, когда заходишь, а ночью горит "
     "тускло. Утром шторы открываются и свет плавно разгорается."),
    ("Воздух", "В каждой комнате кондиционер. В гостиной очиститель, в спальне увлажнитель и бризер — тихо подаёт уличный воздух через фильтр и подогревает "
     "его, окно открывать не нужно. Датчик показывает, когда душно."),
    ("Тишина", "Стены, общие с соседями, закрыты шумоизоляцией, под полом звукопоглощающая подложка."),
]

STAGES = [
    ("Черновые работы", "Перегородки, электрика, трубы, трассы кондиционеров, шумоизоляция."),
    ("Отделка", "Гидроизоляция и плитка в санузле, стены, натяжные потолки, пол, двери."),
    ("Кухня и санузел", "Кухня, техника, сантехника, свет. После этого можно жить."),
    ("Мебель", "Шкафы, диван, шторы и всё остальное — постепенно."),
]



# --- первый экран: вид сверху, комнаты кликабельны ----------------------------------
# x вправо, y вниз от окон (метры); на картинке план повёрнут: окна справа, спальня сверху
DAY = {"bed-1", "living-1", "living-2", "kitchen"}  # есть и дневная, и вечерняя картинка
SPOTS = {"bed": (0, 0, 3.13, 4.45), "living": (3.33, 0, 6.5, 4.4), "kitchen": (3.84, 4.45, 6.5, 6.41),
         "hall": (2.17, 4.65, 3.8, 9.3), "bath": (4.04, 6.61, 6.5, 9.3)}


def spots():
    names = {rid: n for rid, n, *_ in ROOMS}
    out = []
    for rid, (x0, y0, x1, y1) in SPOTS.items():
        left, top = (9.5 - y1) / 9.7 * 100, (x0 + .2) / 6.9 * 100
        w, h = (y1 - y0) / 9.7 * 100, (x1 - x0) / 6.9 * 100
        out.append(f'<a href="#{rid}" style="left:{left:.2f}%;top:{top:.2f}%;width:{w:.2f}%;height:{h:.2f}%"><span>{names[rid]}</span></a>')
    return "".join(out)


SWITCH = ('<button type="button" class="switch" aria-pressed="false" aria-label="Вечерний свет"><i></i>'
          '<span class="d">День</span><span class="e">Вечер</span></button>')


def shot(img, name, first=False):
    if img in DAY:
        return (f'<figure class="shot pair"><img class="day" src="img/{img}-day.webp" alt="{name} днём" loading="lazy" width="2000" height="1125">'
                f'<img class="eve" src="img/{img}.webp" alt="{name} вечером" loading="lazy" width="2000" height="1125">{SWITCH if first else ""}</figure>')
    return f'<figure class="shot"><img src="img/{img}.webp" alt="{name}" loading="lazy" width="2000" height="1125"></figure>'


def room(rid, n, area, imgs, sw, text):
    chips = "".join(f'<li><button type="button" data-hex="{SW[k][0].upper()}" style="--c:{SW[k][0]}"><i></i><b>{SW[k][1]}</b>'
                    f'<small>{where}</small></button></li>' for k, where in sw)
    rest = "".join(shot(i, n) for i in imgs[1:])
    return (f'<section class="room" id="{rid}">{shot(imgs[0], n, True)}<div class="in"><div class="say"><h2>{n}</h2>'
            f'{f"<p class=area>{area}</p>" if area else ""}<p>{text}</p></div><ul class="paints">{chips}</ul></div>'
            f'{f"<div class=more>{rest}</div>" if rest else ""}</section>')


def page():
    plans = "".join(f'<figure><img src="img/{f}.jpg" alt="{t}" loading="lazy"><figcaption>{t}</figcaption></figure>' for f, t in PLANS)
    ver = str(int(max(os.path.getmtime(os.path.join(HERE, f)) for f in ("model.js", "flat.glb"))))
    out = TEMPLATE
    for k, v in dict(ROOMS="".join(room(*x) for x in ROOMS), SPOTS=spots(), PLANS=plans, SHOP=shopping(),
                     HOW="".join(f"<div><dt>{t}</dt><dd>{d}</dd></div>" for t, d in HOW),
                     STAGES="".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in STAGES),
                     TODAY=datetime.date.today().strftime("%d.%m.%Y"), VER=ver).items():
        out = out.replace(f"%%{k}%%", v)
    return out


TEMPLATE = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
    f.write(page())
print("index.html готов")
