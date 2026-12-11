// Tests of the indoor station dashboard: node --test tests/frontend
import assert from "node:assert/strict";
import { describe, it } from "node:test";

import {
  CARD,
  DASHBOARD_ICON,
  TEXTS,
  dashboardSuggestion,
  findStations,
  generateDashboard,
  glanceCards,
  historyDays,
  stationOf,
  textsIn,
  translated,
  viewPath,
  withTexts,
} from "../../custom_components/hikvision_virtual_indoor_station/frontend/hikvision-indoor-station-dashboard.js";
import { SCREEN, STATIONS, homeAssistant, withScreen } from "./fixtures.mjs";

describe("findStations", () => {
  it("finds each door station with its entry, camera and entities, by name", () => {
    const stations = findStations(homeAssistant(["front", "back"]));
    assert.deepEqual(
      stations.map((station) => station.name),
      ["Back gate", "Front door"],
    );
    const front = stations[1];
    assert.equal(front.device_id, STATIONS.front.device);
    assert.equal(front.entry_id, STATIONS.front.entry);
    // The camera of the main stream, not the sub stream the user enabled
    assert.equal(front.camera, STATIONS.front.camera);
    assert.equal(front.entities.call, STATIONS.front.entities.call);
    assert.equal(front.entities.answer, STATIONS.front.entities.answer);
    // The doors come from the door station itself, not from its buttons
    assert.equal(front.entities.open_door, undefined);
  });

  it("ignores the entities of other integrations, even on the same device", () => {
    const [front] = findStations(homeAssistant(["front"]));
    assert.equal(front.entities.call, STATIONS.front.entities.call);
    assert.equal(findStations(homeAssistant([])).length, 0);
  });

  it("keeps the touch screen out: it is a part of its door station, not one", () => {
    const stations = findStations(withScreen(homeAssistant(["front", "back"])));
    assert.deepEqual(
      stations.map((station) => station.name),
      ["Back gate", "Front door"],
    );
    assert.equal(stations[1].entities[SCREEN.picture], undefined);
  });

  it("prefers the name the user gave the device", () => {
    const hass = homeAssistant(["front"]);
    hass.devices[STATIONS.front.device].name_by_user = "Entrance";
    assert.equal(findStations(hass)[0].name, "Entrance");
  });
});

describe("stationOf", () => {
  const stations = findStations(homeAssistant(["front", "back"]));

  it("returns the door station of the device, or the first one", () => {
    assert.equal(stationOf(stations, { device_id: STATIONS.front.device })?.name, "Front door");
    assert.equal(stationOf(stations, {})?.name, "Back gate");
    assert.equal(stationOf(stations, { device_id: "gone" }), undefined);
  });
});

describe("texts", () => {
  it("are in the language of the user, its base language, or English", () => {
    assert.equal(textsIn("pt-BR").visits, "Visitas");
    assert.equal(textsIn("it-IT").visits, "Visite");
    assert.equal(textsIn("de-CH").visits, "Besuche");
    assert.equal(textsIn("tlh").visits, "Visits");
    assert.equal(textsIn(undefined).visits, "Visits");
  });

  it("exist in every language", () => {
    for (const [language, texts] of Object.entries(TEXTS)) {
      assert.deepEqual(Object.keys(texts).sort(), Object.keys(TEXTS.en).sort(), language);
    }
  });

  it("of the entities come from the integration", async () => {
    const hass = homeAssistant(["front"], {
      "component.hikvision_virtual_indoor_station.entity.button.answer.name": "Atender",
    });
    assert.equal(translated(hass, "entity.button.answer.name"), "Atender");
    assert.equal(translated(hass, "entity.button.reject.name"), undefined);
    // Loaded for the integration when the frontend can
    const loaded = await withTexts({
      ...hass,
      loadBackendTranslation: async (category, integration) => (key) =>
        `${category}:${integration}:${key}`,
    });
    assert.equal(loaded.localize("k"), "entity:hikvision_virtual_indoor_station:k");
    assert.equal(await withTexts(hass), hass);
  });
});

describe("dashboardSuggestion", () => {
  it("is a title that fits the sidebar and the icon", () => {
    assert.deepEqual(dashboardSuggestion(), {
      title: "Hikvision Intercom",
      icon: DASHBOARD_ICON,
    });
  });
});

describe("viewPath", () => {
  it("comes from the name, without accents, unique among the views", () => {
    const taken = new Set();
    assert.equal(viewPath("Portão da Frente", taken), "portao-da-frente");
    assert.equal(viewPath("Portão da frente!", taken), "portao-da-frente-2");
    assert.equal(viewPath("***", taken), "door-station");
  });
});

