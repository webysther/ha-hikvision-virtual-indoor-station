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
  "missed_visits",
  "visits_by_hour",
  "visits_by_day",
  "motion_events",
  "motion_by_hour",
  "motion_by_day",
];

/** The charts of the visits (image entities), in the order they are shown. */
export const CHARTS = ["visits_by_hour", "visits_by_day"];

/** The counters of the visits, whose statistics show the visits of each week. */
export const COUNTERS = ["visits", "missed_visits"];

/** The charts of the motion (image entities), in the order they are shown. */
export const MOTION_CHARTS = ["motion_by_hour", "motion_by_day"];

/** The counter of the motion, whose statistics show the motion of each week. */
export const MOTION_COUNTERS = ["motion_events"];

/** The statistics of the visits and of the motion cover a quarter: 13 weeks. */
export const STATISTICS_DAYS = 13 * 7;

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
 * }} Hass The part of the `hass` object of the frontend these modules read.
 * @typedef {{
 *   device_id: string,
 *   entry_id: string | null,
 *   name: string,
 *   camera: string | null,
 *   entities: Record<string, string>,
 *   screen: Screen | null,
 * }} Station A door station: its device, its config entry, its camera, its
 *   entities by translation key, and its touch screen.
 * @typedef {{
 *   name: string,
 *   picture: string | null,
 *   image: string | null,
 * }} Screen The touch screen of a door station, a device through the door station's:
 *   the select of the picture it shows, and that picture.
 */

/** The translation key of the touch screen's picture shown: a select, and an image. */
export const SCREEN_PICTURE = "screen_picture";

/**
 * Return the door stations of the integration, sorted by name.
 *
 * @param {Hass} hass
 * @returns {Station[]}
 */
