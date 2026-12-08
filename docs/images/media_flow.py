"""Draw the figure of how the door's video and sound reach the card.

One SVG per language of the READMEs (media-flow.svg in English,
media-flow.<language>.svg for the others), from the same layout, in the colours
of the brand: the dark greys of the device and the red of its screen
(custom_components/hikvision_virtual_indoor_station/brand/icon.png).

Run it from anywhere after changing a text or the layout, and commit the SVGs:

    python3 docs/images/media_flow.py

It needs only the standard library. To look at the result as GitHub shows it,
render a PNG with any SVG renderer, for instance cairosvg:

    python3 -c "import cairosvg; cairosvg.svg2png(url='media-flow.svg',
                write_to='media-flow.png')"
"""

# The texts are in Cyrillic, Arabic and Chinese too, with their own punctuation
# ruff: noqa: RUF001

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

HERE = Path(__file__).resolve().parent

# The texts of each language, in the words of its README and of the card's keys
# (Monitor and Answer as the card names them).
TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "aria": (
            "How video and sound reach you: the door station sends its camera's "
            "video and its sound to Home Assistant, which sends both on to your "
            "card; the browser decodes the video and the card plays the sound once "
            "you tap Monitor or Answer."
        ),
        "title": "How video and sound reach you",
        "subtitle": "While the door rings, while you talk, and while you monitor",
        "door": "Door station",
        "camera": "Camera stream",
        "camera_detail": "video (H.264)",
        "sound": "Door's sound",
        "sound_detail": "G.711 (stream or call)",
        "video_label": "video",
        "sound_label": "sound",
        "integration_detail_1": "one camera session, shared by every card,",
        "integration_detail_2": "sends both on to your card",
        "dashboard": "Your dashboard (browser or app)",
        "screen": "On screen",
        "screen_detail": "decoded by the browser",
        "speaker": "Out loud",
        "speaker_detail": "played by the card",
        "tap": "Tap Monitor or Answer to hear the door",
    },
    "it": {
        "aria": (
            "Come ti arrivano video e suono: il citofono manda il video della sua "
            "telecamera e il suo suono a Home Assistant, che li manda entrambi "
            "alla tua scheda; il browser decodifica il video e la scheda riproduce "
            "il suono quando tocchi Monitora o Rispondi."
        ),
        "title": "Come ti arrivano video e suono",
        "subtitle": "Mentre il citofono suona, mentre parli e mentre monitori",
        "door": "Citofono",
        "camera": "Telecamera",
        "camera_detail": "flusso video (H.264)",
        "sound": "Suono della porta",
        "sound_detail": "G.711 (flusso o chiamata)",
        "video_label": "video",
        "sound_label": "suono",
        "integration_detail_1": "una sessione della telecamera, per tutte le schede,",
        "integration_detail_2": "li manda entrambi alla tua scheda",
        "dashboard": "La tua plancia (browser o app)",
        "screen": "Sullo schermo",
        "screen_detail": "decodificato dal browser",
        "speaker": "Ad alta voce",
        "speaker_detail": "riprodotto dalla scheda",
        "tap": "Tocca Monitora o Rispondi per sentire la porta",
    },
    "pt-BR": {
        "aria": (
            "Como o vídeo e o som chegam até você: o porteiro manda o vídeo da "
            "câmera e o som dele ao Home Assistant, que manda os dois ao seu card; "
            "o navegador decodifica o vídeo e o card toca o som quando você toca "
            "em Monitorar ou Atender."
        ),
        "title": "Como vídeo e som chegam a você",
        "subtitle": "Quando a porta toca, na conversa e ao monitorar",
        "door": "Porteiro",
        "camera": "Stream da câmera",
        "camera_detail": "vídeo (H.264)",
        "sound": "Som da porta",
        "sound_detail": "G.711 (stream ou chamada)",
        "video_label": "vídeo",
        "sound_label": "som",
        "integration_detail_1": (
            "uma sessão da câmera, compartilhada por todos os cards,"
        ),
        "integration_detail_2": "manda os dois ao seu card",
        "dashboard": "Seu dashboard (navegador ou app)",
        "screen": "Na tela",
        "screen_detail": "decodificado pelo navegador",
        "speaker": "Em voz alta",
        "speaker_detail": "tocado pelo card",
        "tap": "Toque em Monitorar ou Atender para ouvir",
    },
    "ar": {
        "aria": (
            "كيف يصلك الفيديو والصوت: ترسل محطة الباب فيديو كاميرتها وصوتها إلى "
            "Home Assistant، الذي يرسلهما معًا إلى بطاقتك؛ يفك المتصفح ترميز "
            "الفيديو وتشغّل البطاقة الصوت بمجرد أن تضغط «مراقبة» أو «رد»."
        ),
        "title": "كيف يصلك الفيديو والصوت",
        "subtitle": "أثناء رنين الباب، وأثناء التحدث، وأثناء المراقبة",
        "door": "محطة الباب",
        "camera": "بث الكاميرا",
        "camera_detail": "فيديو (H.264)",
        "sound": "صوت الباب",
        "sound_detail": "G.711 (البث أو المكالمة)",
        "video_label": "فيديو",
        "sound_label": "صوت",
        "integration_detail_1": "جلسة كاميرا واحدة، تتشاركها كل البطاقات،",
        "integration_detail_2": "ويرسلهما معًا إلى بطاقتك",
        "dashboard": "لوحة التحكم (المتصفح أو التطبيق)",
        "screen": "على الشاشة",
        "screen_detail": "يفك المتصفح ترميزه",
        "speaker": "بصوت مسموع",
        "speaker_detail": "تشغّله البطاقة",
        "tap": "اضغط «مراقبة» أو «رد» لسماع الباب",
    },
    "de": {
        "aria": (
            "Wie Video und Ton zu dir kommen: Die Türstation schickt das Video "
            "ihrer Kamera und ihren Ton an Home Assistant, das beides an deine "
            "Karte weiterschickt; der Browser dekodiert das Video, und die Karte "
            "spielt den Ton ab, sobald du auf Überwachen oder Annehmen tippst."
        ),
        "title": "Wie Video und Ton zu dir kommen",
        "subtitle": "Während die Tür klingelt, du sprichst und du überwachst",
        "door": "Türstation",
        "camera": "Kamerastream",
        "camera_detail": "Video (H.264)",
        "sound": "Ton der Tür",
        "sound_detail": "G.711 (Stream oder Anruf)",
        "video_label": "Video",
        "sound_label": "Ton",
        "integration_detail_1": "eine Kamerasitzung, von allen Karten geteilt,",
        "integration_detail_2": "schickt beides an deine Karte weiter",
        "dashboard": "Dein Dashboard (Browser oder App)",
        "screen": "Auf dem Bildschirm",
        "screen_detail": "vom Browser dekodiert",
        "speaker": "Über Lautsprecher",
        "speaker_detail": "von der Karte abgespielt",
        "tap": "Tippe Überwachen oder Annehmen zum Hören",
    },
    "es": {
        "aria": (
            "Cómo te llegan el vídeo y el sonido: la estación de puerta envía el "
            "vídeo de su cámara y su sonido a Home Assistant, que envía ambos a tu "
            "tarjeta; el navegador decodifica el vídeo y la tarjeta reproduce el "
            "sonido cuando tocas Monitorizar o Contestar."
        ),
        "title": "Cómo te llegan vídeo y sonido",
        "subtitle": "Cuando suena la puerta, al hablar y al monitorizar",
        "door": "Estación de puerta",
        "camera": "Transmisión de cámara",
        "camera_detail": "vídeo (H.264)",
        "sound": "Sonido de la puerta",
        "sound_detail": "G.711 (transmisión o llamada)",
        "video_label": "vídeo",
        "sound_label": "sonido",
        "integration_detail_1": "una sesión de cámara, compartida por cada tarjeta,",
        "integration_detail_2": "envía ambos a tu tarjeta",
        "dashboard": "Tu panel (navegador o aplicación)",
        "screen": "En pantalla",
        "screen_detail": "decodificado por el navegador",
        "speaker": "En voz alta",
        "speaker_detail": "reproducido por la tarjeta",
        "tap": "Toca Monitorizar o Contestar para oír la puerta",
    },
    "fr": {
        "aria": (
            "Comment la vidéo et le son vous parviennent : la platine de rue "
            "envoie la vidéo de sa caméra et son son à Home Assistant, qui envoie "
            "les deux à votre carte ; le navigateur décode la vidéo et la carte "
            "joue le son dès que vous touchez Surveiller ou Répondre."
        ),
        "title": "Comment vidéo et son vous arrivent",
        "subtitle": "Quand la porte sonne, quand vous parlez et surveillez",
        "door": "Platine de rue",
        "camera": "Flux de la caméra",
        "camera_detail": "vidéo (H.264)",
        "sound": "Son de la porte",
        "sound_detail": "G.711 (flux ou appel)",
        "video_label": "vidéo",
        "sound_label": "son",
        "integration_detail_1": "une session caméra, partagée par toutes les cartes,",
        "integration_detail_2": "envoie les deux à votre carte",
        "dashboard": "Tableau de bord (navigateur, appli)",
        "screen": "À l'écran",
        "screen_detail": "décodée par le navigateur",
        "speaker": "À voix haute",
        "speaker_detail": "joué par la carte",
        "tap": "Touchez Surveiller ou Répondre pour entendre",
    },
    "ru": {
        "aria": (
            "Как к вам приходят видео и звук: вызывная панель передаёт видео своей "
            "камеры и свой звук в Home Assistant, который передаёт и то и другое в "
            "вашу карточку; браузер декодирует видео, а карточка воспроизводит "
            "звук, когда вы нажмёте «Просмотр» или «Ответить»."
        ),
        "title": "Как к вам приходят видео и звук",
        "subtitle": "Пока звонит дверь, во время разговора и при просмотре",
        "door": "Вызывная панель",
        "camera": "Поток камеры",
        "camera_detail": "видео (H.264)",
        "sound": "Звук двери",
        "sound_detail": "G.711 (поток или вызов)",
        "video_label": "видео",
        "sound_label": "звук",
        "integration_detail_1": "один сеанс камеры, общий для всех карточек,",
        "integration_detail_2": "передаёт и то и другое в вашу карточку",
        "dashboard": "Ваша панель (браузер или приложение)",
        "screen": "На экране",
        "screen_detail": "декодирует браузер",
        "speaker": "Вслух",
        "speaker_detail": "воспроизводит карточка",
        "tap": "Нажмите «Просмотр» или «Ответить»",
    },
    "zh-CN": {
        "aria": (
            "视频和声音如何到达你：门口机将摄像机的视频和它的声音发送到 Home "
            "Assistant，再由 Home Assistant "
            "将两者转发到你的卡片；浏览器解码视频，你点击“监视”或“接听”后，卡片播放声音。"
        ),
        "title": "视频和声音如何到达你",
        "subtitle": "门铃响起时、通话时以及监视时",
        "door": "门口机",
        "camera": "摄像机码流",
        "camera_detail": "视频（H.264）",
        "sound": "门口声音",
        "sound_detail": "G.711（码流或通话）",
        "video_label": "视频",
        "sound_label": "声音",
        "integration_detail_1": "一个摄像机会话，由所有卡片共享，",
        "integration_detail_2": "将两者转发到你的卡片",
        "dashboard": "你的仪表盘（浏览器或应用）",
        "screen": "屏幕显示",
        "screen_detail": "由浏览器解码",
        "speaker": "扬声器播放",
        "speaker_detail": "由卡片播放",
        "tap": "点击“监视”或“接听”收听门口声音",
    },
}