describe("generateDashboard", () => {
  it("has a view for each door station: the card, what it sees now, its motion and its visits", () => {
    const { views } = generateDashboard(homeAssistant(["front", "back"]));
    assert.deepEqual(
      views.map((view) => view.title),
      ["Back gate", "Front door"],
    );
    assert.deepEqual(
      views.map((view) => view.path),
      ["back-gate", "front-door"],
    );
    const [card, glance, motion, visits] = views[1].sections;
    assert.deepEqual(card.cards[0], { type: `custom:${CARD}`, device_id: STATIONS.front.device });
    assert.equal(glance.cards[0].type, "tile");
    assert.equal(motion.cards[0].heading, "Motion");
    assert.equal(visits.cards[0].heading, "Visits");
    assert.equal(views[1].sections.length, 4);
    // Four columns on a wide screen: the card, what it sees now, the motion, the visits
    assert.equal(views[1].max_columns, 4);
  });

  it("has three columns at most on a touch screen, as the dashboards of Home Assistant", (t) => {
    globalThis.matchMedia = (query) => ({ matches: query === "(pointer: coarse)" });
    t.after(() => delete globalThis.matchMedia);

    const { views } = generateDashboard(homeAssistant(["front", "back"]));

    assert.equal(views[1].max_columns, 3);
    // What the door station sees now under its card: the motion and the visits beside,
    // rather than the visits alone on a row of their own
    const [card, motion, visits, ...rest] = views[1].sections;
    assert.deepEqual(card.cards, [
      { type: `custom:${CARD}`, device_id: STATIONS.front.device },
      ...glanceCards(
        findStations(homeAssistant(["front"])).find(
          (station) => station.device_id === STATIONS.front.device,
        ),
      ),
    ]);
    assert.deepEqual(
      [motion, visits].map((section) => section.cards[0].heading),
      ["Motion", "Visits"],
    );
    assert.deepEqual(rest, []);
  });

  it("shows what the door station sees now beside its card where every section fits a row", () => {
    for (const [sidebar, width] of [
      [{}, 1696],
      [{ dockedSidebar: "docked" }, 1696],
      [{ dockedSidebar: "auto" }, 1496],
      [{ dockedSidebar: "always_hidden" }, 1440],
      [{ kioskMode: true }, 1440],
    ]) {
      const hass = { ...homeAssistant(["front", "back"]), ...sidebar };
      const [card, glance] = generateDashboard(hass).views[1].sections;
      const wide = `(min-width: ${width}px)`;

      assert.deepEqual(glance.visibility, [{ condition: "screen", media_query: wide }]);
      // Under the card elsewhere: the card, the motion, the visits
      assert.deepEqual(
        card.cards.slice(1),
        glance.cards.map((tile) => ({
          ...tile,
          visibility: [{ condition: "screen", media_query: `not all and ${wide}` }],
        })),
      );
    }
    // A door station without its motion and its visits: the tiles beside on two columns
    const [, glance] = generateDashboard(homeAssistant(["front", "back"])).views[0].sections;
    assert.deepEqual(glance.visibility, [
      { condition: "screen", media_query: "(min-width: 992px)" },
    ]);
  });

  it("shows beside the card what the door station sees now, two a row", () => {
    const { entities } = STATIONS.front;
    const glance = generateDashboard(homeAssistant(["front", "back"])).views[1].sections[1];
    assert.deepEqual(
      glance.cards,
      [
        // In pairs: the visits, the motion, its call and its events, its network
        entities.visits_this_hour,
        entities.visits_today,
        entities.motion_this_hour,
        entities.motion_today,
        entities.sip_registered,
        entities.event_connection,
        entities.wired_network,
        entities.hik_connect,
      ].map((entity) => ({ type: "tile", entity, name: { type: "entity" } })),
    );
    // A door station with none of it: no section beside the card
    const bare = homeAssistant(["back"]);
    delete bare.entities[STATIONS.back.entities.sip_registered];
    assert.equal(generateDashboard(bare).views[0].sections.length, 1);
  });

  it("covers the days of each door station's options", () => {
    const hass = homeAssistant(["front", "back"]);
    const { views } = generateDashboard(hass, { [STATIONS.front.entry]: 84 });
    const front = views[1].sections;
    assert.equal(front[2].cards[2].days_to_show, 84);
    assert.equal(front[3].cards[2].days_to_show, 84);
  });

  it("shows the visits of a door station: its clock and its days, stacked by outcome", () => {
    const { views } = generateDashboard(homeAssistant(["front", "back"]));
    const { entities } = STATIONS.front;
    const visits = views[1].sections[3];
    assert.deepEqual(visits.cards.slice(1), [
      {
        type: "picture-entity",
        entity: entities.visits_by_hour,
        show_name: false,
        show_state: false,
        grid_options: { columns: 12 },
      },
      {
        type: "statistics-graph",
        // From the bottom of a bar as from the centre of the clock, in its colours; the
        // legend names each without the door station's name, the section's heading
        entities: [
          { entity: entities.answered_visits, color: "#43a047", name: { type: "entity" } },
          { entity: entities.voicemail_visits, color: "#039be5", name: { type: "entity" } },
          { entity: entities.missed_visits, color: "#ffa600", name: { type: "entity" } },
          { entity: entities.rejected_visits, color: "#db4437", name: { type: "entity" } },
        ],
        period: "day",
        stat_types: ["change"],
        chart_type: "bar-stack",
        days_to_show: 28,
        grid_options: { columns: 12 },
      },
    ]);
    // A door station whose visits and motion the frontend does not have yet: the card,
    // and its registration beside it
    assert.deepEqual(
      views[0].sections.map((section) => section.cards[0].type),
      [`custom:${CARD}`, "tile"],
    );
  });

  it("shows the motion of a door station next to its card: its clock and its days", () => {
    const { views } = generateDashboard(homeAssistant(["front", "back"]));
    const motion = views[1].sections[2];
    assert.deepEqual(motion.cards, [
      { type: "heading", heading: "Motion" },
      {
        type: "picture-entity",
        entity: STATIONS.front.entities.motion_by_hour,
        show_name: false,
        show_state: false,
        grid_options: { columns: 12 },
      },
      {
        type: "statistics-graph",
        entities: [
          {
            entity: STATIONS.front.entities.motion_events,
            color: "#03a9f4",
            name: { type: "entity" },
          },
        ],
        period: "day",
        stat_types: ["change"],
        chart_type: "bar-stack",
        days_to_show: 28,
        grid_options: { columns: 12 },
      },
    ]);
    // In the language of the user
    const italian = generateDashboard({ ...homeAssistant(["front"]), language: "it" });
    assert.equal(italian.views[0].sections[2].cards[0].heading, "Movimento");
  });

  it("stacks the counters there are, and shows the clock alone without any", () => {
    const hass = homeAssistant(["front"]);
    delete hass.entities[STATIONS.front.entities.voicemail_visits];
    const stacked = generateDashboard(hass).views[0].sections[3].cards[2];
    assert.deepEqual(
      stacked.entities.map((/** @type {{ entity: string }} */ item) => item.entity),
      ["answered_visits", "missed_visits", "rejected_visits"].map(
        (key) => STATIONS.front.entities[key],
      ),
    );
    for (const key of ["answered_visits", "missed_visits", "rejected_visits"]) {
      delete hass.entities[STATIONS.front.entities[key]];
    }
    const visits = generateDashboard(hass).views[0].sections[3];
    assert.deepEqual(
      visits.cards.map((card) => card.type),
      ["heading", "picture-entity"],
    );
  });

  it("names each tab: a view with an icon shows the icon alone", () => {
    const { views } = generateDashboard(homeAssistant(["front", "back"]));
    assert.ok(views.every((view) => view.icon === undefined));
  });

  it("leaves the touch screen out of the view", () => {
    const { views } = generateDashboard(withScreen(homeAssistant(["front", "back"])));
    assert.equal(views.length, 2);
    assert.ok(
      views[1].sections.every((section) =>
        section.cards.every(
          (/** @type {{ entity?: string }} */ card) =>
            card.entity !== SCREEN.picture && card.entity !== SCREEN.image,
        ),
      ),
    );
  });

  it("says how to add a door station when there is none", () => {
    const { views } = generateDashboard({ ...homeAssistant([]), language: "pt-BR" });
    assert.match(views[0].cards[0].content, /Nenhum porteiro/);
  });
});

describe("historyDays", () => {
  it("reads the days of each door station from its options, the default without them", async () => {
    const stations = findStations(homeAssistant(["front", "back"]));
    /** @type {Record<string, any>[]} */
    const asked = [];
    const hass = {
      ...homeAssistant(["front", "back"]),
      callWS: async (/** @type {Record<string, any>} */ message) => {
        asked.push(message);
        if (message.entry_id === STATIONS.back.entry) throw new Error("not_found");
        return { chart_days: 56 };
      },
    };
    assert.deepEqual(await historyDays(hass, stations), { [STATIONS.front.entry]: 56 });
    assert.deepEqual(asked[0], {
      type: "hikvision_virtual_indoor_station/dashboard_options",
      entry_id: STATIONS.back.entry,
    });
    // A frontend without a connection yet, or a door station without its entry
    assert.deepEqual(await historyDays(homeAssistant(["front"]), stations), {});
    const orphan = [{ ...stations[0], entry_id: null }];
    assert.deepEqual(await historyDays(hass, orphan), {});
  });
});
