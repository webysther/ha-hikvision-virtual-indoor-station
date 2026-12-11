// @ts-check
/**
 * The Hikvision Virtual Indoor Station dashboard: a strategy the frontend of Home
 * Assistant runs to build a view for each door station, with the indoor station card
 * and native cards. It also holds the helpers the card shares with it: finding the
 * door stations among the entities, and the texts.
 *
 * Plain JavaScript without build or dependencies, served by the integration
 * (dashboard.py). The functions are exported for the tests (tests/frontend).
 */

/** The domain of the integration, the platform of its entities. */
export const PLATFORM = "hikvision_virtual_indoor_station";

/** The type of the strategy: `strategy: { type: custom:hikvision-indoor-station }`. */
export const STRATEGY = "hikvision-indoor-station";

/** The custom element of the card: `type: custom:hikvision-indoor-station-card`. */
export const CARD = "hikvision-indoor-station-card";

/** The translation key of the camera of the main stream (the others are sub streams). */
export const MAIN_STREAM = "main_stream";

/** The dashboard's suggestion in Home Assistant's Add dashboard dialog. */
export const DASHBOARD_ICON = "mdi:doorbell-video";

/**
 * The entities of a door station the card and the dashboard use, by translation key
 * (the camera has none: it is the entity of the device).
 */
export const KEYS = [
  "call",
  "doorbell",
  "sip_registered",
  "answer",
  "hang_up",
  "reject",
  "visits",
  "answered_visits",
  "voicemail_visits",
  "missed_visits",
  "rejected_visits",
  "visits_by_hour",
  "visits_this_hour",
  "visits_today",
  "motion_events",
  "motion_by_hour",
  "motion_this_hour",
  "motion_today",
  "event_connection",
  "wired_network",
  "hik_connect",
];

/**
 * What the view shows beside the card, two a row, by translation key: the visits and
 * the motion of now, and whether the door station is reached (its call and its events,
 * its network and Hik-Connect).
 */
export const GLANCE = [
  "visits_this_hour",
  "visits_today",
  "motion_this_hour",
  "motion_today",
  "sip_registered",
  "event_connection",
  "wired_network",
  "hik_connect",
];

/** The charts of the visits (image entities), in the order they are shown. */
export const CHARTS = ["visits_by_hour"];

/**
 * The counters of the visits by outcome, stacked from the bottom of each day's bar in
 * the colours of the clock (charts.py's ORDER and COLORS): together, all the visits.
 */
export const COUNTERS = {
  answered_visits: "#43a047",
  voicemail_visits: "#039be5",
  missed_visits: "#ffa600",
  rejected_visits: "#db4437",
};

/** The charts of the motion (image entities), in the order they are shown. */
export const MOTION_CHARTS = ["motion_by_hour"];

/** The counter of the motion, in the colour of the clock (charts.py's MOTION_COLOR). */
export const MOTION_COUNTERS = { motion_events: "#03a9f4" };

/** The days of the counters' statistics without the door station's options: 4 weeks,
 * the default of their period (`chart_days`). */
export const STATISTICS_DAYS = 4 * 7;

/**
 * @typedef {{
 *   entity_id: string,
 *   device_id?: string | null,
 *   platform?: string,
 *   translation_key?: string | null,
 *   hidden?: boolean,
 * }} EntityEntry An entity of the registry, as the frontend has it.
 * @typedef {{
 *   id: string,
 *   name?: string | null,
 *   name_by_user?: string | null,
 *   config_entries?: string[],
 *   primary_config_entry?: string | null,
 *   via_device_id?: string | null,
 * }} DeviceEntry A device of the registry, as the frontend has it.
 * @typedef {{
 *   entities: Record<string, EntityEntry>,
 *   devices: Record<string, DeviceEntry>,
 *   states: Record<string, { state: string, attributes: Record<string, any> }>,
 *   localize?: (key: string, ...args: any[]) => string,
 *   loadBackendTranslation?: (category: string, integration: string) => Promise<any>,
 *   language?: string,
 *   connection?: any,
 *   callWS?: (message: Record<string, any>) => Promise<any>,
 *   hassUrl?: (path?: string) => string,
 *   callService?: (domain: string, service: string, data?: Record<string, any>) => Promise<any>,
 *   dockedSidebar?: "docked" | "auto" | "always_hidden",
 *   kioskMode?: boolean,
 * }} Hass The part of the `hass` object of the frontend these modules read.
 * @typedef {{
 *   device_id: string,
 *   entry_id: string | null,
 *   name: string,
 *   camera: string | null,
 *   entities: Record<string, string>,
 * }} Station A door station: its device, its config entry, its camera, and its
 *   entities by translation key.
 */

/**
 * Return the door stations of the integration, sorted by name.
 *
 * @param {Hass} hass
 * @returns {Station[]}
 */
export function findStations(hass) {
  /** @type {Map<string, Station>} */
  const stations = new Map();
  for (const entry of Object.values(hass.entities ?? {})) {
    if (entry.platform !== PLATFORM || !entry.device_id) continue;
    const device = hass.devices?.[entry.device_id];
    if (!device) continue;
    // A device through another (the touch screen) is a part of a door station, not one
    if (device.via_device_id) continue;
    let station = stations.get(device.id);
    if (!station) {
      station = {
        device_id: device.id,
        entry_id: device.primary_config_entry ?? device.config_entries?.[0] ?? null,
        name: device.name_by_user || device.name || device.id,
        camera: null,
        entities: {},
      };
      stations.set(device.id, station);
    }
    if (entry.entity_id.startsWith("camera.")) {
      // Its main stream, the camera of the device; another stream only without it
      if (!station.camera || entry.translation_key === MAIN_STREAM)
        station.camera = entry.entity_id;
    } else if (entry.translation_key && KEYS.includes(entry.translation_key)) {
      station.entities[entry.translation_key] = entry.entity_id;
    }
  }
  return [...stations.values()].sort((a, b) => a.name.localeCompare(b.name));
}

/**
 * Return the door station a card shows: the one of its device, or the first one.
 *
 * @param {Station[]} stations
 * @param {{ device_id?: string }} config
 */
export function stationOf(stations, config) {
  return config.device_id
    ? stations.find((station) => station.device_id === config.device_id)
    : stations[0];
}

/**
 * The title Home Assistant suggests for the dashboard: short enough for the sidebar,
 * which cuts the name of the integration, and not translated, as a brand.
 */
export const DASHBOARD_TITLE = "Hikvision Intercom";

/**
 * Return the title and icon Home Assistant suggests in its "Add dashboard" dialog.
 */
export function dashboardSuggestion() {
  return { title: DASHBOARD_TITLE, icon: DASHBOARD_ICON };
}

/**
 * Return `hass` with the texts of the entities of the integration loaded, in the
 * language of the user.
 *
 * @param {Hass} hass
 * @returns {Promise<Hass>}
 */
export async function withTexts(hass) {
  if (!hass.loadBackendTranslation) return hass;
  const localize = await hass.loadBackendTranslation("entity", PLATFORM);
  return { ...hass, localize };
}

/**
 * Return a text of the integration in the language of the user, if the frontend
 * has it.
 *
 * @param {Hass} hass
 * @param {string} key e.g. "entity.button.answer.name"
 * @param {Record<string, string | number>} [values] The placeholders of the text, e.g. `{ door: 2 }`.
 */
export function translated(hass, key, values) {
  return hass.localize?.(`component.${PLATFORM}.${key}`, values) || undefined;
}

/**
 * The texts of the card and the dashboard that are not texts of the entities, by
 * language. The integration's own texts (strings.json) have no place for them.
 */
