# Changelog

All notable changes to Hikvision Virtual Indoor Station are documented here. The
format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions
are `YEAR.MONTH.PATCH`.

## [Unreleased]

### Added

- The calls of a door station (SIP) can be turned off, for who only wants its
  doors, camera, motion and access: **Ring in Home Assistant** when adding it, and
  in **Configure → Call** later. Off, what only the calls bring leaves Home
  Assistant (the call, the doorbell, the visits, the voicemail, the VoIP sensor and
  the buttons to answer, hang up and reject), the card shows no key of a call, no
  repair issue says that the door does not call, and UDP port 5060 is not opened
  unless another door station calls: the integration can then run next to another
  SIP server. Turning them on brings everything back.
- The README's Related projects name [MD Home](https://github.com/kolczan07/MD-HomeAssistant),
  an Android app by kolczan07 built on this integration: it makes Hikvision's
  DS-KH9510-WTE1(B) indoor station a Home Assistant panel that answers the door.
  They also name homeassistant_hikvision, `hikvisioncam`, hikconnect and hikaxpro,
  and say that hikvision_next is not maintained.

### Changed

- Requires aiohikvision 0.3.0b9 exactly, a beta of the library, released with the
  betas of this integration. **It cannot run next to Hikvision Bridge yet:** every
  release of Hikvision Bridge so far (0.9.29 and older) requires aiohikvision 0.2.11
  or older, and Home Assistant runs one release of a library for all integrations:
  the two keep installing their own release over the other's, and while 0.2.11 is
  the one loaded, this integration does not load (its log says "aiohikvision 0.2.11
  is loaded, and this integration needs 0.3.0b9"). If you use Hikvision Bridge, stay
  on 2026.12.14 (or 2026.12.15b1, which shares the bridge's library too) until a
  release of Hikvision Bridge accepts aiohikvision 0.3, or disable one of them. To go
  back once this beta is installed: in the Marketplace, **Redownload** this
  integration at 2026.12.14 or 2026.12.15b1, then restart Home Assistant, which
  installs aiohikvision 0.2.11 again. On 2026.12.14, a door station added with its
  calls off has them on again, as that release has no such option; 2026.12.15b1
  keeps them off.
- Changing a setting that changes others with it (on some door stations, turning WDR on
  turns BLC off) now shows the others' new values at once, rather than at the next
  read, up to 5 minutes later.
- A setting whose numbers go in steps (a sensitivity of 0, 20, 40…) moves in those
  steps, rather than by 1.
- Only the settings the integration has entities for are read every 5 minutes: a
  door station that offers more is asked less. The diagnostics still list every
  setting it offers, without their values.
- A door station whose capabilities list no events now gets its **Motion** and
  **Event connection** sensors too, when it tells the motion of its camera, with the
  **Motion events**, **Motion this hour** and **Motion today** counters, the
  **Motion by hour** image and the motion section of the dashboard.
- A person or vehicle detection (`VMDHumanVehicle`) now counts as motion: the
  **Motion** sensor turns on and the motion counters grow for it, and a door station
  that tells only those detections gets the motion entities. Events the door station
  marks as past are ignored.
- The **Access** event no longer misses entries the door station logged in the same
  second, and reads to the end a log that lists its oldest entry first.
- A snapshot the door station is too busy to take (HTTP 503) is asked for once more.
- A DS-KV6113-WPE1(B) on firmware V2.2.53, which refuses two-way audio, no longer
  offers to talk through its speaker outside a call. A DS-KB8113-IME1(B) on V2.2.60,
  whose two-way audio leaves the factory off, has it turned on the first time you
  talk through its speaker.
- A door station added with an address it cannot be reached at takes up to 3
  seconds longer to say so, while the library checks whether only its SDK port
  answers.
- A door station added from now on starts with its calls (SIP) off: check **Ring
  in Home Assistant** for its button to ring there. Those already added keep their
  calls on: nothing changes for them.
- The options' **Call sound and video** is now **Call**, with whether the button rings
  in Home Assistant, and its texts say what each choice does for you and when to
  change it.

## [2026.12.14] - 2026-12-15

### Changed

- The snapshots of the door station are sharper, in the cards and in the phones'
  notifications: they are taken at the size of the stream (1920x1080 for the main
  one of a DS-KD8003), where a smaller picture, 704x576, was stretched to its
  shape. A door station that refuses that size still gives its own.

## [2026.12.13] - 2026-12-12

### Fixed

- Where the dashboard of a door station has three columns, on a tablet or on a
  narrower computer screen, what the door station sees now goes under its card,
  and the motion and the visits take the other two columns: the visits no longer
  sit alone on a row of their own, under the card. Where four columns fit, on a
  computer, it stays beside the card.

## [2026.12.12] - 2026-12-12

### Added

- A repair issue says when a door station is not heard on SIP while Home
  Assistant ignores SIP from addresses that are none of its door stations': a
  router between them most likely changes the door station's address (NAT), as
  can happen when they are on different networks. Home Assistant hears a door
  station only from its own address. The log says it once, and with the debug
  logs on, each ignored datagram is logged with its address. The README's
  troubleshooting tells how to check it from the machine that hosts Home
  Assistant.
- The diagnostics count the SIP datagrams ignored because they came from
  another address, and the keepalives of the door stations (never where from).

### Fixed

- On a computer, the dashboard has four columns again on a wide screen: the card,
  what the door station sees now, the motion and the visits. Only a touch screen,
  as a tablet zoomed out, has three at most, as the dashboards of Home Assistant.
- A ring whose answer was lost on the way (UDP) and that the door station sent
  again rings as the same call, rather than being refused as busy. Requires
  aiohikvision 0.2.9.

### Changed

- Requires aiohikvision 0.2.11 exactly. Hikvision Bridge accepts it, so the two
  share one installed library.
- The dashboard has three columns at most, as the dashboards of Home Assistant,
  rather than four on a wide screen: the card and what the door station sees now,
  then the motion, with the visits below them.

## [2026.12.11] - 2026-12-11

### Fixed

- **Answered visits**, **Visits with a message** and **Rejected visits** (new in
  2026.12.10) and any counter whose statistics start after its log (**Missed
  visits**, **Motion events**) now show the days before them on the dashboard's
  statistics graphs: about an hour after Home Assistant starts, once the recorder
  has a counter's first hour, the days the integration kept (up to 12 weeks) are
  filled into its statistics, once.

## [2026.12.10] - 2026-12-11

### Added

- The DS-KV6113-WPE1(C), firmware V2.2.65, joins the supported devices: a user
  reports its calls, voicemail, video and settings working.
- **Answered visits**, **Visits with a message** and **Rejected visits** count the
  visits that ended each way, next to **Missed visits** (group **Visits**): the four
  add up to **Visits**, and their statistics give a statistics graph the visits of
  each day by how they ended. They count from the first visit kept, not from today;
  their statistics, as any counter's, start the day they come.

### Changed

- The dashboard shows the days of the visits and of the motion as a statistics
  graph of Home Assistant: a bar a day over the **Period** of the options (4 weeks
  by default), the visits stacked by how they ended in the colours of the clock
  above it. It no longer shows the visits and the motion of each week.
- Beside the card, the dashboard shows what the door station sees now and whether
  it is reached: the visits and the motion of this hour and of today, VoIP, the
  event connection, the wired network and Hik-Connect, two a row (under the card on
  a phone). On a wide screen it has four columns: the card, these, the motion and
  the visits. A dashboard made from it before is built again when it opens.
- Until the options choose them, a door station shows the groups **Device status**,
  **System**, **Visits** and **Motion history**, what the dashboard shows, instead
  of none. One whose groups were chosen keeps its choice.

### Removed

- **Breaking:** the images **Visits by day** and **Motion by day** are gone, and
  leave the entity registry when the integration starts. A dashboard of your own
  that shows them shows an error instead: use a **Statistics graph** card with the
  counters (**Answered visits**, **Visits with a message**, **Missed visits**,
  **Rejected visits**, or **Motion events**), `period: day`, `stat_types: [change]`
  and `chart_type: bar-stack`.

### Fixed

- The diagnostics show when the door station's VoIP registration ends: they showed
  the end of its first registration, long past, once the door station had renewed it.

## [2026.12.9] - 2026-12-11

### Added

- The card can keep the camera live while the line is idle, for a screen on the
  wall: `always_live: true`, or **Always live** in its editor or in the door
  station's options (**Cards** section). It shows the door without its sound, with
  **Monitor** lit: a tap on Monitor turns the live video off until the next call is
  over (or the page is opened again), and a tap again monitors with the sound. It
  does not keep the screen awake, and stops while the page is out of sight, as
  monitoring does.
- A tap on the door's picture in the card opens Home Assistant's dialog of the
  camera, with its player; a live screen opens nothing, as it already plays the door.
- **Event connection** (diagnostic): on while the door station's alert stream is
  open, which the motion comes from, as Hikvision Bridge has it.
- **Restart** (button, configuration, disabled by default) restarts the door
  station, as Hikvision Bridge has it.
- **Entities** in the door station's options chooses the groups of entities it
  shows, each a section of its web page (Image, Video, Audio, Call settings, Call
  priority, Press button to call, Doors, Motion detection, Device status, System)
  or a history Home Assistant keeps (Visits, Motion history). None
  is shown by default, and a door station set up before keeps them all; an unchecked
  group's entities leave Home Assistant until it is checked again, and the door
  station reloads for it, which ends a call in progress. The call, the doorbell, the access, the motion, the cameras, VoIP and
  the buttons of the doors and of the call are always shown. The README shows each
  group's entities.
- **Sub modules** in the door station's options lists the modules plugged into it
  (touch screen, keypad, card reader...), as its web page lists them, and reads
  those checked: none by default, and a door station set up before keeps reading
  its touch screen. A sub module unchecked is not read, its settings leave Home
  Assistant, and the touch screen's device leaves with its pictures and text. In
  2026.12.8b2 the touch screen was a group of entities: one hidden there stays
  unchecked here, as do the groups and sub modules 2026.12.8b2 and b3 left out.

### Changed

- The door station's options open on a menu: **Call sound and video**,
  **Voicemail**, **Charts** and **Cards**, each saved on its own, the others kept
  as they are.
- What a card shows and how it behaves are lists of checkboxes, in its editor and
  in the options' **Cards**, rather than a switch each: **Behavior** (mute the door
  while you talk, always live) and **Show** (name, state and each key). The
  configuration is the same: `show_name: false` and the others stay as they are.
- The levels of the camera's image from 0 to 100 (brightness, contrast,
  saturation, sharpness...) are in %, and **CPU usage** and **Doorbell** take
  Hikvision Bridge's icons, so that both integrations look alike.

