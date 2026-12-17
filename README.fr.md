<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/icon@2x.png" alt="" width="256">
  </picture>
</p>

<h1 align="center">Hikvision Virtual Indoor Station</h1>

<p align="center">Home Assistant comme moniteur intérieur de votre platine de rue vidéo Hikvision : répondez, parlez et ouvrez la porte depuis les tableaux de bord et les téléphones</p>

<p align="center">
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/releases/latest"><img alt="Dernière version" src="https://img.shields.io/github/v/release/webysther/ha-hikvision-virtual-indoor-station?include_prereleases&label=release&color=41BDF5"></a>
  <a href="https://www.home-assistant.io/integrations/marketplace/"><img alt="Dépôt personnalisé du Marketplace" src="https://img.shields.io/badge/Marketplace-custom-41BDF5?logo=homeassistant&logoColor=white"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml"><img alt="Tests" src="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml/badge.svg"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE"><img alt="Licence" src="https://img.shields.io/github/license/webysther/ha-hikvision-virtual-indoor-station?color=41BDF5"></a>
</p>

<p align="center"><a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.md">English</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.zh-CN.md">中文</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.es.md">Español</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.pt-BR.md">Português (Brasil)</a> · <b>Français</b> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ar.md">العربية</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ru.md">Русский</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.de.md">Deutsch</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.it.md">Italiano</a></p>

Faites de Home Assistant le moniteur intérieur de votre platine de rue vidéo
Hikvision. Son bouton sonne dans Home Assistant, sur vos tableaux de bord et vos
téléphones : vous répondez, parlez, raccrochez ou refusez l'appel, et ouvrez la
porte.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card.png" alt="La carte d'une platine de rue, au repos : sa caméra, et ses touches en dessous" width="600">
</p>

Plus de 90 entités sont déjà prises en charge.
Sa page d'appareil dans Home Assistant : les contrôles, capteurs et événements,
les réglages et le diagnostic de la platine de rue.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-sensors.png" alt="Les contrôles, capteurs et événements d'une platine de rue : répondre, raccrocher, ouvrir la porte 1 et refuser ; l'appel, ses flux, les visites et le mouvement, avec leurs graphiques ; les accès et la sonnette" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-1.png" alt="Les réglages d'une platine de rue, première partie : son image, ses boutons, ses volumes, ses portes et son flux principal" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-2.png" alt="Les réglages d'une platine de rue, deuxième partie : les durées d'appel, de message et de sonnerie, le microphone, la détection de mouvement, le haut-parleur, le flux secondaire, l'annonce vocale et le WDR" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-diagnostic.png" alt="Le diagnostic d'une platine de rue : son journal d'accès, ses badges, le décalage de son horloge, ses empreintes digitales, son firmware, Hik-Connect, ses entrées, les platines de rue et moniteurs intérieurs liés, son modèle, sa sortie, ses personnes, son numéro de série, ses sessions vidéo, la VoIP et le réseau filaire, et ses appareils connectés" width="200" align="top">
</p>

## Pourquoi cette intégration

- **Tout en un.** Le serveur SIP qu'appelle la platine de rue, la carte et un
  tableau de bord disposé comme l'écran d'un moniteur intérieur viennent avec
  l'intégration : aucun add-on, serveur SIP, broker MQTT ou compte cloud à
  installer à côté.
- **Hybride, le meilleur de chaque protocole.** SIP porte l'appel, comme la
  platine de rue l'attend d'un moniteur intérieur ; RTP porte votre voix jusqu'à
  la porte, dans les paquets qu'elle joue le mieux, et ramène la voix du visiteur
  une fois l'appel pris ; RTSP apporte son image, et son son pendant que vous
  surveillez ; ISAPI ouvre les portes et parle par son haut-parleur en dehors
  d'un appel.
- **Platinum dès le premier jour.** Elle suit toutes les règles du niveau le plus
  élevé de l'[échelle de qualité des intégrations](https://www.home-assistant.io/docs/quality_scale/) :
  asynchrone, typée, entièrement testée, traduite, avec réparations,
  réauthentification et diagnostics. Le protocole vit dans sa propre
  bibliothèque sur PyPI, [aiohikvision](https://pypi.org/project/aiohikvision/).
- **Testée sur du vrai matériel.** Chaque comportement sur lequel elle s'appuie a
  été mesuré sur une vraie platine de rue (une DS-KD8003-IME1(B)), et les appels
  y sont pris, refusés et raccrochés.

## Fonctionnalités

- **La sonnette sonne dans Home Assistant.** La ligne VoIP de la platine de rue
  s'enregistre auprès de Home Assistant et l'appelle : le visiteur l'entend
  sonner, et l'événement de la sonnette se déclenche.
- **Répondez, raccrochez ou refusez** depuis des boutons, des automatisations ou
  les cartes ; chaque commande nomme son appel, si bien qu'un appui tardif ne
  touche jamais le visiteur suivant.
- **Parlez au visiteur.** Pendant un appel, votre microphone va à la porte avec
  l'appel ; en dehors d'un appel, par le haut-parleur de la porte.
- **Voyez et entendez le visiteur** : la caméra de la platine de rue, lue en
  WebRTC, et la voix du visiteur venue de l'appel lui-même une fois l'appel pris,
  dans tous les navigateurs (un iPad aussi).
- **Ouvrez les portes** câblées à la platine de rue, un bouton pour chacune.
- **Réglez la platine de rue** depuis Home Assistant : l'image de sa caméra, ses
  volumes, la durée d'ouverture de chaque porte, la durée maximale d'un appel et
  son annonce vocale, la date et le nom écrits sur sa vidéo et la fréquence à
  laquelle ses flux envoient une image complète, dans les plages qu'elle indique.
- **Voyez le mouvement** devant la porte : un capteur de mouvement, que la platine
  de rue signale à l'instant même, et sa détection de mouvement activée et réglée
  depuis Home Assistant ; sa fréquence est comptée, tracée par heure et mise en
  graphique par jour comme les visites.
- **Gérez son écran tactile** (un module DS-KD-TDM) : sa luminosité, son thème, sa
  page d'accueil et le bip de ses touches ; les images qu'il affiche quand
  personne ne l'utilise (ajoutez-en une depuis un fichier, choisissez celle
  affichée et voyez-la dans Home Assistant) ; et le texte par-dessus.
- **Répondeur**, si vous le voulez (désactivé par défaut) : une sonnerie à
  laquelle personne ne répond est prise après un délai, un message d'accueil est
  dit par une entité TTS, et le message du visiteur est enregistré dans les
  médias de Home Assistant.
- **Vos téléphones sonnent avec la porte** : une notification avec l'image de la
  porte, qui passe les modes de concentration, avec **Répondre**, **Ouvrir la
  porte** et **Refuser**.
- **Sait quand la porte ne peut pas appeler** : un capteur VoIP (son
  enregistrement SIP), et une réparation qui dirige la ligne VoIP de la platine
  de rue vers Home Assistant.
- **Indique comment ses portes s'ouvrent** : par badge, mot de passe, bouton de
  sortie ou à distance, et ses alarmes (forcée, non fermée, sabotage), sous forme
  d'événement ; une porte peut être maintenue ouverte.
- **Montre sa charge** : son processeur et le nombre de clients qui diffusent sa
  vidéo, et ce que commande chaque entrée et chaque sortie ; et l'écart entre son
  horloge et celle de Home Assistant, avec une réparation quand elle a des
  minutes d'écart.
- **Montre ce qu'affiche sa page d'accueil** : combien de personnes, de badges,
  d'empreintes digitales et d'entrées du journal d'accès elle contient et peut
  contenir, son réseau filaire et Hik-Connect, les appareils qui lui sont liés ;
  et son modèle, son numéro de série et son firmware, sous forme d'entités.
- **Voyez quand viennent les visiteurs** : chaque visite est comptée (prise, un
  message laissé, manquée, refusée) ; une horloge de 24 heures montre les heures
  où la porte sonne, sur les 4 dernières semaines (les options choisissent de 1
  semaine à 1 trimestre), et les statistiques de Home Assistant mettent en
  graphique les visites de chaque jour, empilées selon leur fin.

## Cas d'usage

- Une tablette murale ou les téléphones du foyer comme moniteur intérieur, sans
  moniteur Hikvision ni compte cloud.
- Une notification avec l'image du visiteur quand quelqu'un sonne, et la porte
  ouverte depuis celle-ci.
- Des automatisations : une lumière à la porte quand on sonne la nuit, l'appel
  refusé quand personne n'est à la maison, le portail ouvert pour un visiteur
  connu.

## Installation