export const TEXTS = {
  en: {
    description: "The indoor station of a Hikvision door station: answer, talk, open the door.",
    no_station: "No door station yet: add one in Settings → Devices & services.",
    visits: "Visits",
    motion: "Motion",
    monitor: "Monitor",
    stop_monitor: "Stop monitoring",
    live: "Live",
    unregistered: "The door station is not registered with Home Assistant: it cannot call.",
    talk: "Talk",
    talking: "Talking…",
    talk_https: "Talking needs Home Assistant opened over HTTPS.",
    talk_unsupported: "This browser cannot send its microphone.",
    talk_denied: "The browser was not allowed to use the microphone.",
    talk_failed: "The door station did not open its speaker.",
    replaced: "Someone else is talking to the door station.",
    device: "The door station ended the talk.",
    unloaded: "The integration was reloaded: talk again.",
    call_answered: "A call was answered: talk again, with the call.",
    mute_ring: "Mute ringer",
    unmute_ring: "Ring",
    tap_for_sound: "Tap the card to let the browser ring.",
    tap_to_hear: "Tap the card to hear the door.",
    editor_device: "Door station",
    editor_talk_mode: "Talk key",
    editor_mute_while_talking: "Mute the door while you talk",
    answered_elsewhere: "Answered on another device: Answer to hear and talk here too.",
    talk_hold: "Hold to talk",
    talk_toggle: "Press to talk, press again to stop",
    editor_video: "Video while ringing and in a call",
    editor_always_live: "Always live (Monitor on while idle)",
    editor_behaviour: "Behavior",
    video_webcodecs: "Decoded in the browser (fastest to start)",
    video_player: "Camera player (WebRTC or HLS)",
    video_sip: "The call's own video (SIP), once answered",
    editor_shortcuts: "Shortcuts (lights, scenes, other doors…)",
    editor_show: "Show",
    editor_show_name: "Name",
    editor_show_state: "State",
    editor_show_answer: "Answer key",
    editor_show_hang_up: "Hang up / Reject key",
    editor_show_monitor: "Monitor key",
    editor_show_talk: "Talk key",
    editor_show_ringer: "Ringer key",
    editor_columns: "Columns",
    editor_rows: "Rows",
    editor_auto: "Automatic",
    door: "Door",
    door_numbered: "Door {door}",
  },
  ar: {
    description: "المحطة الداخلية لمحطة باب Hikvision: الرد، والتحدث، وفتح الباب.",
    no_station: "لا توجد محطة باب بعد: أضف واحدة من الإعدادات ← الأجهزة والخدمات.",
    visits: "الزيارات",
    motion: "الحركة",
    monitor: "مراقبة",
    stop_monitor: "إيقاف المراقبة",
    live: "مباشر",
    unregistered: "محطة الباب غير مُسجَّلة لدى Home Assistant: لا يمكنها الاتصال.",
    talk: "تحدث",
    talking: "جارٍ التحدث…",
    talk_https: "يتطلب التحدث فتح Home Assistant عبر HTTPS.",
    talk_unsupported: "لا يستطيع هذا المتصفح إرسال صوت الميكروفون.",
    talk_denied: "لم يُسمح للمتصفح باستخدام الميكروفون.",
    talk_failed: "لم تفتح محطة الباب سماعتها.",
    replaced: "شخص آخر يتحدث إلى محطة الباب.",
    device: "أنهت محطة الباب التحدث.",
    unloaded: "أُعيد تحميل التكامل: تحدث مجددًا.",
    call_answered: "تم الرد على مكالمة: تحدث مجددًا، عبر المكالمة.",
    mute_ring: "كتم الرنين",
    unmute_ring: "الرنين",
    tap_for_sound: "اضغط على البطاقة ليتمكن المتصفح من الرنين.",
    tap_to_hear: "اضغط على البطاقة لسماع الباب.",
    editor_device: "محطة الباب",
    editor_talk_mode: "مفتاح التحدث",
    editor_mute_while_talking: "كتم صوت الباب أثناء تحدثك",
    answered_elsewhere: "تم الرد على جهاز آخر: اضغط «رد» للسماع والتحدث هنا أيضًا.",
    talk_hold: "اضغط مطولًا للتحدث",
    talk_toggle: "اضغط للتحدث، واضغط مجددًا للإيقاف",
    editor_video: "الفيديو أثناء الرنين وفي المكالمة",
    editor_always_live: "مباشر دائمًا («مراقبة» مفعّلة أثناء الخمول)",
    editor_behaviour: "السلوك",
    video_webcodecs: "فك الترميز في المتصفح (الأسرع في البدء)",
    video_player: "مشغّل الكاميرا (WebRTC أو HLS)",
    video_sip: "فيديو المكالمة نفسها (SIP)، بعد الرد",
    editor_shortcuts: "اختصارات (الأضواء، المشاهد، أبواب أخرى…)",
    editor_show: "إظهار",
    editor_show_name: "الاسم",
    editor_show_state: "الحالة",
    editor_show_answer: "مفتاح «رد»",
    editor_show_hang_up: "مفتاح «إنهاء المكالمة / رفض»",
    editor_show_monitor: "مفتاح «مراقبة»",
    editor_show_talk: "مفتاح «تحدث»",
    editor_show_ringer: "مفتاح الرنين",
    editor_columns: "الأعمدة",
    editor_rows: "الصفوف",
    editor_auto: "تلقائي",
    door: "الباب",
    door_numbered: "الباب {door}",
  },
  bn: {
    description: "Hikvision দরজা স্টেশনের ইনডোর স্টেশন: উত্তর দিন, কথা বলুন, দরজা খুলুন।",
    no_station: "এখনও কোনো দরজা স্টেশন নেই: সেটিংস → ডিভাইস ও পরিষেবা-তে একটি যোগ করুন।",
    visits: "ভিজিট",
    motion: "গতি",
    monitor: "মনিটর",
    stop_monitor: "মনিটর বন্ধ করুন",
    live: "লাইভ",
    unregistered: "দরজা স্টেশন Home Assistant-এ নিবন্ধিত নয়: এটি কল করতে পারে না।",
    talk: "কথা বলুন",
    talking: "কথা বলছেন…",
    talk_https: "কথা বলতে Home Assistant HTTPS দিয়ে খুলতে হবে।",
    talk_unsupported: "এই ব্রাউজার মাইক্রোফোনের শব্দ পাঠাতে পারে না।",
    talk_denied: "ব্রাউজারকে মাইক্রোফোন ব্যবহারের অনুমতি দেওয়া হয়নি।",
    talk_failed: "দরজা স্টেশন এর স্পিকার চালু করেনি।",
    replaced: "অন্য কেউ দরজা স্টেশনের সঙ্গে কথা বলছেন।",
    device: "দরজা স্টেশন কথোপকথন শেষ করেছে।",
    unloaded: "ইন্টিগ্রেশন পুনরায় লোড হয়েছে: আবার কথা বলুন।",
    call_answered: "একটি কলের উত্তর দেওয়া হয়েছে: কলের মাধ্যমে আবার কথা বলুন।",
    mute_ring: "রিংগার নিঃশব্দ করুন",
    unmute_ring: "রিং চালু করুন",
    tap_for_sound: "ব্রাউজারকে বাজাতে দিতে কার্ডে ট্যাপ করুন।",
    tap_to_hear: "দরজার শব্দ শুনতে কার্ডে ট্যাপ করুন।",
    editor_device: "দরজা স্টেশন",
    editor_talk_mode: "কথা বলার বোতাম",
    editor_mute_while_talking: "আপনি কথা বলার সময় দরজা নিঃশব্দ রাখুন",
    answered_elsewhere:
      "অন্য ডিভাইসে উত্তর দেওয়া হয়েছে: এখানেও শুনতে ও কথা বলতে উত্তর দিন চাপুন।",
    talk_hold: "কথা বলতে চেপে ধরে রাখুন",
    talk_toggle: "কথা বলতে চাপুন, থামাতে আবার চাপুন",
    editor_video: "রিং চলাকালীন ও কলে ভিডিও",
    editor_always_live: "সবসময় লাইভ (অলস অবস্থায় মনিটর চালু)",
    editor_behaviour: "আচরণ",
    video_webcodecs: "ব্রাউজারে ডিকোড করা (সবচেয়ে দ্রুত শুরু হয়)",
    video_player: "ক্যামেরা প্লেয়ার (WebRTC বা HLS)",
    video_sip: "কলের নিজস্ব ভিডিও (SIP), উত্তর দেওয়ার পরে",
    editor_shortcuts: "শর্টকাট (আলো, দৃশ্য, অন্য দরজা…)",
    editor_show: "দেখান",
    editor_show_name: "নাম",
    editor_show_state: "অবস্থা",
    editor_show_answer: "উত্তর দিন বোতাম",
    editor_show_hang_up: "কল কাটুন / প্রত্যাখ্যান করুন বোতাম",
    editor_show_monitor: "মনিটর বোতাম",
    editor_show_talk: "কথা বলুন বোতাম",
    editor_show_ringer: "রিংগার বোতাম",
    editor_columns: "কলাম",
    editor_rows: "সারি",
    editor_auto: "স্বয়ংক্রিয়",
    door: "দরজা",
    door_numbered: "দরজা {door}",
  },
  cs: {
    description:
      "Vnitřní jednotka dveřní stanice Hikvision: přijměte hovor, mluvte, otevřete dveře.",
    no_station: "Zatím žádná dveřní stanice: přidejte ji v Nastavení → Zařízení a služby.",
    visits: "Návštěvy",
    motion: "Pohyb",
    monitor: "Sledovat",
    stop_monitor: "Ukončit sledování",
    live: "Živě",
    unregistered: "Dveřní stanice není registrovaná v Home Assistant: nemůže volat.",
    talk: "Mluvit",
    talking: "Mluvíte…",
    talk_https: "Mluvení vyžaduje Home Assistant otevřený přes HTTPS.",
    talk_unsupported: "Tento prohlížeč neumí odesílat zvuk z mikrofonu.",
    talk_denied: "Prohlížeč nemá povolení používat mikrofon.",
    talk_failed: "Dveřní stanice nezapnula svůj reproduktor.",
    replaced: "S dveřní stanicí už mluví někdo jiný.",
    device: "Dveřní stanice rozhovor ukončila.",
    unloaded: "Integrace byla znovu načtena: mluvte znovu.",
    call_answered: "Hovor byl přijat: mluvte znovu, v rámci hovoru.",
    mute_ring: "Ztlumit vyzvánění",
    unmute_ring: "Vyzvánět",
    tap_for_sound: "Klepněte na kartu, aby prohlížeč mohl vyzvánět.",
    tap_to_hear: "Klepněte na kartu, abyste slyšeli dveře.",
    editor_device: "Dveřní stanice",
    editor_talk_mode: "Tlačítko Mluvit",
    editor_mute_while_talking: "Ztlumit dveře, když mluvíte",
    answered_elsewhere:
      "Přijato na jiném zařízení: zvolte Přijmout, abyste slyšeli a mluvili i tady.",
    talk_hold: "Podržte a mluvte",
    talk_toggle: "Stiskněte pro mluvení, dalším stiskem ukončíte",
    editor_video: "Video při zvonění a během hovoru",
    editor_always_live: "Vždy živě (Sledovat zapnuto v klidu)",
    editor_behaviour: "Chování",
    video_webcodecs: "Dekódované v prohlížeči (nejrychlejší start)",
    video_player: "Přehrávač kamery (WebRTC nebo HLS)",
    video_sip: "Vlastní video hovoru (SIP), po přijetí",
    editor_shortcuts: "Zkratky (světla, scény, další dveře…)",
    editor_show: "Zobrazit",
    editor_show_name: "Název",
    editor_show_state: "Stav",
    editor_show_answer: "Tlačítko Přijmout",
    editor_show_hang_up: "Tlačítko Zavěsit / Odmítnout",
    editor_show_monitor: "Tlačítko Sledovat",
    editor_show_talk: "Tlačítko Mluvit",
    editor_show_ringer: "Tlačítko vyzvánění",
    editor_columns: "Sloupce",
    editor_rows: "Řádky",
    editor_auto: "Automaticky",
    door: "Dveře",
    door_numbered: "Dveře {door}",
  },
  da: {
    description: "Indendørsstationen til en Hikvision-dørstation: besvar, tal, åbn døren.",
    no_station: "Ingen dørstation endnu: tilføj en under Indstillinger → Enheder & tjenester.",
    visits: "Besøg",
    motion: "Bevægelse",
    monitor: "Overvåg",
    stop_monitor: "Stop overvågning",
    live: "Live",
    unregistered: "Dørstationen er ikke registreret hos Home Assistant: den kan ikke ringe.",
    talk: "Tal",
    talking: "Du taler…",
    talk_https: "For at tale skal Home Assistant være åbnet via HTTPS.",
    talk_unsupported: "Denne browser kan ikke sende sin mikrofon.",
    talk_denied: "Browseren fik ikke lov til at bruge mikrofonen.",
    talk_failed: "Dørstationen åbnede ikke sin højttaler.",
    replaced: "En anden taler med dørstationen.",
    device: "Dørstationen afsluttede samtalen.",
    unloaded: "Integrationen blev genindlæst: tal igen.",
    call_answered: "Et opkald blev besvaret: tal igen, i opkaldet.",
    mute_ring: "Slå ringetone fra",
    unmute_ring: "Ringetone",
    tap_for_sound: "Tryk på kortet, så browseren må ringe.",
    tap_to_hear: "Tryk på kortet for at høre døren.",
    editor_device: "Dørstation",
    editor_talk_mode: "Tasten Tal",
    editor_mute_while_talking: "Gør døren lydløs, mens du taler",
    answered_elsewhere: "Besvaret på en anden enhed: Besvar for også at høre og tale her.",
    talk_hold: "Hold nede for at tale",
    talk_toggle: "Tryk for at tale, tryk igen for at stoppe",
    editor_video: "Video, mens det ringer og under et opkald",
    editor_always_live: "Altid live (Overvåg til i hvile)",
    editor_behaviour: "Adfærd",
    video_webcodecs: "Afkodet i browseren (starter hurtigst)",
    video_player: "Kameraafspiller (WebRTC eller HLS)",
    video_sip: "Opkaldets egen video (SIP), når det er besvaret",
    editor_shortcuts: "Genveje (lys, scener, andre døre…)",
    editor_show: "Vis",
    editor_show_name: "Navn",
    editor_show_state: "Tilstand",
    editor_show_answer: "Tasten Besvar",
    editor_show_hang_up: "Tasten Læg på / Afvis",
    editor_show_monitor: "Tasten Overvåg",
    editor_show_talk: "Tasten Tal",
    editor_show_ringer: "Ringetonetasten",
    editor_columns: "Kolonner",
    editor_rows: "Rækker",
    editor_auto: "Automatisk",
    door: "Dør",
    door_numbered: "Dør {door}",
  },
  de: {
    description: "Die Innenstation einer Hikvision-Türstation: annehmen, sprechen, Tür öffnen.",
    no_station: "Noch keine Türstation: Füge eine unter Einstellungen → Geräte & Dienste hinzu.",
    visits: "Besuche",
    motion: "Bewegung",
    monitor: "Überwachen",
    stop_monitor: "Beenden",
    live: "Live",
    unregistered:
      "Die Türstation ist nicht bei Home Assistant registriert: Sie kann nicht anrufen.",
    talk: "Sprechen",
    talking: "Du sprichst…",
    talk_https: "Zum Sprechen muss Home Assistant über HTTPS geöffnet sein.",
    talk_unsupported: "Dieser Browser kann sein Mikrofon nicht senden.",
    talk_denied: "Der Browser durfte das Mikrofon nicht verwenden.",
    talk_failed: "Die Türstation hat ihren Lautsprecher nicht eingeschaltet.",
    replaced: "Jemand anderes spricht gerade mit der Türstation.",
    device: "Die Türstation hat das Gespräch beendet.",
    unloaded: "Die Integration wurde neu geladen: Sprich erneut.",
    call_answered: "Ein Anruf wurde angenommen: Sprich erneut, über den Anruf.",
    mute_ring: "Klingelton stumm",
    unmute_ring: "Klingelton",
    tap_for_sound: "Tippe auf die Karte, damit der Browser klingeln darf.",
    tap_to_hear: "Tippe auf die Karte, um die Tür zu hören.",
    editor_device: "Türstation",
    editor_talk_mode: "Taste „Sprechen“",
    editor_mute_while_talking: "Tür stummschalten, während du sprichst",
    answered_elsewhere:
      "Auf einem anderen Gerät angenommen: Annehmen, um auch hier zu hören und zu sprechen.",
    talk_hold: "Zum Sprechen gedrückt halten",
    talk_toggle: "Zum Sprechen drücken, zum Beenden erneut drücken",
    editor_video: "Video beim Klingeln und während des Anrufs",
    editor_always_live: "Immer live („Überwachen“ im Ruhezustand an)",
    editor_behaviour: "Verhalten",
    video_webcodecs: "Im Browser dekodiert (startet am schnellsten)",
    video_player: "Kamera-Player (WebRTC oder HLS)",
    video_sip: "Das eigene Video des Anrufs (SIP), nach dem Annehmen",
    editor_shortcuts: "Verknüpfungen (Licht, Szenen, andere Türen…)",
    editor_show: "Anzeigen",
    editor_show_name: "Name",
    editor_show_state: "Zustand",
    editor_show_answer: "Taste „Annehmen“",
    editor_show_hang_up: "Taste „Auflegen / Ablehnen“",
    editor_show_monitor: "Taste „Überwachen“",
    editor_show_talk: "Taste „Sprechen“",
    editor_show_ringer: "Klingeltaste",
    editor_columns: "Spalten",
    editor_rows: "Zeilen",
    editor_auto: "Automatisch",
    door: "Tür",
    door_numbered: "Tür {door}",
  },
  el: {
    description:
      "Η εσωτερική μονάδα ενός θυροτηλεφώνου Hikvision: απαντήστε, μιλήστε, ανοίξτε την πόρτα.",
    no_station:
      "Δεν υπάρχει ακόμη θυροτηλέφωνο: προσθέστε ένα στις Ρυθμίσεις → Συσκευές & υπηρεσίες.",
    visits: "Επισκέψεις",
    motion: "Κίνηση",
    monitor: "Παρακολούθηση",
    stop_monitor: "Διακοπή παρακολούθησης",
    live: "Ζωντανά",
    unregistered:
      "Το θυροτηλέφωνο δεν είναι εγγεγραμμένο στο Home Assistant: δεν μπορεί να καλέσει.",
    talk: "Ομιλία",
    talking: "Ομιλία…",
    talk_https: "Για ομιλία, το Home Assistant πρέπει να είναι ανοιχτό μέσω HTTPS.",
    talk_unsupported: "Αυτό το πρόγραμμα περιήγησης δεν μπορεί να στείλει το μικρόφωνό του.",
    talk_denied: "Το πρόγραμμα περιήγησης δεν έλαβε άδεια να χρησιμοποιήσει το μικρόφωνο.",
    talk_failed: "Το θυροτηλέφωνο δεν άνοιξε το ηχείο του.",
    replaced: "Κάποιος άλλος μιλά στο θυροτηλέφωνο.",
    device: "Το θυροτηλέφωνο τερμάτισε την ομιλία.",
    unloaded: "Η ενσωμάτωση επαναφορτώθηκε: μιλήστε ξανά.",
    call_answered: "Απαντήθηκε μια κλήση: μιλήστε ξανά, μέσω της κλήσης.",
    mute_ring: "Σίγαση κουδουνιού",
    unmute_ring: "Κουδούνι",
    tap_for_sound: "Πατήστε την κάρτα για να μπορεί να χτυπά το πρόγραμμα περιήγησης.",
    tap_to_hear: "Πατήστε την κάρτα για να ακούσετε την πόρτα.",
    editor_device: "Θυροτηλέφωνο",
    editor_talk_mode: "Πλήκτρο Ομιλία",
    editor_mute_while_talking: "Σίγαση της πόρτας όσο μιλάτε",
    answered_elsewhere:
      "Απαντήθηκε σε άλλη συσκευή: πατήστε Απάντηση για να ακούτε και να μιλάτε και από εδώ.",
    talk_hold: "Κρατήστε πατημένο για ομιλία",
    talk_toggle: "Πατήστε για ομιλία, πατήστε ξανά για διακοπή",
    editor_video: "Βίντεο όταν χτυπά και σε κλήση",
    editor_always_live: "Πάντα ζωντανά (Παρακολούθηση ενεργή σε αναμονή)",
    editor_behaviour: "Συμπεριφορά",
    video_webcodecs: "Αποκωδικοποίηση στο πρόγραμμα περιήγησης (ξεκινά πιο γρήγορα)",
    video_player: "Πρόγραμμα αναπαραγωγής κάμερας (WebRTC ή HLS)",
    video_sip: "Το βίντεο της ίδιας της κλήσης (SIP), μετά την απάντηση",
    editor_shortcuts: "Συντομεύσεις (φώτα, σκηνές, άλλες πόρτες…)",
    editor_show: "Εμφάνιση",
    editor_show_name: "Όνομα",
    editor_show_state: "Κατάσταση",
    editor_show_answer: "Πλήκτρο Απάντηση",
    editor_show_hang_up: "Πλήκτρο Τερματισμός κλήσης / Απόρριψη",
    editor_show_monitor: "Πλήκτρο Παρακολούθηση",
    editor_show_talk: "Πλήκτρο Ομιλία",
    editor_show_ringer: "Πλήκτρο κουδουνιού",
    editor_columns: "Στήλες",
    editor_rows: "Γραμμές",
    editor_auto: "Αυτόματο",
    door: "Πόρτα",
    door_numbered: "Πόρτα {door}",
  },
  es: {
    description:
      "El monitor interior de una estación de puerta Hikvision: contestar, hablar, abrir la puerta.",
    no_station:
      "Todavía no hay ninguna estación de puerta: añade una en Configuración → Dispositivos y servicios.",
    visits: "Visitas",
    motion: "Movimiento",
    monitor: "Monitorizar",
    stop_monitor: "Detener",
    live: "En directo",
    unregistered: "La estación de puerta no está registrada en Home Assistant: no puede llamar.",
    talk: "Hablar",
    talking: "Hablando…",
    talk_https: "Para hablar, abre Home Assistant por HTTPS.",
    talk_unsupported: "Este navegador no puede enviar su micrófono.",
    talk_denied: "El navegador no tiene permiso para usar el micrófono.",
    talk_failed: "La estación de puerta no abrió su altavoz.",
    replaced: "Otra persona está hablando con la estación de puerta.",
    device: "La estación de puerta terminó la conversación.",
    unloaded: "La integración se ha recargado: vuelve a hablar.",
    call_answered: "Se ha contestado una llamada: vuelve a hablar, por la llamada.",
    mute_ring: "Silenciar timbre",
    unmute_ring: "Timbre",
    tap_for_sound: "Toca la tarjeta para que el navegador pueda sonar.",
    tap_to_hear: "Toca la tarjeta para oír la puerta.",
    editor_device: "Estación de puerta",
    editor_talk_mode: "Tecla Hablar",
    editor_mute_while_talking: "Silenciar la puerta mientras hablas",
    answered_elsewhere: "Contestada en otro dispositivo: Contestar para oír y hablar también aquí.",
    talk_hold: "Mantener pulsado para hablar",
    talk_toggle: "Pulsar para hablar, volver a pulsar para parar",
    editor_video: "Vídeo mientras suena y en llamada",
    editor_always_live: "Siempre en directo (Monitorizar activo en reposo)",
    editor_behaviour: "Comportamiento",
    video_webcodecs: "Decodificado en el navegador (arranca más rápido)",
    video_player: "Reproductor de la cámara (WebRTC o HLS)",
    video_sip: "El vídeo de la propia llamada (SIP), una vez contestada",
    editor_shortcuts: "Atajos (luces, escenas, otras puertas…)",
    editor_show: "Mostrar",
    editor_show_name: "Nombre",
    editor_show_state: "Estado",
    editor_show_answer: "Tecla Contestar",
    editor_show_hang_up: "Tecla Colgar / Rechazar",
    editor_show_monitor: "Tecla Monitorizar",
    editor_show_talk: "Tecla Hablar",
    editor_show_ringer: "Tecla del timbre",
    editor_columns: "Columnas",
    editor_rows: "Filas",
    editor_auto: "Automático",
    door: "Puerta",
    door_numbered: "Puerta {door}",
  },
  fa: {
    description: "ایستگاه داخلی یک ایستگاه درب Hikvision: پاسخ دهید، صحبت کنید، درب را باز کنید.",
    no_station:
      "هنوز ایستگاه دربی وجود ندارد: یکی را در تنظیمات ← دستگاه‌ها و سرویس‌ها اضافه کنید.",
    visits: "بازدیدها",
    motion: "حرکت",
    monitor: "نظارت",
    stop_monitor: "توقف نظارت",
    live: "زنده",
    unregistered: "ایستگاه درب در Home Assistant ثبت نشده است: نمی‌تواند تماس بگیرد.",
    talk: "صحبت",
    talking: "در حال صحبت…",
    talk_https: "برای صحبت کردن باید Home Assistant از طریق HTTPS باز شده باشد.",
    talk_unsupported: "این مرورگر نمی‌تواند صدای میکروفون را بفرستد.",
    talk_denied: "به مرورگر اجازه استفاده از میکروفون داده نشد.",
    talk_failed: "ایستگاه درب بلندگوی خود را باز نکرد.",
    replaced: "شخص دیگری در حال صحبت با ایستگاه درب است.",
    device: "ایستگاه درب گفتگو را پایان داد.",
    unloaded: "یکپارچه‌سازی دوباره بارگذاری شد: دوباره صحبت کنید.",
    call_answered: "به یک تماس پاسخ داده شد: دوباره، از طریق تماس، صحبت کنید.",
    mute_ring: "بی‌صدا کردن زنگ",
    unmute_ring: "زنگ",
    tap_for_sound: "روی کارت ضربه بزنید تا مرورگر بتواند زنگ بزند.",
    tap_to_hear: "برای شنیدن صدای درب روی کارت ضربه بزنید.",
    editor_device: "ایستگاه درب",
    editor_talk_mode: "کلید صحبت",
    editor_mute_while_talking: "بی‌صدا کردن درب هنگام صحبت شما",
    answered_elsewhere:
      "روی دستگاه دیگری پاسخ داده شد: برای شنیدن و صحبت در اینجا هم «پاسخ» را بزنید.",
    talk_hold: "برای صحبت نگه دارید",
    talk_toggle: "برای صحبت فشار دهید، برای توقف دوباره فشار دهید",
    editor_video: "ویدیو هنگام زنگ و در تماس",
    editor_always_live: "همیشه زنده («نظارت» روشن در حالت آماده)",
    editor_behaviour: "رفتار",
    video_webcodecs: "رمزگشایی در مرورگر (سریع‌ترین شروع)",
    video_player: "پخش‌کننده دوربین (WebRTC یا HLS)",
    video_sip: "ویدیوی خود تماس (SIP)، پس از پاسخ",
    editor_shortcuts: "میان‌برها (چراغ‌ها، صحنه‌ها، درب‌های دیگر…)",
    editor_show: "نمایش",
    editor_show_name: "نام",
    editor_show_state: "وضعیت",
    editor_show_answer: "کلید «پاسخ»",
    editor_show_hang_up: "کلید «قطع تماس / رد کردن»",
    editor_show_monitor: "کلید «نظارت»",
    editor_show_talk: "کلید «صحبت»",
    editor_show_ringer: "کلید زنگ",
    editor_columns: "ستون‌ها",
    editor_rows: "ردیف‌ها",
    editor_auto: "خودکار",
    door: "درب",
    door_numbered: "درب {door}",
  },
  fi: {
    description: "Hikvision-ovikameran sisäyksikkö: vastaa, puhu, avaa ovi.",
    no_station: "Ovikameraa ei vielä ole: lisää se kohdassa Asetukset → Laitteet ja palvelut.",
    visits: "Käynnit",
    motion: "Liike",
    monitor: "Valvo",
    stop_monitor: "Lopeta valvonta",
    live: "Suora",
    unregistered: "Ovikamera ei ole rekisteröitynyt Home Assistantiin: se ei voi soittaa.",
    talk: "Puhu",
    talking: "Puhutaan…",
    talk_https: "Puhuminen vaatii, että Home Assistant on avattu HTTPS-yhteydellä.",
    talk_unsupported: "Tämä selain ei voi lähettää mikrofoninsa ääntä.",
    talk_denied: "Selain ei saanut lupaa käyttää mikrofonia.",
    talk_failed: "Ovikamera ei avannut kaiutintaan.",
    replaced: "Joku muu puhuu ovikameran kanssa.",
    device: "Ovikamera lopetti puheen.",
    unloaded: "Integraatio ladattiin uudelleen: puhu uudelleen.",
    call_answered: "Puheluun vastattiin: puhu uudelleen, puhelun kautta.",
    mute_ring: "Mykistä soittoääni",
    unmute_ring: "Soittoääni",
    tap_for_sound: "Napauta korttia, jotta selain voi soida.",
    tap_to_hear: "Napauta korttia kuullaksesi oven.",
    editor_device: "Ovikamera",
    editor_talk_mode: "Puhu-painike",
    editor_mute_while_talking: "Mykistä ovi puhuessasi",
    answered_elsewhere:
      "Vastattu toisella laitteella: paina Vastaa kuullaksesi ja puhuaksesi myös täällä.",
    talk_hold: "Pidä painettuna puhuaksesi",
    talk_toggle: "Paina puhuaksesi, paina uudelleen lopettaaksesi",
    editor_video: "Video soiton ja puhelun aikana",
    editor_always_live: "Aina suorana (Valvo päällä levossa)",
    editor_behaviour: "Toiminta",
    video_webcodecs: "Purettu selaimessa (nopein käynnistyä)",
    video_player: "Kameran soitin (WebRTC tai HLS)",
    video_sip: "Puhelun oma video (SIP), kun puheluun on vastattu",
    editor_shortcuts: "Pikavalinnat (valot, tilanteet, muut ovet…)",
    editor_show: "Näytä",
    editor_show_name: "Nimi",
    editor_show_state: "Tila",
    editor_show_answer: "Vastaa-painike",
    editor_show_hang_up: "Lopeta puhelu / Hylkää -painike",
    editor_show_monitor: "Valvo-painike",
    editor_show_talk: "Puhu-painike",
    editor_show_ringer: "Soittoäänen painike",
    editor_columns: "Sarakkeet",
    editor_rows: "Rivit",
    editor_auto: "Automaattinen",
    door: "Ovi",
    door_numbered: "Ovi {door}",
  },
  fr: {
    description:
      "Le moniteur intérieur d'une platine de rue Hikvision : répondre, parler, ouvrir la porte.",
    no_station:
      "Aucune platine de rue pour l'instant : ajoutez-en une dans Paramètres → Appareils et services.",
    visits: "Visites",
    motion: "Mouvement",
    monitor: "Surveiller",
    stop_monitor: "Arrêter",
    live: "En direct",
    unregistered:
      "La platine de rue n'est pas enregistrée auprès de Home Assistant : elle ne peut pas appeler.",
    talk: "Parler",
    talking: "En train de parler…",
    talk_https: "Pour parler, ouvrez Home Assistant en HTTPS.",
    talk_unsupported: "Ce navigateur ne peut pas envoyer son microphone.",
    talk_denied: "Le navigateur n'a pas été autorisé à utiliser le microphone.",
    talk_failed: "La platine de rue n'a pas ouvert son haut-parleur.",
    replaced: "Quelqu'un d'autre parle à la platine de rue.",
    device: "La platine de rue a mis fin à la conversation.",
    unloaded: "L'intégration a été rechargée : parlez à nouveau.",
    call_answered: "Un appel a été pris : parlez à nouveau, via l'appel.",
    mute_ring: "Couper la sonnerie",
    unmute_ring: "Sonnerie",
    tap_for_sound: "Touchez la carte pour que le navigateur puisse sonner.",
    tap_to_hear: "Touchez la carte pour entendre la porte.",
    editor_device: "Platine de rue",
    editor_talk_mode: "Touche Parler",
    editor_mute_while_talking: "Couper le son de la porte pendant que vous parlez",
    answered_elsewhere: "Pris sur un autre appareil : Répondre pour entendre et parler ici aussi.",
    talk_hold: "Maintenir pour parler",
    talk_toggle: "Appuyer pour parler, appuyer de nouveau pour arrêter",
    editor_video: "Vidéo pendant la sonnerie et l'appel",
    editor_always_live: "Toujours en direct (Surveiller actif au repos)",
    editor_behaviour: "Comportement",
    video_webcodecs: "Décodée dans le navigateur (démarrage le plus rapide)",
    video_player: "Lecteur de la caméra (WebRTC ou HLS)",
    video_sip: "La vidéo de l'appel lui-même (SIP), une fois répondu",
    editor_shortcuts: "Raccourcis (lumières, scènes, autres portes…)",
    editor_show: "Afficher",
    editor_show_name: "Nom",
    editor_show_state: "État",
    editor_show_answer: "Touche Répondre",
    editor_show_hang_up: "Touche Raccrocher / Refuser",
    editor_show_monitor: "Touche Surveiller",
    editor_show_talk: "Touche Parler",
    editor_show_ringer: "Touche de la sonnerie",
    editor_columns: "Colonnes",
    editor_rows: "Lignes",
    editor_auto: "Automatique",
    door: "Porte",
    door_numbered: "Porte {door}",
  },
  hi: {
    description: "Hikvision डोर स्टेशन का इनडोर स्टेशन: उत्तर दें, बात करें, दरवाज़ा खोलें।",
    no_station: "अभी कोई डोर स्टेशन नहीं है: सेटिंग्स → डिवाइस और सेवाएँ में एक जोड़ें।",
    visits: "विज़िट",
    motion: "गति",
    monitor: "मॉनिटर",
    stop_monitor: "मॉनिटरिंग रोकें",
    live: "लाइव",
    unregistered: "डोर स्टेशन Home Assistant में रजिस्टर नहीं है: वह कॉल नहीं कर सकता।",
    talk: "बोलें",
    talking: "बात हो रही है…",
    talk_https: "बात करने के लिए Home Assistant को HTTPS पर खोलना ज़रूरी है।",
    talk_unsupported: "यह ब्राउज़र अपना माइक्रोफ़ोन नहीं भेज सकता।",
    talk_denied: "ब्राउज़र को माइक्रोफ़ोन उपयोग करने की अनुमति नहीं मिली।",
    talk_failed: "डोर स्टेशन ने अपना स्पीकर नहीं खोला।",
    replaced: "कोई और डोर स्टेशन से बात कर रहा है।",
    device: "डोर स्टेशन ने बातचीत समाप्त कर दी।",
    unloaded: "इंटीग्रेशन फिर से लोड हुआ: फिर से बात करें।",
    call_answered: "एक कॉल का उत्तर दिया गया: कॉल के ज़रिए फिर से बात करें।",
    mute_ring: "रिंगर म्यूट करें",
    unmute_ring: "रिंग",
    tap_for_sound: "ब्राउज़र को बजने देने के लिए कार्ड पर टैप करें।",
    tap_to_hear: "दरवाज़े की आवाज़ सुनने के लिए कार्ड पर टैप करें।",
    editor_device: "डोर स्टेशन",
    editor_talk_mode: "बोलें कुंजी",
    editor_mute_while_talking: "आपके बोलते समय दरवाज़े को म्यूट करें",
    answered_elsewhere:
      "दूसरे डिवाइस पर उत्तर दिया गया: यहाँ भी सुनने और बात करने के लिए उत्तर दें दबाएँ।",
    talk_hold: "बोलने के लिए दबाकर रखें",
    talk_toggle: "बोलने के लिए दबाएँ, रोकने के लिए फिर से दबाएँ",
    editor_video: "रिंग के दौरान और कॉल में वीडियो",
    editor_always_live: "हमेशा लाइव (निष्क्रिय होने पर मॉनिटर चालू)",
    editor_behaviour: "व्यवहार",
    video_webcodecs: "ब्राउज़र में डिकोड (सबसे तेज़ शुरुआत)",
    video_player: "कैमरा प्लेयर (WebRTC या HLS)",
    video_sip: "कॉल का अपना वीडियो (SIP), उत्तर देने के बाद",
    editor_shortcuts: "शॉर्टकट (लाइटें, सीन, दूसरे दरवाज़े…)",
    editor_show: "दिखाएँ",
    editor_show_name: "नाम",
    editor_show_state: "स्थिति",
    editor_show_answer: "उत्तर दें कुंजी",
    editor_show_hang_up: "कॉल काटें / अस्वीकार करें कुंजी",
    editor_show_monitor: "मॉनिटर कुंजी",
    editor_show_talk: "बोलें कुंजी",
    editor_show_ringer: "रिंगर कुंजी",
    editor_columns: "कॉलम",
    editor_rows: "पंक्तियाँ",
    editor_auto: "स्वचालित",
    door: "दरवाज़ा",
    door_numbered: "दरवाज़ा {door}",
  },
  hu: {
    description: "Egy Hikvision kaputelefon beltéri egysége: hívás fogadása, beszéd, ajtónyitás.",
    no_station:
      "Még nincs kaputelefon: adjon hozzá egyet a Beállítások → Eszközök és szolgáltatások menüben.",
    visits: "Látogatások",
    motion: "Mozgás",
    monitor: "Figyelés",
    stop_monitor: "Figyelés leállítása",
    live: "Élő",
    unregistered: "A kaputelefon nincs regisztrálva a Home Assistantban: nem tud hívni.",
    talk: "Beszéd",
    talking: "Beszél…",
    talk_https: "A beszédhez a Home Assistantot HTTPS-en keresztül kell megnyitni.",
    talk_unsupported: "Ez a böngésző nem tudja továbbítani a mikrofont.",
    talk_denied: "A böngésző nem kapott engedélyt a mikrofon használatára.",
    talk_failed: "A kaputelefon nem kapcsolta be a hangszóróját.",
    replaced: "Valaki más beszél a kaputelefonnal.",
    device: "A kaputelefon befejezte a beszélgetést.",
    unloaded: "Az integráció újratöltődött: beszéljen újra.",
    call_answered: "Egy hívást fogadtak: beszéljen újra, a hívásban.",
    mute_ring: "Csengőhang némítása",
    unmute_ring: "Csengőhang",
    tap_for_sound: "Koppintson a kártyára, hogy a böngésző csengethessen.",
    tap_to_hear: "Koppintson a kártyára, hogy hallja az ajtót.",
    editor_device: "Kaputelefon",
    editor_talk_mode: "Beszéd gomb",
    editor_mute_while_talking: "Ajtó némítása, amíg beszél",
    answered_elsewhere:
      "Egy másik eszközön fogadták: a Fogadás gombbal itt is hallhat és beszélhet.",
    talk_hold: "Tartsa lenyomva a beszédhez",
    talk_toggle: "Nyomja meg a beszédhez, majd újra a befejezéshez",
    editor_video: "Videó csengetéskor és hívás közben",
    editor_always_live: "Mindig élő (Figyelés bekapcsolva nyugalomban)",
    editor_behaviour: "Működés",
    video_webcodecs: "Dekódolás a böngészőben (leggyorsabb indulás)",
    video_player: "Kameralejátszó (WebRTC vagy HLS)",
    video_sip: "A hívás saját videója (SIP), fogadás után",
    editor_shortcuts: "Gyorsgombok (lámpák, jelenetek, más ajtók…)",
    editor_show: "Megjelenítés",
    editor_show_name: "Név",
    editor_show_state: "Állapot",
    editor_show_answer: "Fogadás gomb",
    editor_show_hang_up: "Bontás / Elutasítás gomb",
    editor_show_monitor: "Figyelés gomb",
    editor_show_talk: "Beszéd gomb",
    editor_show_ringer: "Csengőhang gomb",
    editor_columns: "Oszlopok",
    editor_rows: "Sorok",
    editor_auto: "Automatikus",
    door: "Ajtó",
    door_numbered: "Ajtó {door}",
  },
  id: {
    description: "Stasiun dalam ruangan untuk stasiun pintu Hikvision: jawab, bicara, buka pintu.",
    no_station: "Belum ada stasiun pintu: tambahkan di Pengaturan → Perangkat & Layanan.",
    visits: "Kunjungan",
    motion: "Gerakan",
    monitor: "Pantau",
    stop_monitor: "Berhenti memantau",
    live: "Langsung",
    unregistered:
      "Stasiun pintu tidak terdaftar di Home Assistant: stasiun pintu tidak dapat memanggil.",
    talk: "Bicara",
    talking: "Berbicara…",
    talk_https: "Untuk berbicara, buka Home Assistant melalui HTTPS.",
    talk_unsupported: "Browser ini tidak dapat mengirim suara mikrofon.",
    talk_denied: "Browser tidak diizinkan memakai mikrofon.",
    talk_failed: "Stasiun pintu tidak menyalakan speakernya.",
    replaced: "Orang lain sedang berbicara dengan stasiun pintu.",
    device: "Stasiun pintu mengakhiri pembicaraan.",
    unloaded: "Integrasi dimuat ulang: bicara lagi.",
    call_answered: "Sebuah panggilan dijawab: bicara lagi, melalui panggilan.",
    mute_ring: "Bisukan dering",
    unmute_ring: "Dering",
    tap_for_sound: "Ketuk kartu agar browser dapat berdering.",
    tap_to_hear: "Ketuk kartu untuk mendengar pintu.",
    editor_device: "Stasiun pintu",
    editor_talk_mode: "Tombol Bicara",
    editor_mute_while_talking: "Bisukan pintu saat Anda berbicara",
    answered_elsewhere:
      "Dijawab di perangkat lain: tekan Jawab untuk mendengar dan berbicara di sini juga.",
    talk_hold: "Tahan untuk bicara",
    talk_toggle: "Tekan untuk bicara, tekan lagi untuk berhenti",
    editor_video: "Video saat berdering dan dalam panggilan",
    editor_always_live: "Selalu langsung (Pantau aktif saat siaga)",
    editor_behaviour: "Perilaku",
    video_webcodecs: "Didekode di browser (paling cepat dimulai)",
    video_player: "Pemutar kamera (WebRTC atau HLS)",
    video_sip: "Video panggilan itu sendiri (SIP), setelah dijawab",
    editor_shortcuts: "Pintasan (lampu, adegan, pintu lain…)",
    editor_show: "Tampilkan",
    editor_show_name: "Nama",
    editor_show_state: "Status",
    editor_show_answer: "Tombol Jawab",
    editor_show_hang_up: "Tombol Tutup panggilan / Tolak",
    editor_show_monitor: "Tombol Pantau",
    editor_show_talk: "Tombol Bicara",
    editor_show_ringer: "Tombol dering",
    editor_columns: "Kolom",
    editor_rows: "Baris",
    editor_auto: "Otomatis",
    door: "Pintu",
    door_numbered: "Pintu {door}",
  },
  it: {
    description: "Il posto interno di un citofono Hikvision: rispondi, parla, apri la porta.",
    no_station: "Ancora nessun citofono: aggiungine uno in Impostazioni → Dispositivi e servizi.",
    visits: "Visite",
    motion: "Movimento",
    monitor: "Monitora",
    stop_monitor: "Interrompi",
    live: "Dal vivo",
    unregistered: "Il citofono non è registrato in Home Assistant: non può chiamare.",
    talk: "Parla",
    talking: "Stai parlando…",
    talk_https: "Per parlare serve Home Assistant aperto in HTTPS.",
    talk_unsupported: "Questo browser non può inviare il microfono.",
    talk_denied: "Il browser non ha il permesso di usare il microfono.",
    talk_failed: "Il citofono non ha aperto il suo altoparlante.",
    replaced: "Qualcun altro sta parlando al citofono.",
    device: "Il citofono ha chiuso la conversazione.",
    unloaded: "L'integrazione è stata ricaricata: parla di nuovo.",
    call_answered: "Una chiamata è stata risposta: parla di nuovo, con la chiamata.",
    mute_ring: "Silenzia suoneria",
    unmute_ring: "Suoneria",
    tap_for_sound: "Tocca la scheda per far suonare il browser.",
    tap_to_hear: "Tocca la scheda per sentire la porta.",
    editor_device: "Citofono",
    editor_talk_mode: "Tasto Parla",
    editor_mute_while_talking: "Silenzia il citofono mentre parli",
    answered_elsewhere:
      "Risposto su un altro dispositivo: Rispondi per sentire e parlare anche qui.",
    talk_hold: "Tieni premuto per parlare",
    talk_toggle: "Premi per parlare, premi di nuovo per smettere",
    editor_video: "Video durante lo squillo e la chiamata",
    editor_always_live: "Sempre dal vivo (Monitora attivo a riposo)",
    editor_behaviour: "Comportamento",
    video_webcodecs: "Decodificato nel browser (parte prima)",
    video_player: "Lettore della telecamera (WebRTC o HLS)",
    video_sip: "Il video della chiamata stessa (SIP), dopo la risposta",
    editor_shortcuts: "Scorciatoie (luci, scene, altre porte…)",
    editor_show: "Mostra",
    editor_show_name: "Nome",
    editor_show_state: "Stato",
    editor_show_answer: "Tasto Rispondi",
    editor_show_hang_up: "Tasto Riaggancia / Rifiuta",
    editor_show_monitor: "Tasto Monitora",
    editor_show_talk: "Tasto Parla",
    editor_show_ringer: "Tasto della suoneria",
    editor_columns: "Colonne",
    editor_rows: "Righe",
    editor_auto: "Automatico",
    door: "Porta",
    door_numbered: "Porta {door}",
  },
  ja: {
    description: "Hikvision ドアステーションの室内機: 応答、通話、ドアの解錠。",
    no_station: "ドアステーションがまだありません。設定 → デバイスとサービス で追加してください。",
    visits: "来訪",
    motion: "動き",
    monitor: "モニター",
    stop_monitor: "モニター停止",
    live: "ライブ",
    unregistered: "ドアステーションが Home Assistant に登録されていないため、呼び出しできません。",
    talk: "話す",
    talking: "通話中…",
    talk_https: "話すには Home Assistant を HTTPS で開く必要があります。",
    talk_unsupported: "このブラウザーはマイクの音声を送信できません。",
    talk_denied: "ブラウザーにマイクの使用が許可されていません。",
    talk_failed: "ドアステーションがスピーカーを開きませんでした。",
    replaced: "別の人がドアステーションと話しています。",
    device: "ドアステーションが通話を終了しました。",
    unloaded: "統合が再読み込みされました。もう一度話してください。",
    call_answered: "通話に応答しました。通話の中でもう一度話してください。",
    mute_ring: "着信音をミュート",
    unmute_ring: "着信音",
    tap_for_sound: "カードをタップすると、ブラウザーで着信音が鳴るようになります。",
    tap_to_hear: "カードをタップすると、玄関の音が聞こえます。",
    editor_device: "ドアステーション",
    editor_talk_mode: "「話す」キー",
    editor_mute_while_talking: "話している間は玄関の音をミュート",
    answered_elsewhere: "別のデバイスで応答しました。応答を押すと、ここでも聞いて話せます。",
    talk_hold: "押している間だけ話す",
    talk_toggle: "押して話し、もう一度押して終了",
    editor_video: "呼び出し中と通話中の映像",
    editor_always_live: "常にライブ（待機中はモニターをオン）",
    editor_behaviour: "動作",
    video_webcodecs: "ブラウザーでデコード（開始が最速）",
    video_player: "カメラプレーヤー（WebRTC または HLS）",
    video_sip: "通話自体の映像（SIP）、応答後",
    editor_shortcuts: "ショートカット（照明、シーン、他のドア…）",
    editor_show: "表示",
    editor_show_name: "名前",
    editor_show_state: "状態",
    editor_show_answer: "応答キー",
    editor_show_hang_up: "終話/拒否キー",
    editor_show_monitor: "モニターキー",
    editor_show_talk: "「話す」キー",
    editor_show_ringer: "着信音キー",
    editor_columns: "列",
    editor_rows: "行",
    editor_auto: "自動",
    door: "ドア",
    door_numbered: "ドア{door}",
  },
  ko: {
    description: "Hikvision 도어 스테이션의 실내 스테이션: 응답, 통화, 문 열기.",
    no_station: "아직 도어 스테이션이 없습니다. 설정 → 기기 및 서비스에서 추가하세요.",
    visits: "방문",
    motion: "동작",
    monitor: "모니터",
    stop_monitor: "모니터 중지",
    live: "실시간",
    unregistered: "도어 스테이션이 Home Assistant에 등록되지 않아 호출할 수 없습니다.",
    talk: "말하기",
    talking: "말하는 중…",
    talk_https: "말하려면 Home Assistant를 HTTPS로 열어야 합니다.",
    talk_unsupported: "이 브라우저는 마이크 소리를 보낼 수 없습니다.",
    talk_denied: "브라우저에 마이크 사용 권한이 없습니다.",
    talk_failed: "도어 스테이션이 스피커를 열지 않았습니다.",
    replaced: "다른 사람이 도어 스테이션과 말하고 있습니다.",
    device: "도어 스테이션이 대화를 끝냈습니다.",
    unloaded: "통합 구성 요소가 다시 로드되었습니다. 다시 말하세요.",
    call_answered: "통화에 응답했습니다. 통화로 다시 말하세요.",
    mute_ring: "벨소리 음소거",
    unmute_ring: "벨소리",
    tap_for_sound: "카드를 탭하면 브라우저에서 벨이 울릴 수 있습니다.",
    tap_to_hear: "카드를 탭하면 현관 소리를 들을 수 있습니다.",
    editor_device: "도어 스테이션",
    editor_talk_mode: "말하기 키",
    editor_mute_while_talking: "말하는 동안 현관 소리 음소거",
    answered_elsewhere: "다른 기기에서 응답했습니다. 응답을 누르면 여기서도 듣고 말할 수 있습니다.",
    talk_hold: "누르고 있는 동안 말하기",
    talk_toggle: "눌러서 말하고, 다시 눌러서 멈추기",
    editor_video: "호출 중 및 통화 중 영상",
    editor_always_live: "항상 실시간 (대기 중 모니터 켜짐)",
    editor_behaviour: "동작",
    video_webcodecs: "브라우저에서 디코딩(가장 빠른 시작)",
    video_player: "카메라 플레이어(WebRTC 또는 HLS)",
    video_sip: "통화 자체 영상(SIP), 응답 후",
    editor_shortcuts: "바로 가기(조명, 장면, 다른 문…)",
    editor_show: "표시",
    editor_show_name: "이름",
    editor_show_state: "상태",
    editor_show_answer: "응답 키",
    editor_show_hang_up: "끊기/거절 키",
    editor_show_monitor: "모니터 키",
    editor_show_talk: "말하기 키",
    editor_show_ringer: "벨소리 키",
    editor_columns: "열",
    editor_rows: "행",
    editor_auto: "자동",
    door: "문",
    door_numbered: "문 {door}",
  },
  nb: {
    description: "Innendørsstasjonen for en Hikvision-dørstasjon: svar, snakk, åpne døren.",
    no_station: "Ingen dørstasjon ennå: legg til en under Innstillinger → Enheter og tjenester.",
    visits: "Besøk",
    motion: "Bevegelse",
    monitor: "Overvåk",
    stop_monitor: "Stopp overvåking",
    live: "Direkte",
    unregistered: "Dørstasjonen er ikke registrert hos Home Assistant: den kan ikke ringe.",
    talk: "Snakk",
    talking: "Snakker…",
    talk_https: "For å snakke må Home Assistant være åpnet over HTTPS.",
    talk_unsupported: "Denne nettleseren kan ikke sende mikrofonen sin.",
    talk_denied: "Nettleseren fikk ikke lov til å bruke mikrofonen.",
    talk_failed: "Dørstasjonen åpnet ikke høyttaleren sin.",
    replaced: "Noen andre snakker med dørstasjonen.",
    device: "Dørstasjonen avsluttet samtalen.",
    unloaded: "Integrasjonen ble lastet inn på nytt: snakk igjen.",
    call_answered: "En samtale ble besvart: snakk igjen, i samtalen.",
    mute_ring: "Demp ringingen",
    unmute_ring: "Ringing",
    tap_for_sound: "Trykk på kortet for å la nettleseren ringe.",
    tap_to_hear: "Trykk på kortet for å høre døren.",
    editor_device: "Dørstasjon",
    editor_talk_mode: "Snakk-knappen",
    editor_mute_while_talking: "Demp døren mens du snakker",
    answered_elsewhere: "Besvart på en annen enhet: trykk Svar for å høre og snakke her også.",
    talk_hold: "Hold inne for å snakke",
    talk_toggle: "Trykk for å snakke, trykk igjen for å stoppe",
    editor_video: "Video når det ringer og under samtaler",
    editor_always_live: "Alltid direkte (Overvåk på i hvile)",
    editor_behaviour: "Oppførsel",
    video_webcodecs: "Dekodet i nettleseren (raskest å starte)",
    video_player: "Kameraets avspiller (WebRTC eller HLS)",
    video_sip: "Samtalens egen video (SIP), når den er besvart",
    editor_shortcuts: "Snarveier (lys, scener, andre dører…)",
    editor_show: "Vis",
    editor_show_name: "Navn",
    editor_show_state: "Tilstand",
    editor_show_answer: "Svar-knappen",
    editor_show_hang_up: "Legg på / Avvis-knappen",
    editor_show_monitor: "Overvåk-knappen",
    editor_show_talk: "Snakk-knappen",
    editor_show_ringer: "Knappen for ringelyd",
    editor_columns: "Kolonner",
    editor_rows: "Rader",
    editor_auto: "Automatisk",
    door: "Dør",
    door_numbered: "Dør {door}",
  },
  nl: {
    description: "De binnenpost van een Hikvision-deurstation: opnemen, spreken, de deur openen.",
    no_station: "Nog geen deurstation: voeg er een toe via Instellingen → Apparaten en diensten.",
    visits: "Bezoeken",
    motion: "Beweging",
    monitor: "Meekijken",
    stop_monitor: "Stoppen",
    live: "Live",
    unregistered: "Het deurstation is niet geregistreerd bij Home Assistant: het kan niet bellen.",
    talk: "Spreken",
    talking: "Je spreekt…",
    talk_https: "Spreken kan alleen als Home Assistant via HTTPS is geopend.",
    talk_unsupported: "Deze browser kan zijn microfoon niet doorsturen.",
    talk_denied: "De browser mocht de microfoon niet gebruiken.",
    talk_failed: "Het deurstation heeft zijn luidspreker niet geopend.",
    replaced: "Iemand anders spreekt met het deurstation.",
    device: "Het deurstation heeft het gesprek beëindigd.",
    unloaded: "De integratie is opnieuw geladen: spreek opnieuw.",
    call_answered: "Een oproep is opgenomen: spreek opnieuw, via de oproep.",
    mute_ring: "Beltoon dempen",
    unmute_ring: "Beltoon",
    tap_for_sound: "Tik op de kaart zodat de browser mag overgaan.",
    tap_to_hear: "Tik op de kaart om de deur te horen.",
    editor_device: "Deurstation",
    editor_talk_mode: "Toets Spreken",
    editor_mute_while_talking: "De deur dempen terwijl je spreekt",
    answered_elsewhere:
      "Opgenomen op een ander apparaat: Opnemen om ook hier te horen en te spreken.",
    talk_hold: "Ingedrukt houden om te spreken",
    talk_toggle: "Druk om te spreken, druk nogmaals om te stoppen",
    editor_video: "Video tijdens het overgaan en in een oproep",
    editor_always_live: "Altijd live (Meekijken aan in rust)",
    editor_behaviour: "Gedrag",
    video_webcodecs: "Gedecodeerd in de browser (start het snelst)",
    video_player: "Cameraspeler (WebRTC of HLS)",
    video_sip: "De eigen video van de oproep (SIP), na het opnemen",
    editor_shortcuts: "Snelkoppelingen (lampen, scènes, andere deuren…)",
    editor_show: "Tonen",
    editor_show_name: "Naam",
    editor_show_state: "Status",
    editor_show_answer: "Toets Opnemen",
    editor_show_hang_up: "Toets Ophangen / Weigeren",
    editor_show_monitor: "Toets Meekijken",
    editor_show_talk: "Toets Spreken",
    editor_show_ringer: "Beltoontoets",
    editor_columns: "Kolommen",
    editor_rows: "Rijen",
    editor_auto: "Automatisch",
    door: "Deur",
    door_numbered: "Deur {door}",
  },
  pl: {
    description:
      "Stacja wewnętrzna dla stacji drzwiowej Hikvision: odbierz, porozmawiaj, otwórz drzwi.",
    no_station: "Brak stacji drzwiowych: dodaj ją w Ustawienia → Urządzenia oraz usługi.",
    visits: "Wizyty",
    motion: "Ruch",
    monitor: "Podgląd",
    stop_monitor: "Zatrzymaj podgląd",
    live: "Na żywo",
    unregistered: "Stacja drzwiowa nie jest zarejestrowana w Home Assistant: nie może dzwonić.",
    talk: "Mów",
    talking: "Rozmowa…",
    talk_https: "Rozmowa wymaga otwarcia Home Assistant przez HTTPS.",
    talk_unsupported: "Ta przeglądarka nie może przesyłać dźwięku z mikrofonu.",
    talk_denied: "Przeglądarka nie ma zgody na użycie mikrofonu.",
    talk_failed: "Stacja drzwiowa nie włączyła głośnika.",
    replaced: "Ktoś inny rozmawia ze stacją drzwiową.",
    device: "Stacja drzwiowa zakończyła rozmowę.",
    unloaded: "Integracja została przeładowana: zacznij mówić ponownie.",
    call_answered: "Połączenie zostało odebrane: mów ponownie, już w ramach połączenia.",
    mute_ring: "Wycisz dzwonek",
    unmute_ring: "Dzwonek",
    tap_for_sound: "Dotknij karty, aby przeglądarka mogła dzwonić.",
    tap_to_hear: "Dotknij karty, aby słyszeć drzwi.",
    editor_device: "Stacja drzwiowa",
    editor_talk_mode: "Przycisk Mów",
    editor_mute_while_talking: "Wyciszaj drzwi, gdy mówisz",
    answered_elsewhere:
      "Odebrano na innym urządzeniu: naciśnij Odbierz, aby słyszeć i mówić także tutaj.",
    talk_hold: "Przytrzymaj, aby mówić",
    talk_toggle: "Naciśnij, aby mówić, i ponownie, aby skończyć",
    editor_video: "Wideo podczas dzwonienia i rozmowy",
    editor_always_live: "Zawsze na żywo (Podgląd włączony w spoczynku)",
    editor_behaviour: "Działanie",
    video_webcodecs: "Dekodowane w przeglądarce (startuje najszybciej)",
    video_player: "Odtwarzacz kamery (WebRTC lub HLS)",
    video_sip: "Wideo samego połączenia (SIP) po odebraniu",
    editor_shortcuts: "Skróty (światła, sceny, inne drzwi…)",
    editor_show: "Pokaż",
    editor_show_name: "Nazwa",
    editor_show_state: "Stan",
    editor_show_answer: "Przycisk Odbierz",
    editor_show_hang_up: "Przycisk Rozłącz / Odrzuć",
    editor_show_monitor: "Przycisk Podgląd",
    editor_show_talk: "Przycisk Mów",
    editor_show_ringer: "Przycisk dzwonka",
    editor_columns: "Kolumny",
    editor_rows: "Wiersze",
    editor_auto: "Automatycznie",
    door: "Drzwi",
    door_numbered: "Drzwi {door}",
  },
  pt: {
    description:
      "O monitor interior de uma estação de porta Hikvision: atender, falar, abrir a porta.",
    no_station:
      "Ainda não há nenhuma estação de porta: adicione uma em Configuração → Dispositivos & serviços.",
    visits: "Visitas",
    motion: "Movimento",
    monitor: "Monitorizar",
    stop_monitor: "Parar",
    live: "Em direto",
    unregistered: "A estação de porta não está registada no Home Assistant: não consegue chamar.",
    talk: "Falar",
    talking: "A falar…",
    talk_https: "Para falar, abra o Home Assistant por HTTPS.",
    talk_unsupported: "Este navegador não consegue enviar o microfone.",
    talk_denied: "O navegador não tem permissão para usar o microfone.",
    talk_failed: "A estação de porta não abriu o altifalante.",
    replaced: "Outra pessoa está a falar com a estação de porta.",
    device: "A estação de porta terminou a conversa.",
    unloaded: "A integração foi recarregada: fale de novo.",
    call_answered: "Uma chamada foi atendida: fale de novo, pela chamada.",
    mute_ring: "Silenciar campainha",
    unmute_ring: "Campainha",
    tap_for_sound: "Toque no cartão para o navegador poder tocar.",
    tap_to_hear: "Toque no cartão para ouvir a porta.",
    editor_device: "Estação de porta",
    editor_talk_mode: "Tecla Falar",
    editor_mute_while_talking: "Silenciar a porta enquanto fala",
    answered_elsewhere: "Atendida noutro dispositivo: Atender para ouvir e falar também aqui.",
    talk_hold: "Manter premido para falar",
    talk_toggle: "Premir para falar, premir de novo para parar",
    editor_video: "Vídeo a tocar e em chamada",
    editor_always_live: "Sempre em direto (Monitorizar ligado em repouso)",
    editor_behaviour: "Comportamento",
    video_webcodecs: "Descodificado no navegador (arranca mais depressa)",
    video_player: "Leitor da câmara (WebRTC ou HLS)",
    video_sip: "O vídeo da própria chamada (SIP), depois de atender",
    editor_shortcuts: "Atalhos (luzes, cenas, outras portas…)",
    editor_show: "Mostrar",
    editor_show_name: "Nome",
    editor_show_state: "Estado",
    editor_show_answer: "Tecla Atender",
    editor_show_hang_up: "Tecla Desligar / Recusar",
    editor_show_monitor: "Tecla Monitorizar",
    editor_show_talk: "Tecla Falar",
    editor_show_ringer: "Tecla da campainha",
    editor_columns: "Colunas",
    editor_rows: "Linhas",
    editor_auto: "Automático",
    door: "Porta",
    door_numbered: "Porta {door}",
  },
  "pt-BR": {
    description: "O monitor interno de um porteiro Hikvision: atender, falar, abrir a porta.",
    no_station: "Nenhum porteiro ainda: adicione um em Configurações → Dispositivos e serviços.",
    visits: "Visitas",
    motion: "Movimento",
    monitor: "Monitorar",
    stop_monitor: "Parar",
    live: "Ao vivo",
    unregistered: "O porteiro não está registrado no Home Assistant: ele não consegue chamar.",
    talk: "Falar",
    talking: "Falando…",
    talk_https: "Para falar, abra o Home Assistant por HTTPS.",
    talk_unsupported: "Este navegador não consegue enviar o microfone.",
    talk_denied: "O navegador não tem permissão para usar o microfone.",
    talk_failed: "O porteiro não abriu o alto-falante.",
    replaced: "Outra pessoa está falando com o porteiro.",
    device: "O porteiro encerrou a fala.",
    unloaded: "A integração foi recarregada: fale de novo.",
    call_answered: "Uma chamada foi atendida: fale de novo, pela chamada.",
    mute_ring: "Silenciar campainha",
    unmute_ring: "Campainha",
    tap_for_sound: "Toque no card para o navegador poder tocar.",
    tap_to_hear: "Toque no card para ouvir a porta.",
    editor_device: "Porteiro",
    editor_talk_mode: "Tecla Falar",
    editor_mute_while_talking: "Silenciar o porteiro enquanto você fala",
    answered_elsewhere: "Atendida em outro aparelho: Atender para ouvir e falar aqui também.",
    talk_hold: "Segurar para falar",
    talk_toggle: "Apertar para falar, apertar de novo para parar",
    editor_video: "Vídeo tocando e na chamada",
    editor_always_live: "Sempre ao vivo (Monitorar ligado em repouso)",
    editor_behaviour: "Comportamento",
    video_webcodecs: "Decodificado no navegador (começa mais rápido)",
    video_player: "Player da câmera (WebRTC ou HLS)",
    video_sip: "O vídeo da própria chamada (SIP), depois de atender",
    editor_shortcuts: "Atalhos (luzes, cenas, outras portas…)",
    editor_show: "Mostrar",
    editor_show_name: "Nome",
    editor_show_state: "Estado",
    editor_show_answer: "Tecla Atender",
    editor_show_hang_up: "Tecla Desligar / Recusar",
    editor_show_monitor: "Tecla Monitorar",
    editor_show_talk: "Tecla Falar",
    editor_show_ringer: "Tecla da campainha",
    editor_columns: "Colunas",
    editor_rows: "Linhas",
    editor_auto: "Automático",
    door: "Porta",
    door_numbered: "Porta {door}",
  },
  ro: {
    description: "Postul interior al unui interfon Hikvision: răspundeți, vorbiți, deschideți ușa.",
    no_station: "Încă niciun interfon: adăugați unul în Configurare → Dispozitive și servicii.",
    visits: "Vizite",
    motion: "Mișcare",
    monitor: "Monitorizare",
    stop_monitor: "Opriți monitorizarea",
    live: "Live",
    unregistered: "Interfonul nu este înregistrat la Home Assistant: nu poate apela.",
    talk: "Vorbește",
    talking: "Vorbiți…",
    talk_https: "Pentru a vorbi, Home Assistant trebuie deschis prin HTTPS.",
    talk_unsupported: "Acest browser nu poate trimite microfonul.",
    talk_denied: "Browserul nu are permisiunea de a folosi microfonul.",
    talk_failed: "Interfonul nu și-a pornit difuzorul.",
    replaced: "Altcineva vorbește la interfon.",
    device: "Interfonul a încheiat convorbirea.",
    unloaded: "Integrarea a fost reîncărcată: vorbiți din nou.",
    call_answered: "S-a răspuns la un apel: vorbiți din nou, prin apel.",
    mute_ring: "Dezactivați soneria",
    unmute_ring: "Sonerie",
    tap_for_sound: "Atingeți cardul ca browserul să poată suna.",
    tap_to_hear: "Atingeți cardul ca să auziți ușa.",
    editor_device: "Interfon",
    editor_talk_mode: "Tasta Vorbește",
    editor_mute_while_talking: "Opriți sunetul ușii cât vorbiți",
    answered_elsewhere: "Preluat pe alt dispozitiv: Răspunde ca să auziți și să vorbiți și aici.",
    talk_hold: "Țineți apăsat pentru a vorbi",
    talk_toggle: "Apăsați pentru a vorbi, apăsați din nou pentru a opri",
    editor_video: "Video când sună și în timpul apelului",
    editor_always_live: "Mereu live (Monitorizare pornită în repaus)",
    editor_behaviour: "Comportament",
    video_webcodecs: "Decodat în browser (pornește cel mai repede)",
    video_player: "Playerul camerei (WebRTC sau HLS)",
    video_sip: "Video-ul propriu al apelului (SIP), după răspuns",
    editor_shortcuts: "Scurtături (lumini, scene, alte uși…)",
    editor_show: "Afișează",
    editor_show_name: "Nume",
    editor_show_state: "Stare",
    editor_show_answer: "Tasta Răspunde",
    editor_show_hang_up: "Tasta Închide / Respinge",
    editor_show_monitor: "Tasta Monitorizare",
    editor_show_talk: "Tasta Vorbește",
    editor_show_ringer: "Tasta soneriei",
    editor_columns: "Coloane",
    editor_rows: "Rânduri",
    editor_auto: "Automat",
    door: "Ușă",
    door_numbered: "Ușa {door}",
  },
  ru: {
    description: "Монитор для вызывной панели Hikvision: ответить, поговорить, открыть дверь.",
    no_station:
      "Вызывных панелей пока нет: добавьте панель в разделе Настройки → Устройства и службы.",
    visits: "Посещения",
    motion: "Движение",
    monitor: "Просмотр",
    stop_monitor: "Остановить просмотр",
    live: "Прямой эфир",
    unregistered: "Вызывная панель не зарегистрирована в Home Assistant: она не может звонить.",
    talk: "Говорить",
    talking: "Разговор…",
    talk_https: "Чтобы говорить, откройте Home Assistant по HTTPS.",
    talk_unsupported: "Этот браузер не может передавать звук с микрофона.",
    talk_denied: "Браузеру не разрешено использовать микрофон.",
    talk_failed: "Вызывная панель не включила динамик.",
    replaced: "С вызывной панелью говорит кто-то другой.",
    device: "Вызывная панель завершила разговор.",
    unloaded: "Интеграция перезагружена: начните говорить снова.",
    call_answered: "На вызов ответили: говорите снова, уже в рамках вызова.",
    mute_ring: "Выключить звонок",
    unmute_ring: "Звонок",
    tap_for_sound: "Коснитесь карточки, чтобы браузер мог звонить.",
    tap_to_hear: "Коснитесь карточки, чтобы слышать дверь.",
    editor_device: "Вызывная панель",
    editor_talk_mode: "Кнопка «Говорить»",
    editor_mute_while_talking: "Отключать звук двери, пока вы говорите",
    answered_elsewhere:
      "Ответили на другом устройстве: нажмите «Ответить», чтобы слышать и говорить и здесь.",
    talk_hold: "Удерживайте, чтобы говорить",
    talk_toggle: "Нажмите, чтобы говорить, и ещё раз, чтобы закончить",
    editor_video: "Видео во время звонка и разговора",
    editor_always_live: "Всегда в прямом эфире («Просмотр» включён в режиме ожидания)",
    editor_behaviour: "Поведение",
    video_webcodecs: "Декодирование в браузере (запускается быстрее всего)",
    video_player: "Плеер камеры (WebRTC или HLS)",
    video_sip: "Видео самого вызова (SIP) после ответа",
    editor_shortcuts: "Ярлыки (свет, сцены, другие двери…)",
    editor_show: "Показывать",
    editor_show_name: "Имя",
    editor_show_state: "Состояние",
    editor_show_answer: "Кнопка «Ответить»",
    editor_show_hang_up: "Кнопка «Завершить вызов / Отклонить»",
    editor_show_monitor: "Кнопка «Просмотр»",
    editor_show_talk: "Кнопка «Говорить»",
    editor_show_ringer: "Кнопка звонка",
    editor_columns: "Столбцы",
    editor_rows: "Строки",
    editor_auto: "Автоматически",
    door: "Дверь",
    door_numbered: "Дверь {door}",
  },
  sv: {
    description: "Inomhusstationen för en Hikvision-dörrstation: svara, prata, öppna dörren.",
    no_station: "Ingen dörrstation än: lägg till en under Inställningar → Enheter och tjänster.",
    visits: "Besök",
    motion: "Rörelse",
    monitor: "Övervaka",
    stop_monitor: "Sluta övervaka",
    live: "Live",
    unregistered: "Dörrstationen är inte registrerad hos Home Assistant: den kan inte ringa.",
    talk: "Prata",
    talking: "Pratar…",
    talk_https: "För att prata måste Home Assistant vara öppnat via HTTPS.",
    talk_unsupported: "Den här webbläsaren kan inte skicka sin mikrofon.",
    talk_denied: "Webbläsaren fick inte använda mikrofonen.",
    talk_failed: "Dörrstationen öppnade inte sin högtalare.",
    replaced: "Någon annan pratar med dörrstationen.",
    device: "Dörrstationen avslutade samtalet.",
    unloaded: "Integrationen laddades om: prata igen.",
    call_answered: "Ett samtal besvarades: prata igen, i samtalet.",
    mute_ring: "Tysta ringsignalen",
    unmute_ring: "Ringsignal",
    tap_for_sound: "Tryck på kortet så att webbläsaren kan ringa.",
    tap_to_hear: "Tryck på kortet för att höra dörren.",
    editor_device: "Dörrstation",
    editor_talk_mode: "Knappen Prata",
    editor_mute_while_talking: "Tysta dörren medan du pratar",
    answered_elsewhere:
      "Besvarat på en annan enhet: tryck på Svara för att höra och prata även här.",
    talk_hold: "Håll in för att prata",
    talk_toggle: "Tryck för att prata, tryck igen för att sluta",
    editor_video: "Video när det ringer och under samtal",
    editor_always_live: "Alltid live (Övervaka på i viloläge)",
    editor_behaviour: "Beteende",
    video_webcodecs: "Avkodad i webbläsaren (startar snabbast)",
    video_player: "Kamerans spelare (WebRTC eller HLS)",
    video_sip: "Samtalets egen video (SIP), när det har besvarats",
    editor_shortcuts: "Genvägar (lampor, scener, andra dörrar…)",
    editor_show: "Visa",
    editor_show_name: "Namn",
    editor_show_state: "Tillstånd",
    editor_show_answer: "Knappen Svara",
    editor_show_hang_up: "Knappen Lägg på / Avvisa",
    editor_show_monitor: "Knappen Övervaka",
    editor_show_talk: "Knappen Prata",
    editor_show_ringer: "Ringsignalknappen",
    editor_columns: "Kolumner",
    editor_rows: "Rader",
    editor_auto: "Automatiskt",
    door: "Dörr",
    door_numbered: "Dörr {door}",
  },
  tr: {
    description: "Bir Hikvision kapı istasyonunun iç ünitesi: yanıtlayın, konuşun, kapıyı açın.",
    no_station:
      "Henüz kapı istasyonu yok: Ayarlar → Cihazlar ve hizmetler bölümünden bir tane ekleyin.",
    visits: "Ziyaretler",
    motion: "Hareket",
    monitor: "İzle",
    stop_monitor: "İzlemeyi durdur",
    live: "Canlı",
    unregistered: "Kapı istasyonu Home Assistant'a kayıtlı değil: arama yapamaz.",
    talk: "Konuş",
    talking: "Konuşuluyor…",
    talk_https: "Konuşmak için Home Assistant'ın HTTPS üzerinden açılmış olması gerekir.",
    talk_unsupported: "Bu tarayıcı mikrofon sesini gönderemiyor.",
    talk_denied: "Tarayıcının mikrofonu kullanmasına izin verilmedi.",
    talk_failed: "Kapı istasyonu hoparlörünü açmadı.",
    replaced: "Kapı istasyonuyla başka biri konuşuyor.",
    device: "Kapı istasyonu konuşmayı sonlandırdı.",
    unloaded: "Entegrasyon yeniden yüklendi: yeniden konuşun.",
    call_answered: "Bir çağrı yanıtlandı: çağrı üzerinden yeniden konuşun.",
    mute_ring: "Zili sustur",
    unmute_ring: "Zil",
    tap_for_sound: "Tarayıcının çalabilmesi için karta dokunun.",
    tap_to_hear: "Kapıyı duymak için karta dokunun.",
    editor_device: "Kapı istasyonu",
    editor_talk_mode: "Konuş tuşu",
    editor_mute_while_talking: "Siz konuşurken kapının sesini kapat",
    answered_elsewhere:
      "Başka bir cihazda yanıtlandı: burada da duymak ve konuşmak için Yanıtla'ya basın.",
    talk_hold: "Konuşmak için basılı tutun",
    talk_toggle: "Konuşmak için basın, durdurmak için yeniden basın",
    editor_video: "Çalarken ve çağrı sırasında video",
    editor_always_live: "Her zaman canlı (Beklemedeyken İzle açık)",
    editor_behaviour: "Davranış",
    video_webcodecs: "Tarayıcıda çözülür (en hızlı başlayan)",
    video_player: "Kamera oynatıcısı (WebRTC veya HLS)",
    video_sip: "Çağrının kendi videosu (SIP), yanıtlandıktan sonra",
    editor_shortcuts: "Kısayollar (ışıklar, sahneler, diğer kapılar…)",
    editor_show: "Göster",
    editor_show_name: "Ad",
    editor_show_state: "Durum",
    editor_show_answer: "Yanıtla tuşu",
    editor_show_hang_up: "Kapat / Reddet tuşu",
    editor_show_monitor: "İzle tuşu",
    editor_show_talk: "Konuş tuşu",
    editor_show_ringer: "Zil tuşu",
    editor_columns: "Sütunlar",
    editor_rows: "Satırlar",
    editor_auto: "Otomatik",
    door: "Kapı",
    door_numbered: "Kapı {door}",
  },
  uk: {
    description: "Монітор для викличної панелі Hikvision: відповісти, поговорити, відчинити двері.",
    no_station:
      "Викличних панелей поки немає: додайте панель у розділі Налаштування → Пристрої та сервіси.",
    visits: "Відвідування",
    motion: "Рух",
    monitor: "Перегляд",
    stop_monitor: "Зупинити перегляд",
    live: "Наживо",
    unregistered: "Викличну панель не зареєстровано в Home Assistant: вона не може дзвонити.",
    talk: "Говорити",
    talking: "Розмова…",
    talk_https: "Щоб говорити, відкрийте Home Assistant через HTTPS.",
    talk_unsupported: "Цей браузер не може передавати звук із мікрофона.",
    talk_denied: "Браузеру не дозволено використовувати мікрофон.",
    talk_failed: "Виклична панель не увімкнула динамік.",
    replaced: "З викличною панеллю говорить хтось інший.",
    device: "Виклична панель завершила розмову.",
    unloaded: "Інтеграцію перезавантажено: почніть говорити знову.",
    call_answered: "На виклик відповіли: говоріть знову, уже в межах виклику.",
    mute_ring: "Вимкнути дзвінок",
    unmute_ring: "Дзвінок",
    tap_for_sound: "Торкніться картки, щоб браузер міг дзвонити.",
    tap_to_hear: "Торкніться картки, щоб чути двері.",
    editor_device: "Виклична панель",
    editor_talk_mode: "Кнопка «Говорити»",
    editor_mute_while_talking: "Вимикати звук дверей, поки ви говорите",
    answered_elsewhere:
      "Відповіли на іншому пристрої: натисніть «Відповісти», щоб чути й говорити і тут.",
    talk_hold: "Утримуйте, щоб говорити",
    talk_toggle: "Натисніть, щоб говорити, і ще раз, щоб закінчити",
    editor_video: "Відео під час дзвінка й розмови",
    editor_always_live: "Завжди наживо («Перегляд» увімкнено в режимі очікування)",
    editor_behaviour: "Поведінка",
    video_webcodecs: "Декодування в браузері (запускається найшвидше)",
    video_player: "Програвач камери (WebRTC або HLS)",
    video_sip: "Відео самого виклику (SIP) після відповіді",
    editor_shortcuts: "Ярлики (світло, сцени, інші двері…)",
    editor_show: "Показувати",
    editor_show_name: "Ім'я",
    editor_show_state: "Стан",
    editor_show_answer: "Кнопка «Відповісти»",
    editor_show_hang_up: "Кнопка «Завершити виклик / Відхилити»",
    editor_show_monitor: "Кнопка «Перегляд»",
    editor_show_talk: "Кнопка «Говорити»",
    editor_show_ringer: "Кнопка дзвінка",
    editor_columns: "Стовпці",
    editor_rows: "Рядки",
    editor_auto: "Автоматично",
    door: "Двері",
    door_numbered: "Двері {door}",
  },
  ur: {
    description: "Hikvision ڈور اسٹیشن کا انڈور اسٹیشن: جواب دیں، بات کریں، دروازہ کھولیں۔",
    no_station: "ابھی کوئی ڈور اسٹیشن نہیں: ترتیبات ← آلات اور خدمات میں ایک شامل کریں۔",
    visits: "آمد",
    motion: "حرکت",
    monitor: "مانیٹر",
    stop_monitor: "مانیٹرنگ بند کریں",
    live: "لائیو",
    unregistered: "ڈور اسٹیشن Home Assistant کے ساتھ رجسٹرڈ نہیں ہے: یہ کال نہیں کر سکتا۔",
    talk: "بات کریں",
    talking: "بات ہو رہی ہے…",
    talk_https: "بات کرنے کے لیے Home Assistant کا HTTPS پر کھلا ہونا ضروری ہے۔",
    talk_unsupported: "یہ براؤزر اپنا مائیکروفون نہیں بھیج سکتا۔",
    talk_denied: "براؤزر کو مائیکروفون استعمال کرنے کی اجازت نہیں ملی۔",
    talk_failed: "ڈور اسٹیشن نے اپنا اسپیکر نہیں کھولا۔",
    replaced: "کوئی اور ڈور اسٹیشن سے بات کر رہا ہے۔",
    device: "ڈور اسٹیشن نے بات چیت ختم کر دی۔",
    unloaded: "انٹیگریشن دوبارہ لوڈ ہوئی: دوبارہ بات کریں۔",
    call_answered: "ایک کال کا جواب دیا گیا: کال کے ساتھ دوبارہ بات کریں۔",
    mute_ring: "گھنٹی خاموش کریں",
    unmute_ring: "گھنٹی",
    tap_for_sound: "براؤزر کو گھنٹی بجانے دینے کے لیے کارڈ پر ٹیپ کریں۔",
    tap_to_hear: "دروازے کی آواز سننے کے لیے کارڈ پر ٹیپ کریں۔",
    editor_device: "ڈور اسٹیشن",
    editor_talk_mode: "بات کریں بٹن",
    editor_mute_while_talking: "آپ کے بولتے وقت دروازے کی آواز بند کریں",
    answered_elsewhere:
      "دوسرے آلے پر جواب دیا گیا: یہاں بھی سننے اور بات کرنے کے لیے «جواب دیں» دبائیں۔",
    talk_hold: "بات کرنے کے لیے دبائے رکھیں",
    talk_toggle: "بات کرنے کے لیے دبائیں، بند کرنے کے لیے دوبارہ دبائیں",
    editor_video: "گھنٹی اور کال کے دوران ویڈیو",
    editor_always_live: "ہمیشہ لائیو (انتظار میں «مانیٹر» آن)",
    editor_behaviour: "رویہ",
    video_webcodecs: "براؤزر میں ڈی کوڈ (سب سے تیز آغاز)",
    video_player: "کیمرا پلیئر (WebRTC یا HLS)",
    video_sip: "کال کی اپنی ویڈیو (SIP)، جواب دینے کے بعد",
    editor_shortcuts: "شارٹ کٹس (لائٹس، مناظر، دوسرے دروازے…)",
    editor_show: "دکھائیں",
    editor_show_name: "نام",
    editor_show_state: "حالت",
    editor_show_answer: "«جواب دیں» بٹن",
    editor_show_hang_up: "«کال ختم کریں / مسترد کریں» بٹن",
    editor_show_monitor: "«مانیٹر» بٹن",
    editor_show_talk: "«بات کریں» بٹن",
    editor_show_ringer: "گھنٹی کا بٹن",
    editor_columns: "کالم",
    editor_rows: "قطاریں",
    editor_auto: "خودکار",
    door: "دروازہ",
    door_numbered: "دروازہ {door}",
  },
  vi: {
    description: "Màn hình trong nhà cho trạm cửa Hikvision: trả lời, đàm thoại, mở cửa.",
    no_station: "Chưa có trạm cửa nào: hãy thêm trong Cài đặt → Thiết bị & dịch vụ.",
    visits: "Lượt khách",
    motion: "Chuyển động",
    monitor: "Giám sát",
    stop_monitor: "Dừng giám sát",
    live: "Trực tiếp",
    unregistered: "Trạm cửa chưa đăng ký với Home Assistant: nó không thể gọi.",
    talk: "Nói",
    talking: "Đang nói…",
    talk_https: "Để đàm thoại, hãy mở Home Assistant qua HTTPS.",
    talk_unsupported: "Trình duyệt này không thể gửi âm thanh micrô.",
    talk_denied: "Trình duyệt không được phép dùng micrô.",
    talk_failed: "Trạm cửa không bật loa.",
    replaced: "Có người khác đang nói chuyện với trạm cửa.",
    device: "Trạm cửa đã kết thúc đàm thoại.",
    unloaded: "Tích hợp đã được tải lại: hãy nói lại.",
    call_answered: "Một cuộc gọi đã được trả lời: hãy nói lại, qua cuộc gọi.",
    mute_ring: "Tắt chuông",
    unmute_ring: "Bật chuông",
    tap_for_sound: "Chạm vào thẻ để trình duyệt có thể đổ chuông.",
    tap_to_hear: "Chạm vào thẻ để nghe âm thanh ở cửa.",
    editor_device: "Trạm cửa",
    editor_talk_mode: "Phím Nói",
    editor_mute_while_talking: "Tắt tiếng cửa khi bạn nói",
    answered_elsewhere: "Đã trả lời trên thiết bị khác: nhấn Trả lời để nghe và nói ở đây.",
    talk_hold: "Giữ để nói",
    talk_toggle: "Nhấn để nói, nhấn lần nữa để dừng",
    editor_video: "Video khi đổ chuông và trong cuộc gọi",
    editor_always_live: "Luôn trực tiếp (Giám sát bật khi rảnh)",
    editor_behaviour: "Hành vi",
    video_webcodecs: "Giải mã trong trình duyệt (khởi động nhanh nhất)",
    video_player: "Trình phát camera (WebRTC hoặc HLS)",
    video_sip: "Video riêng của cuộc gọi (SIP), sau khi trả lời",
    editor_shortcuts: "Phím tắt (đèn, cảnh, cửa khác…)",
    editor_show: "Hiển thị",
    editor_show_name: "Tên",
    editor_show_state: "Trạng thái",
    editor_show_answer: "Phím Trả lời",
    editor_show_hang_up: "Phím Gác máy / Từ chối",
    editor_show_monitor: "Phím Giám sát",
    editor_show_talk: "Phím Nói",
    editor_show_ringer: "Phím chuông",
    editor_columns: "Cột",
    editor_rows: "Hàng",
    editor_auto: "Tự động",
    door: "Cửa",
    door_numbered: "Cửa {door}",
  },
  "zh-Hans": {
    description: "海康威视门口机的室内机：接听、通话、开门。",
    no_station: "还没有门口机：请在 设置 → 设备与服务 中添加。",
    visits: "来访",
    motion: "移动",
    monitor: "监视",
    stop_monitor: "停止监视",
    live: "实时",
    unregistered: "门口机未注册到 Home Assistant：它无法呼叫。",
    talk: "通话",
    talking: "通话中…",
    talk_https: "需要通过 HTTPS 打开 Home Assistant 才能对讲。",
    talk_unsupported: "此浏览器无法发送麦克风声音。",
    talk_denied: "浏览器未获准使用麦克风。",
    talk_failed: "门口机没有打开扬声器。",
    replaced: "其他人正在与门口机对讲。",
    device: "门口机结束了对讲。",
    unloaded: "集成已重新加载：请重新开始对讲。",
    call_answered: "通话已接听：请在通话中重新开始对讲。",
    mute_ring: "铃声静音",
    unmute_ring: "响铃",
    tap_for_sound: "点击卡片，让浏览器可以响铃。",
    tap_to_hear: "点击卡片，收听门口声音。",
    editor_device: "门口机",
    editor_talk_mode: "通话键",
    editor_mute_while_talking: "说话时将门口静音",
    answered_elsewhere: "已在其他设备上接听：点击“接听”也可在此收听和通话。",
    talk_hold: "按住说话",
    talk_toggle: "按一下开始说话，再按一下停止",
    editor_video: "响铃和通话时的视频",
    editor_always_live: "始终实时（空闲时开启监视）",
    editor_behaviour: "行为",
    video_webcodecs: "在浏览器中解码（启动最快）",
    video_player: "摄像机播放器（WebRTC 或 HLS）",
    video_sip: "通话自带的视频（SIP），接听后显示",
    editor_shortcuts: "快捷方式（灯光、场景、其他门…）",
    editor_show: "显示",
    editor_show_name: "名称",
    editor_show_state: "状态",
    editor_show_answer: "“接听”键",
    editor_show_hang_up: "“挂断/拒接”键",
    editor_show_monitor: "“监视”键",
    editor_show_talk: "“通话”键",
    editor_show_ringer: "铃声键",
    editor_columns: "列",
    editor_rows: "行",
    editor_auto: "自动",
    door: "门",
    door_numbered: "门 {door}",
  },
};