# The product's name and the APIs keep their names in every language.
INTEGRATION = "Hikvision Virtual Indoor Station"
DECODER = "(WebCodecs)"
PLAYER = "(Web Audio)"

FONTS = '-apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
STYLE = f"""\
  <defs>
    <linearGradient id="screen" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#e3242b"/>
      <stop offset="1" stop-color="#8a0d12"/>
    </linearGradient>
  </defs>
  <style>
    text {{ font-family: {FONTS}; }}
    .title {{ font-size: 40px; font-weight: 700; fill: #ffffff; }}
    .sub {{ font-size: 20px; fill: #9a9a9e; }}
    .h {{ font-size: 30px; font-weight: 700; fill: #ffffff; }}
    .n {{ font-size: 24px; font-weight: 700; fill: #ffffff; }}
    .t {{ font-size: 24px; font-weight: 600; fill: #f2f2f3; }}
    .s {{ font-size: 19px; fill: #a8a8ad; }}
    .lab {{ font-size: 19px; font-weight: 600; }}
    .chip {{ fill: #2c2c2f; stroke: #3d3d41; stroke-width: 1.5; }}
    .video {{ stroke: #d4d4d8; stroke-width: 5; fill: none; }}
    .sound {{ stroke: #e3242b; stroke-width: 5; stroke-dasharray: 12 8; fill: none; }}
  </style>"""