Depuis le [Marketplace](https://www.home-assistant.io/integrations/marketplace/)
de Home Assistant :

[![Ouvrez votre instance Home Assistant et ouvrez Hikvision Virtual Indoor Station dans le Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=webysther&repository=ha-hikvision-virtual-indoor-station&category=integration)

1. Ouvrez le lien ci-dessus, ou **Paramètres → Marketplace → Ajouter depuis un
   lien**, et ajoutez
   `https://github.com/webysther/ha-hikvision-virtual-indoor-station`.
2. Ouvrez **Hikvision Virtual Indoor Station** et installez-la.

Home Assistant 2026.10 ou plus récent.

## Configuration

**Paramètres → Appareils et services → Ajouter une intégration → Hikvision
Virtual Indoor Station**, puis :

| Champ | Quoi indiquer |
| --- | --- |
| Hôte | L'adresse IP ou le nom de la platine de rue sur votre réseau |
| Nom d'utilisateur | Un compte de sa page web (son compte admin convient) |
| Mot de passe | Le mot de passe de ce compte |
| Sonner dans Home Assistant | Désactivé sauf si coché : son bouton sonne dans Home Assistant, qui répond et parle. Sans cela, ses portes, sa caméra, le mouvement et l'accès fonctionnent, et la suite de cette section est inutile |

Pour ses appels, dirigez la platine de rue vers Home Assistant, dans sa page web :

1. **System and Maintenance → System Configuration → Network → Device Access →
   VoIP**, ligne **VoIP1** :
   - activez **Enable VoIP Gateway** ;
   - **Server IP Address** : l'adresse de Home Assistant ; **Server Port** :
     5060 ;
   - **Register User Name** et **Number** : un numéro pour la platine de rue,
     comme `100` (Home Assistant ne vérifie pas le **Registration Password**) ;
   - **Display User Name** : un nom pour la platine de rue ;
   - **Expiry Time** peut rester à 60 minutes : Home Assistant le réduit à 10 ;
   - laissez **Enable P2P** désactivé.

   Une fois enregistré, **Registration Status** affiche **Registered**.

   ![La ligne VoIP de la platine de rue, enregistrée auprès de Home Assistant](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/voip.png)

2. **Video Intercom → Call Parameters → Number Settings** : associez le logement
   du bouton d'appel (logement 1) à la ligne SIP. L'écran de la porte affiche son
   nom pendant les appels.

   ![Le logement 1 associé à la ligne SIP](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/number-settings.png)

3. **Video Intercom → Call Parameters → Call Priority** : **Telephone Gateway**
   en **Priority1**, pour que le bouton appelle Home Assistant. Son **Ring
   Duration** est le temps pendant lequel un appel sonne avant d'être manqué
   (l'entité **Durée de sonnerie SIP** le modifie ensuite).

   ![Telephone Gateway en première priorité d'appel](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/call-priority.png)

4. Réglez l'audio SIP sur G.711 uniquement.

Le capteur **VoIP** s'active dès que la platine de rue s'enregistre. S'il reste
désactivé, une réparation apparaît au bout de dix minutes : elle montre auprès de
qui la ligne VoIP s'enregistre actuellement et, avec **Valider**, la dirige vers
Home Assistant (l'étape 1, sauf son numéro, son nom et son mot de passe, qui
restent inchangés ; elle est relue ensuite). Les étapes 2 à 4 restent à votre
charge. L'adresse, le compte et le mot de passe peuvent être modifiés plus tard
avec **Reconfigurer**.

### Options

**Configurer** sur l'entrée de la platine de rue ouvre un menu de ses options,
chacune enregistrée à part : **Appel** (si son bouton sonne dans Home Assistant, et comment ses appels sont lus), son [**Répondeur**](#répondeur) (désactivé par défaut), ses **Graphiques**,
les valeurs par défaut de ses **Cartes** et les [**Entités**](#groupes-dentités) affichées. Les choix par défaut utilisent ce que
fournit Home Assistant ; une modification s'applique dès l'appel suivant, et un
appel en cours continue.

| Option | Choix |
| --- | --- |
| Sonner dans Home Assistant | Si son bouton sonne dans Home Assistant (désactivé par défaut ; activé pour une platine de rue ajoutée avant cette option). Désactivé, ce que seuls les appels apportent quitte Home Assistant : l'appel, la sonnette, les visites, le répondeur, le capteur VoIP et les boutons de l'appel ; les téléphones ne sonnent pas, et le port 5060 n'est pas ouvert sauf si une autre platine de rue appelle. La platine de rue est rechargée pour prendre la modification, ce qui met fin à un appel en cours |
| Son de l'appel | Ce qui lit le son de la porte pendant un appel : la bibliothèque standard de Python (par défaut) ou aiortc |
| Vidéo de l'appel | Ce qui reçoit la vidéo de la porte pendant un appel, quand une carte la demande en répondant (`video: sip`) : PyAV (par défaut) ou aiortc |
| Période | Les jours que couvrent les graphiques des visites et des mouvements (leurs horloges, et les jours du tableau de bord), aujourd'hui en dernier : 1 semaine, 2 semaines, 1 mois (4 semaines, par défaut), 2 mois ou 1 trimestre (12 semaines) |
| Périodes de mouvement | La durée de chaque période de la journée du graphique des mouvements, comptée depuis minuit : 4, 6 (par défaut), 8 ou 12 heures |
| Cartes | Les valeurs par défaut des cartes de la platine de rue, appliquées aussitôt : chaque carte les suit pour ce que sa propre configuration omet |

aiortc n'est pas installé avec Home Assistant : le choisir l'installe, comme Home
Assistant installe les dépendances d'une intégration, et les options le refusent
quand il ne peut pas l'être (le journal dit pourquoi). Ce n'est pas une
dépendance de l'intégration, car il retient PyAV à une ancienne version : un Home
Assistant plus récent ne pourrait pas l'installer, et ne chargerait alors plus du
tout l'intégration. S'il disparaît plus tard (une mise à jour de Home Assistant),
il est réinstallé au chargement de la platine de rue, et une réparation le
signale quand il ne peut pas l'être ; en attendant, les appels sont lus avec les
choix par défaut.

### Groupes d'entités

**Configurer → Entités** choisit les groupes d'entités que la platine de rue
affiche : tant qu'ils ne sont pas choisis, État de l'appareil, Système, Visites
et Historique des mouvements, ce que montre le tableau de bord (une platine de
rue configurée avant la 2026.12.8 les garde tous). Chaque groupe suit une section de la page web de la platine de
rue, ou un historique que garde Home Assistant. Décocher un groupe retire ses
entités de Home Assistant, et le cocher à nouveau les fait revenir ; la platine
de rue est rechargée pour prendre la modification, ce qui met fin à un appel en
cours. Ce qui fait la raison d'être de la platine de rue n'est dans aucun groupe
et s'affiche toujours : l'appel, la sonnette, l'accès, le mouvement, les
caméras, VoIP, et les boutons des portes et de l'appel. Ses appels désactivés, ce
qu'ils apportent n'est pas affiché, visites comprises.

| Groupe | Entités | Image |
| --- | --- | --- |
| Image | Mode jour/nuit, Sensibilité jour/nuit, Luminosité, Contraste, Saturation, Netteté, WDR, Niveau WDR, Compensation de contre-jour, Zone de compensation de contre-jour, Fréquence du secteur, Date sur la vidéo, Nom sur la vidéo | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/image.png" alt="Les entités du groupe Image" width="240"> |
| Vidéo | Codec vidéo du flux principal, Résolution du flux principal, Fréquence d'images du flux principal, Contrôle du débit du flux principal, Qualité vidéo du flux principal, Débit maximal du flux principal, Intervalle des I-frames du flux principal (de même pour chaque autre flux) | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/video.png" alt="Les entités du groupe Vidéo" width="240"> |
| Audio | Codec audio du flux principal (de même pour chaque autre flux) ; Volume du microphone, Volume du haut-parleur, Volume d'appel | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/audio.png" alt="Les entités du groupe Audio" width="240"> |
| Paramètres d'appel | Durée maximale d'appel, Durée maximale de message, Durée maximale de sonnerie | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_settings.png" alt="Les entités du groupe Paramètres d'appel" width="240"> |
| Priorité d'appel | Durée de sonnerie SIP | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_priority.png" alt="Les entités du groupe Priorité d'appel" width="240"> |
| Appel par bouton | Numéro du bouton d'appel, Rétroéclairage des boutons | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_buttons.png" alt="Les entités du groupe Appel par bouton" width="240"> |
| Portes | Durée d'ouverture de la porte, Nom de la porte, Maintenir la porte ouverte (une par porte) ; Annonce vocale à l'ouverture d'une porte, Annonce vocale de la porte | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/doors.png" alt="Les entités du groupe Portes" width="240"> |
| Détection de mouvement | Détection de mouvement, Sensibilité de détection de mouvement | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_detection.png" alt="Les entités du groupe Détection de mouvement" width="240"> |
| État de l'appareil | Personnes, Capacité de personnes, Badges, Capacité de badges, Empreintes digitales, Capacité d'empreintes digitales, Entrées du journal d'accès, Capacité du journal d'accès, Platines de rue liées en ligne, Platines de rue liées hors ligne, Moniteurs intérieurs liés en ligne, Moniteurs intérieurs liés hors ligne, Réseau filaire, Hik-Connect | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/status.png" alt="Les entités du groupe État de l'appareil" width="240"> |
| Système | Modèle, Numéro de série, Firmware, Décalage d'horloge, Utilisation du processeur, Sessions vidéo, Entrée N, Sortie N, Connexion des événements, Redémarrer | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/system.png" alt="Les entités du groupe Système" width="240"> |
| Visites | Visites, Visites répondues, Visites avec message, Visites manquées, Visites refusées, Visites cette heure-ci, Visites aujourd’hui, Visites par heure | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/visits.png" alt="Les entités du groupe Visites" width="240"> |
| Historique des mouvements | Événements de mouvement, Mouvements cette heure-ci, Mouvements aujourd’hui, Mouvements par heure | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_history.png" alt="Les entités du groupe Historique des mouvements" width="240"> |

Pas à pas, de la platine de rue au tableau de bord et aux téléphones :
[le tutoriel](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/docs/tutorial.md) (en anglais).

## Tableau de bord et carte

L'intégration apporte sa propre carte et son propre tableau de bord : il n'y a
rien d'autre à installer.

- **Le tableau de bord** : **Paramètres → Tableaux de bord → Ajouter un tableau de
  bord → Hikvision Virtual Indoor Station**. Il a une vue par platine de rue : sa
  carte et, à côté, ce que la platine de rue voit en ce moment (les visites et
  les mouvements de cette heure et d'aujourd'hui) et si elle est joignable (VoIP,
  la connexion des événements, le réseau filaire, Hik-Connect) ; puis son
  mouvement et ses visites, côte à côte sur un grand écran, l'un sous l'autre sur
  un téléphone. Le mouvement, en bleu,
  concerne une platine de rue qui le signale : quand sa caméra le voit, ses mouvements de chaque période de la journée (de 6 heures par défaut), et sa fréquence chaque jour. Les
  visites : quand la porte sonne (une horloge de 24 heures), et les visites de
  chaque jour, empilées selon leur fin, les deux sur la période des options (4
  semaines par défaut).
  Le vert est pris, le bleu un message laissé, l'ambre manqué et le rouge refusé,
  comme les touches de la carte. Les jours sont un graphique de statistiques de
  Home Assistant, tiré des statistiques à long terme des compteurs. Home
  Assistant les commence le jour où un compteur arrive ; les jours que son
  journal gardait déjà (jusqu'à 12 semaines) sont complétés une heure plus tard.
- **La carte** : **Hikvision Virtual Indoor Station** dans le sélecteur de cartes
  de n'importe quel tableau de bord, avec un éditeur visuel. Elle est disposée
  comme l'écran d'un moniteur intérieur :
  - la caméra de la porte, en direct pendant que la porte sonne, pendant un appel
    ou pendant que vous surveillez, et son image le reste du temps ; par-dessus,
    le nom de la platine de rue et l'état de l'appel quand il y en a un ;
  - **Répondre** et **Refuser** pendant que la porte sonne, **Raccrocher** une
    fois l'appel pris, **Surveiller** au repos, et **Couper la sonnerie** pour ce
    navigateur ;
  - **Parler** : maintenez-la (ou la barre d'espace dessus). Votre
    voix part avec l'appel, ou par le haut-parleur de la porte au repos, et le son
    de la porte est coupé pendant que vous parlez, sauf si la carte est réglée
    pour parler par-dessus ;
  - à droite sur la même rangée, une touche par porte qui s'ouvre, au nom de la
    porte (celui que lui donne la platine de rue, ou celui donné à son bouton),
    et vos raccourcis ;
  - l'écran reste allumé pendant que la porte sonne, pendant un appel et pendant
    que vous surveillez (en HTTPS, là où le navigateur le permet).

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/visits.png" alt="Les visites d'une platine de rue : quand la porte sonne, et les visites de chaque jour selon leur fin" width="360">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/motion.png" alt="Le mouvement d'une platine de rue : quand il est vu, et le mouvement de chaque jour" width="360">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card-editor.png" alt="L'éditeur visuel de la carte" width="440">
</p>

```yaml
type: custom:hikvision-indoor-station-card
# La platine de rue (son appareil) ; la première si omis
device_id: 0123456789abcdef0123456789abcdef
# hold (par défaut) ou toggle : appuyez une fois pour parler, une fois pour arrêter
talk_mode: hold
# false : la porte reste audible pendant que vous parlez (dans les deux sens à
# la fois). Idéal avec un casque, ou un appareil qui annule son propre écho
# (téléphones, iPad)
mute_while_talking: true
# La vidéo pendant que la porte sonne et pendant un appel : webcodecs (par
# défaut, décodée par le navigateur, la plus rapide à démarrer), player (le
# lecteur de la caméra, WebRTC ou HLS) ou sip (la vidéo de l'appel lui-même une
# fois pris). Chacune se rabat sur la suivante. La surveillance décode toujours
# le flux avec son son
video: webcodecs
# true : la caméra reste en direct quand la ligne est libre (un écran au mur),
# sans le son, Surveiller allumée ; la toucher l'éteint jusqu'au prochain appel
always_live: false
# D'autres entités : les boutons sont pressés, les scènes et les scripts activés,
# les automatisations déclenchées, le reste basculé
shortcuts:
  - light.porch
  - entity: scene.welcome
    name: Bienvenue
    icon: mdi:hand-wave
# false : les touches n'affichent que leurs icônes
show_name: true
# false : ni nom ni état de l'appel par-dessus la caméra
show_state: true
# false : masque cette touche
show_answer: true
show_hang_up: true
show_monitor: true
show_talk: true
show_ringer: true
# Touches par rangée (1 à 12), ou rangées de touches (1 à 4) ; sans eux, une
# rangée tant qu'elles tiennent. Une dernière rangée avec moins de touches est
# centrée
# columns: 3
# rows: 2
```

Les options de la platine de rue (**Configurer → Cartes**) fixent les valeurs
par défaut de toutes ses cartes : tout ce qui précède sauf `device_id`. Une carte
les suit pour ce que sa configuration omet : plusieurs cartes partagent ainsi un
réglage, et une carte remplacée sur un tableau de bord le garde. L'éditeur
visuel les montre et n'écrit que ce qui diffère. `columns` et `rows` vont
ensemble : une carte qui fixe l'un ne prend aucun des deux aux valeurs par défaut
(`columns: auto` garde la disposition automatique).

Les navigateurs retiennent le son d'une page jusqu'à ce qu'on la touche : la
carte demande un appui si la porte sonne avant. Les téléphones ne jouent eux
aussi le son de la porte qu'après un appui : **Répondre** et **Surveiller**
l'activent, et quand un appel est pris depuis une notification, la carte demande
un appui pour entendre la porte. La carte joue elle-même le son de la porte, pas
le lecteur de la caméra : pendant un appel il vient de l'appel, et pendant que
vous surveillez, du flux de la porte. Ainsi, un navigateur dont le lecteur de la
caméra n'a pas le son G.711 (un iPad, qui lit la caméra en HLS) entend aussi la
porte. La surveillance le fait quelle que soit la valeur de `video`, puisque le
lecteur de la caméra est muet quand il lit du HLS (ce que font souvent les
applications Home Assistant). Un appel ne s'entend que sur l'appareil qui l'a
pris : les autres écrans ouverts sur la même platine de rue l'affichent sans son,
et leur **Répondre** le rejoint là aussi. Pour parler, Home Assistant doit être
ouvert en HTTPS.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/media-flow.fr.svg" alt="Comment la vidéo et le son de la porte vous parviennent : la caméra et le son de la platine de rue vont à Home Assistant, qui envoie les deux à la carte ; le navigateur décode la vidéo et la carte joue le son">
</p>

## Applications mobiles

Chaque téléphone ou tablette avec l'application Home Assistant (**Application
mobile**, comme l'appelle Home Assistant) peut sonner avec une platine de rue :
**Paramètres → Appareils et services → Hikvision Virtual Indoor Station**, puis
**Ajouter une application mobile** sur la platine de rue.

| Champ | Ce qu'il fait |
| --- | --- |
| Application mobile | Un appareil de l'application Home Assistant (Mobile App) |
| Ne pas déranger | L'application mobile n'est pas avertie quand cette platine de rue sonne |
| Peut ouvrir la porte | La notification a un bouton qui ouvre la porte |

Les deux derniers peuvent être modifiés plus tard (**Modifier l'application
mobile**, sur l'application mobile) ; en ajouter ou en modifier une
n'interrompt pas un appel. Chaque application mobile est aussi un appareil à
part entière, **<application mobile> sur <platine de rue>**, avec un interrupteur
**Ne pas déranger**, pour un tableau de bord ou une automatisation (le calme la
nuit). Quand la porte sonne, chaque application mobile reçoit une notification
avec l'image de la porte, délivrée immédiatement (time-sensitive sur iOS,
priorité haute sur Android), avec :

- **Répondre** : ouvre le panneau du moniteur intérieur, une page avec la carte
  de la platine de rue, qui répond à cet appel ;
- **Ouvrir la porte** : ouvre la première porte munie d'une gâche, en arrière-plan
  (un iPhone demande d'abord à être déverrouillé) ;
- **Refuser** : la platine de rue indique occupé.

Les boutons ne fonctionnent que tant que leur appel dure, et la notification
disparaît dès que l'appel est pris ailleurs, manqué ou terminé. Un appui sur la
notification ouvre le panneau sans répondre. Une application mobile qui quitte
Home Assistant fait l'objet d'une réparation, qui la retire de la platine de rue.

## Écran tactile

Une platine de rue munie d'un module d'écran tactile (DS-KD-TDM) a un second
appareil, son **écran tactile**, lié à celui de la platine de rue. Ses réglages
sont des entités : **Luminosité**, **Thème** (`dark`, `light`), **Page
d'accueil** (`dial`, `contacts`, `callbutton`, `card`) et **Bip des touches**.

**Configurer → Sous-modules** liste les modules branchés sur la platine de rue,
tels que sa page web les liste (modèle et identifiant), et lit ceux qui sont
cochés : aucun, par défaut (une platine de rue configurée avant la 2026.12.8
continue de lire son écran tactile). Cocher celui de l'écran tactile l'ajoute à
Home Assistant, avec ses entités ; décoché, la platine de rue ne le lit plus.

Quand personne ne l'utilise, l'écran affiche une des images JPG que la platine de
rue conserve (5 au maximum sur une DS-KD8003). **Image affichée** (une sélection)
la choisit parmi elles ; **Image affichée** (une image) la montre dans Home
Assistant, quand c'est Home Assistant qui l'a ajoutée : la platine de rue ne rend
jamais ses images. Tant que l'écran affiche une image ajoutée depuis la page web
de la platine de rue, l'image est indisponible : ajoutez cette image via Home
Assistant (`add_screen_picture`) pour la voir. **Texte** et **Afficher le texte**
sont le texte par-dessus les images (64 caractères au maximum).

Deux actions ajoutent et suppriment les images :

| Action | Champ | Ce qu'il fait |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.add_screen_picture` | `config_entry_id` | La platine de rue |
| | `file` | L'image : un fichier dans un dossier que Home Assistant a le droit de lire (`allowlist_external_dirs`, qui contient `/config/www`) |
| | `name` (facultatif) | Son nom, en lettres et chiffres ; le nom du fichier par défaut |
| | `show` (facultatif) | L'afficher tout de suite (`true` par défaut) |
| `hikvision_virtual_indoor_station.remove_screen_picture` | `config_entry_id` | La platine de rue |
| | `picture` | Son nom, tel que **Image affichée** le liste (`welcome.jpg`) |

Une image est d'abord adaptée à l'écran : tournée dans le sens de la prise de
vue, réduite pour tenir dans sa fenêtre (600 × 1024 sur une DS-KD8003) et
enregistrée en un JPG assez léger pour la platine de rue (1 Mo). Par exemple, une
image de Noël en décembre :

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

## Répondeur

Quand personne ne répond, Home Assistant peut le faire : après un délai, il prend
l'appel, dit un message d'accueil par une entité de synthèse vocale (TTS), émet
un bip et enregistre ce que dit le visiteur, puis raccroche. Il est désactivé par
défaut ; activez-le dans les options de la platine de rue (**Configurer → Répondeur**) :

| Option | Ce qu'elle fait |
| --- | --- |
| Répondeur | Activé ou désactivé (désactivé par défaut) |
| Répondre après | Secondes de sonnerie avant que Home Assistant réponde, de 5 à 118 (30 par défaut). Ce délai doit rester inférieur à la **Durée de sonnerie SIP** de la platine de rue (30 à 120 s sur une DS-KD8003), après laquelle la porte abandonne : les options refusent un délai plus long, et si la durée de sonnerie est raccourcie plus tard, le répondeur répond 2 s avant sa fin (le journal le signale) |
| Voix du message d'accueil | L'entité TTS qui dit le message d'accueil (Home Assistant Cloud, Piper, Google Translate...) |
| Message d'accueil | Ce que le visiteur entend avant le bip. Vide : le bip seul |

Le message, de 30 secondes au maximum, est un WAV dans les médias de Home
Assistant (**Médias** > **My media** > `hikvision_virtual_indoor_station` >
`voicemail`, nommé d'après le moment de l'enregistrement), conservé 8 semaines
puis supprimé. La sonnette le signale par l'événement
`voicemail`, dont le `recording` est l'id de source média du message
(`media-source://media_source/local/...`, lisible sur un lecteur multimédia) ;
les téléphones reçoivent une notification qui ouvre le média. Tant que le
répondeur tient l'appel, le capteur Appel vaut `voicemail`, et la visite est
comptée comme un message laissé (un visiteur qui part avant le bip est un appel
manqué).

Home Assistant doit pouvoir écrire dans son dossier de médias. Dans un conteneur
(Docker), ce dossier est `/media` par défaut : montez-y un dossier de l'hôte où
l'utilisateur qui exécute Home Assistant peut écrire (son `PUID` dans l'image de
LinuxServer) ; sans lui, les messages sont refusés, ou perdus avec le conteneur :

```yaml
services:
  homeassistant:
    volumes:
      - ./media:/media
```

Sans montage, `media_dirs` dans `configuration.yaml` peut désigner à la place un
dossier de la configuration (`local: /config/media`).

Quand le message ne peut pas être écrit, le journal dit pourquoi, et il est perdu.

Répondre depuis une carte entre-temps (Répondre, ou Parler une fois
l'appel rejoint) reprend l'appel : le message d'accueil ou l'enregistrement
s'arrête, et rien n'est conservé. Un appel pris, refusé ou terminé avant le délai
n'est pas touché.

> [!IMPORTANT]
> Enregistrer les visiteurs peut exiger leur consentement, ou au moins un avis à
> la porte, là où vous habitez (lois sur la vie privée et la protection des
> données, comme le RGPD dans l'Union européenne ou la LGPD au Brésil). Vous êtes
> responsable d'en faire un usage légal : dites dans le message d'accueil que le
> message est enregistré, et vérifiez les règles locales avant de l'activer. C'est
> pourquoi il est désactivé par défaut.

## Tonalité de retour d'appel

Pendant que la platine de rue sonne, le visiteur entend sa tonalité de retour
d'appel. Deux actions la modifient :

| Action | Champ | Ce qu'il fait |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.set_ringback_tone` | `config_entry_id` | La platine de rue |
| | `file` | Le son (MP3, WAV, OGG...) : un fichier dans un dossier que Home Assistant a le droit de lire (`allowlist_external_dirs`, qui contient `/config/www`) |
| | `name` (facultatif) | Son nom, en lettres, chiffres, `-` et `_` ; le nom du fichier par défaut |
| `hikvision_virtual_indoor_station.remove_ringback_tone` | `config_entry_id` | La platine de rue, qui sonne de nouveau avec sa propre tonalité |

Le son est d'abord converti en WAV que la platine de rue accepte : mono, 8 kHz,
coupé à sa taille (800 Kio sur une DS-KD8003, environ 50 secondes). Une platine
de rue qui n'accepte pas de tonalité de retour d'appel refuse l'action.

## Suppression

**Paramètres → Appareils et services → Hikvision Virtual Indoor Station** :
**Supprimer**, dans les trois points de la platine de rue, la retire, avec son
appareil et ses entités. Dirigez ensuite la ligne VoIP de la platine de rue
ailleurs (ou désactivez-la), et désinstallez l'intégration depuis le Marketplace.
Une application mobile seule se retire avec **Supprimer** dans les trois points
de sa ligne, sous sa platine de rue. Les visites et le mouvement d'une platine de
rue sont oubliés avec elle, ainsi que les copies des images ajoutées à son écran
tactile.

## Comment les données sont mises à jour

Comment chaque partie de la platine de rue parvient à Home Assistant :

```text
                           Platine de rue
   ┌───────────────────────┬──────────────┬────────────────────────┐
   │ SIP  UDP 5060         │ RTSP 554     │ ISAPI HTTP 80          │
   │ (la platine appelle)  │ (HA demande) │ (HA demande)           │
   ▼                       ▼              ▼                        │
┌─────────────── Home Assistant (intégration) ──────────────────┐  │
│ sip.py CallServer       live.py (LiveHub)                     │  │
│  ├ sonne/répond/BYE      └ H.264 + G.711 ─► carte (WebCodecs) │  │
│  ├ son de l'appel (RTP) ─► carte (door-sound.js)              │  │
│  └ station.py ─► capteur Appel, événement Sonnette,           │  │
│                  téléphones, répondeur, visites (VisitLog)    │  │
│                                                               │  │
│ GET /ISAPI/Event/notification/alertStream ◄───────────────────┼──┤
│  (connexion toujours ouverte : la platine écrit une trame VMD │  │
│   "active" toutes les quelques secondes pendant un mouvement) │  │
│   └ EventMonitor ─► Mouvement (on ; off à la fin des trames)  │  │
│                       └ MotionLog : compte les "on" / 15 min  │  │
│                         ─► événements / par heure             │  │
│                                                               │  │
│ Lectures (ISAPI GET) :                                        │  │
│   HealthCoordinator    1 min  sorties, CPU, sessions ◄────────┼──┤
│   SettingsCoordinator  5 min  réglages, entrées, portes, ◄────┼──┤
│                               horloge, page d'accueil         │  │
│   AccessCoordinator   10 s    journal ─► événement Accès ◄────┼──┘
└───────────────────────────────────────────────────────────────┘
```

- **Les appels sont poussés**, au moment où ils arrivent : la platine de rue
  appelle Home Assistant en SIP, et le capteur d'appel, l'événement de la
  sonnette et les cartes changent aussitôt.
- **Le mouvement est poussé** lui aussi : Home Assistant garde ouvert le flux
  d'alertes de la platine de rue, et le capteur de mouvement est indisponible
  tant qu'il est fermé.
- **Une fois par minute**, la platine de rue est interrogée sur ce que commandent
  ses sorties et sur sa charge (trois petites requêtes) : ses entités sont
  indisponibles tant qu'elle ne répond pas. Une porte dont la sortie ne commande
  plus de gâche perd son bouton, et le retrouve avec sa gâche (l'entrée se
  recharge).
- **Toutes les 10 secondes**, son journal d'accès est lu pour savoir ce qui s'est
  passé à ses portes (une recherche) : la platine de rue ne le pousse pas, et
  l'événement d'accès le montre dans ce délai.
- **Toutes les 5 minutes**, sont lus ses réglages et ses entrées, si chaque porte
  est maintenue ouverte, son horloge, ce qu'affiche sa page d'accueil, ainsi que
  les images et le texte de son écran tactile : une platine de rue qui diffuse sa
  vidéo fait tourner son processeur à plein régime, donc ce qui change rarement
  est lu moins souvent. Un réglage modifié depuis Home Assistant est relu
  aussitôt.
- **L'enregistrement** : la platine de rue s'enregistre au plus toutes les 10
  minutes, et envoie un keepalive toutes les 20 secondes tant qu'elle est
  enregistrée.
- **La caméra** diffuse à la demande ; son image est prise quand un tableau de
  bord la demande.
- **Les téléphones** sont avertis quand la porte sonne, et la notification est
  retirée quand l'appel est pris ailleurs, manqué ou terminé.
- **Les visites** sont comptées à la fin de chaque appel, et celles des 12
  dernières semaines sont conservées dans Home Assistant (quand la porte a sonné
  et comment l'appel s'est terminé, rien sur l'appelant). Les graphiques sont
  dessinés quand un tableau de bord les affiche.
- **Le mouvement** est compté chaque fois que le capteur de mouvement s'active,
  par quart d'heure, et celui des 12 dernières semaines est conservé dans Home
  Assistant (combien de fois, jamais une image).

## Limitations connues

- **Un seul serveur SIP, port 5060.** Il ne peut pas fonctionner à côté d'un autre
  serveur SIP sur le même port, comme l'intégration Voice over IP. Les appels de
  toutes les platines de rue désactivés, le port reste libre.
- **G.711 uniquement.** L'Opus et le G.722.1 des platines de rue ne sont pas
  standard.
- **La durée de conversation de la platine de rue** met fin à l'appel (90
  secondes par défaut) : augmentez-la avec son entité **Durée maximale d'appel**.
- **Half duplex.** L'annuleur d'écho de la platine de rue baisse la voix du
  visiteur pendant que vous parlez : parlez chacun votre tour. La carte coupe la
  porte pendant que vous parlez ; `mute_while_talking: false` la garde audible,
  au risque d'un écho venant d'un haut-parleur proche du microphone.
- **Parler exige HTTPS** dans le navigateur (le microphone).
- **Trois boutons sur Android** : une notification n'ouvre que la première porte
  munie d'une gâche.
- **Les notifications exigent un téléphone en ligne** : elles passent par le
  service push de l'application Home Assistant, qui limite le nombre qu'un
  téléphone reçoit par jour.
- **Les images de l'écran tactile** : la platine de rue ne les rend jamais, donc
  seules celles ajoutées depuis Home Assistant peuvent y être vues. Il en affiche
  une à la fois.

## Dépannage

- **L'ajout indique "Config flow could not be loaded: Invalid handler specified".**
  Home Assistant n'a pas encore chargé l'intégration : redémarrez-le après avoir
  téléchargé l'intégration depuis le Marketplace (et après chaque mise à jour),
  puis ajoutez-la. Si le message persiste, Home Assistant n'a pas pu installer
  ses bibliothèques ou la charger : dans **Paramètres → Système → Journaux**,
  cherchez `hikvision_virtual_indoor_station` et `aiohikvision`, et joignez ces
  lignes à une issue avec votre version et votre type d'installation de Home
  Assistant. Les [diagnostics](#diagnostics) exigent que la platine de rue soit
  configurée, ils n'existent donc pas encore.
- **Le journal indique "aiohikvision 0.2.11 is loaded, and this integration needs …".**
  Une autre intégration a installé sa propre version d'aiohikvision, la
  bibliothèque sur laquelle repose cette intégration, et Home Assistant exécute
  toutes les intégrations dans un seul processus Python, avec une version de
  chaque bibliothèque : celle chargée en premier reste jusqu'au redémarrage.
  Hikvision Bridge 0.9.26 et antérieures exigent aiohikvision 0.1.6, et 0.9.27b1 à
  0.9.29 exigent 0.2.11 ou antérieure : elles partagent celle de cette intégration
  jusqu'à 2026.12.15b1, pas celle des versions suivantes, qui exigent aiohikvision
  0.3. Mettez à jour l'autre intégration vers une version qui accepte celle de cette
  intégration, ou désactivez ses entrées, puis redémarrez Home Assistant. Aucune
  version de Hikvision Bridge n'accepte encore aiohikvision 0.3 : en attendant,
  gardez cette intégration en 2026.12.15b1 ou antérieure à côté d'elle (Redownload
  dans cette version, dans le Marketplace), ou désactivez l'une des deux.
- **Une carte affiche une erreur de configuration après une mise à jour ou un
  redémarrage.** La page s'est ouverte pendant que Home Assistant démarrait, avant
  que l'intégration ne propose sa carte, et une page ne charge les cartes des
  intégrations qu'à son ouverture : rechargez-la (dans l'application Home
  Assistant, tirez le tableau de bord vers le bas).
- **Le bouton ne sonne pas.** Ses appels doivent être activés dans ses options
  (**Configurer → Appel**). Vérifiez ensuite le capteur **VoIP**. Désactivé : la ligne
  VoIP ne pointe pas vers Home Assistant (voir Configuration), ou le port 5060
  est bloqué entre les deux. Une réparation dirige la ligne vers Home Assistant,
  ou indique que la ligne y pointe déjà.
- **Une réparation indique que la platine de rue semble joindre Home Assistant
  depuis une autre adresse.** Home Assistant n'entend une platine de rue que
  depuis sa propre adresse, celle de la configuration, et ignore le SIP de toute
  autre. Quand elles sont sur des réseaux différents (sous-réseaux, VLAN), un
  routeur entre eux peut changer l'adresse de la platine de rue (NAT,
  masquerading) : son SIP arrive alors depuis celle du routeur et il est ignoré,
  alors que sa vidéo et ses réglages, que Home Assistant demande, fonctionnent
  toujours. Faites passer par le routeur le trafic entre les deux réseaux sans
  changer l'adresse de la platine de rue, et laissez passer l'UDP de la platine
  de rue vers Home Assistant : le port 5060 et les ports que choisit chaque
  appel. Avec les journaux de débogage activés, chaque datagramme ignoré est
  journalisé avec son adresse (`Dropped … not a door station`). Sur la machine
  qui héberge Home Assistant (un hôte Proxmox, par exemple),
  `tcpdump -ni <son interface> udp port 5060` montre si le SIP de la platine de
  rue arrive, et depuis quelle adresse.
- **La configuration est réessayée, en indiquant que le port 5060 est occupé.**
  Un autre serveur SIP y écoute : arrêtez-le, ou arrêtez l'intégration Voice over
  IP.
- **La platine de rue bipe trois fois et n'affiche rien.** Aucun serveur SIP n'a
  répondu : Home Assistant était éteint ou injoignable.
- **Pas de son vers la porte, ou un son haché.** Réglez l'audio SIP de la platine
  de rue sur G.711 uniquement.
- **L'appel se termine tout seul au bout de 90 secondes.** C'est la durée de
  conversation de la platine de rue : augmentez-la avec son entité **Durée
  maximale d'appel**.
- **La porte 2 n'a pas de bouton Ouvrir la porte.** Sa sortie fait sonner une
  sonnette ou ne commande rien (voir son capteur **Sortie**) : réglez-la sur
  Electric Lock dans la page web de la platine de rue (Access Control → I/O
  Settings), et le bouton revient.
- **Accès indique Non fermée après chaque ouverture.** L'entrée du contact de
  porte (entrée 1) est activée sans capteur câblé, donc la platine de rue ne voit
  jamais la porte se fermer : câblez-en un, ou désactivez l'entrée dans sa page
  web.
- **Un téléphone ne sonne pas.** Autorisez les notifications de l'application
  Home Assistant sur celui-ci, et vérifiez qu'il n'est pas en **Ne pas déranger**
  pour cette platine de rue. Son application doit être connectée : Home
  Assistant a alors son action de notification
  (`notify.mobile_app_<son nom>`).
- **La vidéo met du temps à démarrer.** Activez **Précharger le flux de la
  caméra** dans les paramètres de la caméra de la platine de rue : son flux est
  alors toujours prêt (cela garde un flux de la platine de rue ouvert). Ou
  baissez l'**Intervalle des I-frames** de son flux (activez-le d'abord ; 60
  images, 2 secondes, sur une DS-KD8003) : un spectateur attend la prochaine
  image complète, et un intervalle plus court coûte de la bande passante.
- **Les instantanés sur les téléphones montrent le nom de la platine de rue.** Sa
  caméra l'écrit sur son image : désactivez **Nom sur la vidéo** (activez-le
  d'abord).
- **Une réparation indique que l'horloge de la platine de rue n'est pas à
  l'heure.** Elle s'en sert pour horodater son journal d'accès, ses instantanés et
  la date sur sa vidéo : dans sa page web, faites-la régler par NTP depuis un
  serveur de temps qu'elle peut joindre, dans votre fuseau horaire. Le capteur
  **Décalage d'horloge** (activez-le d'abord) la suit.
- **Une réparation indique que la platine de rue sonne en retard dans Home
  Assistant.** Son bouton appelle ses destinataires par priorité (sa **Call
  Priority**), et sa ligne VoIP n'est pas dans la première : Home Assistant ne
  sonne qu'après que les destinataires précédents sont restés sans réponse (60
  secondes par défaut). La correction de la réparation place la ligne VoIP dans
  la première priorité ; les destinataires déjà présents sonnent en même temps
  qu'elle.
- **La vidéo rame ou se fige.** Regardez **Sessions vidéo** et **Utilisation du
  processeur** : chaque client qui diffuse la platine de rue (Home Assistant, un
  enregistreur, l'application Hik-Connect) la charge, et avec son processeur
  proche de 90 % la vidéo ralentit (**Utilisation du processeur** est désactivée
  par défaut : activez-la pour la suivre, voir le tableau ci-dessous). Diffusez-la
  depuis moins d'endroits, ou lisez sa caméra **Flux secondaire** (activez-la
  d'abord) : une image plus petite, plus légère pour la platine de rue et le
  téléphone.
- **Pour voir ce que fait la carte.** Ouvrez la console du navigateur (sur un
  ordinateur, F12 ; sur un téléphone, par le débogage à distance) et filtrez-la
  par `hikvision-indoor-station`. La carte y indique, une ligne par changement :
  comment elle lit la vidéo et pourquoi (WebCodecs ou le lecteur de Home
  Assistant, et lequel : WebRTC, HLS), le temps qu'a pris la première image, son
  codec et sa taille, pourquoi WebCodecs a échoué, quand le navigateur retient le
  son ou la sonnerie jusqu'à un appui, les états de l'appel et la conversation.
  Aucune adresse : collez-la dans une issue. Dans l'application Home Assistant,
  dont la console est hors de portée, les mêmes lignes vont dans le journal de
  Home Assistant tant que ses journaux de débogage sont activés (voir
  ci-dessous).

Avant d'ouvrir une issue, activez les journaux de débogage (**Paramètres →
Appareils et services → Hikvision Virtual Indoor Station → Activer la
journalisation de débogage**), redémarrez l'intégration, reproduisez ce qui
échoue, puis désactivez-les : Home Assistant télécharge le journal. Il est court
et dit une seule fois ce dont une correction a besoin : comment la platine de rue
a été reconnue (modèle, firmware, ce qu'elle sait faire, les comportements
définis pour son modèle), ce qui a été configuré (portes, entrées, sorties,
haut-parleur, caméras, SIP), ses flux, et chaque requête qui échoue. Joignez-le
avec les [diagnostics](#diagnostics) : ils contiennent le rapport de la platine
de rue, lu sans rien modifier et sans adresses, noms ni compte.

## Diagnostics

Les diagnostics sont un fichier qui dit ce qu'est une platine de rue, comment
elle a été configurée et ce qu'elle répond : la première chose dont une issue à
son sujet a besoin. Pour les télécharger :

1. **Paramètres → Appareils et services → Hikvision Virtual Indoor Station**.
2. Dans les trois points (⋮) de la ligne de la platine de rue, **Télécharger les
   diagnostics**. Sa page d'appareil propose la même chose, dans les trois points
   de ses informations d'appareil.

Home Assistant enregistre un fichier JSON. Quand quelque chose échoue, activez
d'abord les journaux de débogage : **Activer la journalisation de débogage** dans
le même menu, rechargez l'intégration, reproduisez ce qui échoue, téléchargez les
diagnostics, puis **Désactiver la journalisation de débogage** : Home Assistant
télécharge le journal. Joignez les deux.

Ce qu'ils contiennent :

- La version de l'intégration, et l'entrée : son port, mais pas l'adresse, le
  compte ni le mot de passe, qui sont masqués. Ses options, sans le message
  d'accueil du répondeur (il peut nommer le foyer).
- La platine de rue : modèle, firmware, matériel et type d'appareil ; ses portes,
  son haut-parleur, son port RTSP et ses flux (codec, taille, fréquence d'images,
  débit, son) ; son enregistrement SIP (si elle est enregistrée, son user agent,
  quand il expire) ; combien de datagrammes SIP sont venus d'autres adresses et
  ont été ignorés, et combien de keepalives sont arrivés (des nombres, jamais
  d'où) ; son dernier appel (son état, comment il s'est terminé, ses
  horaires et son jeton, sans le Call-ID SIP, l'appelant ni l'appelé) et les
  paquets de son son ; sa charge (processeur, sessions vidéo), ses entrées et les
  valeurs de ses réglages, sans les noms de ses portes.
- Les téléphones : si chacun est en ne pas déranger, peut ouvrir la porte et a
  une action de notification ; pas qui ils sont.
- Combien de visites et de détections de mouvement sont conservées, jamais quand.
- Le rapport de la platine de rue, établi par aiohikvision : les documents
  qu'elle renvoie en ISAPI, lus uniquement en GET (ce qu'elle est, ses capacités,
  ses flux, entrées et sorties, ses événements, l'interphonie et le contrôle
  d'accès), en entier, avec ce que la bibliothèque en tire (les comportements
  définis pour son modèle et son firmware, ce qu'elle n'a pas reconnu, les
  requêtes qui ont échoué). Ils sont anonymisés : ses adresses IPv4 sont
  remplacées par des adresses des plages de documentation (192.0.2.x, la même
  partout où elle apparaît) ; le compte, les numéros de série, les adresses MAC,
  les ID d'appareil, les UUID, les adresses IPv6, les jetons, les clés et les mots
  de passe sont masqués, tout comme les noms donnés par les personnes (l'appareil,
  ses canaux, portes et ports, son nom d'hôte, son réseau Wi-Fi, son emplacement
  et son contact). Le rapport ne lit jamais ses utilisateurs, badges, visages,
  images, journal d'accès, certificats, Wi-Fi, interfaces réseau ni hôtes de
  notification.

Les valeurs masquées se lisent `**REDACTED**`. Le fichier est fait pour être
joint tel quel à une issue, mais jetez-y d'abord un œil : une valeur que vous
préféreriez garder pour vous peut encore s'y trouver. Joignez-le à une issue dans
[le gestionnaire d'issues](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues),
avec ce que vous avez fait, ce que vous attendiez et ce qui s'est passé.

## Appareils pris en charge

Platines de rue vidéo Hikvision avec SIP standard (une ligne VoIP) dans leur
firmware.

| Modèle | Firmware | État |
| --- | --- | --- |
| DS-KD8003-IME1(B) | V3.7.3 | Testée : appels, conversation, portes, vidéo, réglages |
| DS-KV6113-WPE1(C) | V2.2.65 | Signalée par un utilisateur : appels, répondeur, vidéo, réglages |
| Autres modèles de la série DS-KD8003 | V3.7.1 build250709 ou plus récent | Prise en charge, pas encore testée |
| Autres platines de rue DS-KD et DS-KV avec une ligne VoIP | Avec SIP standard | Devrait fonctionner, pas encore testée |
| Module d'écran tactile DS-KD-TDM (sur une DS-KD8003) | V1.0.3 | Testé : réglages, images, texte |

Les firmwares plus anciens de la série DS-KD8003 n'ont que les appels propres à
Hikvision (P2P), que l'intégration ne parle pas. Vous l'avez essayée sur un autre
modèle ? Merci
d'[ouvrir une issue](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues)
avec son modèle et son firmware, que cela ait fonctionné ou non, et il rejoindra
le tableau.

## Entités

| Entité | Ce qu'elle fait |
| --- | --- |
| Flux principal (caméra) | L'image et le son de la porte (RTSP), et les instantanés |
| Flux secondaire (caméra, désactivée par défaut) | La même chose, plus légère à lire (720p sur une DS-KD8003) ; une caméra par autre flux de la platine de rue |
| Sonnette (événement) | `ring`, `answered`, `rejected`, `missed`, `ended`, avec l'id de l'appel ; `voicemail`, avec le message (`recording`) |
| Appel (capteur) | `idle`, `ringing`, `answered`, `voicemail` |
| VoIP (diagnostic) | Activé tant que la platine de rue peut appeler Home Assistant |
| Mouvement (capteur binaire) | Activé tant que la caméra de la platine de rue voit du mouvement ; seulement quand la platine de rue le signale |
| Ouvrir la porte (bouton) | Un par porte dont la sortie commande une gâche, au nom de la porte quand la page web de la platine de rue lui en donne un (**Ouvrir Gate**), sinon numéroté quand la platine de rue a plusieurs portes ; une porte dont la sortie fait sonner une sonnette, ou ne commande rien, n'en a pas |
| Maintenir la porte ouverte (interrupteur, désactivé par défaut ; un par porte munie d'une gâche, numéroté quand il y en a plusieurs) | Maintient la porte ouverte : sa gâche reste ouverte jusqu'à ce que l'interrupteur soit désactivé ; seulement quand la commande à distance de la platine de rue le permet |
| Accès (événement) | Ce que dit le journal d'accès de la platine de rue, avec la porte : `card`, `password`, `exit_button`, `remote`, `indoor_station` (comment une porte s'est ouverte), `held_open`, `forced_open`, `not_closed`, `open_too_long`, `tamper` ; qui tenait le badge reste en dehors |
| Sortie (diagnostic) | Ce que commande une sortie configurable : `electric_lock`, `doorbell`, `disabled` |
| Entrée (diagnostic) | Ce à quoi est câblée une entrée configurable : `door_contact`, `exit_button`, `disabled` |
| Utilisation du processeur, Sessions vidéo (diagnostic) | La charge de la platine de rue : son processeur, et le nombre de clients qui diffusent sa vidéo. Utilisation du processeur est désactivée par défaut : chaque lecture du processeur (chaque minute tant qu'elle est activée) écrit une entrée dans le journal d'accès de la platine de rue, qui ne garde que ses dernières entrées et perdrait les vraies |
| Visites, Visites répondues, Visites avec message, Visites manquées, Visites refusées (capteurs) | Combien de visites sont venues, et combien se sont terminées de chaque façon (prise, un message laissé, manquée, refusée) : des compteurs dont les statistiques donnent les visites de chaque jour, semaine ou mois ; les quatre façons font ensemble toutes les visites |
| Visites cette heure-ci, Visites aujourd’hui (capteurs) | Combien de visites ont sonné depuis le début de l'heure, et du jour (dans le fuseau horaire de Home Assistant) ; une visite compte une fois son appel terminé, à l'heure où elle a sonné |
| Visites par heure (image) | Un graphique : quand la porte sonne (24 heures), sur la période des options (les 4 dernières semaines par défaut) ; vert pris, bleu un message laissé, ambre manqué, rouge refusé |
| Événements de mouvement (capteur) | Combien de fois la caméra a vu un mouvement commencer : un compteur dont les statistiques donnent le mouvement de chaque jour, semaine ou mois ; seulement quand la platine de rue signale le mouvement |
| Mouvements cette heure-ci, Mouvements aujourd’hui (capteurs) | Combien de fois la caméra a vu un mouvement commencer depuis le début de l'heure, et du jour (dans le fuseau horaire de Home Assistant) ; seulement quand la platine de rue signale le mouvement |
| Mouvements par heure (image) | Un graphique : quand la caméra voit du mouvement (24 heures, avec ses mouvements de chaque période de la journée), sur la période des options (les 4 dernières semaines par défaut) ; seulement quand la platine de rue signale le mouvement |
| Répondre, Raccrocher, Refuser (boutons) | Agissent sur l'appel en cours |
| Redémarrer (bouton, configuration, désactivé par défaut) | Redémarre la platine de rue : elle est injoignable une ou deux minutes, et un appel en cours se termine. Nommé par Home Assistant, dans sa langue |
| Volume du microphone, Volume du haut-parleur, Volume d'appel (configuration) | Les volumes de la platine de rue |
| Durée d'ouverture de la porte (configuration) | Combien de temps une porte reste ouverte, en secondes ; une par porte |
| Nom de la porte (configuration) | Le nom d'une porte, tel que la page web de la platine de rue le fixe (1 à 32 caractères sur une DS-KD8003) ; un par porte. Un nouveau nom, ici ou dans la page web, nomme le bouton **Ouvrir la porte** de la porte, sa touche sur la carte et les notifications des téléphones : l'intégration se recharge pour le prendre |
| Durée maximale d'appel (configuration) | Combien de temps dure un appel pris avant que la platine de rue raccroche, en secondes (90 à 1800 sur une DS-KD8003) |
| Détection de mouvement, Sensibilité de détection de mouvement (configuration) | Si la caméra de la platine de rue détecte le mouvement, et avec quelle sensibilité (1 à 6 sur une DS-KD8003) |
| Rétroéclairage des boutons (configuration) | Quand les boutons d'appel s'allument : `on`, `off`, `auto`, ou `custom` (les horaires définis dans la page web de la platine de rue) |
| Numéro du bouton d'appel (configuration, désactivé par défaut ; un par bouton, numéroté quand il y en a plusieurs) | Le logement qu'appelle le bouton d'appel (1 à 9999 sur une DS-KD8003), qui mène à un moniteur intérieur ou au numéro SIP qui fait sonner Home Assistant : ne le modifiez qu'avec les Number Settings |
| Durée de sonnerie SIP (configuration) | Combien de temps un appel sonne dans Home Assistant avant d'être manqué : le Ring Duration de la priorité d'appel de sa ligne SIP, en secondes (30 à 120 sur une DS-KD8003) |
| Durée maximale de sonnerie, Durée maximale de message (configuration, désactivées par défaut) | Combien de temps la platine de rue fait sonner un moniteur intérieur, et le plus long message qu'un visiteur laisse ; un appel vers Home Assistant sonne plutôt pendant la durée de sonnerie SIP |
| Annonce vocale à l'ouverture d'une porte, Annonce vocale de la porte (configuration) | Si la platine de rue parle quand une porte s'ouvre, et ce qu'elle dit : `long`, `short`, `doorisopen` |
| Mode jour/nuit, Luminosité, Contraste, Saturation, Netteté, WDR (configuration) | L'image de la caméra |
| Luminosité, Thème, Page d'accueil, Bip des touches (écran tactile, configuration) | Les réglages de l'écran tactile |
| Image affichée (écran tactile, sélection et image) | L'image que l'écran affiche au repos : choisissez-la, et voyez-la quand Home Assistant l'a ajoutée |
| Texte, Afficher le texte (écran tactile, configuration) | Le texte par-dessus les images, et s'il s'affiche |
| Date sur la vidéo, Nom sur la vidéo (configuration, désactivés par défaut) | Si la caméra de la platine de rue écrit la date et son nom sur sa vidéo et ses instantanés |
| Codec vidéo, résolution, fréquence d'images, contrôle du débit, qualité vidéo, débit maximal, codec audio du flux principal ; les mêmes du flux secondaire (configuration) | La vidéo et le son de chaque flux, parmi les choix que la platine de rue propose pour lui : H.264, MJPEG ou H.265 ; la taille de son image ; ses images par seconde ; un débit variable (à une qualité, jusqu'à son maximum) ou constant ; en kbit/s ; G.711 µ-law ou A-law. La carte décode le H.264 (et le H.265 là où le navigateur le fait) |
| Intervalle des I-frames du flux principal, Intervalle des I-frames du flux secondaire (configuration, désactivés par défaut) | La fréquence à laquelle un flux envoie une image complète, en images (1 à 400 sur une DS-KD8003) : un spectateur attend la suivante |
| Décalage d'horloge (diagnostic, désactivé par défaut) | De combien de secondes l'horloge de la platine de rue avance sur celle de Home Assistant (négatif : retarde) |
| Personnes, Badges, Empreintes digitales, Entrées du journal d'accès (diagnostic) | Ce que la platine de rue contient, tel que l'affiche la page d'accueil de sa page web (Device Capacity) : des compteurs dont les statistiques donnent l'historique |
| Capacité de personnes, Capacité de badges, Capacité d'empreintes digitales, Capacité du journal d'accès (diagnostic) | Combien elle peut en contenir (2000 personnes, 6000 badges, 1000 empreintes digitales et 1000 entrées du journal sur une DS-KD8003) : un journal d'accès plein écrase ses entrées les plus anciennes |
| Réseau filaire, Hik-Connect (diagnostic) | Son Network Status : si son réseau filaire est connecté, et si elle est en ligne sur Hik-Connect (désactivé quand il n'est pas activé) |
| Connexion des événements (diagnostic) | Activé tant que le flux d'alertes de la platine de rue est ouvert, d'où vient le mouvement : désactivé, le mouvement est inconnu jusqu'à ce que le flux se rouvre de lui-même. Seulement avec le capteur de mouvement |
| Platines de rue liées en ligne / hors ligne, Moniteurs intérieurs liés en ligne / hors ligne (diagnostic) | Combien d'appareils lui sont liés, tels que les affiche la liste Device de sa page web |
| Modèle, Numéro de série, Firmware (diagnostic) | Ce qu'est la platine de rue, sous forme d'entités qu'une carte peut afficher ; lus lors de sa configuration |

Les réglages apparaissent quand la platine de rue les propose, avec ses plages et
ses choix. Sensibilité jour/nuit, Niveau WDR, Compensation de contre-jour, sa
zone et Fréquence du secteur sont là aussi, désactivés par défaut.

Les noms des entités suivent la langue de Home Assistant.

## Exemples d'automatisation

Une notification quand quelqu'un sonne (chaque événement change l'état de la
sonnette, même deux sonneries de suite) :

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
      title: Quelqu'un est à la porte
      message: "{{ now().strftime('%H:%M') }}"
```

Refuser les appels quand personne n'est à la maison :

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

## Contribuer

Voir [AGENTS.md](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/AGENTS.md)
(en anglais) : comment l'intégration est organisée, ses vérifications et ses
conventions. Le protocole vit dans
[aiohikvision](https://github.com/webysther/aio-hikvision).

## Projets liés

Cette intégration est l'un des nombreux projets qui amènent les appareils
Hikvision dans Home Assistant, créés par des gens qui partagent ce qu'ils
construisent. Certains vont bien avec elle : Hikvision Bridge pour vos caméras et
enregistreurs, installée à ses côtés, et MD Home pour un moniteur intérieur
Hikvision au mur. D'autres suivent une voie différente, et l'un d'eux conviendra
peut-être mieux à votre maison. Jetez-y un œil !

- [Hikvision Bridge](https://github.com/yannik2480/hikvision_bridge) : caméras,
  enregistreurs et platines de rue en ISAPI local (événements, flux en direct,
  enregistrements, portes). Le code ISAPI
  d'[aiohikvision](https://github.com/webysther/aio-hikvision) en vient.
- [MD Home](https://github.com/kolczan07/MD-HomeAssistant) : une application Android
  qui fait du moniteur intérieur DS-KH9510-WTE1(B) de Hikvision un panneau Home
  Assistant. Elle sonne, montre la porte, permet de parler et l'ouvre grâce à
  cette intégration, à côté des lumières, du chauffage et de la musique.
- [Hikvision-Addons](https://github.com/pergolafabio/Hikvision-Addons) : un
  add-on bâti sur le SDK Hikvision qui expose la sonnette en MQTT, pour répondre
  aux appels, les refuser et les raccrocher, et ouvrir les portes.
- [SIP Indoor Station](https://github.com/arturzx/sip-indoor-station) : un
  serveur SIP et un pont audio WebRTC pour les platines de rue SIP, avec son
  [intégration](https://github.com/arturzx/sip-indoor-station-integration), sa
  [carte](https://github.com/arturzx/sip-indoor-station-card) et son
  [add-on](https://github.com/arturzx/hass-addons) dans des dépôts séparés.
- [Hikvision Doorbell Integration](https://github.com/acardace/hikvision-doorbell-integration) :
  audio bidirectionnel WebRTC en ISAPI, avec son
  [serveur](https://github.com/acardace/hikvision-doorbell-server).
- [Hikvision Intercom](https://github.com/schmidt-gabriel/hikvision-intercom-hass-integration) :
  détection de la sonnette et portes en ISAPI.
- [Hikvision Intercom (2 fils)](https://github.com/TimLuist1/hikvision-intercom) :
  interphones 2 fils via le SDK Hikvision.
- [Hik-Connect](https://github.com/tomasbedrich/home-assistant-hikconnect) :
  sonnettes connectées via le cloud Hik-Connect, bâtie sur
  [hikconnect](https://github.com/tomasbedrich/hikconnect).
- [Intercom HomeKit](https://github.com/DmytryS/intercom-homekit) : un add-on qui
  fait d'une platine de rue une sonnette vidéo Apple HomeKit.

Caméras et enregistreurs :

- [Hikvision](https://www.home-assistant.io/integrations/hikvision/),
  l'intégration fournie avec Home Assistant, bâtie sur
  [pyHik](https://github.com/mezz64/pyHik).
- [Hikvision NVR / IP cameras](https://github.com/maciej-or/hikvision_next)
  (`hikvision_next`) : non maintenue, migrez vers [Hikvision
  Bridge](https://github.com/yannik2480/hikvision_bridge).
- [homeassistant_hikvision](https://github.com/corvis/homeassistant_hikvision) :
  le flux d'alertes sous forme de capteurs binaires.
- [`hikvisioncam`](https://www.home-assistant.io/integrations/hikvisioncam/),
  l'ancienne intégration de caméras de Home Assistant, bâtie sur
  [hikvision](https://github.com/fbradyirl/hikvision).

Centrales d'alarme :

- [hikaxpro](https://github.com/petrleocompel/hikaxpro) : une bibliothèque pour
  la centrale d'alarme AX PRO.

## Licence

Le code est sous
[licence MIT](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE).

Hikvision et Home Assistant sont des marques de leurs propriétaires, citées ici
uniquement pour les identifier, sans impliquer leur approbation ; ce projet n'est
pas affilié à Hikvision. L'icône de l'intégration est une création originale.