## [2026.12.7] - 2026-12-11

### Added

- The charts of the visits and of the motion cover the period a door station's
  options choose (**Charts** section, **Period**): 1 week, 2 weeks, 1 month (4
  weeks, the default), 2 months or 1 quarter (12 weeks), today the last. The clocks
  now count the same days as the bars beside them: their total is the bars' sum
  (they counted 8 weeks against the bars' 4). The visits and the motion are kept 12
  weeks; voicemail messages are still deleted after 8.
- **Door name**: each door's name as a configuration entity (**Door 1 name**,
  **Door 2 name**), 1 to 32 characters on a DS-KD8003. A new name, given here or in
  the door station's web page (read again every 5 minutes), names the door's **Open
  door** button, its key on the card and the phones' notifications: the integration
  reloads to take it, and the button keeps its entity ID. Requires aiohikvision 0.2.7.
- The README's Troubleshooting tells why the card can show a configuration error
  after an update or a restart, and that reloading the page brings it back.
- **Visits this hour** and **Visits today**: how many visits rang since the hour,
  and the day, began, back to 0 as each starts; a visit counts once its call is
  over, at the hour it rang.
- **Motion this hour** and **Motion today**: how many times the camera saw motion
  start since the hour, and the day, began, for a tile or an automation; back to 0
  as each hour, and each day, starts.
