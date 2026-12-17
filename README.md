<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/icon@2x.png" alt="" width="256">
  </picture>
</p>

<h1 align="center">Hikvision Virtual Indoor Station</h1>

<p align="center">Home Assistant as the indoor station of your Hikvision video door station: answer, talk and open the door from dashboards and phones</p>

<p align="center">
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/webysther/ha-hikvision-virtual-indoor-station?include_prereleases&label=release&color=41BDF5"></a>
  <a href="https://www.home-assistant.io/integrations/marketplace/"><img alt="Marketplace custom repository" src="https://img.shields.io/badge/Marketplace-custom-41BDF5?logo=homeassistant&logoColor=white"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml"><img alt="Tests" src="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml/badge.svg"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/github/license/webysther/ha-hikvision-virtual-indoor-station?color=41BDF5"></a>
</p>

<p align="center"><b>English</b> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.zh-CN.md">中文</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.es.md">Español</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.pt-BR.md">Português (Brasil)</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.fr.md">Français</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ar.md">العربية</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ru.md">Русский</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.de.md">Deutsch</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.it.md">Italiano</a></p>

Make Home Assistant the indoor station of your Hikvision video door station. Its
button rings in Home Assistant, on your dashboards and phones: you answer, talk,
hang up or refuse the call, and open the door.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card.png" alt="The card of a door station, idle: its camera, and its keys below it" width="600">
</p>

More than 90 entities are already mapped.
Its device page in Home Assistant: the controls, sensors and events, the settings
and the diagnostics of the door station.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-sensors.png" alt="The controls, sensors and events of a door station: answer, hang up, open door 1 and reject; the call, its streams, the visits and the motion, with their charts; the access and the doorbell" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-1.png" alt="The settings of a door station, first part: its image, buttons, volumes, doors and main stream" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-2.png" alt="The settings of a door station, second part: its call, message and ring durations, microphone, motion detection, speaker, sub stream, voice prompt and WDR" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-diagnostic.png" alt="The diagnostics of a door station: its access log, cards, clock offset, fingerprints, firmware, Hik-Connect, inputs, linked door and indoor stations, model, output, persons, serial number, video sessions, VoIP and wired network, and its connected devices" width="200" align="top">
</p>

## Why this integration

- **All in one.** The SIP server the door station calls, the card and a dashboard
  laid out like the screen of an indoor station come with the integration: no
  add-on, SIP server, MQTT broker or cloud account to set up next to it.
- **Hybrid, the best of each protocol.** SIP carries the call, as the door
  station expects from an indoor station; RTP carries your voice to the door, in
  the packets it plays best, and brings the visitor's voice back once answered;
  RTSP brings its picture, and its sound while you monitor; ISAPI opens the doors
  and talks through its speaker outside a call.