/**
 * Return the texts in a language, or in English when there are none in it.
 *
 * @param {string | undefined} language e.g. "pt-BR", "it-IT"
 * @returns {typeof TEXTS.en}
 */
export function textsIn(language) {
  const languages = /** @type {Record<string, typeof TEXTS.en>} */ (TEXTS);
  if (!language) return TEXTS.en;
  return languages[language] ?? languages[language.split("-")[0]] ?? TEXTS.en;
}

/**
 * Return the path of the view of a door station, from its name ("Front door" →
 * "front-door"), unique among the paths already taken.
 *
 * @param {string} name
 * @param {Set<string>} taken The paths of the other views; this one is added to them.
 */
export function viewPath(name, taken) {
  const base =
    name
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "") || "door-station";
  let path = base;
  for (let number = 2; taken.has(path); number += 1) path = `${base}-${number}`;
  taken.add(path);
  return path;
}

/**
 * Return the card of a chart of the visits or the motion: its image, the width of its
 * section.
 *
 * @param {string} entity
 */
export function chartPicture(entity) {
  return {
    type: "picture-entity",
    entity,
    show_name: false,
    show_state: false,
    grid_options: { columns: 12 },
  };
}

/**
 * Return what the counters (of the visits, or of the motion) counted each day, from
 * their statistics: a bar a day, the counters stacked in their colours. The legend
 * names each counter without its device's name, which the section's heading says.
 *
 * @param {{ entity: string, color: string }[]} counters
 * @param {number} [days] The days shown, today the last: the period of the options.
 */