- The chart of the visits by hour names each outcome under its count (answered,
  message left, missed, rejected), as the doorbell names its events, in Home
  Assistant's language: the colours alone said nothing.
- A door station's options (**Cards** section) give all its cards their defaults:
  the way to talk, muting the door while talking, the video, the shortcuts, the
  keys and names shown, and the layout. A card follows them for what its own
  configuration leaves out, so several cards share one setup and a card replaced on
  a dashboard keeps it; a change reaches open cards at once. The card's editor shows
  them and writes only what differs; `columns: auto` (or `rows: auto`) keeps the
  automatic layout over the defaults'.
- The card can hide its **Answer** and **Hang up** keys (**Hang up** is **Reject**
  while the door rings), for a card that only monitors, talks and opens:
  `show_answer: false` and `show_hang_up: false`, or in its editor (#3).
- How the data is updated, in the README, starts with a drawing of how each part of
  the door station reaches Home Assistant: SIP, RTSP, its alert stream and what is
  read over ISAPI.
- What the home page of the door station's web page shows, as diagnostic
  entities: how many persons, cards, fingerprints and access log entries it holds
  (**Persons**, **Cards**, **Fingerprints**, **Access log entries**, with their
  history) and can hold (**… capacity**); its network status (**Wired network**,
  **Hik-Connect**); and how many door stations and indoor stations are linked to
  it, online and offline. Read every 5 minutes with its settings; reading them adds
  nothing to its access log. Requires aiohikvision 0.2.6.
- **Model**, **Serial number** and **Firmware** of the door station as entities,
  for a card to show them.
- The integration and its card in 27 more languages, those of Hikvision Bridge:
  Arabic, Bengali, Chinese (Simplified), Czech, Danish, Dutch, Finnish, French,
  German, Greek, Hindi, Hungarian, Indonesian, Japanese, Korean, Norwegian Bokmål,
  Persian, Polish, Portuguese, Romanian, Russian, Spanish, Swedish, Turkish,
  Ukrainian, Urdu and Vietnamese. The README in Arabic, Chinese, French, German,
  Russian and Spanish too.

### Changed

- The chart of the motion by hour splits the whole day into periods of 6 hours
  (0–6, 6–12, 12–18, 18–24), each with its motion and in the order of the day,
  instead of naming its three busiest single hours. A door station's options
  (**Charts** section, **Motion periods**) choose periods of 4, 6, 8 or 12 hours;
  periods of 1 hour, which 2026.12.7b3 offered, become periods of 4.
- The **SIP registration** sensor is named **VoIP**, as the door station's web page
  names its line. A sensor already added keeps its entity ID.
- A door's key on the card, and on the notifications of the phones, takes the name you
  gave its **Open door** button ("Open gate", say), as soon as you rename it (#3).
- A door the door station's web page names opens by that name: its **Open door**
  button and the phones' notifications say **Open Gate** for a door named Gate, and
  the card's key **Gate** (its factory names, Door1 and Door2, keep **Open door 1**
  and **Open door 2**). A name you give the button comes first; a door renamed in the web page
  takes its new name when the integration is reloaded.

- The card's **Push to talk** key is **Talk**, in every language.
- A door's key on the card shows the door's name alone: it opens it, so **Door 1**,
  **Door 2** (or **Door** for a door station with one) instead of **Open door 1**.
  The button entities and the phones' notifications keep **Open door 1**.

### Removed

- The door station's webhook and its repair issue (**… does not post its events to
  Home Assistant**). The alert stream already brings its motion, also while a
  recorder follows it, and a DS-KD8003 posted nothing to its notification host.
  Its id leaves the entry data. If you confirmed that repair, the door station's
  notification host still points at the webhook: harmless, as nothing posts there.