- **Platinum from day one.** It follows every rule of the top tier of the
  [integration quality scale](https://www.home-assistant.io/docs/quality_scale/):
  async, typed, fully tested, translated, with repairs, reauthentication and
  diagnostics. The protocol lives in its own library on PyPI,
  [aiohikvision](https://pypi.org/project/aiohikvision/).
- **Tested on real hardware.** Every behaviour it relies on was measured on a
  real door station (a DS-KD8003-IME1(B)), and calls are answered, refused and
  hung up on it.

## Features

- **The doorbell rings in Home Assistant.** The door station's VoIP line registers
  with Home Assistant and calls it: the visitor hears it ring, and the doorbell
  event fires.
- **Answer, hang up or refuse** from buttons, automations or the cards; every
  command names its call, so a late tap never touches the next visitor.
- **Talk to the visitor.** During a call your microphone goes to the door with the
  call; outside a call, through the door's speaker.
- **See and hear the visitor**: the camera of the door station, played with
  WebRTC, and the visitor's voice from the call itself once answered, in every
  browser (an iPad too).
- **Open the doors** wired to the door station, one button each.
- **Tune the door station** from Home Assistant: the image of its camera, its
  volumes, how long each door stays open, how long a call may last and its voice
  prompt, the date and name written over its video and how often its streams send
  a whole picture, within the ranges it reports.
- **See motion** in front of the door: a motion sensor, pushed by the door station
  as it happens, and its motion detection switched and tuned from Home Assistant;
  how often it comes is counted, charted by hour and graphed by day as the visits.
- **Manage its touch screen** (a DS-KD-TDM module): its brightness, theme, home
  page and key tone; the pictures it shows while nobody uses it (add one from a
  file, choose the one shown and see it in Home Assistant); and the text over them.
- **Voicemail**, if you want it (off by default): a ring nobody answers is
  answered after a delay, a greeting is said through a TTS entity, and the
  visitor's message is recorded in Home Assistant's media.
- **Your phones ring with the door**: a notification with the door's picture,
  through focus modes, with **Answer**, **Open door** and **Reject** on it.
- **Knows when the door cannot call**: a VoIP sensor (its SIP registration), and a
  repair issue whose fix points the door station's VoIP line at Home Assistant.
- **Tells how its doors open**: by card, password, exit button or from afar, and
  its alarms (forced open, not closed, tampered with), as an event; a door can be
  held open.
- **Shows how loaded it is**: its CPU and how many clients stream its video, and
  what each input and output is wired for; and how far its clock is from Home
  Assistant's, with a repair issue when it is minutes off.
- **Shows what its home page shows**: how many persons, cards, fingerprints and
  access log entries it holds and can hold, its wired network and Hik-Connect,
  the devices linked to it; and its model, serial number and firmware, as
  entities.
- **See when visitors come**: every visit is counted (answered, a message left,
  missed, refused); a 24-hour clock shows the hours the door rings, over the last 4
  weeks (the options choose from 1 week to a quarter), and Home Assistant's
  statistics graph the visits of each day, stacked by how they ended.

## Use cases

- A wall tablet or the phones of the household as the indoor station, with no
  Hikvision monitor and no cloud account.
- A notification with the visitor's picture when someone rings, and the door
  opened from it.
- Automations: a light at the door when it rings at night, the call refused while
  nobody is home, the gate opened for a known visitor.

## Installation

From the [Marketplace](https://www.home-assistant.io/integrations/marketplace/)
of Home Assistant:

[![Open your Home Assistant instance and open Hikvision Virtual Indoor Station in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=webysther&repository=ha-hikvision-virtual-indoor-station&category=integration)

1. Open the link above, or **Settings → Marketplace → Add from link**, and add
   `https://github.com/webysther/ha-hikvision-virtual-indoor-station`.
2. Open **Hikvision Virtual Indoor Station** and install it.

Home Assistant 2026.10 or newer.

## Configuration

**Settings → Devices & services → Add integration → Hikvision Virtual Indoor
Station**, then:

| Field | What to give |
| --- | --- |
| Host | The IP address or name of the door station on your network |
| Username | An account of its web page (its admin account works) |
| Password | The password of that account |
| Ring in Home Assistant | Off unless checked: its button rings in Home Assistant, which answers and talks. Without it, its doors, camera, motion and access work, and the rest of this section is not needed |

For its calls, point the door station at Home Assistant, in its web page:

1. **System and Maintenance → System Configuration → Network → Device Access →
   VoIP**, line **VoIP1**:
   - turn on **Enable VoIP Gateway**;
   - **Server IP Address**: the address of Home Assistant; **Server Port**:
     5060;
   - **Register User Name** and **Number**: a number for the door station, such
     as `100` (Home Assistant does not check the **Registration Password**);
   - **Display User Name**: a name for the door station;
   - **Expiry Time** can stay at 60 minutes: Home Assistant shortens it to 10;
   - leave **Enable P2P** off.

   Once saved, **Registration Status** shows **Registered**.

   ![The VoIP line of the door station, registered with Home Assistant](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/voip.png)

2. **Video Intercom → Call Parameters → Number Settings**: map the room of the
   call button (room 1) to the SIP line. The door's screen shows its name during
   calls.

   ![Room 1 mapped to the SIP line](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/number-settings.png)

3. **Video Intercom → Call Parameters → Call Priority**: **Telephone Gateway**
   as **Priority1**, so the button calls Home Assistant. Its **Ring Duration**
   is how long a call rings before it is missed (the **SIP ring duration**
   entity changes it later).

   ![Telephone Gateway as the first call priority](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/call-priority.png)

4. Set the SIP audio to G.711 only.

The **VoIP** sensor turns on once the door station registers. If it
stays off, a repair issue comes after ten minutes: its fix shows where the VoIP
line registers now, and on **Submit** points it at Home Assistant (step 1, but
for its number, name and password, which stay as they are; it is read back).
Steps 2 to 4 stay yours. The address, account and password can be changed later
with **Reconfigure**.

### Options

**Configure** on the door station's entry opens a menu of its options, each
saved on its own: **Call** (whether its button rings in Home Assistant, and how its calls are read), its
[**Voicemail**](#voicemail) (off by default), its **Charts**, the defaults of
its **Cards** and the [**Entities**](#entity-groups) it shows. The defaults use what Home Assistant ships; a change applies from
the next call, and a call in progress goes on.

| Option | Choices |
| --- | --- |
| Ring in Home Assistant | Whether its button rings in Home Assistant (off by default; on for a door station added before this option). Off, what only the calls bring leaves Home Assistant: the call, the doorbell, the visits, the voicemail, the VoIP sensor and the buttons of the call; the phones do not ring, and port 5060 is not opened unless another door station calls. The door station reloads to take the change, which ends a call in progress |
| Call sound | What reads the door's sound during a call: Python's standard library (default) or aiortc |
| Call video | What receives the door's video of a call, when a card asks for it on answering (`video: sip`): PyAV (default) or aiortc |
| Period | The days the charts of the visits and of the motion cover (their clocks, and the days of the dashboard), today the last: 1 week, 2 weeks, 1 month (4 weeks, the default), 2 months or 1 quarter (12 weeks) |
| Motion periods | How many hours each period of the motion chart's day lasts, counted from midnight: 4, 6 (default), 8 or 12 hours |
| Cards | The defaults of the door station's [cards](#dashboard-and-card), applied at once: each card follows them for what its own configuration leaves out |

aiortc is not installed with Home Assistant: choosing it installs it, as Home
Assistant installs an integration's requirements, and the options refuse it when
it cannot be (the log says why). It is not a requirement of the integration, as
it holds PyAV back: a newer Home Assistant could not install it, and would then
not load the integration at all. If it goes away later (an update of Home
Assistant), it is installed again when the door station loads, and a repair issue
says so when it cannot be; the calls are read with the defaults meanwhile.

### Entity groups

**Configure → Entities** chooses the groups of entities the door station shows:
until they are chosen, Device status, System, Visits and Motion history, what the
dashboard shows (a door station set up before 2026.12.8 keeps them all). Each
group follows a section of the door station's web page, or a history Home
Assistant keeps. Unchecking a group removes its entities from Home Assistant,
and checking it again brings them back; the door station reloads to take the
change, which ends a call in progress. What the door station is for is in no
group, and always shows: the call, the doorbell, the access, the motion, the
cameras, VoIP, and the buttons of the doors and of the call. With its calls off,
what they bring is left out, the visits included.

| Group | Entities | Picture |
| --- | --- | --- |
| Image | Day/night mode, Day/night sensitivity, Brightness, Contrast, Saturation, Sharpness, WDR, WDR level, Backlight compensation, Backlight compensation area, Power line frequency, Date on video, Name on video | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/image.png" alt="The entities of the group Image" width="240"> |
| Video | Main stream video codec, Main stream resolution, Main stream frame rate, Main stream bitrate control, Main stream video quality, Main stream maximum bitrate, Main stream I-frame interval (the same for each other stream) | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/video.png" alt="The entities of the group Video" width="240"> |
| Audio | Main stream audio codec (the same for each other stream); Microphone volume, Speaker volume, Call volume | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/audio.png" alt="The entities of the group Audio" width="240"> |
| Call settings | Maximum call duration, Maximum message duration, Maximum ring duration | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_settings.png" alt="The entities of the group Call settings" width="240"> |
| Call priority | SIP ring duration | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_priority.png" alt="The entities of the group Call priority" width="240"> |
| Press button to call | Call button number, Button backlight | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_buttons.png" alt="The entities of the group Press button to call" width="240"> |
| Doors | Door open time, Door name, Hold door open (one per door); Voice prompt when a door opens, Door voice prompt | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/doors.png" alt="The entities of the group Doors" width="240"> |
| Motion detection | Motion detection, Motion sensitivity | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_detection.png" alt="The entities of the group Motion detection" width="240"> |
| Device status | Persons, Person capacity, Cards, Card capacity, Fingerprints, Fingerprint capacity, Access log entries, Access log capacity, Linked door stations online, Linked door stations offline, Linked indoor stations online, Linked indoor stations offline, Wired network, Hik-Connect | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/status.png" alt="The entities of the group Device status" width="240"> |
| System | Model, Serial number, Firmware, Clock offset, CPU usage, Video sessions, Input N, Output N, Event connection, Restart | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/system.png" alt="The entities of the group System" width="240"> |
| Visits | Visits, Answered visits, Visits with a message, Missed visits, Rejected visits, Visits this hour, Visits today, Visits by hour | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/visits.png" alt="The entities of the group Visits" width="240"> |
| Motion history | Motion events, Motion this hour, Motion today, Motion by hour | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_history.png" alt="The entities of the group Motion history" width="240"> |

Step by step, from the door station to the dashboard and the phones:
[the tutorial](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/docs/tutorial.md).

## Dashboard and card

The integration brings its own card and dashboard: there is nothing else to
install.

- **The dashboard**: **Settings → Dashboards → Add dashboard → Hikvision Virtual
  Indoor Station**. It has a view for each door station: its card, and beside it
  what the door station sees now (the visits and the motion of this hour and of
  today) and whether it is reached (VoIP, the event connection, the wired network,
  Hik-Connect); then its motion and its visits, side by side on a wide screen, one
  under the other on a phone. The motion, in blue, is for a door station
  that notifies it: when its camera sees it, its motion in each period of the day (of 6 hours by default), and how
  often on each day. The visits: when the door rings (a 24-hour clock), and the
  visits of each day, stacked by how they ended, both over the period of the
  options (4 weeks by default). Green is answered, blue a message left, amber missed
  and red refused, as the keys of the card. The days are a statistics graph of Home
  Assistant, from the counters' long-term statistics. Home Assistant starts
  those of a counter the day it comes; the days its log already kept (up to 12
  weeks) are filled in an hour later.
- **The card**: **Hikvision Virtual Indoor Station** in the card picker of any
  dashboard, with a visual editor. It is laid out like the screen of an indoor
  station:
  - the door's camera, live while the door rings, during a call or while you
    monitor, and its picture otherwise; on top of it, the name of the door
    station and the state of the call while there is one;
  - **Answer** and **Reject** while the door rings, **Hang up** once answered,
    **Monitor** while idle, and **Mute ringer** for this browser;
  - **Talk**: hold it (or the space bar on it). Your voice goes with the
    call, or through the door's speaker while idle, and the door's sound is
    muted while you talk, unless the card is set to talk over it;
  - on the right of the same row, a key for each door that opens, named as the
    door (the name the door station gives it, or the one given to its button),
    and your shortcuts;
  - the screen stays on while the door rings, during a call and while you
    monitor (over HTTPS, where the browser allows it).

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/visits.png" alt="The visits of a door station: when the door rings, and the visits of each day by how they ended" width="360">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/motion.png" alt="The motion of a door station: when it is seen, and the motion of each day" width="360">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card-editor.png" alt="The visual editor of the card" width="440">
</p>

```yaml
type: custom:hikvision-indoor-station-card
# The door station (its device); the first one when left out
device_id: 0123456789abcdef0123456789abcdef
# hold (the default) or toggle: press once to talk, once to stop
talk_mode: hold
# false: the door is still heard while you talk (both ways at once). Best
# with headphones, or a device that cancels its own echo (phones, iPads)
mute_while_talking: true
# The video while the door rings and during a call: webcodecs (the default,
# decoded by the browser, fastest to start), player (the camera player,
# WebRTC or HLS) or sip (the call's own video once answered). Each falls
# back to the next. Monitoring always decodes the stream with its sound
video: webcodecs
# true: the camera stays live while the line is idle (a screen on the wall),
# silent, with Monitor lit; tapping Monitor turns it off until the next call
always_live: false
# Other entities: buttons are pressed, scenes and scripts turned on,
# automations triggered, the rest toggled
shortcuts:
  - light.porch
  - entity: scene.welcome
    name: Welcome
    icon: mdi:hand-wave
# false: the keys show their icons only
show_name: true
# false: no name and no call state on top of the camera
show_state: true
# false: hides that key
show_answer: true
show_hang_up: true
show_monitor: true
show_talk: true
show_ringer: true
# Keys per row (1 to 12), or rows of keys (1 to 4); without them, one
# row while they fit. A last row with fewer keys is centred
# columns: 3
# rows: 2
```

The door station's options (**Configure → Cards**) set the defaults of all its
cards: everything above but `device_id`. A card follows them for what its
configuration leaves out, so several cards share one setup, and a card replaced
on a dashboard keeps it. The visual editor shows them and writes only what
differs. `columns` and `rows` go together: a card that sets either takes neither
from the defaults (`columns: auto` keeps the automatic layout).

Browsers hold the sound of a page until it is tapped: the card asks for a tap
when the door rings before that. Phones also play the door's sound only from a
tap: **Answer** and **Monitor** turn it on, and when a call is answered from a
notification the card asks for a tap to hear the door. The card plays the door's
sound itself, not the camera player: during a call it comes from the call, and
while you monitor from the door's stream. So a browser whose camera player has
no G.711 sound (an iPad, which plays the camera with HLS) hears the door too.
Monitoring does so whatever `video` says, since the camera player is silent
when it plays HLS (the Home Assistant apps often do).
A call is heard only on the device that answered it: other screens open on the
same door station show it without sound, and their **Answer** joins it there too.
Talking needs Home Assistant opened over HTTPS.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/media-flow.svg" alt="How the door's video and sound reach you: the door station's camera and sound go to Home Assistant, which sends both on to the card; the browser decodes the video and the card plays the sound">
</p>

## Mobile apps

Each phone or tablet with the Home Assistant app (**Mobile App**, as Home Assistant
calls it) can ring with a door station: **Settings → Devices & services →
Hikvision Virtual Indoor Station**, then **Add mobile app** on the door station.

| Field | What it does |
| --- | --- |
| Mobile app | A device of the Home Assistant app (Mobile App) |
| Do not disturb | The mobile app is not notified when this door station rings |
| Can open the door | The notification has a button that opens the door |

The last two can be changed later (**Reconfigure** on the mobile app); adding or
changing one does not interrupt a call. Each mobile app is also a device of its
own, **<mobile app> at <door station>**, with a **Do not disturb** switch, for a
dashboard or an automation (quiet at night). When the door rings, each mobile app gets
a notification with the door's picture, delivered at once (time-sensitive on
iOS, high priority on Android), with:

- **Answer**: opens the indoor station panel, a page with the door station's
  card, which answers that call;
- **Open door**: opens the first door with a lock, in the background (an iPhone
  asks to be unlocked first);
- **Reject**: the door station shows busy.

The buttons work only while their call lasts, and the notification goes away
once the call is answered elsewhere, missed or over. A tap on the notification
opens the panel without answering. A mobile app that leaves Home Assistant has a
repair issue, whose fix removes it from the door station.

## Touch screen

A door station with a touch screen module (DS-KD-TDM) has a second device, its
**touch screen**, linked to the door station's. Its settings are entities:
**Brightness**, **Theme** (`dark`, `light`), **Home page** (`dial`, `contacts`,
`callbutton`, `card`) and **Key tone**.

**Configure → Sub modules** lists the modules plugged into the door station, as
its web page lists them (model and id), and reads those checked: none by default
(a door station set up before 2026.12.8 keeps reading its touch screen).
Checking the touch screen's adds it to Home Assistant, with its entities;
unchecked, the door station no longer reads it.

While nobody uses it, the screen shows one of the JPG pictures the door station
keeps (5 at most on a DS-KD8003). **Picture shown** (a select) chooses it among
them; **Picture shown** (an image) shows it in Home Assistant, when Home Assistant
added it: the door station never gives its pictures back. While the screen shows
a picture added on the door station's web page, the image is unavailable: add
that picture through Home Assistant (`add_screen_picture`) to see it. **Text** and **Show text**
are the text over the pictures (64 characters at most).

Two actions add and remove the pictures:

| Action | Field | What it does |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.add_screen_picture` | `config_entry_id` | The door station |
| | `file` | The picture: a file in a folder Home Assistant may read (`allowlist_external_dirs`, which holds `/config/www`) |
| | `name` (optional) | Its name, in letters and digits; the file's name by default |
| | `show` (optional) | Show it at once (`true` by default) |
| `hikvision_virtual_indoor_station.remove_screen_picture` | `config_entry_id` | The door station |
| | `picture` | Its name, as **Picture shown** lists it (`welcome.jpg`) |

A picture is made to fit the screen first: turned as it was taken, made smaller to
fit its window (600 × 1024 on a DS-KD8003) and saved as a JPG small enough for the
door station (1 MB). For example, a Christmas picture in December:

```yaml
triggers:
  - trigger: template
    value_template: "{{ now().month == 12 and now().day == 1 }}"
actions:
  - action: hikvision_virtual_indoor_station.add_screen_picture
    data:
      config_entry_id: YOUR_ENTRY_ID
      file: /config/www/christmas.jpg
```

## Voicemail

When nobody answers, Home Assistant can: after a delay it answers the ring, says
a greeting through a text-to-speech (TTS) entity, plays a tone and records what
the visitor says, then hangs up. It is off by default; turn it on in the door
station's options (**Configure → Voicemail**):

| Option | What it does |
| --- | --- |
| Voicemail | On or off (off by default) |
| Answer after | Seconds the door rings before Home Assistant answers, 5 to 118 (30 by default). It must stay below the door station's **SIP ring duration** (30 to 120 s on a DS-KD8003), after which the door gives up: the options refuse a longer delay, and if the ring duration is shortened later, voicemail answers 2 s before it ends (the log says so) |
| Voice of the greeting | The TTS entity that says the greeting (Home Assistant Cloud, Piper, Google Translate...) |
| Greeting | What the visitor hears before the tone. Empty: the tone only |

The message, 30 seconds at most, is a WAV in Home Assistant's media
(**Media** > **My media** > `hikvision_virtual_indoor_station` > `voicemail`,
named after when it was recorded), kept 8 weeks and then
deleted. The doorbell tells it with the event `voicemail`, whose `recording` is
the message's media source id (`media-source://media_source/local/...`, playable
on a media player); the phones get a notification that opens the media. While
voicemail holds the call the Call sensor is `voicemail`, and the visit is
counted as a message left (a visitor who leaves before the tone is a missed
call).

Home Assistant must be able to write into its media folder. In a container
(Docker) that folder is `/media` by default: mount a folder of the host there,
one the user Home Assistant runs as may write (its `PUID` in LinuxServer's
image); without it the messages are refused, or lost with the container:

```yaml
services:
  homeassistant:
    volumes:
      - ./media:/media
```

Without a mount, `media_dirs` in `configuration.yaml` can point at a folder of
the configuration instead (`local: /config/media`).

When the message cannot be written, the log says why, and it is lost.

Answering from a card meanwhile (Answer, or Talk once joined) takes the
call over: the greeting or the recording stops, and nothing is kept. A call
answered, refused or over before the delay is left alone.

> [!IMPORTANT]
> Recording visitors may need their consent, or at least a notice at the door,
> where you live (privacy and data protection laws, such as the GDPR in the
> European Union or the LGPD in Brazil). You are responsible for using it
> lawfully: say in the greeting that the message is recorded, and check your
> local rules before turning it on. That is why it is off by default.

## Ringback tone

While the door station rings, the visitor hears its ringback tone. Two actions
change it:

| Action | Field | What it does |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.set_ringback_tone` | `config_entry_id` | The door station |
| | `file` | The sound (MP3, WAV, OGG...): a file in a folder Home Assistant may read (`allowlist_external_dirs`, which holds `/config/www`) |
| | `name` (optional) | Its name, in letters, digits, `-` and `_`; the file's name by default |
| `hikvision_virtual_indoor_station.remove_ringback_tone` | `config_entry_id` | The door station, which rings with its own tone again |

The sound is made the WAV the door station takes first: mono, 8 kHz, cut to its
size (800 KiB on a DS-KD8003, some 50 seconds). A door station that takes no
ringback tone refuses the action.

## Removal

**Settings → Devices & services → Hikvision Virtual Indoor Station**: **Delete**
in the three dots of the door station removes it, with its device and entities.
Then point the VoIP line of the door station elsewhere (or disable it), and
uninstall the integration from the Marketplace. A mobile app alone is removed
with **Delete** in the three dots of its line, under its door station. The
visits and the motion of a door station are forgotten with it, and the copies
of the pictures added to its touch screen.

## How the data is updated

How each part of the door station reaches Home Assistant:

```text
                            Door station
   ┌───────────────────────┬──────────────┬────────────────────────┐
   │ SIP  UDP 5060         │ RTSP 554     │ ISAPI HTTP 80          │
   │ (the door calls HA)   │ (HA asks)    │ (HA asks)              │
   ▼                       ▼              ▼                        │
┌─────────────── Home Assistant (integration) ──────────────────┐  │
│ sip.py CallServer       live.py (LiveHub)                     │  │
│  ├ ring/answer/BYE       └ H.264 + G.711 ─► card (WebCodecs)  │  │
│  ├ call audio (RTP) ─► card (door-sound.js)                   │  │
│  └ station.py ─► Call sensor, Doorbell event, phones,         │  │
│                  voicemail, visits (VisitLog)                 │  │
│                                                               │  │
│ GET /ISAPI/Event/notification/alertStream ◄───────────────────┼──┤
│  (a connection that stays open; the door writes a VMD         │  │
│   "active" frame every few seconds while it sees motion)      │  │
│   └ EventMonitor ─► Motion (on; off when the frames stop)     │  │
│                       └ MotionLog: counts each "on" per 15 min│  │
│                         ─► Motion events / by hour            │  │
│                                                               │  │
│ Polls (ISAPI GET):                                            │  │
│   HealthCoordinator    1 min  outputs, CPU, sessions ◄────────┼──┤
│   SettingsCoordinator  5 min  settings, inputs, doors, ◄──────┼──┤
│                               clock, home page                │  │
│   AccessCoordinator   10 s    access log ─► Access event ◄────┼──┘
└───────────────────────────────────────────────────────────────┘
```

- **Calls are pushed**, as they happen: the door station calls Home Assistant over
  SIP, and the call sensor, the doorbell event and the cards change at once.
- **Motion is pushed** too: Home Assistant keeps the door station's alert stream
  open, and the motion sensor is unavailable while it is closed.
- **Once a minute** the door station is asked what its outputs drive and how
  loaded it is (three small requests): its entities are unavailable while it does
  not answer. A door whose output no longer drives a lock loses its button, and
  gets it back with its lock (the entry reloads).
- **Every 10 seconds** its access log is read for what happened at its doors (one
  search): the door station does not push it, and the access event shows it within
  that delay.
- **Every 5 minutes** its settings and inputs are read, whether each door is held
  open, its clock, what its home page shows, and the pictures and text of its touch screen: a door station streaming its video runs its CPU high, so
  what rarely changes is read less often. A setting changed from Home Assistant
  is read back at once.
- **The registration**: the door station registers every 10 minutes at most, and
  sends a keepalive every 20 seconds while it does.
- **The camera** streams on demand; its picture is taken when a dashboard asks.
- **The phones** are notified when the door rings, and the notification is taken
  back when the call is answered elsewhere, missed or over.
- **The visits** are counted as each call ends, and those of the last 12 weeks are
  kept in Home Assistant (when the door rang and how the call ended, nothing about
  the caller). The charts are drawn when a dashboard shows them.
- **The motion** is counted each time the motion sensor turns on, by quarter of
  an hour, and that of the last 12 weeks is kept in Home Assistant (how many
  times, never a picture).

## Known limitations

- **One SIP server, port 5060.** It cannot run next to another SIP server on the
  same port, such as the Voice over IP integration. With the calls of every door
  station off, the port is left free.
- **G.711 only.** The Opus and G.722.1 of the door stations are non-standard.
- **The talk time of the door station** ends the call (90 seconds by default):
  raise it with its **Maximum call duration** entity.
- **Half duplex.** The door station's echo canceller lowers the visitor's voice
  while you talk: talk by turns. The card mutes the door while you talk;
  `mute_while_talking: false` keeps it heard, at the risk of an echo from a
  loudspeaker near the microphone.
- **Talking needs HTTPS** in the browser (the microphone).
- **Three buttons on Android**: a notification opens the first door with a lock
  only.
- **The notifications need the phone online**: they go through the push service
  of the Home Assistant app, which limits how many a phone gets a day.
- **The touch screen's pictures**: the door station never gives them back, so only
  those added from Home Assistant can be seen in it. It shows one at a time.

## Troubleshooting

- **Adding it says "Config flow could not be loaded: Invalid handler specified".**
  Home Assistant has not loaded the integration yet: restart it after downloading
  the integration from the Marketplace (and after each update), then add it. If it
  still says so, Home Assistant could not install its libraries or load it: in
  **Settings → System → Logs**, search for `hikvision_virtual_indoor_station` and
  `aiohikvision`, and attach those lines to an issue with your Home Assistant
  version and installation type. The [diagnostics](#diagnostics) need the door
  station set up, so they do not exist yet.
- **The log says "aiohikvision 0.2.11 is loaded, and this integration needs …".**
  Another integration installed its own release of aiohikvision, the library this
  integration is built on, and Home Assistant runs every integration in one Python
  process, with one release of each library: the one loaded first stays until it
  restarts. Hikvision Bridge 0.9.26 and older require aiohikvision 0.1.6, and
  0.9.27b1 to 0.9.29 require 0.2.11 or older: they share this integration's up to
  2026.12.15b1, not that of the later releases, which require aiohikvision 0.3. Update
  that integration to a release that accepts this integration's, or disable its
  entries, then restart Home Assistant. No release of Hikvision Bridge accepts
  aiohikvision 0.3 yet: until one does, keep this integration at 2026.12.15b1 or
  older next to it (Redownload it at that release in the Marketplace), or disable
  one of the two.
- **A card shows "Configuration error" after an update or a restart.** The page
  opened while Home Assistant was starting, before the integration offered its
  card, and a page loads the cards of the integrations only when it opens: reload
  it (in the Home Assistant app, pull the dashboard down).
- **The button does not ring.** Its calls must be on in its options
  (**Configure → Call**). Then check the **VoIP** sensor. Off: the
  VoIP line does not point at Home Assistant (see Configuration), or port 5060 is
  blocked between them. A repair issue points the line at Home Assistant, or
  says the line already does.
- **A repair issue says the door station seems to reach Home Assistant from
  another address.** Home Assistant hears a door station only from its own
  address, the one it was set up with, and ignores SIP from any other. When they
  are on different networks (subnets, VLANs), a router between them may change
  the door station's address (NAT, masquerading): its SIP then arrives from the
  router's and is ignored, while its video and settings, which Home Assistant
  asks for, still work. Have the router pass the traffic between the two networks
  without changing the door station's address, and let UDP from the door station
  to Home Assistant through: port 5060, and the ports each call chooses. With the
  debug logs on, each ignored datagram is logged with its address (`Dropped …
  not a door station`). On the machine that hosts Home Assistant (a Proxmox host,
  say), `tcpdump -ni <its interface> udp port 5060` shows whether the door
  station's SIP arrives, and from which address.
- **Setup is retried, saying port 5060 is taken.** Another SIP server listens there:
  stop it, or the Voice over IP integration.
- **The door station beeps three times and shows nothing.** No SIP server answered:
  Home Assistant was off or unreachable.
- **No sound to the door, or a choppy one.** Set the SIP audio of the door station
  to G.711 only.
- **The call ends by itself after 90 seconds.** That is the talk time of the door
  station: raise it with its **Maximum call duration** entity.
- **Door 2 has no Open door button.** Its output rings a doorbell or drives
  nothing (see its **Output** sensor): set it to Electric Lock in the web page of
  the door station (Access Control → I/O Settings), and the button comes back.
- **Access says Not closed after every opening.** The door contact input (input
  1) is on with no sensor wired to it, so the door station never sees the door
  close: wire one, or turn the input off in its web page.
- **A phone does not ring.** Allow the notifications of the Home Assistant app on
  it, and check that it is not in **Do not disturb** for this door station. Its
  app must be signed in: Home Assistant then has its notify action
  (`notify.mobile_app_<its name>`).
- **The video takes long to start.** Turn on **Preload camera stream** in the
  settings of the door station's camera: its stream is then always ready (it
  keeps one stream of the door station open). Or lower the **I-frame interval** of
  its stream (turn it on first; 60 frames, 2 seconds, on a DS-KD8003): a viewer
  waits for the next whole picture, and a shorter interval costs bandwidth.
- **The snapshots on the phones show the door station's name.** Its camera writes
  it over its picture: turn **Name on video** off (turn it on first).
- **A repair issue says the clock of the door station is wrong.** It stamps its
  access log, its snapshots and the date over its video with it: in its web page,
  have it set by NTP from a time server it reaches, in your time zone. The
  **Clock offset** sensor (turn it on first) follows it.
- **A repair issue says the door station rings Home Assistant late.** Its button
  calls its targets by priority (its **Call Priority**), and its VoIP line is not
  in the first one: Home Assistant rings only after the targets before it went
  unanswered (60 seconds by default). The issue's fix puts the VoIP line in the
  first priority; the targets already there ring together with it.
- **The video lags or freezes.** Look at **Video sessions** and **CPU usage**:
  every client that streams the door station (Home Assistant, a recorder, the
  Hik-Connect app) loads it, and with its CPU near 90% the video slows down
  (**CPU usage** is disabled by default: enable it to watch it, see the table below).
  Stream it from fewer places, or play its **Sub stream** camera (turn it on
  first): a smaller picture, lighter for the door station and the phone.
- **To see what the card does.** Open the browser's console (on a computer, F12;
  on a phone, through remote debugging) and filter it by
  `hikvision-indoor-station`. The card tells there, one line per change: how it
  plays the video and why (WebCodecs or Home Assistant's player, and which
  player: WebRTC, HLS), how long the first picture took, its codec and size, why
  WebCodecs failed, when the browser holds the sound or the ring until a tap,
  the call's states and the talk. No addresses: paste it into an issue. In the
  Home Assistant app, whose console is out of reach, the same lines go to Home
  Assistant's log while its debug logs are on (see below).

Before opening an issue, turn on the debug logs (**Settings → Devices & services →
Hikvision Virtual Indoor Station → Enable debug logging**), restart the
integration, do what fails, then turn them off: Home Assistant downloads the log.
It is short and says what a fix needs, once: how the door station was recognised
(model, firmware, what it can do, the behaviours set for its model), what was set up
(doors, inputs, outputs, speaker, cameras, SIP), its streams, and each request that
fails. Attach it with the [diagnostics](#diagnostics): they hold the door station's
report, read without changing anything and without addresses, names or the
account.

## Diagnostics

The diagnostics are a file that says what a door station is, how it was set up and
what it answers: the first thing an issue about it needs. To download them:

1. **Settings → Devices & services → Hikvision Virtual Indoor Station**.
2. In the three dots (⋮) of the door station's line, **Download diagnostics**.
   Its device page has the same, in the three dots of its device info.

Home Assistant saves a JSON file. When something fails, turn on the debug logs
first: **Enable debug logging** in the same menu, reload the integration, do what
fails, download the diagnostics, then **Disable debug logging**: Home Assistant
downloads the log. Attach both.

What they hold:

- The version of the integration, and the entry: its port, but not the address,
  the account nor the password, which are masked. Its options, without the
  voicemail's greeting (it may name the household).
- The door station: model, firmware, hardware and device type; its doors,
  speaker, RTSP port and streams (codec, size, frame rate, bitrate, sound); its
  SIP registration (whether it is registered, its user agent, when it runs out); how many
  SIP datagrams came from other addresses and were ignored, and how many
  keepalives arrived (counts, never where from);
  its latest call (its state, how it ended, its times and token, without the SIP
  Call-ID, the caller or the callee) and the packets of its sound; its load (CPU, video
  sessions), inputs and the values of its settings, without its doors' names.
- The phones: whether each is in do not disturb, may open the door and has a
  notify action; not who they are.
- How many visits and motion detections are kept, never when.
- The door station's report, made by aiohikvision: the documents it answers over
  ISAPI, read with GET only (what it is, its capabilities, streams, inputs and
  outputs, events, intercom and access control), whole, with what the library
  makes of them (the behaviours set for its model and firmware, what it did not
  recognise, the requests that failed). They are anonymized: its IPv4 addresses
  are replaced by addresses of the documentation ranges (192.0.2.x, the same one
  wherever it appears); the account, the serial numbers, the MAC addresses, the
  device IDs, UUIDs, IPv6 addresses, tokens, keys and passwords are masked, and so
  are the names people give (the device, its channels, doors and ports, its host
  name, Wi-Fi network, location and contact). The report never reads its users,
  cards, faces, pictures, access log, certificates, Wi-Fi, network interfaces nor
  notification hosts.

Masked values read `**REDACTED**`. The file is meant to be attached to an issue as
it is, but have a look at it first: a value you would rather keep may still be
somewhere in it. Attach it to an issue in
[the issue tracker](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues),
with what you did, what you expected and what happened.

## Supported devices

Hikvision video door stations with standard SIP (a VoIP line) in their firmware.

| Model | Firmware | State |
| --- | --- | --- |
| DS-KD8003-IME1(B) | V3.7.3 | Tested: calls, talk, doors, video, settings |
| DS-KV6113-WPE1(C) | V2.2.65 | Reported by a user: calls, voicemail, video, settings |
| Other models of the DS-KD8003 series | V3.7.1 build250709 or newer | Supported, not tested yet |
| Other DS-KD and DS-KV door stations with a VoIP line | With standard SIP | Expected to work, not tested yet |
| DS-KD-TDM touch screen module (on a DS-KD8003) | V1.0.3 | Tested: settings, pictures, text |

Older firmware of the DS-KD8003 series has only Hikvision's own calls (P2P), which
the integration does not speak. Tried it on another model? Please
[open an issue](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues)
with its model and firmware, whether it worked or not, and it joins the table.

## Entities

| Entity | What it does |
| --- | --- |
| Main stream (camera) | The door's picture and sound (RTSP), and snapshots |
| Sub stream (camera, disabled by default) | The same, lighter to play (720p on a DS-KD8003); one camera per other stream of the door station |
| Doorbell (event) | `ring`, `answered`, `rejected`, `missed`, `ended`, with the call's id; `voicemail`, with the message (`recording`) |
| Call (sensor) | `idle`, `ringing`, `answered`, `voicemail` |
| VoIP (diagnostic) | On while the door station can call Home Assistant |
| Motion (binary sensor) | On while the door station's camera sees motion; only when the door station notifies it |
| Open door (button) | One per door whose output drives a lock, named after the door when the door station's web page names it (**Open Gate**), else numbered when the door station has several doors; a door whose output rings a doorbell, or drives nothing, has none |
| Hold door open (switch, disabled by default; one per door with a lock, numbered when there are several) | Holds the door open: its lock stays open until the switch is turned off; only when the door station's remote control does it |
| Access (event) | What the door station's access log tells, with the door: `card`, `password`, `exit_button`, `remote`, `indoor_station` (how a door opened), `held_open`, `forced_open`, `not_closed`, `open_too_long`, `tamper`; who held the card stays out |
| Output (diagnostic) | What a changeable output drives: `electric_lock`, `doorbell`, `disabled` |
| Input (diagnostic) | What a changeable input is wired for: `door_contact`, `exit_button`, `disabled` |
| CPU usage, Video sessions (diagnostic) | How loaded the door station is: its CPU, and how many clients stream its video. CPU usage is disabled by default: each read of the CPU (every minute while it is enabled) writes an entry to the door station's access log, which keeps only its latest entries and would lose the real ones |
| Visits, Answered visits, Visits with a message, Missed visits, Rejected visits (sensors) | How many visits came, and how many ended in each way (answered, a message left, missed, refused): counters whose statistics give the visits of each day, week or month; the four ways add up to all the visits |
| Visits this hour, Visits today (sensors) | How many visits rang since the hour, and the day, began (in Home Assistant's time zone); a visit counts once its call is over, at the hour it rang |
| Visits by hour (image) | A chart: when the door rings (24 hours), over the period of the options (the last 4 weeks by default); green answered, blue a message left, amber missed, red refused |
| Motion events (sensor) | How many times the camera saw motion start: a counter whose statistics give the motion of each day, week or month; only when the door station notifies motion |
| Motion this hour, Motion today (sensors) | How many times the camera saw motion start since the hour, and the day, began (in Home Assistant's time zone); only when the door station notifies motion |
| Motion by hour (image) | A chart: when the camera sees motion (24 hours, with its motion in each period of the day), over the period of the options (the last 4 weeks by default); only when the door station notifies motion |
| Answer, Hang up, Reject (buttons) | Act on the current call |
| Restart (button, configuration, disabled by default) | Restarts the door station: it is unreachable for a minute or two, and a call in progress ends. Named by Home Assistant, in its language |
| Microphone volume, Speaker volume, Call volume (configuration) | The volumes of the door station |
| Door open time (configuration) | How long a door stays open, in seconds; one per door |
| Door name (configuration) | A door's name, as the door station's web page sets it (1 to 32 characters on a DS-KD8003); one per door. A new name, here or in the web page, names the door's **Open door** button, its key on the card and the phones' notifications: the integration reloads to take it |
| Maximum call duration (configuration) | How long an answered call lasts before the door station hangs it up, in seconds (90 to 1800 on a DS-KD8003) |
| Motion detection, Motion sensitivity (configuration) | Whether the door station's camera detects motion, and how sensitive it is (1 to 6 on a DS-KD8003) |
| Button backlight (configuration) | When the call buttons light up: `on`, `off`, `auto`, or `custom` (the hours set on the door station's web page) |
| Call button number (configuration, disabled by default; one per button, numbered when there are several) | The room the call button calls (1 to 9999 on a DS-KD8003), which leads to an indoor station or to the SIP number that rings Home Assistant: change it only with Number Settings |
| SIP ring duration (configuration) | How long a call rings Home Assistant before it is missed: the Ring Duration of the call priority of its SIP line, in seconds (30 to 120 on a DS-KD8003) |
| Maximum ring duration, Maximum message duration (configuration, disabled by default) | How long the door station rings an indoor station, and the longest message a visitor leaves; a call to Home Assistant rings for the SIP ring duration instead |
| Voice prompt when a door opens, Door voice prompt (configuration) | Whether the door station speaks when a door opens, and what: `long`, `short`, `doorisopen` |
| Day/night mode, Brightness, Contrast, Saturation, Sharpness, WDR (configuration) | The image of the camera |
| Brightness, Theme, Home page, Key tone (touch screen, configuration) | The settings of the touch screen |
| Picture shown (touch screen, select and image) | The picture the screen shows while idle: choose it, and see it when Home Assistant added it |
| Text, Show text (touch screen, configuration) | The text over the pictures, and whether it shows |
| Date on video, Name on video (configuration, disabled by default) | Whether the door station's camera writes the date and its name over its video and snapshots |
| Main stream video codec, resolution, frame rate, bitrate control, video quality, maximum bitrate, audio codec; the same of the Sub stream (configuration) | The video and sound of each stream, among the choices the door station offers for it: H.264, MJPEG or H.265; its picture size; its pictures a second; a variable bitrate (at a quality, up to its maximum) or a constant one; in kbit/s; G.711 µ-law or A-law. The card decodes H.264 (and H.265 where the browser does) |
| Main stream I-frame interval, Sub stream I-frame interval (configuration, disabled by default) | How often a stream sends a whole picture, in frames (1 to 400 on a DS-KD8003): a viewer waits for the next one |
| Clock offset (diagnostic, disabled by default) | How many seconds the door station's clock is ahead of Home Assistant's (negative: behind) |
| Persons, Cards, Fingerprints, Access log entries (diagnostic) | What the door station holds, as the home page of its web page shows it (Device Capacity): counters whose statistics give their history |
| Person capacity, Card capacity, Fingerprint capacity, Access log capacity (diagnostic) | How many it can hold (2000 persons, 6000 cards, 1000 fingerprints and 1000 log entries on a DS-KD8003): a full access log overwrites its oldest entries |
| Wired network, Hik-Connect (diagnostic) | Its Network Status: whether its wired network is connected, and whether it is online on Hik-Connect (off when not enabled) |
| Event connection (diagnostic) | On while the door station's alert stream is open, which the motion comes from: off, the motion is unknown until the stream opens again by itself. Only with the motion sensor |
| Linked door stations online / offline, Linked indoor stations online / offline (diagnostic) | How many devices are linked to it, as its web page's Device list shows them |
| Model, Serial number, Firmware (diagnostic) | What the door station is, as entities a card can show; read when it is set up |

The settings appear when the door station offers them, with its ranges and
choices. Day/night sensitivity, WDR level, Backlight compensation, its area and
Power line frequency are there too, disabled by default.

## Automation examples

A notification when someone rings (each event changes the state of the doorbell,
even two rings in a row):

```yaml
triggers:
  - trigger: state
    entity_id: event.door_station_doorbell
    not_from: [unavailable, unknown]
conditions:
  - condition: template
    value_template: "{{ trigger.to_state.attributes.event_type == 'ring' }}"
actions:
  - action: notify.notify
    data:
      title: Someone is at the door
      message: "{{ now().strftime('%H:%M') }}"
```

Refuse the calls while nobody is home:

```yaml
triggers:
  - trigger: state
    entity_id: sensor.door_station_call
    to: ringing
conditions:
  - condition: state
    entity_id: zone.home
    state: "0"
actions:
  - action: button.press
    target:
      entity_id: button.door_station_reject
```

## Contributing

See [AGENTS.md](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/AGENTS.md):
how the integration is laid out, its checks and its conventions. The protocol lives
in [aiohikvision](https://github.com/webysther/aio-hikvision).

## Related projects

This integration is one of many projects that bring Hikvision devices to Home
Assistant, made by people who share what they build. Some go well with it:
Hikvision Bridge for your cameras and recorders, installed side by side, and MD
Home for a Hikvision indoor station on your wall. Others take a different path,
and one of them may suit your home better. Take a look!

- [Hikvision Bridge](https://github.com/yannik2480/hikvision_bridge): cameras,
  recorders and door stations over local ISAPI (events, live streams,
  recordings, doors). The ISAPI code of
  [aiohikvision](https://github.com/webysther/aio-hikvision) comes from it.
- [MD Home](https://github.com/kolczan07/MD-HomeAssistant): an Android app that turns
  Hikvision's DS-KH9510-WTE1(B) indoor station into a Home Assistant panel. It
  rings, shows the door, talks and opens it through this integration, next to
  the lights, the heating and the music.
- [Hikvision-Addons](https://github.com/pergolafabio/Hikvision-Addons): an add-on
  built on the Hikvision SDK that exposes the doorbell over MQTT, to answer,
  refuse and hang up calls and open the doors.
- [SIP Indoor Station](https://github.com/arturzx/sip-indoor-station): a SIP
  server and WebRTC audio bridge for SIP door stations, with its
  [integration](https://github.com/arturzx/sip-indoor-station-integration),
  [card](https://github.com/arturzx/sip-indoor-station-card) and
  [add-on](https://github.com/arturzx/hass-addons) in separate repositories.
- [Hikvision Doorbell Integration](https://github.com/acardace/hikvision-doorbell-integration):
  WebRTC two-way audio over ISAPI, with its
  [server](https://github.com/acardace/hikvision-doorbell-server).
- [Hikvision Intercom](https://github.com/schmidt-gabriel/hikvision-intercom-hass-integration):
  doorbell detection and doors over ISAPI.
- [Hikvision Intercom (2-wire)](https://github.com/TimLuist1/hikvision-intercom):
  2-wire intercoms through the Hikvision SDK.
- [Hik-Connect](https://github.com/tomasbedrich/home-assistant-hikconnect):
  smart doorbells through the Hik-Connect cloud, built on
  [hikconnect](https://github.com/tomasbedrich/hikconnect).
- [Intercom HomeKit](https://github.com/DmytryS/intercom-homekit): an add-on
  that makes a door station an Apple HomeKit video doorbell.

Cameras and recorders:

- [Hikvision](https://www.home-assistant.io/integrations/hikvision/), the
  integration that ships with Home Assistant, built on
  [pyHik](https://github.com/mezz64/pyHik).
- [Hikvision NVR / IP cameras](https://github.com/maciej-or/hikvision_next)
  (`hikvision_next`): not maintained, migrate to [Hikvision
  Bridge](https://github.com/yannik2480/hikvision_bridge).
- [homeassistant_hikvision](https://github.com/corvis/homeassistant_hikvision):
  the alert stream as binary sensors.
- [`hikvisioncam`](https://www.home-assistant.io/integrations/hikvisioncam/),
  the legacy camera of Home Assistant, built on
  [hikvision](https://github.com/fbradyirl/hikvision).

Alarm panels:

- [hikaxpro](https://github.com/petrleocompel/hikaxpro): a library for the AX
  PRO alarm panel.

## License

The code is under the
[MIT License](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE).

Hikvision and Home Assistant are trademarks of their owners, named here only to
identify them, without implying their endorsement; this project is not affiliated
with Hikvision. The icon of the integration is original art.