export function dailyStatistics(counters, days = STATISTICS_DAYS) {
  return {
    type: "statistics-graph",
    entities: counters.map((counter) => ({ ...counter, name: { type: "entity" } })),
    period: "day",
    stat_types: ["change"],
    chart_type: "bar-stack",
    days_to_show: days,
    grid_options: { columns: 12 },
  };
}

/**
 * Return the section of what a door station keeps (its visits, or its motion): its
 * clock and its days, from its counters; none without any of them.
 *
 * @param {Station} station
 * @param {string} heading
 * @param {string[]} chartKeys
 * @param {Record<string, string>} counterColors The colour of each counter, by key.
 * @param {number} [days] The days of the counters, as the clocks' (the options').
 */
export function historySections(station, heading, chartKeys, counterColors, days) {
  const charts = chartKeys.map((key) => station.entities[key]).filter(Boolean);
  const counters = Object.entries(counterColors)
    .filter(([key]) => station.entities[key])
    .map(([key, color]) => ({ entity: station.entities[key], color }));
  if (!charts.length && !counters.length) return [];
  return [
    {
      type: "grid",
      cards: [
        { type: "heading", heading },
        ...charts.map(chartPicture),
        ...(counters.length ? [dailyStatistics(counters, days)] : []),
      ],
    },
  ];
}