### Fixed

- A door station whose capabilities do not show its video (no snapshot, no video
  section) has its cameras again, and the card its live picture: it was left
  without a camera, the camera entity unavailable and the card's monitor black.
  Its streams are now asked of it directly (#4).
- A door station that refuses one of the reads behind its web page's home page
  (persons, cards, access log entries, linked devices) loads again: since 2026.12.7b1
  it was left unloaded, its camera and every entity unavailable. Only the
  entities of that home page are missing then, or unavailable while it cannot be
  read; its settings stay available.
- When another integration has loaded another release of aiohikvision first
  (Hikvision Bridge 0.9.26 and older load 0.1.6), the log says which release is
  loaded, which one this integration needs and what to do, instead of "cannot
  import name 'AlarmServer' from 'aiohikvision'", and the README's Troubleshooting
  tells why. Hikvision Bridge 0.9.27b1 and newer share this integration's.
- The voicemail's greeting is spoken with a TTS that sends its sound in parts, such
  as ElevenLabs: the call stayed silent. The README tells where the messages go
  when Home Assistant runs in a container, whose media folder it may not be allowed
  to write.

## [2026.12.6] - 2026-12-07

### Added

- A repair issue when the door station rings Home Assistant late: its button calls its
  targets by priority, and its VoIP line was not in the first one, so Home Assistant
  rang only after the others went unanswered (60 seconds by default). Its fix puts the
  VoIP line in the first priority, next to the targets already there, once confirmed.
  Requires aiohikvision 0.2.4.
- Each mobile app that rings with a door station is a device of its own, with a
  **Do not disturb** switch: keep it quiet from a dashboard or an automation (at
  night, say) instead of reconfiguring it. The mobile app's form still changes it.
- The video and sound of each stream, as configuration of the door station: its
  video codec, resolution, frame rate, bitrate control (variable or constant), video
  quality, maximum bitrate (kbit/s) and audio codec, for the main and the sub
  stream, among the choices the door station offers. Requires aiohikvision 0.2.4.
- Your own ringback tone, what a visitor hears while the door station rings: the
  **Set the ringback tone** action takes a sound file (MP3, WAV, OGG...) and makes it
  the WAV the door station takes; **Remove the ringback tone** brings its own back.
  Requires aiohikvision 0.2.4.
- Voicemail, in a door station's options and off by default: a ring nobody answers
  within the delay (30 seconds by default, kept below the door station's SIP ring
  duration) is answered by Home Assistant, which says your greeting through a
  text-to-speech entity, plays a tone and records the visitor's message (30 seconds
  at most) as a WAV in its media, kept 8 weeks. The doorbell tells it with the new
  event `voicemail` and the message (`recording`), the Call sensor shows `voicemail`
  meanwhile, the visits count it, and the phones get a notification. Answering or
  talking from a card takes the call over. Recording visitors may need their consent
  where you live: see the README.
- The door station's events over HTTP, kept by the integration: each door station
  has a webhook of its own in Home Assistant, and a repair issue when none of its
  notification hosts points at it. Its fix shows which host it takes and where that
  host posts now, and points it at Home Assistant once you confirm (what it posted
  to before no longer gets the events; removing the door station frees that host
  again). The **Motion** sensor then stays available while a recorder or another
  integration holds the door station's alert stream, which serves one client at a
  time. The diagnostics say whether the door station posts there, never the
  webhook's id.
  Requires aiohikvision 0.2.5.

### Changed

- Choosing aiortc in a door station's options installs it, as Home Assistant
  installs an integration's requirements, instead of asking you to install it
  first (which Home Assistant OS does not let you do). When it goes away, as after
  an update of Home Assistant, it is installed again when the door station loads;
  the repair issue now says only when it cannot be installed.
- The dashboard is shorter: each door station's view has its card, then its
  motion and its visits side by side. The activity and the touch screen's picture
  left it; they are still on the door station's device page.
- Requires aiohikvision 0.2.5 exactly. Hikvision Bridge accepts it, so the two
  integrations still share one installed library.

