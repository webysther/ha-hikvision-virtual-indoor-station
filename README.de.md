<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/icon@2x.png" alt="" width="256">
  </picture>
</p>

<h1 align="center">Hikvision Virtual Indoor Station</h1>

<p align="center">Home Assistant als Innenstation deiner Hikvision-Video-Türstation: annehmen, sprechen und die Tür öffnen, von Dashboards und Handys aus</p>

<p align="center">
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/webysther/ha-hikvision-virtual-indoor-station?include_prereleases&label=release&color=41BDF5"></a>
  <a href="https://www.home-assistant.io/integrations/marketplace/"><img alt="Marketplace custom repository" src="https://img.shields.io/badge/Marketplace-custom-41BDF5?logo=homeassistant&logoColor=white"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml"><img alt="Tests" src="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml/badge.svg"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/github/license/webysther/ha-hikvision-virtual-indoor-station?color=41BDF5"></a>
</p>

<p align="center"><a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.md">English</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.zh-CN.md">中文</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.es.md">Español</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.pt-BR.md">Português (Brasil)</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.fr.md">Français</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ar.md">العربية</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ru.md">Русский</a> · <b>Deutsch</b> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.it.md">Italiano</a></p>

Mach Home Assistant zur Innenstation deiner Hikvision-Video-Türstation. Ihre
Taste klingelt in Home Assistant, auf deinen Dashboards und Handys: Du nimmst den
Anruf an, sprichst, legst auf oder lehnst ab, und öffnest die Tür.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card.png" alt="Die Karte einer Türstation im Ruhezustand: ihre Kamera und darunter ihre Tasten" width="600">
</p>

Mehr als 90 Entitäten sind bereits abgebildet.
Ihre Geräteseite in Home Assistant: die Steuerelemente, Sensoren und Ereignisse,
die Einstellungen und die Diagnose der Türstation.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-sensors.png" alt="Die Steuerelemente, Sensoren und Ereignisse einer Türstation: annehmen, auflegen, Tür 1 öffnen und ablehnen; der Anruf, ihre Streams, die Besuche und die Bewegung, mit ihren Diagrammen; der Zutritt und die Türklingel" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-1.png" alt="Die Einstellungen einer Türstation, erster Teil: ihr Bild, ihre Tasten, Lautstärken, Türen und der Hauptstream" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-2.png" alt="Die Einstellungen einer Türstation, zweiter Teil: die Dauer von Gesprächen, Nachrichten und Klingeln, das Mikrofon, die Bewegungserkennung, der Lautsprecher, der Substream, die Sprachansage und WDR" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-diagnostic.png" alt="Die Diagnose einer Türstation: ihr Zutrittsprotokoll, Karten, Uhrabweichung, Fingerabdrücke, Firmware, Hik-Connect, Eingänge, verknüpfte Tür- und Innenstationen, Modell, Ausgang, Personen, Seriennummer, Videositzungen, VoIP und Kabelnetzwerk, und ihre verbundenen Geräte" width="200" align="top">
</p>

## Warum diese Integration

- **Alles in einem.** Der SIP-Server, den die Türstation anruft, die Karte und ein
  Dashboard, das wie der Bildschirm einer Innenstation aufgebaut ist, kommen mit
  der Integration: kein Add-on, kein SIP-Server, kein MQTT-Broker und kein
  Cloud-Konto, das du daneben einrichten musst.
- **Hybrid, das Beste jedes Protokolls.** SIP trägt den Anruf, wie es die
  Türstation von einer Innenstation erwartet; RTP bringt deine Stimme zur Tür, in
  den Paketen, die sie am besten abspielt, und nach dem Annehmen die Stimme des
  Besuchers zurück; RTSP bringt ihr Bild, und ihren Ton, während du überwachst;
  ISAPI öffnet die Türen und spricht außerhalb eines Anrufs über ihren
  Lautsprecher.