# The canvas: wide enough to fill GitHub's column, taller than wide.
WIDTH = 880
HEIGHT = 1120
CENTER = 450
# The left edge of the boxes and the headings, right of the step circles.
LEFT = 110
FULL = 680
HALF = 320
# The two columns: the video on the left, the sound on the right.
VIDEO_X = 270
SOUND_X = 630
VIDEO_COLOUR = "#d4d4d8"
SOUND_COLOUR = "#e3242b"
# Below a box's top, its first line; then the gap after a title and a detail.
FIRST_LINE = 48
AFTER_TITLE = 33
AFTER_DETAIL = 27
# The arrows between two steps: their length and where their label sits.
ARROW = 102
ARROW_LABEL = 70


def text(
    css: str,
    at: tuple[int, int],
    content: str,
    *,
    centred: bool = True,
    fill: str | None = None,
) -> str:
    """Draw one line of text at (x, y), centred on x unless told otherwise."""
    x, y = at
    extra = f' fill="{fill}"' if fill else ""
    extra += ' text-anchor="middle"' if centred else ""
    return f'<text class="{css}" x="{x}" y="{y}"{extra}>{escape(content)}</text>'


def step(number: int, y: int, heading: str) -> list[str]:
    """Draw the red numbered circle of a step and its heading."""
    circle = f'<circle cx="70" cy="{y}" r="24" fill="url(#screen)"/>'
    return [
        circle + text("n", (70, y + 9), str(number)),
        text("h", (LEFT, y + 11), heading, centred=False),
    ]