### Fixed

- 2026.12.6b1 failed to set up a door station ("'DoorStation' object has no
  attribute 'read_voip_first'") where aiohikvision 0.2.3 was installed: it accepted
  that release, which lacks what this version calls. It now requires 0.2.5, which
  Home Assistant installs when it restarts.
- The door station's access log no longer fills with Home Assistant's reads: each
  read of its CPU, once a minute, was an entry there (757 of the 913 a DS-KD8003
  held), pushing out the real accesses. **CPU usage** is now disabled by default,
  and the CPU is read only while it is enabled. If you had it, disable it unless
  you watch it.

## [2026.12.5] - 2026-12-07

### Added

- How often the camera sees motion, as the visits: **Motion events**, a counter
  whose statistics give the motion of each day, week or month, and two charts,
  **Motion by hour** (a 24-hour clock of the last 8 weeks, with its three busiest
  hours) and **Motion by day** (each of the last 28 days). The dashboard shows them
  after the visits, in blue. Only for a door station that notifies motion; its
  motion is kept in Home Assistant by quarter of an hour (how many times, never a
  picture), and forgotten when the door station is removed.
- What the camera writes over its picture: **Date on video** and **Name on
  video**, disabled by default. The name shows on every snapshot the phones get:
  turn it off to keep it out of them. Requires aiohikvision 0.2.2.
- **Main stream I-frame interval** and **Sub stream I-frame interval**, disabled by
  default: how often a stream sends a whole picture, in frames (60, 2 seconds, on
  a DS-KD8003). A viewer waits for the next one: a shorter interval starts the
  video sooner and costs bandwidth. Requires aiohikvision 0.2.2.
- The door station's clock: **Clock offset**, a diagnostic sensor disabled by
  default, says how far it is from Home Assistant's, and a repair issue says so
  when it is more than 5 minutes off. The door station stamps its access log, its
  snapshots and the date over its video with it. Requires aiohikvision 0.2.2.

- Options for each door station (**Configure**): what reads the sound of its
  calls (Python's standard library, or aiortc) and what receives their video
  (PyAV, or aiortc). They apply from the next call, without a reload. aiortc is
  refused while it is not installed, and a repair issue tells when options that
  chose it lost it.
- The card can keep the door heard while you talk, both ways at once:
  `mute_while_talking: false` (**Mute the door while you talk** in its editor).
  Best with headphones, or on a phone or iPad, which cancel their own echo.
- The card keeps the screen on while the door rings, during a call and while
  you monitor, as an indoor station's (over HTTPS, where the browser allows it):
  a tablet on the wall no longer dims in the middle of a call.
- How long a call may last, from Home Assistant: **Maximum call duration**, after
  which the door station hangs up an answered call (90 seconds by default, up to
  1800 on a DS-KD8003). **Maximum ring duration** and **Maximum message duration**
  come too, disabled by default: they are the ring of an indoor station and the
  message a visitor leaves, not the ring of a call to Home Assistant. That one is
  **SIP ring duration**: how long a call rings Home Assistant before it is
  missed (the Ring Duration of the call priority, 60 seconds by default, 30 to
  120 on a DS-KD8003). Requires aiohikvision 0.2.2.
- Motion in front of the door: a **Motion** sensor, pushed by the door station's
  alert stream as it happens, and **Motion detection** and **Motion sensitivity**
  to switch and tune it from Home Assistant. Requires aiohikvision 0.2.2.
- The call buttons: **Button backlight** chooses when they light up (on, off,
  automatic, or the custom hours set on the door station's web page), and **Call
  button number**, disabled by default, the room each button calls (one per
  button). Requires aiohikvision 0.2.2.
- The repair issue of a door station that does not call Home Assistant can now
  fix it: it shows where the door station's VoIP line registers, and on
  **Submit** points it at Home Assistant (the line turned on, P2P off; its
  number, name and password stay as they are), then reads it back. Requires
  aiohikvision 0.2.2.
- **Access**, an event of what the door station's access log tells, read every
  10 seconds: how a door opened (by card, with the password, by its exit button,
  remotely or from an indoor station), a door held open, and the alarms (forced
  open, not closed, open too long, tampered with), with the door. Who held the
  card is left out. Requires aiohikvision 0.2.2.
- **Hold door open**, disabled by default: a switch per door with a lock that
  holds it open, its lock open until the switch is turned off. Requires
  aiohikvision 0.2.2.

### Changed

- The dashboard shows a door station's touch screen in the door station's view
  (the picture it shows, and the select that chooses it), not in a view of its
  own; the tabs show the name of each door station instead of the same icon.
- A door whose output rings a doorbell, or drives nothing, no longer has an
  **Open door** button that is always unavailable: its button is removed, and
  comes back when its output drives a lock again (Home Assistant's health panel
  no longer counts it among the unavailable entities).
- **Visit** on the touch screen's device opens the door station's page of its
  sub modules.
- Requires aiohikvision 0.2.1: each door station chooses what reads its calls,
  and Home Assistant stopping during a call with video no longer logs an error
  from the video's thread.

### Fixed

- The **Motion** sensor turns on when the camera sees motion: a DS-KD8003 sends
  its motion in a form of its own, now understood. Troubleshooting tells why it can
  be unavailable: a recorder such as Synology Surveillance Station holding the door
  station's alerts. Requires aiohikvision 0.2.3.
- Home Assistant 2026.12 no longer warns that the integration unpacks its
  device's info or reads the config entries of a phone's device, which would stop
  working in 2027.
- Closing the Home Assistant app on Android, which keeps it running, no longer
  leaves the door's sound playing: out of sight, the card ends the monitoring
  and the talk, and the door's sound and video stop until it is back in sight.
- A call is heard only on the device that answered it: a dashboard left open on
  another computer no longer plays it. Other screens show the call without
  sound, and their **Answer** joins it.

## [2026.12.4] - 2026-12-06

### Added

- The touch screen of a door station (a DS-KD-TDM module) is a device of its own,
  next to the door station's: its brightness, theme, home page and key tone are
  entities; **Picture shown** chooses which of its pictures the screen shows
  while nobody uses it, and shows it in Home Assistant when Home Assistant added
  it; **Text** and **Show text** are the text over the pictures.
- Two actions: **Add a picture to the touch screen** (from a file Home Assistant
  may read, made to fit the screen, and shown at once unless told not to) and
  **Remove a picture from the touch screen**.

### Changed

- Requires aiohikvision 0.2.0, its first stable release: it adds the touch screen,
  and waits long enough for a door station to take a picture.

## [2026.12.3] - 2026-12-06

### Added

- The card's lines in the browser's console also go to Home Assistant's log
  while the integration's debug logs are on, saying where the card runs (a
  browser, the Android or iOS app): the console of the apps is out of reach.

### Fixed

- Monitoring plays the door's sound with `video: player` too: the option is
  about ringing and calls, and the camera player it chose was silent when it
  played HLS (the Home Assistant apps often do). Monitoring now always decodes
  the door's stream with its sound, and falls back to the camera player only
  without WebCodecs.

## [2026.12.2] - 2026-12-06

### Fixed

- Monitoring plays the door's sound on every browser: an iPad heard nothing, and
  Android asked for another tap. The card now plays it itself, as it plays the
  sound of a call: it comes with the door's stream, and the tap on **Monitor**
  turns it on. With `video: player`, or without WebCodecs, the camera player
  plays it as before.

### Changed

- The main camera is named **Main stream**, as the door station names its
  streams, next to **Sub stream**; it took the name of the door station. Its
  entity ID does not change.

### Added

- The card tells in the browser's console (filter it by
  `hikvision-indoor-station`) how it plays the door's video and why: WebCodecs or
  Home Assistant's player, and which player (WebRTC, HLS); how long the first
  picture took, its codec and size; why WebCodecs failed; when the browser holds
  the sound or the ring until a tap; the states of the call, the commands and the
  talk. One line per change, without addresses, ready to paste into an issue.

## [2026.12.1] - 2026-12-06

### Changed

- A new dashboard comes named **Hikvision Intercom**, which fits the sidebar; the
  name of the integration was cut there. A dashboard already added keeps its name
  (change it in Settings → Dashboards).

## [2026.12.0] - 2026-12-06

The first version: Home Assistant answers the calls of a Hikvision video door
station.

### Added

- A door station is added by its address and an account; a refused account asks
  to sign in again, and the address or account can be changed (Reconfigure).
  A wrong password does not lock the account: once the door station says two
  attempts or fewer remain, Home Assistant stops trying and asks you to sign in.
- A SIP server for the door stations, shared by every entry: their VoIP line
  registers with Home Assistant and calls it.
- The doorbell event (`ring`, `answered`, `rejected`, `missed`, `ended`, with the
  call's id), the call sensor and the SIP registration sensor.
- Buttons to open each door, and to answer, hang up or refuse the call.
- The camera of the door station: its RTSP stream, with the visitor's voice, and
  snapshots. A snapshot takes the shape of the live video: a door station takes
  its pictures at a size of its own (11:9 on a DS-KD8003, which streams 16:9),
  which squeezed the picture in every card.
- Websocket commands for the cards: the state of the door, the call by its id,
  opening a door, and talking (with the call during an answered call, through
  the door's speaker otherwise).
- The door station is asked who it is once a minute: its entities are unavailable
  while it does not answer.
- The SIP registration counts the door's keepalives too, so it is right after a
  restart of Home Assistant; a repair issue says how to point a door station that
  does not call Home Assistant.
- Icons for every entity and state, and original brand art.
- Diagnostics without addresses, names, account or SIP Call-ID; they tell what
  each phone may do, not who it is.
- The indoor station card (`custom:hikvision-indoor-station-card`), in the card
  picker: a standard card of the theme, laid out like an indoor station. The
  door's camera is on top, with the name and the state of the call while there
  is one (**Live** while monitoring, nothing while the line is free); its
  picture keeps the shape of the live video. The keys
  under it are always in the same places and lit when they can be pressed:
  Answer (green), Hang up (red, refusing a call that rings), Monitor, Push to
  talk and the ringer. The camera plays live while the door rings, during a call
  or while monitoring, and shows its picture otherwise; the door's sound plays
  once answered or monitored. A key for each door that opens and the shortcuts
  sit on the right of the same row (a door whose output does not drive a lock
  has none), `show_name: false` leaves the keys with their icons only,
  `show_state: false` takes the name and the state off the camera,
  `show_monitor`, `show_talk` and `show_ringer: false` hide those keys, and
  `columns` sets how many keys a row takes, or `rows` how many rows they take
  (a last row with fewer keys is centred). A
  warning shows when the door station is not registered.
- Push-to-talk on the card: hold the button (or the space bar on it), or press
  it once to talk and once to stop (`talk_mode: toggle`). Your voice goes with
  an answered call, or through the door's speaker while idle; the door's sound
  is muted while you talk. The card says why a talk could not start (HTTPS, the
  microphone's permission) or why it ended.
- The browser rings while the door rings, with a bell key to mute it
  (remembered by each browser), and asks for a tap when the browser holds the
  sound. The time of an answered call is counted.
- The door's sound on phones and tablets, which play it only from a tap:
  **Answer** and **Monitor** turn it on within their tap, and when the browser
  still keeps it muted or paused (a call answered from a notification), the
  card asks for a tap to hear the door.
- Shortcuts on the card for other entities (a light, a scene, another door):
  buttons are pressed, scenes and scripts turned on, automations triggered, the
  rest toggled. The card has a visual editor: the door station, the way to talk,
  the shortcuts and whether the keys show their names.
- Phones and tablets with the Home Assistant app (Mobile App) are added to a
  door station as its extensions (**Add mobile app** on its entry), each with its
  own do not disturb and
  whether it may open the door. Adding or changing one does not interrupt a
  call.
- The phones ring with the door station: a notification with the door's
  picture, delivered at once (time-sensitive on iOS, high priority on Android),
  with **Answer**, **Open door** (on an unlocked iPhone) and **Reject**. Answer
  opens the indoor station panel, which answers that call on the phone. The
  buttons work only while their call lasts, and the
  notification goes away when the call is answered elsewhere, missed or over.
  The notifications name the call by a digest, never by its SIP Call-ID. A
  phone that leaves Home Assistant has a repair issue, whose fix removes it
  from the door station.
- The indoor station panel: a door station's card on a page of its own, out of
  the sidebar, opened by the notifications.
- The indoor station dashboard (`custom:hikvision-indoor-station`, in **Add
  dashboard**): a view for each door station, named after it, with its card,
  its activity and its visits.
- The visits: every ring is counted once its call is over (**Visits** and
  **Missed visits**, whose statistics give the visits of each day, week or
  month), and those of the last 8 weeks are kept in Home Assistant, with nothing
  about the caller. Two charts draw them, without words so that they read in
  every language: **Visits by hour**, a 24-hour clock of when the door rings with
  the share of answered, missed and refused visits, and **Visits by day**, each
  of the last 28 days with the weekends shaded. The dashboard shows them in a
  **Visits** section, with the visits of each week of the last quarter. A
  removed door station forgets its visits.
- The README shows how to set the door station up, with pictures of its web page
  (VoIP line, number and call priority).
- The README in Italian and Brazilian Portuguese, with a section on the
  dashboard and the card.
- A tutorial (`docs/tutorial.md`), from a door station to a working indoor
  station with its dashboard and phones, and an overview for language models
  (`llms.txt`).
- A door opens only when its output drives a lock: the door stations list every
  door they can open remotely, even one whose relay rings a doorbell or drives
  nothing (Access Control → I/O Settings). Its button is unavailable, the card's
  key is off, and an **Output** diagnostic sensor tells what each changeable
  output drives (electric lock, doorbell, disabled). The outputs are read once a
  minute, as the door station's web page can change them.
- The settings of the door station, as configuration entities, as it offers them
  and within its ranges: its microphone, speaker and call volumes; how long each
  door stays open; whether and what it says when a door opens; the image of its
  camera (day/night mode, brightness, contrast, saturation, sharpness, WDR; the
  day/night sensitivity, WDR level, backlight compensation and power line
  frequency are there too, disabled by default). They are read every 5 minutes,
  and a change is read back from the door station.
- A lean debug log, rich in what a fix needs: one record says how the door station
  was recognised (model, firmware, what it can do, the behaviours set for its model)
  and one what was set up (doors, inputs, outputs, speaker, cameras, SIP, phones);
  the streams are logged when they change, and each failing request once, until it
  answers again. The minute-by-minute polling no longer fills it: only its failures
  and recoveries are logged.
- The diagnostics hold the door station's report (aiohikvision's): its documents read
  with GET only and anonymized, what it can do, and what the library does not cover
  or recognise yet.
- A camera for each stream of the door station: the main stream is the camera it had,
  and the **Sub stream** (720p on a DS-KD8003, lighter for the door station and the
  phones) is a camera of its own, disabled by default: a door station serves few video
  sessions at once. The diagnostics list the streams (codec, size, frame rate, key
  frames, sound).
- An **Input** diagnostic sensor for each changeable input (door contact, exit
  button, disabled), and **CPU usage** and **Video sessions**: how loaded the
  door station is, as every client streaming its video loads it.

### Changed since 2026.11.0b1

- The visitor's voice comes from the call itself once answered, in every browser:
  an iPad, whose camera player (Home Assistant's HLS) has no G.711 sound, now
  hears them. The camera's sound is muted during the call, so that the visitor is
  not heard twice, and plays again while monitoring.
- The card's editor chooses the columns from a list (Automatic, then 2 to 12)
  and the rows of keys too (`rows`); full rows of keys line up, and a last row
  with fewer keys is centred instead of spread across the card.
- The card's video starts faster while the door rings and during a call, where the
  browser can decode it (WebCodecs: Chrome, Edge, Safari 16.4+, Firefox 130+, the
  companion apps): Home Assistant reads the door's sub stream once for every card
  and hands each new card the pictures from the last key picture, without WebRTC
  or HLS. The pictures go over a connection of their own: a slow phone skips ahead
  to the next key picture instead of slowing Home Assistant's connection. Monitoring
  keeps the camera player, which carries the door's sound; a browser without
  WebCodecs, a stream that fails, or one that shows nothing within 5 seconds falls
  back to it, and the next call tries the live video again.
- The card's `video` chooses how it shows the door while it rings and during a
  call (**Video while ringing and in a call** in its editor): `webcodecs` (the
  default, as above), `player` (Home Assistant's camera player, WebRTC or HLS) or
  `sip` (the video of the call itself once answered: the card asks for it when
  it answers, and shows the door's stream while it rings). Each falls back to
  the next: the call's video to the stream, the stream to the player. The video
  of a call is read with PyAV, which Home Assistant ships: nothing more to
  install. Monitoring keeps the camera player whatever the choice, for its
  sound.
- With the sub stream enabled, the card and the dashboard still show the main
  stream.
- The visits are written as the door station unloads: a visit right before a reload
  is no longer lost, and a door station removed right after a visit leaves no file
  behind. A call ended by unloading is still a visit, and the chart of the hours
  leaves out visits older than 8 weeks even when no new one came.
- The doorbell fires one `ring` per ring: a DS-KD8003 tells its call again right
  after ringing, which fired it twice.
- The camera and the diagnostics no longer fail while the door station does not
  answer: the camera has no stream address until it does.
- The door's sound in a call stays closer to the visitor (at most 0.25 s behind),
  plays on an iPhone with the silent switch on (Safari 17 and later), and keeps
  playing when the dashboard moves the card (a tablet turned).
- The card goes live as soon as the door rings, also in a panel just opened from a
  notification: it loads the camera player as soon as it shows, and no longer
  keeps the picture when the frontend takes more than 5 seconds to load it.
- Requires aiohikvision 0.2.0 beta 3 (its ISAPI, RTP, RTSP and SIP extras): door stations
  reached over HTTPS keep the TLS settings of Home Assistant's session; what the
  outputs and inputs are wired for, the settings and the load are read; the
  door's sound comes with the call; the streams are listed. Every door station gets
  the microphone in 40 ms packets again (beta 2 sent 20 ms to all but the DS-KD8003,
  which slows the sound of a door station); an account the door's video refuses
  stops every request, as one its API refuses does, so retries cannot lock it; a
  password is no longer shown in the log of a video error; a snapshot the door
  station is briefly too busy for is asked again; a call ended from both sides
  at once ends once; and the video of a call is asked for per call, and read with
  PyAV alone.
- The door station is asked what its outputs drive and how loaded it is once a
  minute, in place of who it is.
- The integration is in the **Doorbells and intercoms** category.
- The code is now under the MIT license.
- **Visit** on the device page opens the web page of the door station over
  HTTPS.

[Unreleased]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.14...HEAD
[2026.12.14]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.13...v2026.12.14
[2026.12.13]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.12...v2026.12.13
[2026.12.12]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.11...v2026.12.12
[2026.12.11]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.10...v2026.12.11
[2026.12.10]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.9...v2026.12.10
[2026.12.9]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.7...v2026.12.9
[2026.12.7]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.6...v2026.12.7
[2026.12.6]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.5...v2026.12.6
[2026.12.5]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.4...v2026.12.5
[2026.12.4]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.3...v2026.12.4
[2026.12.3]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.2...v2026.12.3
[2026.12.2]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.1...v2026.12.2
[2026.12.1]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/compare/v2026.12.0...v2026.12.1
[2026.12.0]: https://github.com/webysther/ha-hikvision-virtual-indoor-station/releases/tag/v2026.12.0