/**
 * Return what the door station sees now and whether it is reached, as tiles two a row;
 * none without any of it.
 *
 * @param {Station} station
 */
export function glanceCards(station) {
  return GLANCE.map((key) => station.entities[key])
    .filter(Boolean)
    .map((entity) => ({ type: "tile", entity, name: { type: "entity" } }));
}

/**
 * The narrowest column of a sections view, in px: its `--column-min-width`
 * (hui-sections-view.ts).
 */
const COLUMN_MIN_WIDTH = 320;

/**
 * The space between the columns of a sections view, and at its edges, in px: its
 * `--column-gap` (hui-sections-view.ts).
 */
const VIEW_GAP = 32;

/**
 * The width of the sidebar of Home Assistant by its state, in px (home-assistant-main.ts):
 * open, collapsed to its icons, hidden.
 */
const SIDEBAR_WIDTHS = { docked: 256, auto: 56, always_hidden: 0 };

/**
 * Return the width of the sidebar of the user, as the dashboard is generated: none in kiosk
 * mode. Below 871 px the sidebar is a drawer, but so narrow a screen has fewer columns than
 * any query of the dashboard asks.
 *
 * @param {Hass} hass
 */
function sidebarWidth(hass) {
  if (hass.kioskMode) return 0;
  return SIDEBAR_WIDTHS[hass.dockedSidebar ?? "docked"] ?? SIDEBAR_WIDTHS.docked;
}