export function findStations(hass) {
  /** @type {Map<string, Station>} */
  const stations = new Map();
  /** @type {Map<string, Screen>} The touch screens, by the device they are through. */
  const screens = new Map();
  for (const entry of Object.values(hass.entities ?? {})) {
    if (entry.platform !== PLATFORM || !entry.device_id) continue;
    const device = hass.devices?.[entry.device_id];
    if (!device) continue;
    // A device through another (the touch screen) is a part of its door station
    if (device.via_device_id) {
      let screen = screens.get(device.via_device_id);
      if (!screen) {
        screen = {
          name: device.name_by_user || device.name || device.id,
          picture: null,
          image: null,
        };
        screens.set(device.via_device_id, screen);
      }
      if (entry.translation_key === SCREEN_PICTURE) {
        if (entry.entity_id.startsWith("select.")) screen.picture = entry.entity_id;
        if (entry.entity_id.startsWith("image.")) screen.image = entry.entity_id;
      }
      continue;
    }
    let station = stations.get(device.id);
    if (!station) {
      station = {
        device_id: device.id,
        entry_id: device.primary_config_entry ?? device.config_entries?.[0] ?? null,
        name: device.name_by_user || device.name || device.id,
        camera: null,
        entities: {},
        screen: null,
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
  for (const [device, screen] of screens) {
    const station = stations.get(device);
    if (station && (screen.picture || screen.image)) station.screen = screen;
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
    activity: "Activity",
    visits: "Visits",
    motion: "Motion",
    monitor: "Monitor",
    stop_monitor: "Stop monitoring",
    live: "Live",
    unregistered: "The door station is not registered with Home Assistant: it cannot call.",
    talk: "Push to talk",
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
    editor_talk_mode: "Push-to-talk",
    editor_mute_while_talking: "Mute the door while you talk",
    answered_elsewhere: "Answered on another device: Answer to hear and talk here too.",
    talk_hold: "Hold to talk",
    talk_toggle: "Press to talk, press again to stop",
    editor_video: "Video while ringing and in a call",
    video_webcodecs: "Decoded in the browser (fastest to start)",
    video_player: "Camera player (WebRTC or HLS)",
    video_sip: "The call's own video (SIP), once answered",
    editor_shortcuts: "Shortcuts (lights, scenes, other doors…)",
    editor_show_name: "Show name",
    editor_show_state: "Show state",
    editor_show_monitor: "Show the Monitor key",
    editor_show_talk: "Show the Push to talk key",
    editor_show_ringer: "Show the ringer key",
    editor_columns: "Columns",
    editor_rows: "Rows",
    editor_auto: "Automatic",
  },
  it: {
    description: "Il posto interno di un citofono Hikvision: rispondi, parla, apri la porta.",
    no_station: "Ancora nessun citofono: aggiungine uno in Impostazioni → Dispositivi e servizi.",
    activity: "Attività",
    visits: "Visite",
    motion: "Movimento",
    monitor: "Monitora",
    stop_monitor: "Interrompi",
    live: "Dal vivo",
    unregistered: "Il citofono non è registrato in Home Assistant: non può chiamare.",
    talk: "Premi per parlare",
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
    editor_talk_mode: "Premi per parlare",
    editor_mute_while_talking: "Silenzia il citofono mentre parli",
    answered_elsewhere:
      "Risposto su un altro dispositivo: Rispondi per sentire e parlare anche qui.",
    talk_hold: "Tieni premuto per parlare",
    talk_toggle: "Premi per parlare, premi di nuovo per smettere",
    editor_video: "Video durante lo squillo e la chiamata",
    video_webcodecs: "Decodificato nel browser (parte prima)",
    video_player: "Lettore della telecamera (WebRTC o HLS)",
    video_sip: "Il video della chiamata stessa (SIP), dopo la risposta",
    editor_shortcuts: "Scorciatoie (luci, scene, altre porte…)",
    editor_show_name: "Mostra il nome",
    editor_show_state: "Mostra lo stato",
    editor_show_monitor: "Mostra il tasto Monitora",
    editor_show_talk: "Mostra il tasto Premi per parlare",
    editor_show_ringer: "Mostra il tasto della suoneria",
    editor_columns: "Colonne",
    editor_rows: "Righe",
    editor_auto: "Automatico",
  },
  "pt-BR": {
    description: "O monitor interno de um porteiro Hikvision: atender, falar, abrir a porta.",
    no_station: "Nenhum porteiro ainda: adicione um em Configurações → Dispositivos e serviços.",
    activity: "Atividade",
    visits: "Visitas",
    motion: "Movimento",
    monitor: "Monitorar",
    stop_monitor: "Parar",
    live: "Ao vivo",
    unregistered: "O porteiro não está registrado no Home Assistant: ele não consegue chamar.",
    talk: "Aperte para falar",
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
    editor_talk_mode: "Apertar para falar",
    editor_mute_while_talking: "Silenciar o porteiro enquanto você fala",
    answered_elsewhere: "Atendida em outro aparelho: Atender para ouvir e falar aqui também.",
    talk_hold: "Segurar para falar",
    talk_toggle: "Apertar para falar, apertar de novo para parar",
    editor_video: "Vídeo tocando e na chamada",
    video_webcodecs: "Decodificado no navegador (começa mais rápido)",
    video_player: "Player da câmera (WebRTC ou HLS)",
    video_sip: "O vídeo da própria chamada (SIP), depois de atender",
    editor_shortcuts: "Atalhos (luzes, cenas, outras portas…)",
    editor_show_name: "Mostrar nome",
    editor_show_state: "Mostrar estado",
    editor_show_monitor: "Mostrar a tecla Monitorar",
    editor_show_talk: "Mostrar a tecla Aperte para falar",
    editor_show_ringer: "Mostrar a tecla da campainha",
    editor_columns: "Colunas",
    editor_rows: "Linhas",
    editor_auto: "Automático",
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
 * Return what the counters (of the visits, or of the motion) counted each week of the
 * last quarter, from their statistics.
 *
 * @param {string[]} entities
 */
export function weeklyStatistics(entities) {
  return {
    type: "statistics-graph",
    entities,
    period: "week",
    stat_types: ["change"],
    chart_type: "bar",
    days_to_show: STATISTICS_DAYS,
    grid_options: { columns: 12 },
  };
}

/**
 * Return the section of what a door station keeps (its visits, or its motion): its
 * charts and the weeks of its counters; none without any of them.
 *
 * @param {Station} station
 * @param {string} heading
 * @param {string[]} chartKeys
 * @param {string[]} counterKeys
 */
export function historySections(station, heading, chartKeys, counterKeys) {
  const charts = chartKeys.map((key) => station.entities[key]).filter(Boolean);
  const counters = counterKeys.map((key) => station.entities[key]).filter(Boolean);
  if (!charts.length && !counters.length) return [];
  return [
    {
      type: "grid",
      cards: [
        { type: "heading", heading },
        ...charts.map(chartPicture),
        ...(counters.length ? [weeklyStatistics(counters)] : []),
      ],
    },
  ];
}

/**
 * Return the section of a touch screen: the picture it shows, while Home Assistant has
 * it (it keeps only the pictures it added), and the select that chooses it.
 *
 * @param {Screen} screen
 */
export function screenSection(screen) {
  return {
    type: "grid",
    cards: [
      { type: "heading", heading: screen.name },
      ...(screen.image
        ? [
            {
              type: "conditional",
              conditions: [{ condition: "state", entity: screen.image, state_not: "unavailable" }],
              card: { ...chartPicture(screen.image) },
            },
          ]
        : []),
      ...(screen.picture
        ? [{ type: "tile", entity: screen.picture, grid_options: { columns: 12 } }]
        : []),
    ],
  };
}

/**
 * Return the view of a door station: the card, its activity, its visits, its motion
 * and its touch screen. Its tab shows its name: a tab with an icon shows the icon alone.
 *
 * @param {Station} station
 * @param {Hass} hass
 * @param {string} [path] The path of the view; from the name of the door station by default.
 */
export function stationView(station, hass, path = viewPath(station.name, new Set())) {
  const texts = textsIn(hass.language);
  const activity = ["doorbell", "call", "sip_registered"]
    .map((key) => station.entities[key])
    .filter(Boolean);
  return {
    title: station.name,
    path,
    type: "sections",
    max_columns: 3,
    sections: [
      { type: "grid", cards: [{ type: `custom:${CARD}`, device_id: station.device_id }] },
      {
        type: "grid",
        cards: [
          { type: "heading", heading: texts.activity },
          { type: "logbook", target: { entity_id: activity }, hours_to_show: 48 },
        ],
      },
      ...historySections(station, texts.visits, CHARTS, COUNTERS),
      ...historySections(station, texts.motion, MOTION_CHARTS, MOTION_COUNTERS),
      ...(station.screen ? [screenSection(station.screen)] : []),
    ],
  };
}

/**
 * Return the dashboard: a view for each door station.
 *
 * @param {Hass} hass
 */
export function generateDashboard(hass) {
  const stations = findStations(hass);
  if (!stations.length) {
    const texts = textsIn(hass.language);
    return { views: [{ cards: [{ type: "markdown", content: texts.no_station }] }] };
  }
  const taken = new Set();
  return {
    views: stations.map((station) => stationView(station, hass, viewPath(station.name, taken))),
  };
}

if (typeof customElements !== "undefined") {
  /** The dashboard: `strategy: { type: custom:hikvision-indoor-station }`. */
  class IndoorStationDashboardStrategy extends HTMLElement {
    static registryDependencies = ["entities", "devices"];

    static noEditor = true;

    /** @param {object} _config @param {Hass} hass */
    static async generate(_config, hass) {
      return generateDashboard(await withTexts(hass));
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
      return station
        ? stationView(station, await withTexts(hass))
        : generateDashboard(hass).views[0];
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
