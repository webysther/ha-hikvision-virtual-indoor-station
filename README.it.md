<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/icon@2x.png" alt="" width="256">
  </picture>
</p>

<h1 align="center">Hikvision Virtual Indoor Station</h1>

<p align="center">Home Assistant come posto interno del tuo citofono Hikvision: rispondi, parla e apri la porta dalle plance e dai telefoni</p>

<p align="center">
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/releases/latest"><img alt="Ultima versione" src="https://img.shields.io/github/v/release/webysther/ha-hikvision-virtual-indoor-station?include_prereleases&label=release&color=41BDF5"></a>
  <a href="https://www.home-assistant.io/integrations/marketplace/"><img alt="Repository personalizzato del Marketplace" src="https://img.shields.io/badge/Marketplace-custom-41BDF5?logo=homeassistant&logoColor=white"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml"><img alt="Test" src="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml/badge.svg"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE"><img alt="Licenza" src="https://img.shields.io/github/license/webysther/ha-hikvision-virtual-indoor-station?color=41BDF5"></a>
</p>

<p align="center"><a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.md">English</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.zh-CN.md">中文</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.es.md">Español</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.pt-BR.md">Português (Brasil)</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.fr.md">Français</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ar.md">العربية</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ru.md">Русский</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.de.md">Deutsch</a> · <b>Italiano</b></p>

Fai di Home Assistant il posto interno del tuo citofono video Hikvision. Il suo
pulsante suona in Home Assistant, sulle tue plance e sui telefoni: rispondi,
parli, riagganci o rifiuti la chiamata, e apri la porta.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card.png" alt="La scheda di un citofono, a riposo: la sua telecamera, e i suoi tasti sotto" width="600">
</p>

Sono già mappate più di 90 entità.
La sua pagina del dispositivo in Home Assistant: i controlli, i sensori e gli
eventi, le impostazioni e la diagnostica del citofono.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-sensors.png" alt="I controlli, i sensori e gli eventi di un citofono: rispondi, riaggancia, apri la porta 1 e rifiuta; la chiamata, i suoi flussi, le visite e il movimento, con i loro grafici; gli accessi e il campanello" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-1.png" alt="Le impostazioni di un citofono, prima parte: la sua immagine, i pulsanti, i volumi, le porte e il flusso principale" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-2.png" alt="Le impostazioni di un citofono, seconda parte: la durata delle chiamate, dei messaggi e degli squilli, il microfono, il rilevamento del movimento, l'altoparlante, il flusso secondario, il messaggio vocale e il WDR" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-diagnostic.png" alt="La diagnostica di un citofono: il registro accessi, le tessere, lo scarto dell'orologio, le impronte digitali, il firmware, Hik-Connect, gli ingressi, i citofoni e i posti interni collegati, il modello, l'uscita, le persone, il numero di serie, le sessioni video, il VoIP e la rete cablata, e i suoi dispositivi collegati" width="200" align="top">
</p>

## Perché questa integrazione

- **Tutto in uno.** Il server SIP che il citofono chiama, la scheda e una plancia
  disegnata come lo schermo di un posto interno arrivano con l'integrazione:
  nessun add-on, server SIP, broker MQTT o account cloud da configurare accanto.
- **Ibrida, il meglio di ogni protocollo.** SIP porta la chiamata, come il
  citofono si aspetta da un posto interno; RTP porta la tua voce alla porta, nei
  pacchetti che riproduce meglio, e riporta la voce del visitatore una volta
  risposto; RTSP porta l'immagine, e il suono mentre monitori; ISAPI apre le
  porte e parla dal suo altoparlante fuori da una chiamata.