- **Platinum vom ersten Tag an.** Sie erfüllt jede Regel der höchsten Stufe der
  [Qualitätsskala für Integrationen](https://www.home-assistant.io/docs/quality_scale/):
  asynchron, typisiert, vollständig getestet, übersetzt, mit Reparaturen,
  erneuter Anmeldung und Diagnose. Das Protokoll steckt in einer eigenen
  Bibliothek auf PyPI, [aiohikvision](https://pypi.org/project/aiohikvision/).
- **Auf echter Hardware getestet.** Jedes Verhalten, auf das sie sich stützt,
  wurde an einer echten Türstation gemessen (einer DS-KD8003-IME1(B)), und Anrufe
  werden darauf angenommen, abgelehnt und aufgelegt.

## Funktionen

- **Die Türklingel klingelt in Home Assistant.** Die VoIP-Leitung der Türstation
  registriert sich bei Home Assistant und ruft es an: Der Besucher hört es
  klingeln, und das Türklingel-Ereignis wird ausgelöst.
- **Annehmen, auflegen oder ablehnen** über Tasten, Automationen oder die Karten;
  jeder Befehl nennt seinen Anruf, sodass ein verspätetes Tippen nie den nächsten
  Besucher trifft.
- **Sprich mit dem Besucher.** Während eines Anrufs geht dein Mikrofon mit dem
  Anruf zur Tür; außerhalb eines Anrufs über den Lautsprecher der Tür.
- **Sieh und hör den Besucher**: die Kamera der Türstation, mit WebRTC
  abgespielt, und nach dem Annehmen die Stimme des Besuchers aus dem Anruf selbst,
  in jedem Browser (auch auf einem iPad).
- **Öffne die Türen**, die an die Türstation angeschlossen sind, mit je einer
  Taste.
- **Stell die Türstation ein**, von Home Assistant aus: das Bild ihrer Kamera,
  ihre Lautstärken, wie lange jede Tür offen bleibt, wie lange ein Anruf dauern
  darf und ihre Sprachansage, Datum und Name über ihrem Video und wie oft ihre
  Streams ein ganzes Bild senden, innerhalb der Bereiche, die sie meldet.
- **Sieh Bewegung** vor der Tür: ein Bewegungssensor, den die Türstation meldet,
  sobald sie passiert, und ihre Bewegungserkennung, von Home Assistant aus
  geschaltet und eingestellt; wie oft sie vorkommt, wird gezählt und wie die
  Besuche nach Stunde als Diagramm und nach Tag als Statistikgrafik gezeigt.
- **Verwalte ihren Touchscreen** (ein DS-KD-TDM-Modul): Helligkeit, Design,
  Startseite und Tastenton; die Bilder, die er zeigt, während ihn niemand
  benutzt (füge eines aus einer Datei hinzu, wähle das angezeigte und sieh es in
  Home Assistant); und den Text darüber.
- **Anrufbeantworter**, wenn du ihn willst (standardmäßig aus): Ein Klingeln, das
  niemand annimmt, wird nach einer Verzögerung angenommen, eine Ansage wird über
  eine TTS-Entität gesprochen, und die Nachricht des Besuchers wird in den Medien
  von Home Assistant aufgenommen.
- **Deine Handys klingeln mit der Tür**: eine Benachrichtigung mit dem Bild der
  Tür, auch durch Fokus-Modi hindurch, mit **Annehmen**, **Tür öffnen** und
  **Ablehnen** darauf.
- **Weiß, wenn die Tür nicht anrufen kann**: ein VoIP-Sensor (ihre
  SIP-Registrierung) und eine Reparaturmeldung, deren Behebung die VoIP-Leitung
  der Türstation auf Home Assistant ausrichtet.
- **Sagt, wie sich ihre Türen öffnen**: mit Karte, Passwort, Austrittstaster oder
  aus der Ferne, und ihre Alarme (aufgebrochen, nicht geschlossen, Sabotage), als
  Ereignis; eine Tür lässt sich offen halten.
- **Zeigt, wie ausgelastet sie ist**: ihre CPU und wie viele Clients ihr Video
  streamen, und wofür jeder Eingang und Ausgang verdrahtet ist; und wie weit ihre
  Uhr von der von Home Assistant abweicht, mit einer Reparaturmeldung, wenn sie
  Minuten falsch geht.
- **Zeigt, was ihre Startseite zeigt**: wie viele Personen, Karten,
  Fingerabdrücke und Einträge im Zutrittsprotokoll sie hat und haben kann, ihr
  Kabelnetzwerk und Hik-Connect, die mit ihr verknüpften Geräte; und ihr Modell,
  ihre Seriennummer und Firmware, als Entitäten.
- **Sieh, wann Besucher kommen**: Jeder Besuch wird gezählt (angenommen,
  Nachricht hinterlassen, verpasst, abgelehnt); eine 24-Stunden-Uhr zeigt die
  Stunden, zu denen die Tür klingelt, in den letzten 4 Wochen (die Optionen
  wählen von 1 Woche bis 1 Quartal), und die Statistiken von Home Assistant
  zeigen die Besuche jedes Tages als Grafik, gestapelt danach, wie sie endeten.

## Anwendungsfälle

- Ein Wandtablet oder die Handys des Haushalts als Innenstation, ohne
  Hikvision-Monitor und ohne Cloud-Konto.
- Eine Benachrichtigung mit dem Bild des Besuchers, wenn jemand klingelt, und die
  Tür direkt daraus geöffnet.
- Automationen: Licht an der Tür, wenn es nachts klingelt, der Anruf abgelehnt,
  während niemand zu Hause ist, das Tor für einen bekannten Besucher geöffnet.

## Installation

Aus dem [Marketplace](https://www.home-assistant.io/integrations/marketplace/)
von Home Assistant:

[![Open your Home Assistant instance and open Hikvision Virtual Indoor Station in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=webysther&repository=ha-hikvision-virtual-indoor-station&category=integration)

1. Öffne den Link oben, oder **Einstellungen → Marketplace → Über Link
   hinzufügen**, und füge
   `https://github.com/webysther/ha-hikvision-virtual-indoor-station` hinzu.
2. Öffne **Hikvision Virtual Indoor Station** und installiere sie.

Home Assistant 2026.10 oder neuer.

## Konfiguration

**Einstellungen → Geräte & Dienste → Integration hinzufügen → Hikvision Virtual
Indoor Station**, dann:

| Feld | Was anzugeben ist |
| --- | --- |
| Host | IP-Adresse oder Name der Türstation in deinem Netzwerk |
| Benutzername | Ein Konto ihrer Weboberfläche (ihr Admin-Konto genügt) |
| Passwort | Das Passwort dieses Kontos |
| In Home Assistant klingeln | Aus, solange nicht angekreuzt: Ihre Taste klingelt in Home Assistant, das annimmt und spricht. Ohne das funktionieren Türen, Kamera, Bewegung und Zutritt, und der Rest dieses Abschnitts ist nicht nötig |

Richte für ihre Anrufe die Türstation auf Home Assistant aus, in ihrer
Weboberfläche:

1. **System and Maintenance → System Configuration → Network → Device Access →
   VoIP**, Leitung **VoIP1**:
   - schalte **Enable VoIP Gateway** ein;
   - **Server IP Address**: die Adresse von Home Assistant; **Server Port**:
     5060;
   - **Register User Name** und **Number**: eine Nummer für die Türstation, etwa
     `100` (Home Assistant prüft das **Registration Password** nicht);
   - **Display User Name**: ein Name für die Türstation;
   - **Expiry Time** kann auf 60 Minuten bleiben: Home Assistant verkürzt sie auf
     10;
   - lass **Enable P2P** aus.

   Nach dem Speichern zeigt **Registration Status** **Registered**.

   ![Die VoIP-Leitung der Türstation, bei Home Assistant registriert](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/voip.png)

2. **Video Intercom → Call Parameters → Number Settings**: Ordne den Raum der
   Ruftaste (Raum 1) der SIP-Leitung zu. Der Bildschirm der Tür zeigt während der
   Anrufe ihren Namen.

   ![Raum 1 der SIP-Leitung zugeordnet](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/number-settings.png)

3. **Video Intercom → Call Parameters → Call Priority**: **Telephone Gateway**
   als **Priority1**, damit die Taste Home Assistant anruft. Ihre **Ring
   Duration** ist, wie lange ein Anruf klingelt, bevor er verpasst ist (die
   Entität **SIP-Klingeldauer** ändert sie später).

   ![Telephone Gateway als erste Rufpriorität](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/call-priority.png)

4. Stell das SIP-Audio auf ausschließlich G.711.

Der Sensor **VoIP** schaltet sich ein, sobald sich die Türstation registriert.
Bleibt er aus, erscheint nach zehn Minuten eine Reparaturmeldung: Ihre Behebung
zeigt, wo sich die VoIP-Leitung jetzt registriert, und richtet sie mit **OK**
auf Home Assistant aus (Schritt 1, außer Nummer, Name und Passwort, die bleiben,
wie sie sind; danach wird sie zurückgelesen). Die Schritte 2 bis 4 bleiben bei
dir. Adresse, Konto und Passwort lassen sich später mit **Neu konfigurieren**
ändern.

### Optionen

**Konfigurieren** am Eintrag der Türstation öffnet ein Menü ihrer Optionen, jede
für sich gespeichert: **Anruf** (ob ihre Taste in Home Assistant klingelt und wie ihre Anrufe gelesen werden), ihren [**Anrufbeantworter**](#anrufbeantworter) (standardmäßig aus), ihre
**Diagramme**, die Standards ihrer **Karten** und die angezeigten [**Entitäten**](#entitätsgruppen). Die Standardwerte nutzen, was
Home Assistant mitbringt; eine Änderung gilt ab dem nächsten Anruf, und ein
laufender Anruf geht weiter.

| Option | Auswahl |
| --- | --- |
| In Home Assistant klingeln | Ob ihre Taste in Home Assistant klingelt (standardmäßig aus; an bei einer Türstation, die vor dieser Option hinzugefügt wurde). Aus verschwindet aus Home Assistant, was nur die Anrufe bringen: der Anruf, die Türklingel, die Besuche, der Anrufbeantworter, der Sensor VoIP und die Tasten des Anrufs; die Telefone klingeln nicht, und Port 5060 wird nicht geöffnet, sofern keine andere Türstation anruft. Die Türstation wird dafür neu geladen, was einen laufenden Anruf beendet |
| Ton des Anrufs | Was den Ton der Tür während eines Anrufs liest: die Python-Standardbibliothek (Standard) oder aiortc |
| Video des Anrufs | Was das Video der Tür bei einem Anruf empfängt, wenn eine Karte es beim Annehmen anfordert (`video: sip`): PyAV (Standard) oder aiortc |
| Zeitraum | Die Tage, die die Diagramme der Besuche und der Bewegung abdecken (ihre Uhren und die Tage des Dashboards), heute als letzter: 1 Woche, 2 Wochen, 1 Monat (4 Wochen, Standard), 2 Monate oder 1 Quartal (12 Wochen) |
| Bewegungszeiträume | Wie lang jeder Zeitraum des Tages im Bewegungsdiagramm ist, ab Mitternacht gezählt: 4, 6 (Standard), 8 oder 12 Stunden |
| Karten | Die Standards der Karten der Türstation, sofort angewendet: Jede Karte folgt ihnen für das, was ihre eigene Konfiguration auslässt |

aiortc wird nicht mit Home Assistant installiert: Wählst du es, wird es
installiert, so wie Home Assistant die Abhängigkeiten einer Integration
installiert, und die Optionen lehnen es ab, wenn das nicht geht (das Protokoll
sagt, warum). Es ist keine Abhängigkeit der Integration, da es PyAV auf einer
alten Version festhält: Ein neueres Home Assistant könnte es nicht installieren
und würde die Integration dann überhaupt nicht laden. Verschwindet es später
(durch ein Update von Home Assistant), wird es beim Laden der Türstation erneut
installiert, und eine Reparaturmeldung sagt es, wenn das nicht geht; die Anrufe
werden in der Zwischenzeit mit den Standardwerten gelesen.

### Entitätsgruppen

**Konfigurieren → Entitäten** wählt die Gruppen von Entitäten, die die
Türstation zeigt: solange keine gewählt sind, Gerätestatus, System, Besuche und
Bewegungsverlauf, also das, was das Dashboard zeigt (eine vor 2026.12.8
eingerichtete Türstation behält alle). Jede Gruppe folgt einem Bereich der Weboberfläche der
Türstation oder einem Verlauf, den Home Assistant führt. Wird eine Gruppe
abgewählt, werden ihre Entitäten aus Home Assistant entfernt, und erneut
ausgewählt kommen sie zurück; die Türstation wird dafür neu geladen, was einen
laufenden Anruf beendet. Wofür die Türstation da ist, steht in keiner Gruppe und
wird immer angezeigt: der Anruf, die Türklingel, der Zutritt, die Bewegung, die
Kameras, VoIP und die Tasten der Türen und des Anrufs. Sind ihre Anrufe aus, fehlt, was
sie bringen, auch die Besuche.

| Gruppe | Entitäten | Bild |
| --- | --- | --- |
| Bild | Tag/Nacht-Modus, Tag/Nacht-Empfindlichkeit, Helligkeit, Kontrast, Sättigung, Schärfe, WDR, WDR-Stufe, Gegenlichtkompensation, Gegenlichtkompensation Bereich, Netzfrequenz, Datum im Video, Name im Video | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/image.png" alt="Die Entitäten der Gruppe Bild" width="240"> |
| Video | Videocodec Hauptstream, Auflösung Hauptstream, Bildrate Hauptstream, Bitratensteuerung Hauptstream, Videoqualität Hauptstream, Maximale Bitrate Hauptstream, I-frame-Intervall Hauptstream (dasselbe für jeden weiteren Stream) | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/video.png" alt="Die Entitäten der Gruppe Video" width="240"> |
| Audio | Audiocodec Hauptstream (dasselbe für jeden weiteren Stream); Mikrofonlautstärke, Lautsprecherlautstärke, Gesprächslautstärke | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/audio.png" alt="Die Entitäten der Gruppe Audio" width="240"> |
| Anrufeinstellungen | Maximale Gesprächsdauer, Maximale Nachrichtendauer, Maximale Klingeldauer | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_settings.png" alt="Die Entitäten der Gruppe Anrufeinstellungen" width="240"> |
| Anrufpriorität | SIP-Klingeldauer | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_priority.png" alt="Die Entitäten der Gruppe Anrufpriorität" width="240"> |
| Ruftaste | Nummer der Ruftaste, Tastenbeleuchtung | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_buttons.png" alt="Die Entitäten der Gruppe Ruftaste" width="240"> |
| Türen | Türöffnungszeit, Türname, Tür offen halten (je Tür); Sprachansage beim Türöffnen, Sprachansage der Tür | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/doors.png" alt="Die Entitäten der Gruppe Türen" width="240"> |
| Bewegungserkennung | Bewegungserkennung, Bewegungsempfindlichkeit | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_detection.png" alt="Die Entitäten der Gruppe Bewegungserkennung" width="240"> |
| Gerätestatus | Personen, Personenkapazität, Karten, Kartenkapazität, Fingerabdrücke, Fingerabdruckkapazität, Einträge im Zutrittsprotokoll, Kapazität des Zutrittsprotokolls, Verknüpfte Türstationen online, Verknüpfte Türstationen offline, Verknüpfte Innenstationen online, Verknüpfte Innenstationen offline, Kabelnetzwerk, Hik-Connect | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/status.png" alt="Die Entitäten der Gruppe Gerätestatus" width="240"> |
| System | Modell, Seriennummer, Firmware, Uhrabweichung, CPU-Auslastung, Videositzungen, Eingang N, Ausgang N, Ereignisverbindung, Neu starten | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/system.png" alt="Die Entitäten der Gruppe System" width="240"> |
| Besuche | Besuche, Angenommene Besuche, Besuche mit Nachricht, Verpasste Besuche, Abgelehnte Besuche, Besuche in dieser Stunde, Besuche heute, Besuche nach Stunde | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/visits.png" alt="Die Entitäten der Gruppe Besuche" width="240"> |
| Bewegungsverlauf | Bewegungsereignisse, Bewegung in dieser Stunde, Bewegung heute, Bewegung nach Stunde | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_history.png" alt="Die Entitäten der Gruppe Bewegungsverlauf" width="240"> |

Schritt für Schritt, von der Türstation bis zum Dashboard und zu den Handys:
[das Tutorial](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/docs/tutorial.md) (auf Englisch).

## Dashboard und Karte

Die Integration bringt ihre eigene Karte und ihr eigenes Dashboard mit: Es gibt
nichts weiter zu installieren.

- **Das Dashboard**: **Einstellungen → Dashboards → Dashboard hinzufügen →
  Hikvision Virtual Indoor Station**. Es hat eine Ansicht für jede Türstation:
  ihre Karte und daneben, was die Türstation gerade sieht (die Besuche und die
  Bewegung dieser Stunde und von heute) und ob sie erreichbar ist (VoIP, die
  Ereignisverbindung, das Kabelnetzwerk, Hik-Connect); dann ihre Bewegung und
  ihre Besuche, nebeneinander auf einem breiten Bildschirm, untereinander auf
  einem Handy. Die Bewegung,
  in Blau, gibt es für eine Türstation, die sie meldet: wann ihre Kamera sie
  sieht, ihre Bewegung in jedem Zeitraum des Tages (standardmäßig je 6 Stunden), und wie oft an jedem Tag.
  Die Besuche: wann die Tür klingelt (eine 24-Stunden-Uhr) und die Besuche jedes
  Tages, gestapelt danach, wie sie endeten, beide im Zeitraum der Optionen
  (standardmäßig 4 Wochen). Grün ist angenommen, Blau Nachricht hinterlassen, Bernstein verpasst
  und Rot abgelehnt, wie die Tasten der Karte. Die Tage sind eine
  Statistikgrafik von Home Assistant, aus den Langzeitstatistiken der Zähler.
  Home Assistant beginnt sie für einen Zähler an dem Tag, an dem er kommt; die
  Tage, die sein Protokoll schon hatte (bis zu 12 Wochen), werden eine Stunde
  später nachgetragen.
- **Die Karte**: **Hikvision Virtual Indoor Station** in der Kartenauswahl
  jedes Dashboards, mit einem visuellen Editor. Sie ist wie der Bildschirm einer
  Innenstation aufgebaut:
  - die Kamera der Tür, live, während die Tür klingelt, während eines Anrufs oder
    während du überwachst, und sonst ihr Standbild; darüber der Name der
    Türstation und der Zustand des Anrufs, solange es einen gibt;
  - **Annehmen** und **Ablehnen**, während die Tür klingelt, **Auflegen** nach
    dem Annehmen, **Überwachen** im Ruhezustand und **Klingelton stumm** für
    diesen Browser;
  - **Sprechen**: halte sie gedrückt (oder die Leertaste, wenn sie
    ausgewählt ist). Deine Stimme geht mit dem Anruf, oder im Ruhezustand über
    den Lautsprecher der Tür, und der Ton der Tür ist stumm, während du
    sprichst, es sei denn, die Karte ist so eingestellt, dass du darüber
    sprichst;
  - rechts in derselben Reihe eine Taste für jede Tür, die sich öffnet, nach der
    Tür benannt (dem Namen, den die Türstation ihr gibt, oder dem ihrer
    Schaltfläche), und deine Verknüpfungen;
  - der Bildschirm bleibt an, während die Tür klingelt, während eines Anrufs und
    während du überwachst (über HTTPS, wo der Browser es erlaubt).

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/visits.png" alt="Die Besuche einer Türstation: wann die Tür klingelt, und die Besuche jedes Tages danach, wie sie endeten" width="360">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/motion.png" alt="Die Bewegung einer Türstation: wann sie gesehen wird, und die Bewegung jedes Tages" width="360">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card-editor.png" alt="Der visuelle Editor der Karte" width="440">
</p>

```yaml
type: custom:hikvision-indoor-station-card
# Die Türstation (ihr Gerät); ohne Angabe die erste
device_id: 0123456789abcdef0123456789abcdef
# hold (Standard) oder toggle: einmal drücken zum Sprechen, einmal zum Beenden
talk_mode: hold
# false: Die Tür bleibt hörbar, während du sprichst (beide Richtungen
# zugleich). Am besten mit Kopfhörern oder einem Gerät, das sein eigenes Echo
# unterdrückt (Handys, iPads)
mute_while_talking: true
# Das Video beim Klingeln und während eines Anrufs: webcodecs (Standard, vom
# Browser dekodiert, startet am schnellsten), player (der Kamera-Player,
# WebRTC oder HLS) oder sip (das eigene Video des Anrufs nach dem Annehmen).
# Jede Variante weicht auf die nächste aus. Das Überwachen dekodiert den
# Stream immer mit seinem Ton
video: webcodecs
# true: die Kamera bleibt live, solange die Leitung frei ist (ein Bildschirm
# an der Wand), ohne Ton, mit leuchtendem „Überwachen“; ein Tippen darauf
# schaltet sie bis zum nächsten Anruf ab
always_live: false
# Andere Entitäten: Tasten werden gedrückt, Szenen und Skripte aktiviert,
# Automationen ausgelöst, der Rest umgeschaltet
shortcuts:
  - light.porch
  - entity: scene.welcome
    name: Willkommen
    icon: mdi:hand-wave
# false: Die Tasten zeigen nur ihre Symbole
show_name: true
# false: kein Name und kein Anrufzustand über der Kamera
show_state: true
# false: blendet diese Taste aus
show_answer: true
show_hang_up: true
show_monitor: true
show_talk: true
show_ringer: true
# Tasten pro Reihe (1 bis 12) oder Reihen von Tasten (1 bis 4); ohne beides
# eine Reihe, solange sie passen. Eine letzte Reihe mit weniger Tasten wird
# zentriert
# columns: 3
# rows: 2
```

Die Optionen der Türstation (**Konfigurieren → Karten**) legen die Standards
aller ihrer Karten fest: alles oben außer `device_id`. Eine Karte folgt ihnen für
das, was ihre Konfiguration auslässt, so teilen sich mehrere Karten eine
Einrichtung, und eine auf einem Dashboard ersetzte Karte behält sie. Der visuelle
Editor zeigt sie und schreibt nur, was abweicht. `columns` und `rows` gehören
zusammen: Eine Karte, die eines davon setzt, übernimmt keines aus den Standards
(`columns: auto` behält die automatische Anordnung).

Browser halten den Ton einer Seite zurück, bis auf sie getippt wurde: Die Karte
bittet um ein Tippen, wenn die Tür vorher klingelt. Auch Handys spielen den Ton
der Tür nur nach einem Tippen ab: **Annehmen** und **Überwachen** schalten ihn
ein, und wird ein Anruf aus einer Benachrichtigung angenommen, bittet die Karte
um ein Tippen, um die Tür zu hören. Die Karte spielt den Ton der Tür selbst ab,
nicht der Kamera-Player: Während eines Anrufs kommt er aus dem Anruf, und
während du überwachst aus dem Stream der Tür. So hört auch ein Browser, dessen
Kamera-Player keinen G.711-Ton hat (ein iPad, das die Kamera mit HLS abspielt),
die Tür. Das Überwachen tut das unabhängig von `video`, da der Kamera-Player
stumm ist, wenn er HLS abspielt (was die Home Assistant Apps oft tun). Ein Anruf
ist nur auf dem Gerät zu hören, das ihn angenommen hat: Andere Bildschirme, die
dieselbe Türstation geöffnet haben, zeigen ihn ohne Ton, und ihr **Annehmen**
tritt ihm auch dort bei. Zum Sprechen muss Home Assistant über HTTPS geöffnet
sein.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/media-flow.de.svg" alt="Wie Video und Ton der Tür zu dir kommen: Kamera und Ton der Türstation gehen an Home Assistant, das beides an die Karte weiterschickt; der Browser dekodiert das Video und die Karte spielt den Ton ab">
</p>

## Mobile Apps

Jedes Handy oder Tablet mit der Home Assistant App (**Mobile-App**, wie Home
Assistant sie nennt) kann mit einer Türstation klingeln: **Einstellungen →
Geräte & Dienste → Hikvision Virtual Indoor Station**, dann **Mobile App
hinzufügen** an der Türstation.

| Feld | Was es tut |
| --- | --- |
| Mobile App | Ein Gerät mit der Home Assistant App (Mobile App) |
| Nicht stören | Die Mobile App wird nicht benachrichtigt, wenn diese Türstation klingelt |
| Darf die Tür öffnen | Die Benachrichtigung hat eine Taste, die die Tür öffnet |

Die letzten beiden lassen sich später ändern (**Neu konfigurieren** an der
Mobile App); eine hinzuzufügen oder zu ändern unterbricht keinen Anruf. Jede
Mobile App ist außerdem ein eigenes Gerät, **<Mobile App> an <Türstation>**, mit
einem Schalter **Nicht stören**, für ein Dashboard oder eine Automation (nachts
Ruhe). Wenn die Tür klingelt, bekommt jede Mobile App eine Benachrichtigung mit
dem Bild der Tür, sofort zugestellt (zeitkritisch unter iOS, hohe Priorität
unter Android), mit:

- **Annehmen**: öffnet das Panel der Innenstation, eine Seite mit der Karte der
  Türstation, die diesen Anruf annimmt;
- **Tür öffnen**: öffnet die erste Tür mit einem Schloss, im Hintergrund (ein
  iPhone will vorher entsperrt werden);
- **Ablehnen**: Die Türstation zeigt besetzt.

Die Tasten funktionieren nur, solange ihr Anruf dauert, und die Benachrichtigung
verschwindet, sobald der Anruf woanders angenommen wird, verpasst wird oder
vorbei ist. Ein Tippen auf die Benachrichtigung öffnet das Panel, ohne
anzunehmen. Für eine Mobile App, die Home Assistant verlässt, gibt es eine
Reparaturmeldung, deren Behebung sie von der Türstation entfernt.

## Touchscreen

Eine Türstation mit einem Touchscreen-Modul (DS-KD-TDM) hat ein zweites Gerät,
ihren **Touchscreen**, mit dem der Türstation verknüpft. Seine Einstellungen
sind Entitäten: **Helligkeit**, **Design** (`dark`, `light`), **Startseite**
(`dial`, `contacts`, `callbutton`, `card`) und **Tastenton**.

**Konfigurieren → Untermodule** listet die an die Türstation angeschlossenen
Module, wie ihre Weboberfläche sie auflistet (Modell und ID), und liest die
ausgewählten: standardmäßig keine (eine vor 2026.12.8 eingerichtete Türstation
liest ihren Touchscreen weiter). Wird das des Touchscreens ausgewählt, kommt er
mit seinen Entitäten in Home Assistant; abgewählt, liest die Türstation ihn
nicht mehr.

Während ihn niemand benutzt, zeigt der Bildschirm eines der JPG-Bilder, die die
Türstation speichert (höchstens 5 auf einer DS-KD8003). **Angezeigtes Bild** (ein
Select) wählt es unter ihnen aus; **Angezeigtes Bild** (ein Bild) zeigt es in
Home Assistant, wenn Home Assistant es hinzugefügt hat: Die Türstation gibt ihre
Bilder nie heraus. Solange der Bildschirm ein Bild zeigt, das über die
Weboberfläche der Türstation hinzugefügt wurde, ist das Bild nicht verfügbar:
Füge dieses Bild über Home Assistant hinzu (`add_screen_picture`), um es zu
sehen. **Text** und **Text anzeigen** sind der Text über den Bildern (höchstens
64 Zeichen).

Zwei Aktionen fügen die Bilder hinzu und entfernen sie:

| Aktion | Feld | Was es tut |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.add_screen_picture` | `config_entry_id` | Die Türstation |
| | `file` | Das Bild: eine Datei in einem Ordner, den Home Assistant lesen darf (`allowlist_external_dirs`, das `/config/www` enthält) |
| | `name` (optional) | Sein Name, aus Buchstaben und Ziffern; standardmäßig der Name der Datei |
| | `show` (optional) | Sofort anzeigen (standardmäßig `true`) |
| `hikvision_virtual_indoor_station.remove_screen_picture` | `config_entry_id` | Die Türstation |
| | `picture` | Sein Name, wie **Angezeigtes Bild** ihn auflistet (`welcome.jpg`) |

Ein Bild wird zuerst an den Bildschirm angepasst: gedreht, wie es aufgenommen
wurde, verkleinert, bis es in sein Fenster passt (600 × 1024 auf einer
DS-KD8003), und als JPG gespeichert, das klein genug für die Türstation ist
(1 MB). Zum Beispiel ein Weihnachtsbild im Dezember:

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

## Anrufbeantworter

Wenn niemand annimmt, kann Home Assistant es tun: Nach einer Verzögerung nimmt
es den Anruf an, spricht eine Ansage über eine Text-zu-Sprache-Entität (TTS),
spielt einen Ton und nimmt auf, was der Besucher sagt, dann legt es auf. Er ist
standardmäßig aus; schalte ihn in den Optionen der Türstation ein
(**Konfigurieren → Anrufbeantworter**):

| Option | Was sie tut |
| --- | --- |
| Anrufbeantworter | Ein oder aus (standardmäßig aus) |
| Annehmen nach | Sekunden, die die Tür klingelt, bevor Home Assistant annimmt, 5 bis 118 (standardmäßig 30). Muss unter der **SIP-Klingeldauer** der Türstation bleiben (30 bis 120 s auf einer DS-KD8003), nach der die Tür aufgibt: Die Optionen lehnen eine längere Verzögerung ab, und wird die Klingeldauer später verkürzt, nimmt der Anrufbeantworter 2 s vor ihrem Ende an (das Protokoll sagt es) |
| Stimme der Ansage | Die TTS-Entität, die die Ansage spricht (Home Assistant Cloud, Piper, Google Translate...) |
| Ansage | Was der Besucher vor dem Ton hört. Leer: nur der Ton |

Die Nachricht, höchstens 30 Sekunden lang, ist eine WAV-Datei in den Medien von
Home Assistant (**Medien** > **My media** > `hikvision_virtual_indoor_station` >
`voicemail`, nach dem Zeitpunkt der Aufnahme benannt), wird 8 Wochen
aufbewahrt und dann gelöscht. Die Türklingel meldet sie mit dem Ereignis
`voicemail`, dessen `recording` die Media-Source-ID der Nachricht ist
(`media-source://media_source/local/...`, auf einem Mediaplayer abspielbar); die
Handys bekommen eine Benachrichtigung, die die Medien öffnet. Solange der
Anrufbeantworter den Anruf hält, ist der Sensor Anruf `voicemail`, und der Besuch
zählt als hinterlassene Nachricht (ein Besucher, der vor dem Ton geht, ist ein
verpasster Anruf).

Home Assistant muss in seinen Medienordner schreiben können. In einem Container
(Docker) ist dieser Ordner standardmäßig `/media`: Binde dort einen Ordner des
Hosts ein, in den der Benutzer schreiben darf, unter dem Home Assistant läuft
(seine `PUID` im Image von LinuxServer); ohne ihn werden die Nachrichten
abgewiesen oder gehen mit dem Container verloren:

```yaml
services:
  homeassistant:
    volumes:
      - ./media:/media
```

Ohne Einbindung kann `media_dirs` in der `configuration.yaml` stattdessen auf
einen Ordner der Konfiguration zeigen (`local: /config/media`).

Kann die Nachricht nicht geschrieben werden, sagt das Protokoll, warum, und sie
geht verloren.

Nimmt in der Zwischenzeit eine Karte an (Annehmen, oder Sprechen
nach dem Beitreten), übernimmt sie den Anruf: Die Ansage oder die Aufnahme
stoppt, und nichts wird aufbewahrt. Ein Anruf, der vor Ablauf der Verzögerung
angenommen, abgelehnt oder beendet wird, bleibt unberührt.

> [!IMPORTANT]
> Besucher aufzunehmen kann dort, wo du wohnst, ihre Einwilligung erfordern oder
> zumindest einen Hinweis an der Tür (Datenschutzgesetze wie die DSGVO in der
> Europäischen Union oder das LGPD in Brasilien). Du bist dafür verantwortlich,
> ihn rechtmäßig zu nutzen: Sag in der Ansage, dass die Nachricht aufgenommen
> wird, und prüfe deine örtlichen Vorschriften, bevor du ihn einschaltest. Darum
> ist er standardmäßig aus.

## Freiton

Während die Türstation klingelt, hört der Besucher ihren Freiton. Zwei Aktionen
ändern ihn:

| Aktion | Feld | Was es tut |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.set_ringback_tone` | `config_entry_id` | Die Türstation |
| | `file` | Der Ton (MP3, WAV, OGG...): eine Datei in einem Ordner, den Home Assistant lesen darf (`allowlist_external_dirs`, das `/config/www` enthält) |
| | `name` (optional) | Sein Name, aus Buchstaben, Ziffern, `-` und `_`; standardmäßig der Name der Datei |
| `hikvision_virtual_indoor_station.remove_ringback_tone` | `config_entry_id` | Die Türstation, die dann wieder mit ihrem eigenen Ton klingelt |

Der Ton wird zu der WAV-Datei, die die Türstation annimmt: Mono, 8 kHz, auf ihre
Größe gekürzt (800 KiB auf einer DS-KD8003, etwa 50 Sekunden). Eine Türstation,
die keinen Freiton annimmt, lehnt die Aktion ab.

## Entfernen

**Einstellungen → Geräte & Dienste → Hikvision Virtual Indoor Station**:
**Löschen** in den drei Punkten der Türstation entfernt sie, mit ihrem Gerät und
ihren Entitäten. Richte dann die VoIP-Leitung der Türstation woandershin aus
(oder deaktiviere sie) und deinstalliere die Integration aus dem Marketplace.
Eine einzelne Mobile App entfernst du mit **Löschen** in den drei Punkten ihrer
Zeile, unter ihrer Türstation. Die Besuche und die Bewegung einer Türstation
werden mit ihr vergessen, ebenso die Kopien der Bilder, die ihrem Touchscreen
hinzugefügt wurden.

## Wie die Daten aktualisiert werden

Wie jeder Teil der Türstation Home Assistant erreicht:

```text
                             Türstation
   ┌───────────────────────┬──────────────┬────────────────────────┐
   │ SIP  UDP 5060         │ RTSP 554     │ ISAPI HTTP 80          │
   │ (Tür ruft HA an)      │ (HA fragt)   │ (HA fragt)             │
   ▼                       ▼              ▼                        │
┌─────────────── Home Assistant (Integration) ──────────────────┐  │
│ sip.py CallServer       live.py (LiveHub)                     │  │
│  ├ Klingeln/Annahme/BYE  └ H.264 + G.711 ─► Karte (WebCodecs) │  │
│  ├ Anruf-Audio (RTP) ─► Karte (door-sound.js)                 │  │
│  └ station.py ─► Sensor Anruf, Ereignis Türklingel, Handys,   │  │
│                  Anrufbeantworter, Besuche (VisitLog)         │  │
│                                                               │  │
│ GET /ISAPI/Event/notification/alertStream ◄───────────────────┼──┤
│  (eine Verbindung, die offen bleibt; die Tür schreibt alle    │  │
│   paar Sekunden einen VMD-Frame "active", solange sie         │  │
│   Bewegung sieht)                                             │  │
│   └ EventMonitor ─► Bewegung (an; aus, wenn Frames ausbleiben)│  │
│                       └ MotionLog: zählt jedes "an" je 15 Min.│  │
│                         ─► Bewegungsereignisse / Stunde       │  │
│                                                               │  │
│ Abfragen (ISAPI GET):                                         │  │
│   HealthCoordinator    1 min  Ausgänge, CPU, Sitzungen ◄──────┼──┤
│   SettingsCoordinator  5 min  Einstellungen, Eingänge, ◄──────┼──┤
│                               Türen, Uhr, Startseite          │  │
│   AccessCoordinator   10 s    Zutrittsprotokoll ─► Zutritt ◄──┼──┘
└───────────────────────────────────────────────────────────────┘
```

- **Anrufe werden gepusht**, sobald sie passieren: Die Türstation ruft Home
  Assistant über SIP an, und der Anruf-Sensor, das Türklingel-Ereignis und die
  Karten ändern sich sofort.
- **Bewegung wird ebenfalls gepusht**: Home Assistant hält den Alarmstream der
  Türstation offen, und der Bewegungssensor ist nicht verfügbar, solange er
  geschlossen ist.
- **Einmal pro Minute** wird die Türstation gefragt, was ihre Ausgänge steuern
  und wie ausgelastet sie ist (drei kleine Anfragen): Ihre Entitäten sind nicht
  verfügbar, solange sie nicht antwortet. Eine Tür, deren Ausgang kein Schloss
  mehr steuert, verliert ihre Taste und bekommt sie mit ihrem Schloss zurück
  (der Eintrag wird neu geladen).
- **Alle 10 Sekunden** wird ihr Zutrittsprotokoll gelesen, um zu sehen, was an
  ihren Türen passiert ist (eine Suche): Die Türstation pusht es nicht, und das
  Zutritt-Ereignis zeigt es innerhalb dieser Zeit.
- **Alle 5 Minuten** werden ihre Einstellungen und Eingänge gelesen, ob jede Tür
  offen gehalten wird, ihre Uhr, was ihre Startseite zeigt und die Bilder und der
  Text ihres Touchscreens: Eine Türstation, die ihr Video streamt, hat eine hohe
  CPU-Last, also wird, was sich selten ändert, seltener gelesen. Eine in Home
  Assistant geänderte Einstellung wird sofort zurückgelesen.
- **Die Registrierung**: Die Türstation registriert sich höchstens alle 10
  Minuten und sendet, solange sie registriert ist, alle 20 Sekunden ein
  Keepalive.
- **Die Kamera** streamt bei Bedarf; ihr Standbild wird aufgenommen, wenn ein
  Dashboard danach fragt.
- **Die Handys** werden benachrichtigt, wenn die Tür klingelt, und die
  Benachrichtigung wird zurückgenommen, sobald der Anruf woanders angenommen
  wird, verpasst wird oder vorbei ist.
- **Die Besuche** werden am Ende jedes Anrufs gezählt, und die der letzten 12
  Wochen werden in Home Assistant aufbewahrt (wann die Tür klingelte und wie der
  Anruf endete, nichts über den Anrufer). Die Diagramme werden gezeichnet, wenn
  ein Dashboard sie zeigt.
- **Die Bewegung** wird jedes Mal gezählt, wenn der Bewegungssensor einschaltet,
  pro Viertelstunde, und die der letzten 12 Wochen wird in Home Assistant
  aufbewahrt (wie oft, nie ein Bild).

## Bekannte Einschränkungen

- **Ein SIP-Server, Port 5060.** Er kann nicht neben einem anderen SIP-Server
  auf demselben Port laufen, etwa der Integration Voice over IP. Sind die Anrufe
  aller Türstationen aus, bleibt der Port frei.
- **Nur G.711.** Opus und G.722.1 der Türstationen sind nicht standardkonform.
- **Die Gesprächszeit der Türstation** beendet den Anruf (standardmäßig 90
  Sekunden): Erhöhe sie mit ihrer Entität **Maximale Gesprächsdauer**.
- **Halbduplex.** Die Echounterdrückung der Türstation senkt die Stimme des
  Besuchers, während du sprichst: Sprecht abwechselnd. Die Karte schaltet die Tür
  stumm, während du sprichst; `mute_while_talking: false` lässt sie hörbar, mit
  dem Risiko eines Echos von einem Lautsprecher in der Nähe des Mikrofons.
- **Sprechen braucht HTTPS** im Browser (für das Mikrofon).
- **Drei Tasten unter Android**: Eine Benachrichtigung öffnet nur die erste Tür
  mit einem Schloss.
- **Die Benachrichtigungen brauchen ein Handy, das online ist**: Sie laufen über
  den Push-Dienst der Home Assistant App, der begrenzt, wie viele ein Handy pro
  Tag bekommt.
- **Die Bilder des Touchscreens**: Die Türstation gibt sie nie heraus, daher sind
  in Home Assistant nur die zu sehen, die von Home Assistant aus hinzugefügt
  wurden. Er zeigt jeweils eines.

## Fehlerbehebung

- **Beim Hinzufügen steht "Config flow could not be loaded: Invalid handler specified".**
  Home Assistant hat die Integration noch nicht geladen: Starte es neu, nachdem du
  die Integration aus dem Marketplace heruntergeladen hast (und nach jedem
  Update), und füge sie dann hinzu. Steht es immer noch da, konnte Home Assistant
  ihre Bibliotheken nicht installieren oder sie nicht laden: Suche in
  **Einstellungen → System → Protokolle** nach `hikvision_virtual_indoor_station`
  und `aiohikvision` und hänge diese Zeilen an ein Issue an, mit deiner Home
  Assistant Version und Installationsart. Die [Diagnose](#diagnose) braucht die
  eingerichtete Türstation, es gibt sie also noch nicht.
- **Das Protokoll meldet "aiohikvision 0.2.11 is loaded, and this integration needs …".**
  Eine andere Integration hat ihre eigene Version von aiohikvision installiert, der
  Bibliothek, auf der diese Integration aufbaut, und Home Assistant führt alle
  Integrationen in einem Python-Prozess aus, mit einer Version je Bibliothek: Die
  zuerst geladene bleibt bis zum Neustart. Hikvision Bridge 0.9.26 und älter
  verlangen aiohikvision 0.1.6, 0.9.27b1 bis 0.9.29 verlangen 0.2.11 oder älter: Sie
  teilen die dieser Integration bis 2026.12.15b1, nicht die der späteren Versionen,
  die aiohikvision 0.3 verlangen. Aktualisiere jene Integration auf eine Version, die
  die dieser Integration akzeptiert, oder deaktiviere ihre Einträge und starte Home
  Assistant dann neu. Noch akzeptiert keine Version von Hikvision Bridge aiohikvision
  0.3: Bis eine es tut, bleib daneben bei dieser Integration in 2026.12.15b1 oder
  älter (im Marketplace mit Redownload in dieser Version), oder deaktiviere eine der
  beiden.
- **Eine Karte zeigt nach einem Update oder Neustart einen Konfigurationsfehler.**
  Die Seite wurde geöffnet, während Home Assistant startete, bevor die Integration
  ihre Karte anbot, und eine Seite lädt die Karten der Integrationen nur beim
  Öffnen: Lade sie neu (in der Home-Assistant-App das Dashboard nach unten
  ziehen).
- **Die Taste klingelt nicht.** Ihre Anrufe müssen in ihren Optionen an sein
  (**Konfigurieren → Anruf**). Prüfe dann den Sensor **VoIP**. Aus: Die VoIP-Leitung
  zeigt nicht auf Home Assistant (siehe Konfiguration), oder Port 5060 ist
  zwischen beiden blockiert. Eine Reparaturmeldung richtet die Leitung auf Home
  Assistant aus oder sagt, dass sie es schon tut.
- **Eine Reparaturmeldung sagt, dass die Türstation Home Assistant von einer
  anderen Adresse zu erreichen scheint.** Home Assistant hört eine Türstation nur
  von ihrer eigenen Adresse, der der Einrichtung, und ignoriert SIP von jeder
  anderen. Liegen beide in verschiedenen Netzen (Subnetze, VLANs), kann ein Router
  dazwischen die Adresse der Türstation ändern (NAT, Masquerading): Ihr SIP kommt
  dann von der Adresse des Routers und wird ignoriert, während Video und
  Einstellungen, die Home Assistant abfragt, weiter funktionieren. Lass den Router
  den Verkehr zwischen den beiden Netzen weiterleiten, ohne die Adresse der
  Türstation zu ändern, und UDP von der Türstation zu Home Assistant durch: Port
  5060 und die Ports, die jeder Anruf wählt. Mit eingeschalteten Debug-Logs wird
  jedes ignorierte Datagramm mit seiner Adresse protokolliert (`Dropped … not a
  door station`). Auf dem Rechner, der Home Assistant hostet (etwa einem
  Proxmox-Host), zeigt `tcpdump -ni <seine Schnittstelle> udp port 5060`, ob das
  SIP der Türstation ankommt, und von welcher Adresse.
- **Die Einrichtung wird wiederholt, weil Port 5060 belegt ist.** Ein anderer
  SIP-Server lauscht dort: Stoppe ihn, oder die Integration Voice over IP.
- **Die Türstation piept dreimal und zeigt nichts.** Kein SIP-Server hat
  geantwortet: Home Assistant war aus oder nicht erreichbar.
- **Kein Ton zur Tür, oder ein abgehackter.** Stell das SIP-Audio der Türstation
  auf ausschließlich G.711.
- **Der Anruf endet nach 90 Sekunden von selbst.** Das ist die Gesprächszeit der
  Türstation: Erhöhe sie mit ihrer Entität **Maximale Gesprächsdauer**.
- **Tür 2 hat keine Taste Tür öffnen.** Ihr Ausgang lässt eine Türklingel läuten
  oder steuert nichts (siehe ihren Sensor **Ausgang**): Stell ihn in der
  Weboberfläche der Türstation auf Electric Lock (Access Control → I/O Settings),
  und die Taste kommt zurück.
- **Zutritt meldet nach jedem Öffnen Nicht geschlossen.** Der Eingang für den
  Türkontakt (Eingang 1) ist aktiv, ohne dass ein Sensor angeschlossen ist, daher
  sieht die Türstation die Tür nie schließen: Schließ einen an, oder schalte den
  Eingang in ihrer Weboberfläche aus.
- **Ein Handy klingelt nicht.** Erlaube darauf die Benachrichtigungen der Home
  Assistant App und prüfe, dass es für diese Türstation nicht auf **Nicht
  stören** steht. Seine App muss angemeldet sein: Dann hat Home Assistant seine
  Benachrichtigungsaktion (`notify.mobile_app_<its name>`).
- **Das Video braucht lange zum Starten.** Schalte **Kamerastream vorladen** in
  den Einstellungen der Kamera der Türstation ein: Ihr Stream ist dann immer
  bereit (es hält einen Stream der Türstation offen). Oder senke das
  **I-frame-Intervall** ihres Streams (schalte es zuerst ein; 60 Bilder, 2
  Sekunden, auf einer DS-KD8003): Ein Zuschauer wartet auf das nächste ganze
  Bild, und ein kürzeres Intervall kostet Bandbreite.
- **Die Schnappschüsse auf den Handys zeigen den Namen der Türstation.** Ihre
  Kamera schreibt ihn über ihr Bild: Schalte **Name im Video** aus (schalte es
  zuerst ein).
- **Eine Reparaturmeldung sagt, dass die Uhr der Türstation falsch geht.** Sie
  versieht damit ihr Zutrittsprotokoll, ihre Schnappschüsse und das Datum über
  ihrem Video: Lass sie in ihrer Weboberfläche per NTP von einem Zeitserver
  stellen, den sie erreicht, in deiner Zeitzone. Der Sensor **Uhrabweichung**
  (schalte ihn zuerst ein) verfolgt sie.
- **Eine Reparaturmeldung sagt, dass die Türstation bei Home Assistant zu spät
  klingelt.** Ihre Taste ruft ihre Ziele nach Priorität an (ihre **Call
  Priority**), und ihre VoIP-Leitung ist nicht in der ersten: Home Assistant
  klingelt erst, nachdem die Ziele davor unbeantwortet blieben (standardmäßig 60
  Sekunden). Die Behebung der Meldung setzt die VoIP-Leitung in die erste
  Priorität; die Ziele, die schon dort sind, klingeln zusammen mit ihr.
- **Das Video hängt oder friert ein.** Sieh dir **Videositzungen** und
  **CPU-Auslastung** an: Jeder Client, der die Türstation streamt (Home
  Assistant, ein Rekorder, die Hik-Connect-App), belastet sie, und bei einer CPU
  nahe 90 % wird das Video langsamer (**CPU-Auslastung** ist standardmäßig
  deaktiviert: aktiviere sie, um sie zu verfolgen, siehe die Tabelle unten).
  Streame sie von weniger Stellen, oder spiele ihre Kamera **Substream** ab
  (schalte sie zuerst ein): ein kleineres Bild, leichter für die Türstation und
  das Handy.
- **Um zu sehen, was die Karte tut.** Öffne die Konsole des Browsers (am
  Computer F12; am Handy über Remote-Debugging) und filtere sie nach
  `hikvision-indoor-station`. Die Karte schreibt dort, eine Zeile pro Änderung:
  wie sie das Video abspielt und warum (WebCodecs oder der Player von Home
  Assistant, und welcher Player: WebRTC, HLS), wie lange das erste Bild gedauert
  hat, sein Codec und seine Größe, warum WebCodecs fehlgeschlagen ist, wann der
  Browser den Ton oder das Klingeln bis zu einem Tippen zurückhält, die Zustände
  des Anrufs und das Sprechen. Keine Adressen: Füge sie in ein Issue ein. In der
  Home Assistant App, deren Konsole außer Reichweite ist, gehen dieselben Zeilen
  in das Protokoll von Home Assistant, solange seine Debug-Protokolle an sind
  (siehe unten).

Bevor du ein Issue öffnest, schalte die Debug-Protokolle ein (**Einstellungen →
Geräte & Dienste → Hikvision Virtual Indoor Station → Debug-Protokoll
aktivieren**), lade die Integration neu, wiederhole, was fehlschlägt, und
schalte sie dann aus: Home Assistant lädt das Protokoll herunter. Es ist kurz
und sagt einmal, was eine Behebung braucht: wie die Türstation erkannt wurde
(Modell, Firmware, was sie kann, die für ihr Modell gesetzten Verhaltensweisen),
was eingerichtet wurde (Türen, Eingänge, Ausgänge, Lautsprecher, Kameras, SIP),
ihre Streams und jede Anfrage, die fehlschlägt. Hänge es mit der
[Diagnose](#diagnose) an: Sie enthält den Bericht der Türstation, gelesen, ohne
etwas zu ändern, und ohne Adressen, Namen oder das Konto.

## Diagnose

Die Diagnose ist eine Datei, die sagt, was eine Türstation ist, wie sie
eingerichtet wurde und was sie antwortet: das Erste, was ein Issue zu ihr
braucht. So lädst du sie herunter:

1. **Einstellungen → Geräte & Dienste → Hikvision Virtual Indoor Station**.
2. In den drei Punkten (⋮) der Zeile der Türstation **Diagnosedaten
   herunterladen**. Ihre Geräteseite hat dasselbe, in den drei Punkten ihrer
   Geräteinformationen.

Home Assistant speichert eine JSON-Datei. Wenn etwas fehlschlägt, schalte zuerst
die Debug-Protokolle ein: **Debug-Protokoll aktivieren** im selben Menü, lade die
Integration neu, wiederhole, was fehlschlägt, lade die Diagnose herunter, dann
**Debug-Protokoll deaktivieren**: Home Assistant lädt das Protokoll herunter.
Hänge beides an.

Was sie enthält:

- Die Version der Integration und den Eintrag: seinen Port, aber nicht die
  Adresse, das Konto oder das Passwort, die maskiert sind. Seine Optionen, ohne
  die Ansage des Anrufbeantworters (sie kann den Haushalt nennen).
- Die Türstation: Modell, Firmware, Hardware und Gerätetyp; ihre Türen, ihren
  Lautsprecher, ihren RTSP-Port und ihre Streams (Codec, Größe, Bildrate,
  Bitrate, Ton); ihre SIP-Registrierung (ob sie registriert ist, ihren User
  Agent, wann sie abläuft); wie viele SIP-Datagramme von anderen Adressen kamen
  und ignoriert wurden, und wie viele Keepalives ankamen (Zahlen, nie woher); ihren letzten Anruf (seinen Zustand, wie er endete,
  seine Zeiten und sein Token, ohne die SIP-Call-ID, den Anrufer oder den
  Angerufenen) und die Pakete seines Tons; ihre Auslastung (CPU,
  Videositzungen), Eingänge und die Werte ihrer Einstellungen, ohne die Namen ihrer Türen.
- Die Handys: ob jedes auf Nicht stören steht, die Tür öffnen darf und eine
  Benachrichtigungsaktion hat; nicht, wer sie sind.
- Wie viele Besuche und Bewegungserkennungen aufbewahrt werden, nie wann.
- Den Bericht der Türstation, von aiohikvision erstellt: die Dokumente, die sie
  über ISAPI liefert, nur mit GET gelesen (was sie ist, ihre Fähigkeiten,
  Streams, Eingänge und Ausgänge, Ereignisse, Gegensprechanlage und
  Zutrittskontrolle), vollständig, mit dem, was die Bibliothek daraus macht (die
  für ihr Modell und ihre Firmware gesetzten Verhaltensweisen, was sie nicht
  erkannt hat, die fehlgeschlagenen Anfragen). Sie sind anonymisiert: Ihre
  IPv4-Adressen werden durch Adressen aus den Dokumentationsbereichen ersetzt
  (192.0.2.x, dieselbe, wo immer sie vorkommt); das Konto, die Seriennummern, die
  MAC-Adressen, die Geräte-IDs, UUIDs, IPv6-Adressen, Tokens, Schlüssel und
  Passwörter werden maskiert, ebenso die Namen, die Menschen vergeben (das Gerät,
  seine Kanäle, Türen und Ports, sein Hostname, WLAN, Standort und Kontakt). Der
  Bericht liest nie ihre Benutzer, Karten, Gesichter, Bilder, ihr
  Zutrittsprotokoll, Zertifikate, WLAN, Netzwerkschnittstellen oder
  Benachrichtigungs-Hosts.

Maskierte Werte lauten `**REDACTED**`. Die Datei ist dazu gedacht, so wie sie
ist an ein Issue angehängt zu werden, aber wirf vorher einen Blick hinein: Ein
Wert, den du lieber für dich behältst, kann trotzdem irgendwo darin stehen.
Hänge sie an ein Issue im
[Issue-Tracker](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues)
an, mit dem, was du getan hast, was du erwartet hast und was passiert ist.

## Unterstützte Geräte

Hikvision-Video-Türstationen mit Standard-SIP (einer VoIP-Leitung) in ihrer
Firmware.

| Modell | Firmware | Status |
| --- | --- | --- |
| DS-KD8003-IME1(B) | V3.7.3 | Getestet: Anrufe, Sprechen, Türen, Video, Einstellungen |
| DS-KV6113-WPE1(C) | V2.2.65 | Von einem Nutzer gemeldet: Anrufe, Anrufbeantworter, Video, Einstellungen |
| Andere Modelle der Serie DS-KD8003 | V3.7.1 build250709 oder neuer | Unterstützt, noch nicht getestet |
| Andere DS-KD- und DS-KV-Türstationen mit einer VoIP-Leitung | Mit Standard-SIP | Sollte funktionieren, noch nicht getestet |
| Touchscreen-Modul DS-KD-TDM (an einer DS-KD8003) | V1.0.3 | Getestet: Einstellungen, Bilder, Text |

Ältere Firmware der Serie DS-KD8003 kennt nur Hikvisions eigene Anrufe (P2P), die
die Integration nicht spricht. Auf einem anderen Modell ausprobiert? Bitte
[öffne ein Issue](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues)
mit seinem Modell und seiner Firmware, ob es funktioniert hat oder nicht, und es
kommt in die Tabelle.

## Entitäten

| Entität | Was sie tut |
| --- | --- |
| Hauptstream (Kamera) | Bild und Ton der Tür (RTSP), und Schnappschüsse |
| Substream (Kamera, standardmäßig deaktiviert) | Dasselbe, leichter abzuspielen (720p auf einer DS-KD8003); eine Kamera pro weiterem Stream der Türstation |
| Türklingel (Ereignis) | `ring`, `answered`, `rejected`, `missed`, `ended`, mit der ID des Anrufs; `voicemail`, mit der Nachricht (`recording`) |
| Anruf (Sensor) | `idle`, `ringing`, `answered`, `voicemail` |
| VoIP (Diagnose) | An, solange die Türstation Home Assistant anrufen kann |
| Bewegung (Binärsensor) | An, solange die Kamera der Türstation Bewegung sieht; nur wenn die Türstation sie meldet |
| Tür öffnen (Taste) | Eine pro Tür, deren Ausgang ein Schloss steuert, nach der Tür benannt, wenn die Weboberfläche der Türstation ihr einen Namen gibt (**Gate öffnen**), sonst nummeriert, wenn die Türstation mehrere Türen hat; eine Tür, deren Ausgang eine Türklingel läuten lässt oder nichts steuert, hat keine |
| Tür offen halten (Schalter, standardmäßig deaktiviert; einer pro Tür mit Schloss, nummeriert, wenn es mehrere gibt) | Hält die Tür offen: Ihr Schloss bleibt offen, bis der Schalter ausgeschaltet wird; nur wenn die Fernsteuerung der Türstation das kann |
| Zutritt (Ereignis) | Was das Zutrittsprotokoll der Türstation meldet, mit der Tür: `card`, `password`, `exit_button`, `remote`, `indoor_station` (wie eine Tür geöffnet wurde), `held_open`, `forced_open`, `not_closed`, `open_too_long`, `tamper`; wer die Karte hielt, bleibt außen vor |
| Ausgang (Diagnose) | Was ein änderbarer Ausgang steuert: `electric_lock`, `doorbell`, `disabled` |
| Eingang (Diagnose) | Wofür ein änderbarer Eingang verdrahtet ist: `door_contact`, `exit_button`, `disabled` |
| CPU-Auslastung, Videositzungen (Diagnose) | Wie ausgelastet die Türstation ist: ihre CPU, und wie viele Clients ihr Video streamen. CPU-Auslastung ist standardmäßig deaktiviert: Jedes Lesen der CPU (jede Minute, solange sie aktiviert ist) schreibt einen Eintrag in das Zutrittsprotokoll der Türstation, das nur seine letzten Einträge behält und die echten verlieren würde |
| Besuche, Angenommene Besuche, Besuche mit Nachricht, Verpasste Besuche, Abgelehnte Besuche (Sensoren) | Wie viele Besuche kamen und wie viele auf welche Weise endeten (angenommen, Nachricht hinterlassen, verpasst, abgelehnt): Zähler, deren Statistiken die Besuche jedes Tages, jeder Woche oder jedes Monats liefern; die vier Arten ergeben zusammen alle Besuche |
| Besuche in dieser Stunde, Besuche heute (Sensoren) | Wie viele Besuche seit Beginn der Stunde und des Tages (in der Zeitzone von Home Assistant) geklingelt haben; ein Besuch zählt, sobald sein Anruf endet, zur Stunde, in der er klingelte |
| Besuche nach Stunde (Bild) | Ein Diagramm: wann die Tür klingelt (24 Stunden), im Zeitraum der Optionen (standardmäßig die letzten 4 Wochen); grün angenommen, blau Nachricht hinterlassen, bernstein verpasst, rot abgelehnt |
| Bewegungsereignisse (Sensor) | Wie oft die Kamera eine Bewegung beginnen sah: ein Zähler, dessen Statistiken die Bewegung jedes Tages, jeder Woche oder jedes Monats liefern; nur wenn die Türstation Bewegung meldet |
| Bewegung in dieser Stunde, Bewegung heute (Sensoren) | Wie oft die Kamera seit Beginn der Stunde und des Tages (in der Zeitzone von Home Assistant) eine Bewegung beginnen sah; nur wenn die Türstation Bewegung meldet |
| Bewegung nach Stunde (Bild) | Ein Diagramm: wann die Kamera Bewegung sieht (24 Stunden, mit ihrer Bewegung in jedem Zeitraum des Tages), im Zeitraum der Optionen (standardmäßig die letzten 4 Wochen); nur wenn die Türstation Bewegung meldet |
| Annehmen, Auflegen, Ablehnen (Tasten) | Wirken auf den aktuellen Anruf |
| Neu starten (Taste, Konfiguration, standardmäßig deaktiviert) | Startet die Türstation neu: Sie ist ein bis zwei Minuten nicht erreichbar, und ein laufender Anruf endet. Den Namen gibt Home Assistant, in seiner Sprache |
| Mikrofonlautstärke, Lautsprecherlautstärke, Gesprächslautstärke (Konfiguration) | Die Lautstärken der Türstation |
| Türöffnungszeit (Konfiguration) | Wie lange eine Tür offen bleibt, in Sekunden; eine pro Tür |
| Türname (Konfiguration) | Der Name einer Tür, wie ihn die Webseite der Türstation festlegt (1 bis 32 Zeichen bei einer DS-KD8003); einer pro Tür. Ein neuer Name, hier oder auf der Webseite, benennt die Schaltfläche **Tür öffnen** der Tür, ihre Taste auf der Karte und die Benachrichtigungen der Telefone: Die Integration lädt neu, um ihn zu übernehmen |
| Maximale Gesprächsdauer (Konfiguration) | Wie lange ein angenommener Anruf dauert, bevor die Türstation auflegt, in Sekunden (90 bis 1800 auf einer DS-KD8003) |
| Bewegungserkennung, Bewegungsempfindlichkeit (Konfiguration) | Ob die Kamera der Türstation Bewegung erkennt, und wie empfindlich (1 bis 6 auf einer DS-KD8003) |
| Tastenbeleuchtung (Konfiguration) | Wann die Ruftasten leuchten: `on`, `off`, `auto` oder `custom` (die in der Weboberfläche der Türstation eingestellten Zeiten) |
| Nummer der Ruftaste (Konfiguration, standardmäßig deaktiviert; eine pro Taste, nummeriert, wenn es mehrere gibt) | Der Raum, den die Ruftaste anruft (1 bis 9999 auf einer DS-KD8003), der zu einer Innenstation oder zu der SIP-Nummer führt, die Home Assistant klingeln lässt: Ändere sie nur zusammen mit Number Settings |
| SIP-Klingeldauer (Konfiguration) | Wie lange ein Anruf bei Home Assistant klingelt, bevor er verpasst ist: die Ring Duration der Rufpriorität ihrer SIP-Leitung, in Sekunden (30 bis 120 auf einer DS-KD8003) |
| Maximale Klingeldauer, Maximale Nachrichtendauer (Konfiguration, standardmäßig deaktiviert) | Wie lange die Türstation eine Innenstation klingeln lässt, und die längste Nachricht, die ein Besucher hinterlässt; ein Anruf bei Home Assistant klingelt stattdessen für die SIP-Klingeldauer |
| Sprachansage beim Türöffnen, Sprachansage der Tür (Konfiguration) | Ob die Türstation spricht, wenn sich eine Tür öffnet, und was: `long`, `short`, `doorisopen` |
| Tag/Nacht-Modus, Helligkeit, Kontrast, Sättigung, Schärfe, WDR (Konfiguration) | Das Bild der Kamera |
| Helligkeit, Design, Startseite, Tastenton (Touchscreen, Konfiguration) | Die Einstellungen des Touchscreens |
| Angezeigtes Bild (Touchscreen, Select und Bild) | Das Bild, das der Bildschirm im Ruhezustand zeigt: wähle es, und sieh es, wenn Home Assistant es hinzugefügt hat |
| Text, Text anzeigen (Touchscreen, Konfiguration) | Der Text über den Bildern, und ob er angezeigt wird |
| Datum im Video, Name im Video (Konfiguration, standardmäßig deaktiviert) | Ob die Kamera der Türstation das Datum und ihren Namen über ihr Video und ihre Schnappschüsse schreibt |
| Videocodec, Auflösung, Bildrate, Bitratensteuerung, Videoqualität, Maximale Bitrate, Audiocodec des Hauptstreams; dieselben des Substreams (Konfiguration) | Video und Ton jedes Streams, unter den Auswahlmöglichkeiten, die die Türstation dafür bietet: H.264, MJPEG oder H.265; die Bildgröße; die Bilder pro Sekunde; eine variable Bitrate (bei einer Qualität, bis zu ihrem Maximum) oder eine konstante; in kbit/s; G.711 µ-law oder A-law. Die Karte dekodiert H.264 (und H.265, wo der Browser es kann) |
| I-frame-Intervall Hauptstream, I-frame-Intervall Substream (Konfiguration, standardmäßig deaktiviert) | Wie oft ein Stream ein ganzes Bild sendet, in Bildern (1 bis 400 auf einer DS-KD8003): Ein Zuschauer wartet auf das nächste |
| Uhrabweichung (Diagnose, standardmäßig deaktiviert) | Wie viele Sekunden die Uhr der Türstation der von Home Assistant voraus ist (negativ: hinterher) |
| Personen, Karten, Fingerabdrücke, Einträge im Zutrittsprotokoll (Diagnose) | Was die Türstation gespeichert hat, wie es die Startseite ihrer Weboberfläche zeigt (Device Capacity): Zähler, deren Statistiken ihren Verlauf liefern |
| Personenkapazität, Kartenkapazität, Fingerabdruckkapazität, Kapazität des Zutrittsprotokolls (Diagnose) | Wie viele sie speichern kann (2000 Personen, 6000 Karten, 1000 Fingerabdrücke und 1000 Protokolleinträge auf einer DS-KD8003): Ein volles Zutrittsprotokoll überschreibt seine ältesten Einträge |
| Kabelnetzwerk, Hik-Connect (Diagnose) | Ihr Network Status: ob ihr Kabelnetzwerk verbunden ist, und ob sie bei Hik-Connect online ist (aus, wenn nicht aktiviert) |
| Ereignisverbindung (Diagnose) | An, solange der Alarmstrom der Türstation offen ist, aus dem die Bewegung kommt: aus, ist die Bewegung unbekannt, bis sich der Strom von selbst wieder öffnet. Nur mit dem Bewegungssensor |
| Verknüpfte Türstationen online / offline, Verknüpfte Innenstationen online / offline (Diagnose) | Wie viele Geräte mit ihr verknüpft sind, wie die Device-Liste ihrer Weboberfläche sie zeigt |
| Modell, Seriennummer, Firmware (Diagnose) | Was die Türstation ist, als Entitäten, die eine Karte zeigen kann; beim Einrichten gelesen |

Die Einstellungen erscheinen, wenn die Türstation sie anbietet, mit ihren
Bereichen und Auswahlmöglichkeiten. Tag/Nacht-Empfindlichkeit, WDR-Stufe,
Gegenlichtkompensation, ihr Bereich und Netzfrequenz gibt es ebenfalls,
standardmäßig deaktiviert.

Die Namen der Entitäten folgen der Sprache von Home Assistant.

## Beispiele für Automationen

Eine Benachrichtigung, wenn jemand klingelt (jedes Ereignis ändert den Zustand
der Türklingel, auch bei zweimaligem Klingeln hintereinander):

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
      title: Jemand ist an der Tür
      message: "{{ now().strftime('%H:%M') }}"
```

Die Anrufe ablehnen, während niemand zu Hause ist:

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

## Mitwirken

Siehe [AGENTS.md](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/AGENTS.md)
(auf Englisch): wie die Integration aufgebaut ist, ihre Prüfungen und ihre
Konventionen. Das Protokoll steckt in
[aiohikvision](https://github.com/webysther/aio-hikvision).

## Verwandte Projekte

Diese Integration ist eines von vielen Projekten, die Hikvision-Geräte in Home
Assistant bringen, gemacht von Leuten, die teilen, was sie bauen. Einige passen
gut dazu: Hikvision Bridge für deine Kameras und Rekorder, direkt daneben
installiert, und MD Home für eine Hikvision-Innenstation an der Wand. Andere gehen
einen anderen Weg, und vielleicht passt eines davon besser zu deinem Zuhause.
Schau sie dir an!

- [Hikvision Bridge](https://github.com/yannik2480/hikvision_bridge): Kameras,
  Rekorder und Türstationen über lokales ISAPI (Ereignisse, Livestreams,
  Aufnahmen, Türen). Der ISAPI-Code von
  [aiohikvision](https://github.com/webysther/aio-hikvision) stammt daher.
- [MD Home](https://github.com/kolczan07/MD-HomeAssistant): eine Android-App, die
  Hikvisions Innenstation DS-KH9510-WTE1(B) zu einem Bedienpanel für Home
  Assistant macht. Über diese Integration klingelt sie, zeigt die Tür, lässt dich
  sprechen und öffnet sie, neben Licht, Heizung und Musik.
- [Hikvision-Addons](https://github.com/pergolafabio/Hikvision-Addons): ein
  Add-on auf Basis des Hikvision-SDK, das die Türklingel über MQTT bereitstellt,
  um Anrufe anzunehmen, abzulehnen und aufzulegen und die Türen zu öffnen.
- [SIP Indoor Station](https://github.com/arturzx/sip-indoor-station): ein
  SIP-Server und eine WebRTC-Audiobrücke für SIP-Türstationen, mit ihrer
  [Integration](https://github.com/arturzx/sip-indoor-station-integration),
  [Karte](https://github.com/arturzx/sip-indoor-station-card) und ihrem
  [Add-on](https://github.com/arturzx/hass-addons) in eigenen Repositorys.
- [Hikvision Doorbell Integration](https://github.com/acardace/hikvision-doorbell-integration):
  WebRTC-Gegensprechen über ISAPI, mit ihrem
  [Server](https://github.com/acardace/hikvision-doorbell-server).
- [Hikvision Intercom](https://github.com/schmidt-gabriel/hikvision-intercom-hass-integration):
  Klingelerkennung und Türen über ISAPI.
- [Hikvision Intercom (2-Draht)](https://github.com/TimLuist1/hikvision-intercom):
  2-Draht-Gegensprechanlagen über das Hikvision-SDK.
- [Hik-Connect](https://github.com/tomasbedrich/home-assistant-hikconnect):
  smarte Türklingeln über die Hik-Connect-Cloud, auf Basis von
  [hikconnect](https://github.com/tomasbedrich/hikconnect).
- [Intercom HomeKit](https://github.com/DmytryS/intercom-homekit): ein Add-on,
  das eine Türstation zu einer Apple-HomeKit-Videotürklingel macht.

Kameras und Rekorder:

- [Hikvision](https://www.home-assistant.io/integrations/hikvision/), die
  Integration, die mit Home Assistant ausgeliefert wird, auf Basis von
  [pyHik](https://github.com/mezz64/pyHik).
- [Hikvision NVR / IP cameras](https://github.com/maciej-or/hikvision_next)
  (`hikvision_next`): nicht mehr gepflegt, steig auf [Hikvision
  Bridge](https://github.com/yannik2480/hikvision_bridge) um.
- [homeassistant_hikvision](https://github.com/corvis/homeassistant_hikvision):
  der Alarmstream als Binärsensoren.
- [`hikvisioncam`](https://www.home-assistant.io/integrations/hikvisioncam/),
  die ältere Kamera-Integration von Home Assistant, auf Basis von
  [hikvision](https://github.com/fbradyirl/hikvision).

Alarmzentralen:

- [hikaxpro](https://github.com/petrleocompel/hikaxpro): eine Bibliothek für die
  Alarmzentrale AX PRO.

## Lizenz

Der Code steht unter der
[MIT-Lizenz](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE).

Hikvision und Home Assistant sind Marken ihrer jeweiligen Inhaber, hier nur zu
ihrer Kennzeichnung genannt, ohne ihre Billigung zu implizieren; dieses Projekt
ist nicht mit Hikvision verbunden. Das Icon der Integration ist ein eigenes
Werk.