/**
 * Return the media query of the screens on which a sections view has a number of columns,
 * as Home Assistant counts them: the width of the view, without the sidebar, less its
 * edges, plus a gap, by the narrowest column plus a gap.
 *
 * @param {Hass} hass
 * @param {number} columns
 */
export function screenFor(hass, columns) {
  const width = columns * (COLUMN_MIN_WIDTH + VIEW_GAP) + VIEW_GAP + sidebarWidth(hass);
  return `(min-width: ${width}px)`;
}

/**
 * The most columns of the view of a door station: the card, what it sees now, its motion and
 * its visits, in a row on a wide screen.
 */
const MAX_VIEW_COLUMNS = 4;

/**
 * The most columns of the view on a touch screen: three, as the dashboards of Home Assistant
 * (its home, areas and energy strategies). A tablet zoomed out would have four otherwise: an
 * iPad Air at 75 %, 1180 / 0.75 = 1573 px wide in landscape.
 */
const TOUCH_MAX_COLUMNS = 3;

/**
 * The media query of a screen whose main pointer is a finger, as on a tablet or a phone; a
 * computer has a mouse or a touchpad.
 */
const TOUCH_SCREEN = "(pointer: coarse)";

/**
 * Return whether the dashboard is generated on a touch screen: the strategy runs in the browser
 * of the user, each time the page loads. None in Node.
 */