- **Platinum dal primo giorno.** Segue tutte le regole del livello più alto della
  [scala di qualità delle integrazioni](https://www.home-assistant.io/docs/quality_scale/):
  asincrona, tipizzata, interamente testata, tradotta, con riparazioni, nuova
  autenticazione e diagnostica. Il protocollo vive in una libreria propria su
  PyPI, [aiohikvision](https://pypi.org/project/aiohikvision/).
- **Provata su hardware reale.** Ogni comportamento su cui si basa è stato
  misurato su un citofono vero (un DS-KD8003-IME1(B)), e su di esso le chiamate
  vengono risposte, rifiutate e chiuse.

## Funzionalità

- **Il campanello suona in Home Assistant.** La linea VoIP del citofono si
  registra in Home Assistant e lo chiama: il visitatore sente squillare, e
  l'evento del campanello scatta.
- **Rispondi, riaggancia o rifiuta** dai pulsanti, dalle automazioni o dalle
  schede; ogni comando porta l'id della sua chiamata, così un tocco in ritardo
  non tocca mai il visitatore successivo.
- **Parla con il visitatore.** Durante una chiamata il tuo microfono va alla
  porta con la chiamata; fuori da una chiamata, dall'altoparlante del citofono.
- **Vedi e senti il visitatore**: la telecamera del citofono, riprodotta con
  WebRTC, e la voce del visitatore dalla chiamata stessa una volta risposto, in
  ogni browser (anche un iPad).
- **Apri le porte** collegate al citofono, un pulsante per ciascuna.
- **Regola il citofono** da Home Assistant: l'immagine della sua telecamera, i
  suoi volumi, quanto resta aperta ogni porta, quanto può durare una chiamata e il
  suo messaggio vocale, la data e il nome scritti sul suo video e ogni quanto i
  suoi flussi mandano un'immagine intera, entro gli intervalli che indica.
- **Vedi il movimento** davanti alla porta: un sensore di movimento, che il
  citofono segnala all'istante, e il suo rilevamento del movimento acceso e
  regolato da Home Assistant; ogni movimento è contato e appare in un grafico per
  ora e, per giorno, in un grafico delle statistiche, come le visite.
- **Gestisci il suo schermo touch** (un modulo DS-KD-TDM): luminosità, tema,
  pagina iniziale e suono dei tasti; le immagini che mostra quando nessuno lo usa
  (aggiungine una da un file, scegli quella mostrata e vedila in Home Assistant);
  e il testo sopra di esse.
- **Segreteria**, se la vuoi (spenta in modo predefinito): una chiamata a cui
  nessuno risponde riceve risposta dopo un ritardo, un saluto è detto da
  un'entità TTS, e il messaggio del visitatore è registrato nei media di Home
  Assistant.
- **I tuoi telefoni suonano con la porta**: una notifica con la foto della
  porta, anche con le modalità full immersion, con **Rispondi**, **Apri porta** e
  **Rifiuta**.
- **Sa quando la porta non può chiamare**: un sensore VoIP (la sua registrazione SIP), e
  una riparazione che punta la linea VoIP del citofono su Home Assistant.
- **Dice come si aprono le sue porte**: con la tessera, la password, il pulsante
  di uscita o da remoto, e i suoi allarmi (forzata, non chiusa, manomesso), come
  un evento; una porta si può tenere aperta.
- **Mostra quanto è carico**: la sua CPU e quanti client trasmettono il suo
  video, e a cosa è collegato ogni ingresso e ogni uscita; e quanto il suo orologio
  dista da quello di Home Assistant, con una riparazione quando sbaglia di minuti.
- **Mostra ciò che mostra la sua pagina iniziale**: quante persone, tessere,
  impronte digitali e voci del registro accessi contiene e può contenere, la sua
  rete cablata e Hik-Connect, i dispositivi collegati; e il suo modello, numero di
  serie e firmware, come entità.
- **Vedi quando arrivano le visite**: ogni visita è contata (risposta, un
  messaggio lasciato, persa, rifiutata); un orologio di 24 ore mostra le ore in
  cui suona la porta, nelle ultime 4 settimane (le opzioni scelgono da 1
  settimana a 1 trimestre), e le statistiche di Home Assistant mostrano in un
  grafico le visite di ogni giorno, impilate secondo come sono finite.

## Casi d'uso

- Un tablet a parete o i telefoni di casa come posto interno, senza monitor
  Hikvision e senza account cloud.
- Una notifica con la foto del visitatore quando qualcuno suona, e la porta
  aperta da lì.
- Automazioni: una luce all'ingresso quando suona di notte, le chiamate
  rifiutate quando non c'è nessuno in casa, il cancello aperto per un visitatore
  conosciuto.

## Installazione

Dal [Marketplace](https://www.home-assistant.io/integrations/marketplace/) di
Home Assistant:

[![Apri Home Assistant e apri Hikvision Virtual Indoor Station nel Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=webysther&repository=ha-hikvision-virtual-indoor-station&category=integration)

1. Apri il link qui sopra, oppure **Impostazioni → Marketplace → Aggiungi da
   link**, e aggiungi
   `https://github.com/webysther/ha-hikvision-virtual-indoor-station`.
2. Apri **Hikvision Virtual Indoor Station** e installala.

Home Assistant 2026.10 o più recente.

## Configurazione

**Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Hikvision
Virtual Indoor Station**, poi:

| Campo | Cosa indicare |
| --- | --- |
| Host | L'indirizzo IP o il nome del citofono nella tua rete |
| Nome utente | Un account della sua pagina web (va bene il suo account admin) |
| Password | La password di quell'account |
| Suona in Home Assistant | Disattivato se non spuntato: il suo pulsante suona in Home Assistant, che risponde e parla. Senza, le porte, la telecamera, il movimento e l'accesso funzionano, e il resto di questa sezione non serve |

Per le sue chiamate, punta il citofono su Home Assistant, dalla sua pagina web:

1. **System and Maintenance → System Configuration → Network → Device Access →
   VoIP**, linea **VoIP1**:
   - attiva **Enable VoIP Gateway**;
   - **Server IP Address**: l'indirizzo di Home Assistant; **Server Port**:
     5060;
   - **Register User Name** e **Number**: un numero per il citofono, come `100`
     (Home Assistant non controlla la **Registration Password**);
   - **Display User Name**: un nome per il citofono;
   - **Expiry Time** può restare a 60 minuti: Home Assistant lo riduce a 10;
   - lascia **Enable P2P** spento.

   Dopo il salvataggio, **Registration Status** mostra **Registered**.

   ![La linea VoIP del citofono, registrata in Home Assistant](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/voip.png)

2. **Video Intercom → Call Parameters → Number Settings**: collega la stanza del
   pulsante di chiamata (stanza 1) alla linea SIP. Lo schermo del citofono ne
   mostra il nome durante le chiamate.

   ![La stanza 1 collegata alla linea SIP](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/number-settings.png)

3. **Video Intercom → Call Parameters → Call Priority**: **Telephone Gateway**
   come **Priority1**, così il pulsante chiama Home Assistant. Il suo **Ring
   Duration** è per quanto squilla una chiamata prima di essere persa (l'entità
   **SIP ring duration** lo cambia in seguito).

   ![Telephone Gateway come prima priorità di chiamata](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/call-priority.png)

4. Imposta l'audio SIP solo su G.711.

Il sensore **VoIP** si accende quando il citofono si registra. Se
resta spento, dopo dieci minuti arriva una riparazione: mostra presso chi si
registra ora la linea VoIP e, con **Invia**, la punta su Home Assistant (il passo
1, tranne il numero, il nome e la password, che restano come sono; viene riletta).
I passi da 2 a 4 restano a te. L'indirizzo, l'account e la password si possono
cambiare in seguito con **Riconfigura**.

### Opzioni

**Configura** sulla voce del citofono apre un menu delle sue opzioni, ognuna
salvata a parte: **Chiamata** (se il suo pulsante suona in Home Assistant, e come si leggono le sue chiamate), la sua [**Segreteria**](#segreteria) (spenta in modo predefinito), i
suoi **Grafici**, i valori predefiniti delle sue **Schede** e le [**Entità**](#gruppi-di-entità) mostrate. Le scelte
predefinite usano ciò che Home Assistant include; una modifica vale dalla
prossima chiamata, e una chiamata in corso continua.

| Opzione | Scelte |
| --- | --- |
| Suona in Home Assistant | Se il suo pulsante suona in Home Assistant (disattivato per impostazione predefinita; attivato per un citofono aggiunto prima di questa opzione). Disattivato, esce da Home Assistant ciò che portano solo le chiamate: la chiamata, il campanello, le visite, la segreteria, il sensore VoIP e i pulsanti della chiamata; i telefoni non suonano, e la porta 5060 non viene aperta a meno che un altro citofono chiami. Il citofono viene ricaricato per applicare la modifica, il che termina una chiamata in corso |
| Audio della chiamata | Cosa legge l'audio della porta durante una chiamata: la libreria standard di Python (predefinita) o aiortc |
| Video della chiamata | Cosa riceve il video della porta in una chiamata, quando una scheda lo chiede rispondendo (`video: sip`): PyAV (predefinito) o aiortc |
| Periodo | I giorni che coprono i grafici delle visite e del movimento (i loro orologi, e i giorni della plancia), oggi per ultimo: 1 settimana, 2 settimane, 1 mese (4 settimane, predefinito), 2 mesi o 1 trimestre (12 settimane) |
| Periodi di movimento | Quanto dura ciascun periodo della giornata del grafico del movimento, contato dalla mezzanotte: 4, 6 (predefinito), 8 o 12 ore |
| Schede | I valori predefiniti delle schede del citofono, applicati subito: ogni scheda li segue per ciò che la sua configurazione tralascia |

aiortc non è installato con Home Assistant: sceglierlo lo installa, come Home
Assistant installa i requisiti di un'integrazione, e le opzioni lo rifiutano
quando non può esserlo (il registro dice perché). Non è un requisito
dell'integrazione, perché trattiene PyAV a una versione vecchia: un Home
Assistant più recente non potrebbe installarlo, e allora non caricherebbe affatto
l'integrazione. Se poi sparisce (con un aggiornamento di Home Assistant), viene
installato di nuovo quando il citofono si carica, e un problema da riparare lo
dice quando non può esserlo; nel frattempo le chiamate sono lette con le scelte
predefinite.

### Gruppi di entità

**Configura → Entità** sceglie i gruppi di entità che il citofono mostra:
finché non sono scelti, Stato del dispositivo, Sistema, Visite e Cronologia del
movimento, ciò che mostra la plancia (un citofono configurato prima della
2026.12.8 li mantiene tutti). Ogni gruppo segue una sezione della pagina web del citofono, o
una cronologia che Home Assistant conserva. Togliere la spunta a un gruppo
rimuove le sue entità da Home Assistant, e rimetterla le riporta; il citofono
viene ricaricato per applicare la modifica, il che termina una chiamata in
corso. Ciò per cui il citofono esiste non è in nessun gruppo e si vede sempre:
la chiamata, il campanello, l'accesso, il movimento, le telecamere, VoIP e i
pulsanti delle porte e della chiamata. Con le sue chiamate disattivate, ciò che
portano non si vede, visite comprese.

| Gruppo | Entità | Immagine |
| --- | --- | --- |
| Immagine | Modalità giorno/notte, Sensibilità giorno/notte, Luminosità, Contrasto, Saturazione, Nitidezza, WDR, Livello WDR, Compensazione del controluce, Area della compensazione del controluce, Frequenza di rete, Data sul video, Nome sul video | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/image.png" alt="Le entità del gruppo Immagine" width="240"> |
| Video | Codec video del flusso principale, Risoluzione del flusso principale, Frequenza fotogrammi del flusso principale, Controllo bitrate del flusso principale, Qualità video del flusso principale, Bitrate massimo del flusso principale, Intervallo I-frame del flusso principale (lo stesso per ogni altro flusso) | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/video.png" alt="Le entità del gruppo Video" width="240"> |
| Audio | Codec audio del flusso principale (lo stesso per ogni altro flusso); Volume del microfono, Volume dell'altoparlante, Volume in chiamata | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/audio.png" alt="Le entità del gruppo Audio" width="240"> |
| Impostazioni di chiamata | Durata massima della chiamata, Durata massima del messaggio, Durata massima dello squillo | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_settings.png" alt="Le entità del gruppo Impostazioni di chiamata" width="240"> |
| Priorità di chiamata | Durata dello squillo SIP | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_priority.png" alt="Le entità del gruppo Priorità di chiamata" width="240"> |
| Chiamata con pulsante | Numero del pulsante di chiamata, Retroilluminazione dei pulsanti | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_buttons.png" alt="Le entità del gruppo Chiamata con pulsante" width="240"> |
| Porte | Tempo di apertura della porta, Nome della porta, Tieni aperta la porta (una per porta); Messaggio vocale all'apertura di una porta, Messaggio vocale della porta | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/doors.png" alt="Le entità del gruppo Porte" width="240"> |
| Rilevamento del movimento | Rilevamento del movimento, Sensibilità al movimento | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_detection.png" alt="Le entità del gruppo Rilevamento del movimento" width="240"> |
| Stato del dispositivo | Persone, Capacità di persone, Tessere, Capacità di tessere, Impronte digitali, Capacità di impronte digitali, Voci del registro accessi, Capacità del registro accessi, Citofoni collegati online, Citofoni collegati offline, Posti interni collegati online, Posti interni collegati offline, Rete cablata, Hik-Connect | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/status.png" alt="Le entità del gruppo Stato del dispositivo" width="240"> |
| Sistema | Modello, Numero di serie, Firmware, Scarto dell'orologio, Utilizzo della CPU, Sessioni video, Ingresso N, Uscita N, Connessione eventi, Riavvia | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/system.png" alt="Le entità del gruppo Sistema" width="240"> |
| Visite | Visite, Visite con risposta, Visite con messaggio, Visite perse, Visite rifiutate, Visite in quest’ora, Visite oggi, Visite per ora | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/visits.png" alt="Le entità del gruppo Visite" width="240"> |
| Cronologia del movimento | Eventi di movimento, Movimento in quest’ora, Movimento oggi, Movimento per ora | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_history.png" alt="Le entità del gruppo Cronologia del movimento" width="240"> |

Passo dopo passo, dal citofono alla plancia e ai telefoni:
[il tutorial](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/docs/tutorial.md) (in inglese).

## Plancia e scheda

L'integrazione porta la sua scheda e la sua plancia: non c'è nient'altro da
installare.

- **La plancia**: **Impostazioni → Plance → Aggiungi plancia → Hikvision Virtual
  Indoor Station**. Ha una vista per ogni citofono: la sua scheda e, accanto, ciò
  che il citofono vede ora (le visite e il movimento di quest'ora e di oggi) e se
  è raggiungibile (VoIP, la connessione eventi, la rete cablata, Hik-Connect);
  poi il suo movimento e le sue visite, affiancati su uno schermo largo, uno
  sotto l'altro su un telefono. Il movimento, in blu, c'è per un citofono che lo
  segnala: quando la sua telecamera lo vede, il movimento di ciascun periodo della giornata (di 6 ore, per impostazione predefinita), e
  quanti in ogni giorno. Le visite: quando suona la porta (un orologio di 24 ore), e
  le visite di ogni giorno, impilate secondo come sono finite, entrambi nel
  periodo delle opzioni (4 settimane per impostazione predefinita). Verde è risposta, blu un messaggio
  lasciato, ambra persa e rosso rifiutata, come i tasti della scheda. I giorni
  sono un grafico delle statistiche di Home Assistant, dalle statistiche a lungo
  termine dei contatori. Home Assistant le inizia il giorno in cui arriva un
  contatore; i giorni che il suo registro già teneva (fino a 12 settimane)
  vengono completati un'ora dopo.
- **La scheda**: **Hikvision Virtual Indoor Station** nella scelta delle schede
  di qualsiasi plancia, con un editor visuale. È disegnata come lo schermo di un
  posto interno:
  - la telecamera della porta, dal vivo mentre la porta suona, durante una
    chiamata o mentre monitori, e la sua foto per il resto del tempo; sopra, il
    nome del citofono e lo stato della chiamata, quando ce n'è una;
  - **Rispondi** e **Rifiuta** mentre la porta suona, **Riaggancia** dopo aver
    risposto, **Monitora** a riposo, e **Silenzia suoneria** per questo browser;
  - **Parla**: tienilo premuto (o la barra spaziatrice con il
    pulsante selezionato). La tua voce va con la chiamata, o dall'altoparlante
    della porta a riposo, e il suono della porta si spegne mentre parli, a meno
    che la scheda sia impostata per parlarci sopra;
  - a destra, sulla stessa riga, una chiave per ogni porta che si apre, con il
    nome della porta (quello che le dà il citofono, o quello dato al suo
    pulsante), e le tue scorciatoie;
  - lo schermo resta acceso mentre la porta suona, durante una chiamata e mentre
    monitori (in HTTPS, dove il browser lo permette).

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/visits.png" alt="Le visite di un citofono: quando suona la porta, e le visite di ogni giorno secondo come sono finite" width="360">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/motion.png" alt="Il movimento di un citofono: quando viene visto, e il movimento di ogni giorno" width="360">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card-editor.png" alt="L'editor visuale della scheda" width="440">
</p>

```yaml
type: custom:hikvision-indoor-station-card
# Il citofono (il suo dispositivo); se manca, il primo
device_id: 0123456789abcdef0123456789abcdef
# hold (predefinito) o toggle: premi una volta per parlare, una per smettere
talk_mode: hold
# false: la porta si sente anche mentre parli (entrambi i lati insieme).
# Meglio con le cuffie, o su un dispositivo che cancella la propria eco
# (telefoni, iPad)
mute_while_talking: true
# Il video mentre la porta squilla e durante la chiamata: webcodecs (predefinito,
# decodificato dal browser, parte prima), player (il lettore della telecamera,
# WebRTC o HLS) o sip (il video della chiamata stessa, dopo la risposta). Ognuno
# ripiega sul successivo. Il monitoraggio decodifica sempre il flusso con il suo
# suono
video: webcodecs
# true: la telecamera resta dal vivo a linea libera (uno schermo a parete),
# senza audio, con Monitora accesa; toccarla la spegne fino alla prossima
# chiamata
always_live: false
# Altre entità: i pulsanti vengono premuti, le scene e gli script accesi,
# le automazioni avviate, il resto commutato
shortcuts:
  - light.porch
  - entity: scene.welcome
    name: Benvenuto
    icon: mdi:hand-wave
# false: i tasti mostrano solo le icone
show_name: true
# false: niente nome né stato della chiamata sopra la telecamera
show_state: true
# false: nasconde quel tasto
show_answer: true
show_hang_up: true
show_monitor: true
show_talk: true
show_ringer: true
# Tasti per riga (da 1 a 12), o righe di tasti (da 1 a 4); senza, una
# riga finché ci stanno. Un'ultima riga con meno tasti sta al centro
# columns: 3
# rows: 2
```

Le opzioni del citofono (**Configura → Schede**) fissano i valori predefiniti di
tutte le sue schede: tutto quanto sopra tranne `device_id`. Una scheda li segue
per ciò che la sua configurazione tralascia, così più schede condividono una
configurazione, e una scheda sostituita in una dashboard la conserva. L'editor
visivo li mostra e scrive solo ciò che differisce. `columns` e `rows` vanno
insieme: una scheda che ne fissa uno non prende nessuno dei due dai predefiniti
(`columns: auto` mantiene la disposizione automatica).

I browser trattengono il suono di una pagina finché non la si tocca: la scheda
chiede un tocco se la porta suona prima. Anche i telefoni riproducono il suono
della porta solo dopo un tocco: **Rispondi** e **Monitora** lo accendono, e quando
si risponde da una notifica la scheda chiede un tocco per sentire la porta. La
scheda riproduce da sé il suono della porta, non il lettore della telecamera:
durante una chiamata arriva dalla chiamata, e mentre monitori dal flusso della
porta. Così anche un browser il cui lettore della telecamera non ha il suono
G.711 (un iPad, che riproduce la telecamera con HLS) sente la porta. Il
monitoraggio lo fa qualunque sia `video`, perché il lettore della telecamera resta
muto quando usa HLS (le app di Home Assistant spesso lo fanno). Una chiamata si
sente solo sul dispositivo che ha risposto: gli altri schermi aperti sullo stesso
citofono la mostrano senza suono, e il loro **Rispondi** la raggiunge anche lì.
Per parlare serve Home Assistant aperto in HTTPS.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/media-flow.it.svg" alt="Come il video e il suono della porta arrivano a te: la telecamera e il suono della porta vanno a Home Assistant, che li manda alla scheda; il browser decodifica il video e la scheda riproduce il suono">
</p>

## App per dispositivi mobili

Ogni telefono o tablet con l'app di Home Assistant (**App per dispositivi mobili**,
come la chiama Home Assistant) può suonare con un citofono: **Impostazioni →
Dispositivi e servizi → Hikvision Virtual Indoor Station**, poi **Aggiungi app per
dispositivi mobili** sul citofono.

| Campo | Cosa fa |
| --- | --- |
| App per dispositivi mobili | Un dispositivo dell'app di Home Assistant (App per dispositivi mobili) |
| Non disturbare | L'app non viene avvisata quando suona questo citofono |
| Può aprire la porta | La notifica ha un pulsante che apre la porta |

Gli ultimi due si possono cambiare dopo (**Riconfigura** sull'app); aggiungere o
cambiare un'app non interrompe una chiamata. Ogni app è anche un dispositivo,
**<app> su <citofono>**, con un interruttore **Non disturbare**, per una plancia o
un'automazione (silenzio di notte). Quando la porta suona, ogni app
riceve una notifica con la foto della porta, consegnata
subito (time-sensitive su iOS, priorità alta su Android), con:

- **Rispondi**: apre il pannello del posto interno, una pagina con la scheda del
  citofono, che risponde a quella chiamata;
- **Apri porta**: apre la prima porta con una serratura, in background (un
  iPhone chiede di essere sbloccato prima);
- **Rifiuta**: il citofono mostra occupato.

I pulsanti funzionano solo finché dura la loro chiamata, e la notifica sparisce
quando la chiamata riceve risposta altrove, viene persa o finisce. Un tocco sulla
notifica apre il pannello senza rispondere. Un'app che lascia Home Assistant ha
una riparazione, che la rimuove dal citofono.

## Schermo touch

Un citofono con un modulo schermo touch (DS-KD-TDM) ha un secondo dispositivo, il
suo **schermo touch**, collegato a quello del citofono. Le sue impostazioni sono
entità: **Brightness**, **Theme** (`dark`, `light`), **Home page** (`dial`,
`contacts`, `callbutton`, `card`) e **Key tone**.

**Configura → Sottomoduli** elenca i moduli collegati al citofono, come li
elenca la sua pagina web (modello e id), e legge quelli spuntati: nessuno, in
modo predefinito (un citofono configurato prima della 2026.12.8 continua a
leggere il suo schermo touch). Spuntare quello dello schermo touch lo porta in
Home Assistant, con le sue entità; senza spunta, il citofono non lo legge più.

Quando nessuno lo usa, lo schermo mostra una delle immagini JPG che il citofono
conserva (al massimo 5 su un DS-KD8003). **Picture shown** (un select) la sceglie
tra queste; **Picture shown** (un'immagine) la mostra in Home Assistant, quando è
stato Home Assistant ad aggiungerla: il citofono non restituisce mai le sue
immagini. Mentre lo schermo mostra un'immagine aggiunta dalla pagina web del
citofono, l'immagine non è disponibile: aggiungi quell'immagine tramite Home
Assistant (`add_screen_picture`) per vederla. **Text** e **Show text** sono il testo sopra le immagini (al massimo 64
caratteri).

Due azioni aggiungono e rimuovono le immagini:

| Azione | Campo | Cosa fa |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.add_screen_picture` | `config_entry_id` | Il citofono |
| | `file` | L'immagine: un file in una cartella che Home Assistant può leggere (`allowlist_external_dirs`, che comprende `/config/www`) |
| | `name` (facoltativo) | Il suo nome, in lettere e cifre; per impostazione predefinita il nome del file |
| | `show` (facoltativo) | La mostra subito (`true` per impostazione predefinita) |
| `hikvision_virtual_indoor_station.remove_screen_picture` | `config_entry_id` | Il citofono |
| | `picture` | Il suo nome, come lo elenca **Picture shown** (`welcome.jpg`) |

Prima l'immagine viene adattata allo schermo: girata come è stata scattata,
rimpicciolita per entrare nella sua finestra (600 × 1024 su un DS-KD8003) e
salvata come un JPG abbastanza piccolo per il citofono (1 MB). Per esempio,
un'immagine di Natale a dicembre:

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

## Segreteria

Quando nessuno risponde, può farlo Home Assistant: dopo un ritardo risponde alla
chiamata, dice un saluto con un'entità di sintesi vocale (TTS), suona un tono e
registra ciò che dice il visitatore, poi riaggancia. È spenta in modo
predefinito; si accende nelle opzioni del citofono (**Configura → Segreteria**):

| Opzione | Cosa fa |
| --- | --- |
| Segreteria | Accesa o spenta (spenta in modo predefinito) |
| Rispondi dopo | Secondi in cui il citofono squilla prima che Home Assistant risponda, da 5 a 118 (30 in modo predefinito). Deve restare sotto la **durata dello squillo SIP** del citofono (da 30 a 120 s su un DS-KD8003), dopo la quale la porta rinuncia: le opzioni rifiutano un ritardo più lungo, e se la durata dello squillo viene accorciata dopo, la segreteria risponde 2 s prima della fine (il registro lo dice) |
| Voce del saluto | L'entità TTS che dice il saluto (Home Assistant Cloud, Piper, Google Translate...) |
| Saluto | Ciò che il visitatore sente prima del tono. Vuoto: solo il tono |

Il messaggio, al massimo 30 secondi, è un WAV nei media di Home Assistant
(**Media** > **My media** > `hikvision_virtual_indoor_station` > `voicemail`,
con il nome di quando è stato registrato), conservato 8 settimane
e poi cancellato. Il campanello lo dice con l'evento `voicemail`, il cui
`recording` è l'id della sorgente multimediale del messaggio
(`media-source://media_source/local/...`, riproducibile su un lettore
multimediale); i telefoni ricevono una notifica che apre i media. Mentre la
segreteria tiene la chiamata il sensore Call è `voicemail`, e la visita è contata
come un messaggio lasciato (un visitatore che se ne va prima del tono è una
chiamata persa).

Home Assistant deve poter scrivere nella sua cartella dei media. In un container
(Docker) quella cartella è `/media` in modo predefinito: montaci una cartella
dell'host in cui l'utente con cui gira Home Assistant possa scrivere (il suo
`PUID` nell'immagine di LinuxServer); senza, i messaggi sono rifiutati, o vanno
persi con il container:

```yaml
services:
  homeassistant:
    volumes:
      - ./media:/media
```

Senza un mount, `media_dirs` in `configuration.yaml` può indicare invece una
cartella della configurazione (`local: /config/media`).

Quando il messaggio non può essere scritto, il registro dice perché, e va perso.

Rispondere da una scheda nel frattempo (Rispondi, o Parla dopo
essersi uniti) prende la chiamata: il saluto o la registrazione si ferma, e non
si conserva nulla. Una chiamata a cui si risponde, rifiutata o finita prima del
ritardo non viene toccata.

> [!IMPORTANT]
> Registrare i visitatori può richiedere il loro consenso, o almeno un avviso
> alla porta, dove vivi (leggi sulla privacy e sulla protezione dei dati, come il
> GDPR nell'Unione europea). Sei tu responsabile di usarla nel rispetto della
> legge: di' nel saluto che il messaggio viene registrato, e verifica le regole
> locali prima di accenderla. Per questo è spenta in modo predefinito.

## Tono di richiamata

Mentre il citofono squilla, il visitatore sente il suo tono di richiamata. Due
azioni lo cambiano:

| Azione | Campo | Cosa fa |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.set_ringback_tone` | `config_entry_id` | Il citofono |
| | `file` | Il suono (MP3, WAV, OGG...): un file in una cartella che Home Assistant può leggere (`allowlist_external_dirs`, che contiene `/config/www`) |
| | `name` (opzionale) | Il suo nome, in lettere, cifre, `-` e `_`; di default il nome del file |
| `hikvision_virtual_indoor_station.remove_ringback_tone` | `config_entry_id` | Il citofono, che torna a squillare con il suo tono |

Prima il suono diventa il WAV che il citofono accetta: mono, 8 kHz, tagliato alla
sua dimensione (800 KiB su un DS-KD8003, circa 50 secondi). Un citofono che non
accetta un tono di richiamata rifiuta l'azione.

## Rimozione

**Impostazioni → Dispositivi e servizi → Hikvision Virtual Indoor Station**:
**Elimina**, nei tre puntini del citofono, lo rimuove con il suo dispositivo e le
sue entità. Poi punta la linea VoIP del citofono altrove (o disattivala), e
disinstalla l'integrazione dal Marketplace. Una sola app si rimuove con
**Elimina** nei tre puntini della sua riga, sotto il suo citofono. Le visite e il
movimento di un citofono vengono dimenticati con lui, e le copie delle immagini
aggiunte al suo schermo touch.

## Come vengono aggiornati i dati

Come ogni parte del citofono arriva a Home Assistant:

```text
                              Citofono
   ┌───────────────────────┬──────────────┬────────────────────────┐
   │ SIP  UDP 5060         │ RTSP 554     │ ISAPI HTTP 80          │
   │ (il citofono chiama)  │ (HA chiede)  │ (HA chiede)            │
   ▼                       ▼              ▼                        │
┌─────────────── Home Assistant (integrazione) ─────────────────┐  │
│ sip.py CallServer       live.py (LiveHub)                     │  │
│  ├ squillo/risposta/BYE  └ H.264 + G.711 ─► scheda (WebCodecs)│  │
│  ├ audio della chiamata (RTP) ─► scheda (door-sound.js)       │  │
│  └ station.py ─► sensore Call, evento Doorbell, telefoni,     │  │
│                  segreteria, visite (VisitLog)                │  │
│                                                               │  │
│ GET /ISAPI/Event/notification/alertStream ◄───────────────────┼──┤
│  (una connessione sempre aperta: il citofono scrive un frame  │  │
│   VMD "active" ogni pochi secondi mentre vede movimento)      │  │
│   └ EventMonitor ─► Motion (on; off quando i frame smettono)  │  │
│                       └ MotionLog: conta ogni "on" per 15 min │  │
│                         ─► Motion events / ora                │  │
│                                                               │  │
│ Letture (ISAPI GET):                                          │  │
│   HealthCoordinator    1 min  uscite, CPU, sessioni ◄─────────┼──┤
│   SettingsCoordinator  5 min  impostazioni, ingressi, ◄───────┼──┤
│                               porte, orologio, pagina iniz.   │  │
│   AccessCoordinator   10 s    accessi ─► evento Access ◄──────┼──┘
└───────────────────────────────────────────────────────────────┘
```

- **Le chiamate arrivano subito**: il citofono chiama Home Assistant via SIP, e
  il sensore della chiamata, l'evento del campanello e le schede cambiano
  all'istante.
- **Anche il movimento arriva subito**: Home Assistant tiene aperto il flusso di
  allarmi del citofono, e il sensore di movimento è non disponibile mentre è
  chiuso.
- **Una volta al minuto** al citofono viene chiesto cosa comandano le sue
  uscite e quanto è carico (tre piccole richieste): le sue entità non sono
  disponibili finché non risponde. Una porta la cui uscita non comanda più una
  serratura perde il suo pulsante, e lo riottiene con la serratura (la voce si
  ricarica).
- **Ogni 10 secondi** viene letto il suo registro degli accessi per ciò che è
  successo alle sue porte (una ricerca): il citofono non lo invia, e l'evento
  degli accessi lo mostra entro quel tempo.
- **Ogni 5 minuti** vengono letti le sue impostazioni e i suoi ingressi, se ogni
  porta è tenuta aperta, il suo orologio, ciò che mostra la sua pagina iniziale, e le immagini e il testo del suo schermo touch: un citofono che trasmette il suo
  video ha la CPU alta, quindi ciò che cambia di rado viene letto meno spesso.
  Un'impostazione cambiata da Home Assistant viene riletta subito.
- **La registrazione**: il citofono si registra al massimo ogni 10 minuti, e
  manda un keepalive ogni 20 secondi mentre è registrato.
- **La telecamera** trasmette su richiesta; la sua foto viene scattata quando
  una plancia la chiede.
- **I telefoni** vengono avvisati quando la porta suona, e la notifica viene
  ritirata quando la chiamata riceve risposta altrove, viene persa o finisce.
- **Le visite** vengono contate alla fine di ogni chiamata, e quelle delle ultime
  12 settimane sono conservate in Home Assistant (quando ha suonato la porta e
  come è finita la chiamata, niente su chi ha suonato). I grafici vengono
  disegnati quando una plancia li mostra.
- **Il movimento** viene contato ogni volta che il sensore di movimento si
  accende, per quarto d'ora, e quello delle ultime 12 settimane è conservato in
  Home Assistant (quante volte, mai un'immagine).

## Limitazioni note

- **Un server SIP, porta 5060.** Non può funzionare accanto a un altro server SIP
  sulla stessa porta, come l'integrazione Voice over IP. Con le chiamate di tutti i
  citofoni disattivate, la porta resta libera.
- **Solo G.711.** L'Opus e il G.722.1 dei citofoni non sono standard.
- **Il tempo di conversazione del citofono** chiude la chiamata (90 secondi per
  impostazione predefinita): aumentalo con la sua entità **Maximum call duration**.
- **Half duplex.** Il cancellatore d'eco del citofono abbassa la voce del
  visitatore mentre parli: parlate a turno. La scheda silenzia il citofono mentre
  parli; `mute_while_talking: false` lo lascia udibile, con il rischio di un'eco
  da un altoparlante vicino al microfono.
- **Per parlare serve HTTPS** nel browser (per il microfono).
- **Tre pulsanti su Android**: una notifica apre solo la prima porta con una
  serratura.
- **Le notifiche richiedono il telefono online**: passano dal servizio push
  dell'app di Home Assistant, che limita quante un telefono ne riceve al giorno.
- **Le immagini dello schermo touch**: il citofono non le restituisce mai, quindi
  in Home Assistant si vedono solo quelle aggiunte da lì. Ne mostra una alla
  volta.

## Risoluzione dei problemi

- **Aggiungendola dice "Config flow could not be loaded: Invalid handler specified".**
  Home Assistant non ha ancora caricato l'integrazione: riavvialo dopo averla
  scaricata dal Marketplace (e dopo ogni aggiornamento), poi aggiungila. Se lo dice
  ancora, Home Assistant non è riuscito a installare le sue librerie o a caricarla:
  in **Impostazioni → Sistema → Log**, cerca `hikvision_virtual_indoor_station` e
  `aiohikvision`, e allega quelle righe a una segnalazione con la versione e il tipo
  di installazione di Home Assistant. La [diagnostica](#diagnostica) richiede il
  citofono configurato, quindi non esiste ancora.
- **Il log dice "aiohikvision 0.2.11 is loaded, and this integration needs …".**
  Un'altra integrazione ha installato la propria versione di aiohikvision, la
  libreria su cui si basa questa integrazione, e Home Assistant esegue tutte le
  integrazioni in un solo processo Python, con una versione di ogni libreria:
  quella caricata per prima resta fino al riavvio. Hikvision Bridge 0.9.26 e
  precedenti richiedono aiohikvision 0.1.6, e dalla 0.9.27b1 alla 0.9.29 richiedono
  la 0.2.11 o precedente: condividono quella di questa integrazione fino alla
  2026.12.15b1, non quella delle versioni successive, che richiedono aiohikvision
  0.3. Aggiorna quell'integrazione a una versione che accetti quella di questa, o
  disattivane le voci, poi riavvia Home Assistant. Nessuna versione di Hikvision
  Bridge accetta ancora aiohikvision 0.3: finché una non lo fa, tieni questa
  integrazione alla 2026.12.15b1 o precedente accanto a essa (Redownload a quella
  versione, nel Marketplace), o disattiva una delle due.
- **Una scheda mostra un errore di configurazione dopo un aggiornamento o un
  riavvio.** La pagina si è aperta mentre Home Assistant si avviava, prima che
  l'integrazione offrisse la sua scheda, e una pagina carica le schede delle
  integrazioni solo quando si apre: ricaricala (nell'app di Home Assistant,
  trascina la dashboard verso il basso).
- **Il pulsante non suona.** Le sue chiamate devono essere attivate nelle sue
  opzioni (**Configura → Chiamata**). Poi controlla il sensore **VoIP**. Spento:
  la linea VoIP non punta su Home Assistant (vedi Configurazione), oppure la
  porta 5060 è bloccata tra i due. Una riparazione punta la linea su Home
  Assistant, o dice che lo fa già.
- **Una riparazione dice che il citofono sembra raggiungere Home Assistant
  da un altro indirizzo.** Home Assistant sente un citofono solo dal suo
  indirizzo, quello della configurazione, e ignora il SIP di qualsiasi altro.
  Quando sono su reti diverse (sottoreti, VLAN), un router tra di loro può
  cambiare l'indirizzo del citofono (NAT, masquerading): il suo SIP arriva
  allora da quello del router e viene ignorato, mentre il video e le
  impostazioni, che Home Assistant chiede, funzionano ancora. Fai passare al
  router il traffico tra le due reti senza cambiare l'indirizzo del citofono, e
  lascia passare l'UDP dal citofono a Home Assistant: la porta 5060 e le porte che sceglie ogni chiamata. Con i log di debug attivi, ogni
  datagramma ignorato viene registrato con il suo indirizzo (`Dropped … not a
  door station`). Sulla macchina che ospita Home Assistant (un host Proxmox, per
  esempio), `tcpdump -ni <la sua interfaccia> udp port 5060` mostra se il SIP
  del citofono arriva, e da quale indirizzo.
- **La configurazione viene ritentata, dicendo che la porta 5060 è occupata.**
  Un altro server SIP la sta usando: fermalo, oppure ferma l'integrazione Voice
  over IP.
- **Il citofono emette tre bip e non mostra nulla.** Nessun server SIP ha
  risposto: Home Assistant era spento o irraggiungibile.
- **Nessun suono alla porta, o un suono a scatti.** Imposta l'audio SIP del
  citofono solo su G.711.
- **La chiamata si chiude da sola dopo 90 secondi.** È il tempo di conversazione
  del citofono: aumentalo con la sua entità **Maximum call duration**.
- **La porta 2 non ha il pulsante Open door.** La sua uscita comanda un
  campanello o niente (vedi il suo sensore **Output**): impostala su Electric
  Lock nella pagina web del citofono (Access Control → I/O Settings), e il
  pulsante torna.
- **Gli accessi dicono Non chiusa dopo ogni apertura.** L'ingresso del contatto
  della porta (ingresso 1) è attivo senza un sensore collegato, quindi il
  citofono non vede mai la porta chiudersi: collegane uno, o disattiva l'ingresso
  nella sua pagina web.
- **Un telefono non suona.** Consenti le notifiche dell'app di Home Assistant sul
  telefono, e controlla che non sia in **Non disturbare** per questo citofono. La
  sua app deve aver fatto l'accesso: Home Assistant ha allora la sua azione di
  notifica (`notify.mobile_app_<il suo nome>`).
- **Il video tarda a partire.** Attiva **Precaricare il flusso della
  telecamera** nelle impostazioni della telecamera del citofono: il suo flusso è
  allora sempre pronto (tiene aperto un flusso del citofono). Oppure abbassa
  l'**I-frame interval** del suo flusso (attivalo prima; 60 fotogrammi, 2 secondi,
  su un DS-KD8003): chi guarda aspetta la prossima immagine intera, e un
  intervallo più corto costa banda.
- **Le istantanee sui telefoni mostrano il nome del citofono.** La sua telecamera
  lo scrive sopra l'immagine: spegni **Name on video** (attivalo prima).
- **Una riparazione dice che l'orologio del citofono è sbagliato.** Il citofono lo
  usa per la data del registro degli accessi, delle istantanee e della data sul
  video: nella sua pagina web, fallo regolare via NTP da un server dell'ora che
  raggiunge, nel tuo fuso orario. Il sensore **Clock offset** (attivalo prima) lo
  segue.
- **Una riparazione dice che il citofono chiama Home Assistant in ritardo.** Il suo
  pulsante chiama i destinatari per priorità (la sua **Call Priority**), e la sua
  linea VoIP non è nella prima: Home Assistant suona solo dopo che i destinatari
  prima di lei sono rimasti senza risposta (60 secondi di predefinito). La
  correzione mette la linea VoIP nella prima priorità; i destinatari già lì
  suonano insieme a lei.
- **Il video rallenta o si blocca.** Guarda **Video sessions** e **CPU usage**:
  ogni client che trasmette il citofono (Home Assistant, un registratore, l'app
  Hik-Connect) lo carica, e con la CPU vicina al 90% il video rallenta
  (**CPU usage** è disattivato di default: attivalo per seguirlo, vedi la tabella sotto).
  Trasmettilo da meno posti, o riproduci la sua telecamera **Flusso secondario**
  (attivala prima): un'immagine più piccola, più leggera per il citofono e per il
  telefono.
- **Per vedere cosa fa la scheda.** Apri la console del browser (su un computer,
  F12; su un telefono, con il debug remoto) e filtrala per
  `hikvision-indoor-station`. La scheda vi dice, una riga per cambiamento: come
  riproduce il video e perché (WebCodecs o il player di Home Assistant, e quale
  player: WebRTC, HLS), quanto ha impiegato la prima immagine, il suo codec e la
  sua dimensione, perché WebCodecs è fallito, quando il browser trattiene il suono
  o la suoneria fino a un tocco, gli stati della chiamata e la conversazione.
  Senza indirizzi: incollala in una issue. Nell'app di Home Assistant, la cui
  console è fuori portata, le stesse righe vanno nel log di Home Assistant mentre
  i suoi log di debug sono attivi (vedi sotto).

Prima di aprire una issue, attiva i log di debug (**Impostazioni → Dispositivi e
servizi → Hikvision Virtual Indoor Station → Abilita la registrazione di debug**),
ricarica l'integrazione, ripeti ciò che non va e disattivali: Home Assistant scarica
il log. È breve e dice una volta ciò che serve a una correzione: come è stato
riconosciuto il citofono (modello, firmware, cosa sa fare, i comportamenti impostati
per il suo modello), cosa è stato configurato (porte, ingressi, uscite,
altoparlante, telecamere, SIP), i suoi flussi e ogni richiesta che fallisce. Allegalo
con la [diagnostica](#diagnostica): contiene il rapporto del citofono, letto senza
cambiare nulla e senza indirizzi, nomi né account.

## Diagnostica

La diagnostica è un file che dice cos'è un citofono, come è stato configurato e cosa
risponde: la prima cosa che serve a una issue che lo riguarda. Per scaricarla:

1. **Impostazioni → Dispositivi e servizi → Hikvision Virtual Indoor Station**.
2. Nei tre puntini (⋮) della riga del citofono, **Scarica diagnostica**. La pagina
   del suo dispositivo ha la stessa voce, nei tre puntini delle informazioni del
   dispositivo.

Home Assistant salva un file JSON. Quando qualcosa non va, attiva prima i log di
debug: **Abilita la registrazione di debug** nello stesso menu, ricarica
l'integrazione, ripeti ciò che non va, scarica la diagnostica, poi **Disabilita la
registrazione di debug**: Home Assistant scarica il log. Allegali entrambi.

Cosa contiene:

- La versione dell'integrazione, e la voce: la sua porta, ma non l'indirizzo,
  l'account né la password, che sono mascherati. Le sue opzioni, senza il saluto
  della segreteria (può nominare la famiglia).
- Il citofono: modello, firmware, hardware e tipo di dispositivo; le sue porte,
  l'altoparlante, la porta RTSP e i flussi (codec, dimensione, frequenza dei
  fotogrammi, bitrate, suono); la sua registrazione SIP (se è registrato, il suo
  user agent, quando scade); quanti datagrammi SIP sono arrivati da altri
  indirizzi e sono stati ignorati, e quanti keepalive sono arrivati (numeri, mai
  da dove); la sua ultima chiamata (lo stato, come è finita, i
  suoi orari e il token, senza il Call-ID SIP, il chiamante né il chiamato) e i
  pacchetti del suo suono; il suo carico (CPU, sessioni video), gli ingressi e i
  valori delle sue impostazioni, senza i nomi delle sue porte.
- I telefoni: se ognuno è in non disturbare, può aprire la porta e ha un'azione
  di notifica; non chi sono.
- Quante visite e quanti rilevamenti di movimento sono conservati, mai quando.
- Il rapporto del citofono, fatto da aiohikvision: i documenti che risponde via
  ISAPI, letti solo con GET (cos'è, le sue capacità, flussi, ingressi e uscite,
  eventi, citofonia e controllo accessi), interi, con ciò che la libreria ne
  ricava (i comportamenti impostati per il suo modello e firmware, ciò che non ha
  riconosciuto, le richieste fallite). Sono anonimizzati: i suoi indirizzi IPv4
  sono sostituiti da indirizzi degli intervalli di documentazione (192.0.2.x, lo
  stesso ovunque compaia); l'account, i numeri di serie, gli indirizzi MAC, gli ID
  del dispositivo, gli UUID, gli indirizzi IPv6, i token, le chiavi e le password
  sono mascherati, e così i nomi dati dalle persone (il dispositivo, i suoi
  canali, porte, ingressi e uscite, il nome host, la rete Wi-Fi, il luogo e il
  contatto). Il rapporto non legge mai i suoi utenti, tessere, volti, immagini, registro
  degli accessi, certificati, Wi-Fi, interfacce di rete né host di notifica.

I valori mascherati si leggono `**REDACTED**`. Il file è fatto per essere allegato
così com'è a una issue, ma dagli prima un'occhiata: un valore che preferisci tenere
per te può comunque esserci. Allegalo a una issue nel
[tracker delle issue](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues),
con cosa hai fatto, cosa ti aspettavi e cosa è successo.

## Dispositivi supportati

Citofoni video Hikvision con SIP standard (una linea VoIP) nel firmware.

| Modello | Firmware | Stato |
| --- | --- | --- |
| DS-KD8003-IME1(B) | V3.7.3 | Provato: chiamate, conversazione, porte, video, impostazioni |
| DS-KV6113-WPE1(C) | V2.2.65 | Segnalato da un utente: chiamate, segreteria, video, impostazioni |
| Altri modelli della serie DS-KD8003 | V3.7.1 build250709 o più recente | Supportato, non ancora provato |
| Altri citofoni DS-KD e DS-KV con una linea VoIP | Con SIP standard | Dovrebbe funzionare, non ancora provato |
| Modulo schermo touch DS-KD-TDM (su un DS-KD8003) | V1.0.3 | Provato: impostazioni, immagini, testo |

I firmware più vecchi della serie DS-KD8003 hanno solo le chiamate proprie di
Hikvision (P2P), che l'integrazione non parla. L'hai provato su un altro modello?
[Apri una issue](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues)
con il modello e il firmware, che abbia funzionato o no, ed entra nella tabella.

## Entità

| Entità | Cosa fa |
| --- | --- |
| Flusso principale (telecamera) | L'immagine e il suono della porta (RTSP), e le foto |
| Flusso secondario (telecamera, disattivata di default) | Lo stesso, più leggero da riprodurre (720p su un DS-KD8003); una telecamera per ogni altro flusso del citofono |
| Doorbell (evento) | `ring`, `answered`, `rejected`, `missed`, `ended`, con l'id della chiamata; `voicemail`, con il messaggio (`recording`) |
| Call (sensore) | `idle`, `ringing`, `answered`, `voicemail` |
| VoIP (diagnostica) | Acceso finché il citofono può chiamare Home Assistant |
| Motion (sensore binario) | Acceso finché la telecamera del citofono vede movimento; solo quando il citofono segnala il movimento |
| Open door (pulsante) | Uno per porta la cui uscita comanda una serratura, con il nome della porta quando la pagina web del citofono gliene dà uno (**Open Gate**), altrimenti numerati quando il citofono ha più porte; una porta la cui uscita suona un campanello, o non comanda nulla, non ne ha |
| Hold door open (interruttore, disattivato di default; uno per porta con serratura, numerati quando sono più d'una) | Tiene aperta la porta: la sua serratura resta aperta finché l'interruttore non viene spento; solo quando il controllo remoto del citofono lo fa |
| Access (evento) | Ciò che dice il registro degli accessi del citofono, con la porta: `card`, `password`, `exit_button`, `remote`, `indoor_station` (come si è aperta una porta), `held_open`, `forced_open`, `not_closed`, `open_too_long`, `tamper`; chi aveva la tessera resta fuori |
| Output (diagnostica) | Cosa comanda un'uscita configurabile: `electric_lock`, `doorbell`, `disabled` |
| Input (diagnostica) | A cosa è collegato un ingresso configurabile: `door_contact`, `exit_button`, `disabled` |
| CPU usage, Video sessions (diagnostica) | Quanto è carico il citofono: la sua CPU, e quanti client trasmettono il suo video. CPU usage è disattivato di default: ogni lettura della CPU (ogni minuto finché è attivo) scrive una voce nel registro degli accessi del citofono, che tiene solo le ultime e perderebbe quelle vere |
| Visits, Answered visits, Visits with a message, Missed visits, Rejected visits (sensori) | Quante visite sono arrivate, e quante sono finite in ciascun modo (risposta, un messaggio lasciato, persa, rifiutata): contatori le cui statistiche danno le visite di ogni giorno, settimana o mese; i quattro modi sommati danno tutte le visite |
| Visits this hour, Visits today (sensori) | Quante visite hanno suonato dall'inizio dell'ora, e del giorno (nel fuso orario di Home Assistant); una visita conta quando la sua chiamata finisce, all'ora in cui ha suonato |
| Visits by hour (immagine) | Un grafico: quando suona la porta (24 ore), nel periodo delle opzioni (le ultime 4 settimane per impostazione predefinita); verde risposta, blu un messaggio lasciato, ambra persa, rosso rifiutata |
| Motion events (sensore) | Quante volte la telecamera ha visto iniziare un movimento: un contatore le cui statistiche danno il movimento di ogni giorno, settimana o mese; solo quando il citofono segnala il movimento |
| Motion this hour, Motion today (sensori) | Quante volte la telecamera ha visto iniziare un movimento dall'inizio dell'ora, e del giorno (nel fuso orario di Home Assistant); solo quando il citofono segnala il movimento |
| Motion by hour (immagine) | Un grafico: quando la telecamera vede movimento (24 ore, con il movimento di ciascun periodo della giornata), nel periodo delle opzioni (le ultime 4 settimane per impostazione predefinita); solo quando il citofono segnala il movimento |
| Answer, Hang up, Reject (pulsanti) | Agiscono sulla chiamata in corso |
| Riavvia (pulsante, configurazione, disattivato di default) | Riavvia il citofono: resta irraggiungibile per un minuto o due, e una chiamata in corso termina. Lo nomina Home Assistant, nella sua lingua |
| Microphone volume, Speaker volume, Call volume (configurazione) | I volumi del citofono |
| Door open time (configurazione) | Quanto resta aperta una porta, in secondi; una per porta |
| Door name (configurazione) | Il nome di una porta, come lo imposta la pagina web del citofono (da 1 a 32 caratteri su un DS-KD8003); uno per porta. Un nome nuovo, qui o nella pagina web, dà il nome al pulsante **Open door** della porta, alla sua chiave nella scheda e alle notifiche dei telefoni: l'integrazione si ricarica per prenderlo |
| Maximum call duration (configurazione) | Quanto dura una chiamata risposta prima che il citofono riagganci, in secondi (da 90 a 1800 su un DS-KD8003) |
| Motion detection, Motion sensitivity (configurazione) | Se la telecamera del citofono rileva il movimento, e con quale sensibilità (da 1 a 6 su un DS-KD8003) |
| Button backlight (configurazione) | Quando si illuminano i pulsanti di chiamata: `on`, `off`, `auto` o `custom` (gli orari impostati nella pagina web del citofono) |
| Call button number (configurazione, disattivata di default; una per pulsante, numerate quando sono più d'uno) | L'interno che il pulsante di chiamata chiama (da 1 a 9999 su un DS-KD8003), che porta a un posto interno o al numero SIP che squilla in Home Assistant: cambiarlo solo insieme al Number Settings |
| SIP ring duration (configurazione) | Quanto squilla una chiamata in Home Assistant prima di essere persa: il Ring Duration della priorità di chiamata della sua linea SIP, in secondi (da 30 a 120 su un DS-KD8003) |
| Maximum ring duration, Maximum message duration (configurazione, disattivate di default) | Quanto squilla il citofono verso un posto interno, e il messaggio più lungo che un visitatore lascia; una chiamata verso Home Assistant squilla per il SIP ring duration |
| Voice prompt when a door opens, Door voice prompt (configurazione) | Se il citofono parla quando si apre una porta, e cosa dice: `long`, `short`, `doorisopen` |
| Day/night mode, Brightness, Contrast, Saturation, Sharpness, WDR (configurazione) | L'immagine della telecamera |
| Brightness, Theme, Home page, Key tone (schermo touch, configurazione) | Le impostazioni dello schermo touch |
| Picture shown (schermo touch, select e immagine) | L'immagine che lo schermo mostra a riposo: sceglila, e vedila quando l'ha aggiunta Home Assistant |
| Text, Show text (schermo touch, configurazione) | Il testo sopra le immagini, e se si vede |
| Date on video, Name on video (configurazione, disattivati di default) | Se la telecamera del citofono scrive la data e il suo nome sopra il video e le istantanee |
| Codec video, Risoluzione, Frequenza fotogrammi, Controllo bitrate, Qualità video, Bitrate massimo, Codec audio del flusso principale e del flusso secondario (configurazione) | Il video e il suono di ogni flusso, tra le scelte che il citofono offre: H.264, MJPEG o H.265; la dimensione dell'immagine; le immagini al secondo; un bitrate variabile (a una qualità, fino al suo massimo) o costante; in kbit/s; G.711 µ-law o A-law. La scheda decodifica H.264 (e H.265 dove il browser lo fa) |
| Main stream I-frame interval, Sub stream I-frame interval (configurazione, disattivati di default) | Ogni quanto un flusso manda un'immagine intera, in fotogrammi (da 1 a 400 su un DS-KD8003): chi guarda aspetta la prossima |
| Clock offset (diagnostica, disattivato di default) | Di quanti secondi l'orologio del citofono è avanti rispetto a quello di Home Assistant (negativo: indietro) |
| Persons, Cards, Fingerprints, Access log entries (diagnostica) | Ciò che il citofono contiene, come lo mostra la pagina iniziale della sua pagina web (Device Capacity): contatori le cui statistiche ne danno la storia |
| Person capacity, Card capacity, Fingerprint capacity, Access log capacity (diagnostica) | Quanti ne può contenere (2000 persone, 6000 tessere, 1000 impronte e 1000 voci del registro su un DS-KD8003): un registro degli accessi pieno sovrascrive le voci più vecchie |
| Wired network, Hik-Connect (diagnostica) | Il suo Network Status: se la sua rete cablata è connessa, e se è online su Hik-Connect (spento quando non è attivato) |
| Connessione eventi (diagnostica) | Acceso finché il flusso degli allarmi del citofono è aperto, da cui viene il movimento: spento, il movimento è sconosciuto finché il flusso non si riapre da solo. Solo con il sensore di movimento |
| Linked door stations online / offline, Linked indoor stations online / offline (diagnostica) | Quanti dispositivi gli sono collegati, come li mostra l'elenco Device della sua pagina web |
| Model, Serial number, Firmware (diagnostica) | Cos'è il citofono, come entità che una scheda può mostrare; letti quando viene configurato |

Le impostazioni compaiono quando il citofono le offre, con i suoi intervalli e
le sue scelte. Ci sono anche Day/night sensitivity, WDR level, Backlight
compensation, la sua area e Power line frequency, disattivate per impostazione
predefinita.

I nomi delle entità seguono la lingua di Home Assistant.

## Esempi di automazione

Una notifica quando qualcuno suona (ogni evento cambia lo stato del campanello,
anche due squilli di fila):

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
      title: C'è qualcuno alla porta
      message: "{{ now().strftime('%H:%M') }}"
```

Rifiutare le chiamate quando non c'è nessuno in casa:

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

## Contribuire

Vedi [AGENTS.md](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/AGENTS.md)
(in inglese): come è organizzata l'integrazione, i suoi controlli e le sue
convenzioni. Il protocollo vive in
[aiohikvision](https://github.com/webysther/aio-hikvision).

## Progetti correlati

Questa integrazione è uno dei tanti progetti che portano i dispositivi Hikvision
in Home Assistant, creati da persone che condividono ciò che costruiscono. Alcuni
le stanno bene accanto: Hikvision Bridge per le tue telecamere e i tuoi
videoregistratori, installata insieme a lei, e MD Home per un posto interno
Hikvision alla parete. Altri seguono una strada diversa, e uno di loro potrebbe
essere più adatto a casa tua. Dai un'occhiata!

- [Hikvision Bridge](https://github.com/yannik2480/hikvision_bridge):
  telecamere, videoregistratori e citofoni via ISAPI locale (eventi, dirette,
  registrazioni, porte). Il codice ISAPI di
  [aiohikvision](https://github.com/webysther/aio-hikvision) viene da qui.
- [MD Home](https://github.com/kolczan07/MD-HomeAssistant): un'app Android che fa del
  posto interno DS-KH9510-WTE1(B) di Hikvision un pannello di Home Assistant.
  Suona, mostra la porta, permette di parlare e la apre tramite questa
  integrazione, accanto a luci, riscaldamento e musica.
- [Hikvision-Addons](https://github.com/pergolafabio/Hikvision-Addons): un
  add-on costruito sull'SDK di Hikvision che espone il campanello via MQTT, per
  rispondere, rifiutare e chiudere le chiamate e aprire le porte.
- [SIP Indoor Station](https://github.com/arturzx/sip-indoor-station): un server
  SIP e un ponte audio WebRTC per i citofoni SIP, con la sua
  [integrazione](https://github.com/arturzx/sip-indoor-station-integration), la
  sua [scheda](https://github.com/arturzx/sip-indoor-station-card) e il suo
  [add-on](https://github.com/arturzx/hass-addons) in repository separati.
- [Hikvision Doorbell Integration](https://github.com/acardace/hikvision-doorbell-integration):
  audio bidirezionale WebRTC via ISAPI, con il suo
  [server](https://github.com/acardace/hikvision-doorbell-server).
- [Hikvision Intercom](https://github.com/schmidt-gabriel/hikvision-intercom-hass-integration):
  rilevamento del campanello e porte via ISAPI.
- [Hikvision Intercom (2 fili)](https://github.com/TimLuist1/hikvision-intercom):
  videocitofoni a 2 fili tramite l'SDK di Hikvision.
- [Hik-Connect](https://github.com/tomasbedrich/home-assistant-hikconnect):
  campanelli smart tramite il cloud Hik-Connect, basata su
  [hikconnect](https://github.com/tomasbedrich/hikconnect).
- [Intercom HomeKit](https://github.com/DmytryS/intercom-homekit): un add-on che
  fa del citofono un campanello video di Apple HomeKit.

Telecamere e videoregistratori:

- [Hikvision](https://www.home-assistant.io/integrations/hikvision/),
  l'integrazione inclusa in Home Assistant, basata su
  [pyHik](https://github.com/mezz64/pyHik).
- [Hikvision NVR / IP cameras](https://github.com/maciej-or/hikvision_next)
  (`hikvision_next`): non più mantenuta, passa a [Hikvision
  Bridge](https://github.com/yannik2480/hikvision_bridge).
- [homeassistant_hikvision](https://github.com/corvis/homeassistant_hikvision):
  il flusso degli allarmi come sensori binari.
- [`hikvisioncam`](https://www.home-assistant.io/integrations/hikvisioncam/), la
  vecchia integrazione per telecamere di Home Assistant, basata su
  [hikvision](https://github.com/fbradyirl/hikvision).

Centrali d'allarme:

- [hikaxpro](https://github.com/petrleocompel/hikaxpro): una libreria per la
  centrale d'allarme AX PRO.

## Licenza

Il codice è sotto la
[Licenza MIT](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE).

Hikvision e Home Assistant sono marchi dei rispettivi proprietari, citati qui
solo per identificarli, senza implicarne l'approvazione; questo progetto non è
affiliato a Hikvision. L'icona dell'integrazione è un'opera originale.