def chip(x: int, y: int, width: int, height: int, *lines: str) -> list[str]:
    """Draw a grey box with a title and its details, centred in it."""
    out = [
        f'<rect class="chip" x="{x}" y="{y}" width="{width}" height="{height}"'
        ' rx="16"/>'
    ]
    centre = x + width // 2
    baseline = y + FIRST_LINE
    for index, content in enumerate(lines):
        out.append(text("t" if index == 0 else "s", (centre, baseline), content))
        baseline += AFTER_TITLE if index == 0 else AFTER_DETAIL
    return out


def arrows(top: int, video: str = "", sound: str = "") -> list[str]:
    """Draw the video and sound lines going down from one step to the next."""
    out = []
    tip = top + ARROW
    for x, css, colour, label in (
        (VIDEO_X, "video", VIDEO_COLOUR, video),
        (SOUND_X, "sound", SOUND_COLOUR, sound),
    ):
        out.append(f'<line class="{css}" x1="{x}" y1="{top}" x2="{x}" y2="{tip + 4}"/>')
        head = f"M{x - 14} {tip} L{x + 14} {tip} L{x} {tip + 22} Z"
        out.append(f'<path d="{head}" fill="{colour}"/>')
        if label:
            y = top + ARROW_LABEL
            out.append(text("lab", (x + 20, y), label, centred=False, fill=colour))
    return out


def figure(words: dict[str, str]) -> str:
    """Draw the whole SVG in one language."""
    size = f'viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}"'
    label = quoteattr(words["aria"])
    right = LEFT + HALF + 40
    parts = [
        f'<rect width="{WIDTH}" height="{HEIGHT}" rx="28" fill="#1c1c1e"/>',
        "",
        text("title", (CENTER, 82), words["title"]),
        text("sub", (CENTER, 120), words["subtitle"]),
        "",
        "<!-- 1 Door station -->",
        *step(1, 190, words["door"]),
        *chip(LEFT, 232, HALF, 110, words["camera"], words["camera_detail"]),
        *chip(right, 232, HALF, 110, words["sound"], words["sound_detail"]),
        "",
        *arrows(342, words["video_label"], words["sound_label"]),
        "",
        "<!-- 2 Home Assistant -->",
        *step(2, 500, "Home Assistant"),
        *chip(
            LEFT,
            540,
            FULL,
            130,
            INTEGRATION,
            words["integration_detail_1"],
            words["integration_detail_2"],
        ),
        "",
        *arrows(670),
        "",
        "<!-- 3 Your dashboard -->",
        *step(3, 828, words["dashboard"]),
        *chip(LEFT, 868, HALF, 130, words["screen"], words["screen_detail"], DECODER),
        *chip(right, 868, HALF, 130, words["speaker"], words["speaker_detail"], PLAYER),
        "",
        f'<rect x="{LEFT}" y="1022" width="{FULL}" height="64" rx="32"'
        ' fill="url(#screen)"/>',
        text("t", (CENTER, 1062), words["tap"], fill="#ffffff"),
    ]
    body = "\n".join(f"  {part}" if part else "" for part in parts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" {size} role="img"'
        f" aria-label={label}>\n{STYLE}\n\n{body}\n</svg>\n"
    )


def file_of(language: str) -> Path:
    """Name the file of a language: media-flow.svg in English."""
    suffix = "" if language == "en" else f".{language}"
    return HERE / f"media-flow{suffix}.svg"


def main() -> None:
    """Write the figure in every language."""
    for language, words in TEXTS.items():
        path = file_of(language)
        path.write_text(figure(words), encoding="utf-8")
        print(f"wrote {path.relative_to(HERE.parent.parent)}")


if __name__ == "__main__":
    main()