export function onTouchScreen() {
  return globalThis.matchMedia?.(TOUCH_SCREEN).matches ?? false;
}

/**
 * Return the sections of the card and of what the door station sees now: beside the card
 * where every section of the view fits in a row, under it elsewhere, so that the motion
 * and the visits take the other columns rather than one of them a row of its own (three
 * columns on a tablet: the card and the tiles, the motion, the visits).
 *
 * @param {Hass} hass
 * @param {object} card The card of the door station.
 * @param {object[]} glance The tiles of what it sees now.
 * @param {number} following The sections after them: its motion and its visits.
 * @param {number} maxColumns The most columns of the view.
 */
function cardSections(hass, card, glance, following, maxColumns) {
  if (!glance.length) return [{ type: "grid", cards: [card] }];
  const inRow = 2 + following;
  if (inRow > maxColumns) return [{ type: "grid", cards: [card, ...glance] }];
  const wide = screenFor(hass, inRow);
  const narrow = [{ condition: "screen", media_query: `not all and ${wide}` }];
  return [
    {
      type: "grid",
      cards: [card, ...glance.map((tile) => ({ ...tile, visibility: narrow }))],
    },
    {
      type: "grid",
      cards: glance,
      visibility: [{ condition: "screen", media_query: wide }],
    },
  ];
}

/**
 * Return the view of a door station: the card and what it sees now beside it (or under
 * it), then its motion and its visits; on a phone, one under the other.
 * Its tab shows its name: a tab with an icon shows the icon alone.
 *
 * @param {Station} station
 * @param {Hass} hass
 * @param {string} [path] The path of the view; from the name of the door station by default.
 * @param {number} [days] The days of the history: the period of its options.
 */
export function stationView(
  station,
  hass,
  path = viewPath(station.name, new Set()),
  days = STATISTICS_DAYS,
) {
  const texts = textsIn(hass.language);
  const maxColumns = onTouchScreen() ? TOUCH_MAX_COLUMNS : MAX_VIEW_COLUMNS;
  const card = { type: `custom:${CARD}`, device_id: station.device_id };
  const glance = glanceCards(station);
  const history = [
    ...historySections(station, texts.motion, MOTION_CHARTS, MOTION_COUNTERS, days),
    ...historySections(station, texts.visits, CHARTS, COUNTERS, days),
  ];
  return {
    title: station.name,
    path,
    type: "sections",
    max_columns: maxColumns,
    sections: [...cardSections(hass, card, glance, history.length, maxColumns), ...history],
  };
}

/**
 * Return the days the history of each door station covers, by config entry: the
 * period of its options; the default where they cannot be read.
 *
 * @param {Hass} hass
 * @param {Station[]} stations
 * @returns {Promise<Record<string, number>>}
 */
export async function historyDays(hass, stations) {
  /** @type {Record<string, number>} */
  const days = {};
  if (!hass.callWS) return days;
  for (const station of stations) {
    if (!station.entry_id) continue;
    try {
      const options = await hass.callWS({
        type: `${PLATFORM}/dashboard_options`,
        entry_id: station.entry_id,
      });
      if (Number.isInteger(options?.chart_days)) days[station.entry_id] = options.chart_days;
    } catch {
      // A door station not loaded: its default
    }
  }
  return days;
}

/**
 * Return the dashboard: a view for each door station.
 *
 * @param {Hass} hass
 * @param {Record<string, number>} [days] The days of each one's history, by config entry.
 */
export function generateDashboard(hass, days = {}) {
  const stations = findStations(hass);
  if (!stations.length) {
    const texts = textsIn(hass.language);
    return { views: [{ cards: [{ type: "markdown", content: texts.no_station }] }] };
  }
  const taken = new Set();
  return {
    views: stations.map((station) =>
      stationView(
        station,
        hass,
        viewPath(station.name, taken),
        days[station.entry_id ?? ""] ?? STATISTICS_DAYS,
      ),
    ),
  };
}

if (typeof customElements !== "undefined") {
  /** The dashboard: `strategy: { type: custom:hikvision-indoor-station }`. */
  class IndoorStationDashboardStrategy extends HTMLElement {
    static registryDependencies = ["entities", "devices"];

    static noEditor = true;

    /** @param {object} _config @param {Hass} hass */
    static async generate(_config, hass) {
      const withNames = await withTexts(hass);
      return generateDashboard(withNames, await historyDays(hass, findStations(hass)));
    }

    static getCreateSuggestions() {
      return dashboardSuggestion();
    }
  }

  /** A view of one door station: `strategy: { type: ..., device_id }`. */
  class IndoorStationViewStrategy extends HTMLElement {
    static registryDependencies = ["entities", "devices"];

    /** @param {{ device_id?: string }} config @param {Hass} hass */
    static async generate(config, hass) {
      const station = stationOf(findStations(hass), config);
      if (!station) return generateDashboard(hass).views[0];
      const days = await historyDays(hass, [station]);
      return stationView(
        station,
        await withTexts(hass),
        undefined,
        days[station.entry_id ?? ""] ?? STATISTICS_DAYS,
      );
    }
  }

  /** @param {string} tag @param {CustomElementConstructor} strategy */
  const define = (tag, strategy) => customElements.get(tag) || customElements.define(tag, strategy);
  define(`ll-strategy-dashboard-${STRATEGY}`, IndoorStationDashboardStrategy);
  define(`ll-strategy-view-${STRATEGY}`, IndoorStationViewStrategy);

  // Listed in the Add dashboard dialog
  const strategies = /** @type {any} */ (window).customStrategies ?? [];
  /** @type {any} */ (window).customStrategies = strategies;
  if (!strategies.some((/** @type {{ type: string }} */ item) => item.type === STRATEGY)) {
    strategies.push({
      type: STRATEGY,
      strategyType: "dashboard",
      name: "Hikvision Virtual Indoor Station",
      description: textsIn(document.documentElement.lang || navigator.language).description,
      documentationURL:
        "https://github.com/webysther/ha-hikvision-virtual-indoor-station#dashboard-and-card",
    });
  }
}
