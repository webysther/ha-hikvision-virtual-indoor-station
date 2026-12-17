<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/icon@2x.png" alt="" width="256">
  </picture>
</p>

<h1 align="center">Hikvision Virtual Indoor Station</h1>

<p align="center">Home Assistant como monitor interior de tu estación de puerta Hikvision: contesta, habla y abre la puerta desde los paneles y los teléfonos</p>

<p align="center">
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/releases/latest"><img alt="Última versión" src="https://img.shields.io/github/v/release/webysther/ha-hikvision-virtual-indoor-station?include_prereleases&label=release&color=41BDF5"></a>
  <a href="https://www.home-assistant.io/integrations/marketplace/"><img alt="Repositorio personalizado del Marketplace" src="https://img.shields.io/badge/Marketplace-custom-41BDF5?logo=homeassistant&logoColor=white"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml"><img alt="Pruebas" src="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml/badge.svg"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/github/license/webysther/ha-hikvision-virtual-indoor-station?color=41BDF5"></a>
</p>

<p align="center"><a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.md">English</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.zh-CN.md">中文</a> · <b>Español</b> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.pt-BR.md">Português (Brasil)</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.fr.md">Français</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ar.md">العربية</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ru.md">Русский</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.de.md">Deutsch</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.it.md">Italiano</a></p>

Haz de Home Assistant el monitor interior de tu estación de puerta Hikvision. Su
botón suena en Home Assistant, en tus paneles y en tus teléfonos: contestas,
hablas, cuelgas o rechazas la llamada, y abres la puerta.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card.png" alt="La tarjeta de una estación de puerta, en reposo: su cámara, y sus teclas debajo" width="600">
</p>

Ya hay más de 90 entidades mapeadas.
Su página de dispositivo en Home Assistant: los controles, sensores y eventos,
los ajustes y los diagnósticos de la estación de puerta.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-sensors.png" alt="Los controles, sensores y eventos de una estación de puerta: contestar, colgar, abrir la puerta 1 y rechazar; la llamada, sus transmisiones, las visitas y el movimiento, con sus gráficos; los accesos y el timbre" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-1.png" alt="Los ajustes de una estación de puerta, primera parte: su imagen, botones, volúmenes, puertas y transmisión principal" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-2.png" alt="Los ajustes de una estación de puerta, segunda parte: la duración de las llamadas, de los mensajes y del timbre, el micrófono, la detección de movimiento, el altavoz, la subtransmisión, el aviso de voz y el WDR" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-diagnostic.png" alt="Los diagnósticos de una estación de puerta: su registro de accesos, tarjetas, desfase del reloj, huellas dactilares, firmware, Hik-Connect, entradas, estaciones de puerta y monitores interiores vinculados, modelo, salida, personas, número de serie, sesiones de vídeo, VoIP y red cableada, y sus dispositivos conectados" width="200" align="top">
</p>

## Por qué esta integración

- **Todo en uno.** El servidor SIP al que llama la estación de puerta, la tarjeta
  y un panel con la disposición de la pantalla de un monitor interior vienen con
  la integración: ningún complemento, servidor SIP, broker MQTT ni cuenta en la
  nube que configurar al lado.
- **Híbrida, lo mejor de cada protocolo.** SIP lleva la llamada, como la estación
  de puerta espera de un monitor interior; RTP lleva tu voz a la puerta, en los
  paquetes que mejor reproduce, y trae de vuelta la voz del visitante una vez
  contestada; RTSP trae su imagen, y su sonido mientras monitorizas; ISAPI abre
  las puertas y habla por su altavoz fuera de una llamada.
- **Platinum desde el primer día.** Cumple todas las reglas del nivel más alto de
  la [escala de calidad de las integraciones](https://www.home-assistant.io/docs/quality_scale/):
  asíncrona, tipada, totalmente probada, traducida, con reparaciones,
  reautenticación y diagnósticos. El protocolo vive en su propia biblioteca en
  PyPI, [aiohikvision](https://pypi.org/project/aiohikvision/).
- **Probada en hardware real.** Cada comportamiento en el que se apoya se midió en
  una estación de puerta real (una DS-KD8003-IME1(B)), y en ella las llamadas se
  contestan, se rechazan y se cuelgan.

## Funciones

- **El timbre suena en Home Assistant.** La línea VoIP de la estación de puerta se
  registra en Home Assistant y lo llama: el visitante lo oye sonar, y se dispara
  el evento del timbre.
- **Contesta, cuelga o rechaza** desde botones, automatizaciones o las tarjetas;
  cada orden nombra su llamada, así que un toque tardío nunca afecta al siguiente
  visitante.
- **Habla con el visitante.** Durante una llamada tu micrófono va a la puerta con
  la llamada; fuera de una llamada, por el altavoz de la puerta.
- **Ve y oye al visitante**: la cámara de la estación de puerta, reproducida con
  WebRTC, y la voz del visitante desde la propia llamada una vez contestada, en
  cualquier navegador (también en un iPad).
- **Abre las puertas** conectadas a la estación de puerta, un botón para cada una.
- **Ajusta la estación de puerta** desde Home Assistant: la imagen de su cámara,
  sus volúmenes, cuánto tiempo queda abierta cada puerta, cuánto puede durar una
  llamada y su aviso de voz, la fecha y el nombre escritos sobre su vídeo y cada
  cuánto envían sus transmisiones una imagen completa, dentro de los rangos que
  indica.
- **Ve el movimiento** delante de la puerta: un sensor de movimiento, que la
  estación de puerta notifica al momento, y su detección de movimiento activada y
  ajustada desde Home Assistant; cada movimiento se cuenta y aparece en un
  gráfico por hora y, por día, en un gráfico de estadísticas, como las visitas.
- **Gestiona su pantalla táctil** (un módulo DS-KD-TDM): su brillo, tema, página
  de inicio y tono de las teclas; las imágenes que muestra mientras nadie la usa
  (añade una desde un archivo, elige la que se muestra y mírala en Home
  Assistant); y el texto sobre ellas.
- **Contestador**, si lo quieres (desactivado por defecto): una llamada que nadie
  contesta se contesta tras un retardo, se dice un saludo a través de una entidad
  TTS, y el mensaje del visitante se graba en los medios de Home Assistant.
- **Tus teléfonos suenan con la puerta**: una notificación con la imagen de la
  puerta, que atraviesa los modos de concentración, con **Contestar**, **Abrir
  puerta** y **Rechazar**.
- **Sabe cuándo la puerta no puede llamar**: un sensor VoIP (su registro SIP), y
  una reparación que dirige la línea VoIP de la estación de puerta a Home
  Assistant.
- **Cuenta cómo se abren sus puertas**: con tarjeta, contraseña, botón de salida o
  en remoto, y sus alarmas (forzada, no cerrada, manipulada), como un evento; una
  puerta se puede mantener abierta.
- **Muestra lo cargada que está**: su CPU y cuántos clientes transmiten su vídeo,
  y para qué está conectada cada entrada y cada salida; y cuánto se aleja su
  reloj del de Home Assistant, con una reparación cuando se desvía minutos.
- **Muestra lo que muestra su página de inicio**: cuántas personas, tarjetas,
  huellas dactilares y entradas del registro de accesos guarda y puede guardar,
  su red cableada y Hik-Connect, los dispositivos vinculados; y su modelo, número
  de serie y firmware, como entidades.
- **Ve cuándo llegan las visitas**: cada visita se cuenta (contestada, con un
  mensaje dejado, perdida, rechazada); un reloj de 24 horas muestra las horas en
  que suena la puerta, en las últimas 4 semanas (las opciones eligen de 1 semana
  a 1 trimestre), y las estadísticas de Home Assistant muestran en un gráfico las
  visitas de cada día, apiladas según cómo terminaron.

## Casos de uso

- Una tableta en la pared o los teléfonos de la casa como monitor interior, sin
  monitor de Hikvision y sin cuenta en la nube.
- Una notificación con la imagen del visitante cuando alguien llama, y la puerta
  abierta desde ella.
- Automatizaciones: una luz en la entrada cuando llaman de noche, las llamadas
  rechazadas cuando no hay nadie en casa, la cancela abierta para un visitante
  conocido.

## Instalación

Desde el [Marketplace](https://www.home-assistant.io/integrations/marketplace/)
de Home Assistant:

[![Abre Home Assistant y abre Hikvision Virtual Indoor Station en el Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=webysther&repository=ha-hikvision-virtual-indoor-station&category=integration)

1. Abre el enlace de arriba, o **Configuración → Marketplace → Añadir desde
   enlace**, y añade
   `https://github.com/webysther/ha-hikvision-virtual-indoor-station`.
2. Abre **Hikvision Virtual Indoor Station** e instálala.

Home Assistant 2026.10 o posterior.

## Configuración

**Configuración → Dispositivos y servicios → Añadir integración → Hikvision
Virtual Indoor Station**, y después:

| Campo | Qué indicar |
| --- | --- |
| Host | La dirección IP o el nombre de la estación de puerta en tu red |
| Nombre de usuario | Una cuenta de su página web (sirve su cuenta admin) |
| Contraseña | La contraseña de esa cuenta |
| Sonar en Home Assistant | Desactivado si no se marca: su botón suena en Home Assistant, que contesta y habla. Sin ello, sus puertas, su cámara, el movimiento y el acceso funcionan, y el resto de esta sección no hace falta |

Para sus llamadas, dirige la estación de puerta a Home Assistant, en su página web:

1. **System and Maintenance → System Configuration → Network → Device Access →
   VoIP**, línea **VoIP1**:
   - activa **Enable VoIP Gateway**;
   - **Server IP Address**: la dirección de Home Assistant; **Server Port**:
     5060;
   - **Register User Name** y **Number**: un número para la estación de puerta,
     como `100` (Home Assistant no comprueba la **Registration Password**);
   - **Display User Name**: un nombre para la estación de puerta;
   - **Expiry Time** puede quedarse en 60 minutos: Home Assistant lo reduce a 10;
   - deja **Enable P2P** desactivado.

   Una vez guardado, **Registration Status** muestra **Registered**.

   ![La línea VoIP de la estación de puerta, registrada en Home Assistant](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/voip.png)

2. **Video Intercom → Call Parameters → Number Settings**: asocia la habitación
   del botón de llamada (habitación 1) a la línea SIP. La pantalla de la puerta
   muestra su nombre durante las llamadas.

   ![La habitación 1 asociada a la línea SIP](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/number-settings.png)

3. **Video Intercom → Call Parameters → Call Priority**: **Telephone Gateway**
   como **Priority1**, para que el botón llame a Home Assistant. Su **Ring
   Duration** es cuánto suena una llamada antes de perderse (la entidad
   **Duración del timbre SIP** lo cambia después).

   ![Telephone Gateway como primera prioridad de llamada](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/call-priority.png)

4. Deja el audio SIP solo en G.711.

El sensor **VoIP** se activa cuando la estación de puerta se registra. Si sigue
desactivado, a los diez minutos aparece una reparación: muestra dónde se registra
ahora la línea VoIP y, con **Enviar**, la dirige a Home Assistant (el paso 1,
salvo su número, su nombre y su contraseña, que se quedan como están; se vuelve a
leer después). Los pasos 2 a 4 siguen siendo cosa tuya. La dirección, la cuenta y
la contraseña se pueden cambiar después con **Reconfigurar**.

### Opciones

**Configurar** en la entrada de la estación de puerta abre un menú de sus
opciones, cada una guardada por separado: **Llamada**
(si su botón suena en Home Assistant y cómo se leen sus llamadas), su [**Contestador**](#contestador) (desactivado por
defecto), sus **Gráficos**, los valores predeterminados de sus **Tarjetas** y las [**Entidades**](#grupos-de-entidades) que muestra. Los
valores predeterminados usan lo que trae Home Assistant; un cambio se aplica desde
la siguiente llamada, y una llamada en curso continúa.

| Opción | Valores |
| --- | --- |
| Sonar en Home Assistant | Si su botón suena en Home Assistant (desactivado por defecto; activado en una estación de puerta añadida antes de esta opción). Desactivado, sale de Home Assistant lo que solo traen las llamadas: la llamada, el timbre, las visitas, el contestador, el sensor VoIP y los botones de la llamada; los teléfonos no suenan, y el puerto 5060 no se abre salvo que otra estación de puerta llame. La estación de puerta se recarga para aplicar el cambio, lo que termina una llamada en curso |
| Sonido de la llamada | Qué lee el sonido de la puerta durante una llamada: la biblioteca estándar de Python (predeterminado) o aiortc |
| Vídeo de la llamada | Qué recibe el vídeo de la puerta en una llamada, cuando una tarjeta lo pide al contestar (`video: sip`): PyAV (predeterminado) o aiortc |
| Período | Los días que cubren los gráficos de las visitas y del movimiento (sus relojes y los días del panel), hoy el último: 1 semana, 2 semanas, 1 mes (4 semanas, predeterminado), 2 meses o 1 trimestre (12 semanas) |
| Periodos de movimiento | Cuánto dura cada periodo del día del gráfico de movimiento, contado desde medianoche: 4, 6 (predeterminado), 8 o 12 horas |
| Tarjetas | Los valores predeterminados de las tarjetas de la estación de puerta, aplicados al momento: cada tarjeta los sigue en lo que su propia configuración omite |

aiortc no se instala con Home Assistant: elegirlo lo instala, como Home Assistant
instala los requisitos de una integración, y las opciones lo rechazan cuando no
se puede instalar (el registro indica por qué). No es un requisito de la
integración, porque retiene PyAV en una versión antigua: un Home Assistant más
reciente no podría instalarlo, y entonces no cargaría la integración en absoluto.
Si desaparece más adelante (con una actualización de Home Assistant), se vuelve a
instalar cuando se carga la estación de puerta, y una reparación lo avisa cuando
no se puede; mientras tanto, las llamadas se leen con los valores
predeterminados.

### Grupos de entidades

**Configurar → Entidades** elige los grupos de entidades que muestra la estación
de puerta: mientras no se eligen, Estado del dispositivo, Sistema, Visitas e
Historial de movimiento, lo que muestra el panel (una estación de puerta
configurada antes de la 2026.12.8 los conserva todos). Cada grupo sigue una sección de la página web de
la estación de puerta, o un historial que guarda Home Assistant. Desmarcar un
grupo quita sus entidades de Home Assistant, y marcarlo de nuevo las devuelve;
la estación de puerta se recarga para aplicar el cambio, lo que termina una
llamada en curso. Lo que es la razón de ser de la estación de puerta no está en
ningún grupo y se muestra siempre: la llamada, el timbre, el acceso, el
movimiento, las cámaras, VoIP y los botones de las puertas y de la llamada. Con
sus llamadas desactivadas, no se muestra lo que traen, incluidas las visitas.

| Grupo | Entidades | Imagen |
| --- | --- | --- |
| Imagen | Modo día/noche, Sensibilidad día/noche, Brillo, Contraste, Saturación, Nitidez, WDR, Nivel de WDR, Compensación de contraluz, Zona de compensación de contraluz, Frecuencia de la red eléctrica, Fecha en el vídeo, Nombre en el vídeo | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/image.png" alt="Las entidades del grupo Imagen" width="240"> |
| Vídeo | Códec de vídeo de la transmisión principal, Resolución de la transmisión principal, Fotogramas por segundo de la transmisión principal, Control de tasa de bits de la transmisión principal, Calidad de vídeo de la transmisión principal, Tasa de bits máxima de la transmisión principal, Intervalo de I-frames de la transmisión principal (lo mismo de cada otro flujo) | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/video.png" alt="Las entidades del grupo Vídeo" width="240"> |
| Audio | Códec de audio de la transmisión principal (lo mismo de cada otro flujo); Volumen del micrófono, Volumen del altavoz, Volumen de llamada | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/audio.png" alt="Las entidades del grupo Audio" width="240"> |
| Ajustes de llamada | Duración máxima de llamada, Duración máxima del mensaje, Duración máxima del timbre | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_settings.png" alt="Las entidades del grupo Ajustes de llamada" width="240"> |
| Prioridad de llamada | Duración del timbre SIP | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_priority.png" alt="Las entidades del grupo Prioridad de llamada" width="240"> |
| Pulsar botón para llamar | Número del botón de llamada, Retroiluminación de los botones | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_buttons.png" alt="Las entidades del grupo Pulsar botón para llamar" width="240"> |
| Puertas | Tiempo de apertura de la puerta, Nombre de la puerta, Mantener la puerta abierta (una por puerta); Aviso de voz al abrirse una puerta, Aviso de voz de la puerta | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/doors.png" alt="Las entidades del grupo Puertas" width="240"> |
| Detección de movimiento | Detección de movimiento, Sensibilidad de movimiento | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_detection.png" alt="Las entidades del grupo Detección de movimiento" width="240"> |
| Estado del dispositivo | Personas, Capacidad de personas, Tarjetas, Capacidad de tarjetas, Huellas dactilares, Capacidad de huellas dactilares, Entradas del registro de accesos, Capacidad del registro de accesos, Estaciones de puerta vinculadas en línea, Estaciones de puerta vinculadas sin conexión, Monitores interiores vinculados en línea, Monitores interiores vinculados sin conexión, Red cableada, Hik-Connect | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/status.png" alt="Las entidades del grupo Estado del dispositivo" width="240"> |
| Sistema | Modelo, Número de serie, Firmware, Desfase del reloj, Uso de CPU, Sesiones de vídeo, Entrada N, Salida N, Conexión de eventos, Reiniciar | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/system.png" alt="Las entidades del grupo Sistema" width="240"> |
| Visitas | Visitas, Visitas contestadas, Visitas con mensaje, Visitas perdidas, Visitas rechazadas, Visitas esta hora, Visitas hoy, Visitas por hora | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/visits.png" alt="Las entidades del grupo Visitas" width="240"> |
| Historial de movimiento | Eventos de movimiento, Movimiento esta hora, Movimiento hoy, Movimiento por hora | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_history.png" alt="Las entidades del grupo Historial de movimiento" width="240"> |

Paso a paso, de la estación de puerta al panel y a los teléfonos:
[el tutorial](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/docs/tutorial.md) (en inglés).

## Panel y tarjeta

La integración trae su propia tarjeta y su propio panel: no hay nada más que
instalar.

- **El panel**: **Configuración → Paneles de control → Añadir panel de control →
  Hikvision Virtual Indoor Station**. Tiene una vista por cada estación de
  puerta: su tarjeta y, al lado, lo que la estación de puerta ve ahora (las
  visitas y el movimiento de esta hora y de hoy) y si está accesible (VoIP, la
  conexión de eventos, la red cableada, Hik-Connect); después, su movimiento y
  sus visitas, lado a lado en una pantalla ancha, uno debajo del otro en un
  teléfono. El movimiento, en
  azul, aparece en una estación de puerta que lo notifica: cuándo lo ve su
  cámara, su movimiento en cada periodo del día (de 6 horas por defecto), y cuánto cada día. Las
  visitas: cuándo suena la puerta (un reloj de 24 horas) y las visitas de cada
  día, apiladas según cómo terminaron, ambos en el período de las opciones (4
  semanas por defecto). Verde
  es contestada, azul con un mensaje dejado, ámbar perdida y rojo rechazada, como
  las teclas de la tarjeta. Los días son un gráfico de estadísticas de Home
  Assistant, a partir de las estadísticas a largo plazo de los contadores. Home
  Assistant las empieza el día en que llega un contador; los días que su
  registro ya guardaba (hasta 12 semanas) se completan una hora después.
- **La tarjeta**: **Hikvision Virtual Indoor Station** en el selector de tarjetas
  de cualquier panel, con un editor visual. Tiene la disposición de la pantalla
  de un monitor interior:
  - la cámara de la puerta, en directo mientras suena la puerta, durante una
    llamada o mientras monitorizas, y su imagen el resto del tiempo; encima, el
    nombre de la estación de puerta y el estado de la llamada mientras la hay;
  - **Contestar** y **Rechazar** mientras suena la puerta, **Colgar** una vez
    contestada, **Monitorizar** en reposo, y **Silenciar timbre** para este
    navegador;
  - **Hablar**: mantenlo pulsado (o la barra espaciadora con él
    seleccionado). Tu voz va con la llamada, o por el altavoz de la puerta en
    reposo, y el sonido de la puerta se silencia mientras hablas, salvo que la
    tarjeta esté configurada para hablar por encima;
  - a la derecha de la misma fila, una tecla por cada puerta que se abre, con el
    nombre de la puerta (el que le da la estación de puerta, o el dado a su
    botón), y tus atajos;
  - la pantalla se mantiene encendida mientras suena la puerta, durante una
    llamada y mientras monitorizas (por HTTPS, donde el navegador lo permite).

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/visits.png" alt="Las visitas de una estación de puerta: cuándo suena la puerta, y las visitas de cada día según cómo terminaron" width="360">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/motion.png" alt="El movimiento de una estación de puerta: cuándo se ve, y el movimiento de cada día" width="360">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card-editor.png" alt="El editor visual de la tarjeta" width="440">
</p>

```yaml
type: custom:hikvision-indoor-station-card
# La estación de puerta (su dispositivo); si se omite, la primera
device_id: 0123456789abcdef0123456789abcdef
# hold (predeterminado) o toggle: pulsa una vez para hablar, otra para parar
talk_mode: hold
# false: la puerta se sigue oyendo mientras hablas (en ambos sentidos a la vez).
# Mejor con auriculares, o con un dispositivo que cancela su propio eco
# (teléfonos, iPad)
mute_while_talking: true
# El vídeo mientras suena la puerta y durante una llamada: webcodecs
# (predeterminado, decodificado por el navegador, el que arranca más rápido),
# player (el reproductor de la cámara, WebRTC o HLS) o sip (el vídeo de la
# propia llamada, una vez contestada). Cada uno recurre al siguiente si falla.
# Monitorizar siempre decodifica la transmisión con su sonido
video: webcodecs
# true: la cámara sigue en directo con la línea libre (una pantalla en la
# pared), sin sonido, con Monitorizar encendida; tocarla la apaga hasta la
# próxima llamada
always_live: false
# Otras entidades: los botones se pulsan, las escenas y los scripts se
# activan, las automatizaciones se disparan, el resto se alterna
shortcuts:
  - light.porch
  - entity: scene.welcome
    name: Bienvenida
    icon: mdi:hand-wave
# false: las teclas muestran solo sus iconos
show_name: true
# false: sin nombre ni estado de la llamada sobre la cámara
show_state: true
# false: oculta esa tecla
show_answer: true
show_hang_up: true
show_monitor: true
show_talk: true
show_ringer: true
# Teclas por fila (de 1 a 12), o filas de teclas (de 1 a 4); sin ellas, una
# fila mientras quepan. Una última fila con menos teclas queda centrada
# columns: 3
# rows: 2
```

Las opciones de la estación de puerta (**Configurar → Tarjetas**) fijan los
valores predeterminados de todas sus tarjetas: todo lo anterior salvo
`device_id`. Una tarjeta los sigue en lo que su configuración omite, así varias
tarjetas comparten una configuración, y una tarjeta sustituida en un panel la
conserva. El editor visual los muestra y escribe solo lo que difiere. `columns` y
`rows` van juntos: una tarjeta que fija uno no toma ninguno de los
predeterminados (`columns: auto` mantiene la disposición automática).

Los navegadores retienen el sonido de una página hasta que se toca: la tarjeta
pide un toque cuando la puerta suena antes de eso. Los teléfonos, además, solo
reproducen el sonido de la puerta a partir de un toque: **Contestar** y
**Monitorizar** lo activan, y cuando una llamada se contesta desde una
notificación la tarjeta pide un toque para oír la puerta. La tarjeta reproduce
ella misma el sonido de la puerta, no el reproductor de la cámara: durante una
llamada llega de la llamada, y mientras monitorizas de la transmisión de la
puerta. Así, un navegador cuyo reproductor de la cámara no tiene el sonido G.711
(un iPad, que reproduce la cámara con HLS) también oye la puerta. Monitorizar lo
hace diga lo que diga `video`, ya que el reproductor de la cámara queda mudo
cuando reproduce HLS (las aplicaciones de Home Assistant lo hacen a menudo). Una
llamada solo se oye en el dispositivo que la contestó: las demás pantallas
abiertas en la misma estación de puerta la muestran sin sonido, y su
**Contestar** también se une a ella allí. Para hablar hace falta abrir Home
Assistant por HTTPS.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/media-flow.es.svg" alt="Cómo te llegan el vídeo y el sonido de la puerta: la cámara y el sonido de la estación de puerta van a Home Assistant, que envía ambos a la tarjeta; el navegador decodifica el vídeo y la tarjeta reproduce el sonido">
</p>

## Aplicaciones móviles

Cada teléfono o tableta con la aplicación de Home Assistant (**Aplicación
móvil**, como la llama Home Assistant) puede sonar con una estación de puerta:
**Configuración → Dispositivos y servicios → Hikvision Virtual Indoor Station**,
y después **Añadir aplicación móvil** en la estación de puerta.

| Campo | Qué hace |
| --- | --- |
| Aplicación móvil | Un dispositivo de la aplicación de Home Assistant (Mobile App) |
| No molestar | La aplicación móvil no recibe aviso cuando suena esta estación de puerta |
| Puede abrir la puerta | La notificación tiene un botón que abre la puerta |

Los dos últimos se pueden cambiar después (**Reconfigurar** en la aplicación
móvil); añadir o cambiar una no interrumpe ninguna llamada. Cada aplicación móvil
es además un dispositivo propio, **<aplicación móvil> en <estación de puerta>**,
con un interruptor **No molestar**, para un panel o una automatización (silencio
por la noche). Cuando suena la puerta, cada aplicación móvil recibe una
notificación con la imagen de la puerta, entregada al momento (time-sensitive en
iOS, prioridad alta en Android), con:

- **Contestar**: abre el panel del monitor interior, una página con la tarjeta
  de la estación de puerta, que contesta esa llamada;
- **Abrir puerta**: abre la primera puerta con cerradura, en segundo plano (un
  iPhone pide desbloquearlo antes);
- **Rechazar**: la estación de puerta muestra ocupado.

Los botones solo funcionan mientras dura su llamada, y la notificación desaparece
cuando la llamada se contesta en otro lugar, se pierde o termina. Un toque en la
notificación abre el panel sin contestar. Una aplicación móvil que sale de Home
Assistant tiene una reparación, que la quita de la estación de puerta.

## Pantalla táctil

Una estación de puerta con un módulo de pantalla táctil (DS-KD-TDM) tiene un
segundo dispositivo, su **pantalla táctil**, vinculado al de la estación de
puerta. Sus ajustes son entidades: **Brillo**, **Tema** (`dark`, `light`),
**Página de inicio** (`dial`, `contacts`, `callbutton`, `card`) y **Tono de las
teclas**.

**Configurar → Submódulos** lista los módulos conectados a la estación de
puerta, como los lista su página web (modelo e id), y lee los marcados: ninguno,
por defecto (una estación de puerta configurada antes de la 2026.12.8 sigue
leyendo su pantalla táctil). Marcar el de la pantalla táctil la trae a Home
Assistant, con sus entidades; desmarcado, la estación de puerta deja de leerla.

Mientras nadie la usa, la pantalla muestra una de las imágenes JPG que guarda la
estación de puerta (5 como máximo en una DS-KD8003). **Imagen mostrada** (un
selector) la elige entre ellas; **Imagen mostrada** (una imagen) la muestra en
Home Assistant, cuando la añadió Home Assistant: la estación de puerta nunca
devuelve sus imágenes. Mientras la pantalla muestra una imagen añadida desde la
página web de la estación de puerta, la imagen no está disponible: añade esa
imagen a través de Home Assistant (`add_screen_picture`) para verla. **Texto** y
**Mostrar texto** son el texto sobre las imágenes (64 caracteres como máximo).

Dos acciones añaden y eliminan las imágenes:

| Acción | Campo | Qué hace |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.add_screen_picture` | `config_entry_id` | La estación de puerta |
| | `file` | La imagen: un archivo en una carpeta que Home Assistant puede leer (`allowlist_external_dirs`, que incluye `/config/www`) |
| | `name` (opcional) | Su nombre, con letras y números; por defecto, el nombre del archivo |
| | `show` (opcional) | Mostrarla de inmediato (`true` por defecto) |
| `hikvision_virtual_indoor_station.remove_screen_picture` | `config_entry_id` | La estación de puerta |
| | `picture` | Su nombre, tal como aparece en **Imagen mostrada** (`welcome.jpg`) |

Primero la imagen se adapta a la pantalla: girada como se tomó, reducida para
caber en su ventana (600 × 1024 en una DS-KD8003) y guardada como un JPG lo
bastante pequeño para la estación de puerta (1 MB). Por ejemplo, una imagen de
Navidad en diciembre:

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

## Contestador

Cuando nadie contesta, puede hacerlo Home Assistant: tras un retardo contesta la
llamada, dice un saludo a través de una entidad de texto a voz (TTS), reproduce
un pitido y graba lo que dice el visitante, y después cuelga. Está desactivado
por defecto; actívalo en las opciones de la estación de puerta (**Configurar → Contestador**):

| Opción | Qué hace |
| --- | --- |
| Contestador | Activado o desactivado (desactivado por defecto) |
| Contestar después de | Segundos que suena la puerta antes de que Home Assistant conteste, de 5 a 118 (30 por defecto). Debe quedar por debajo de la **Duración del timbre SIP** de la estación de puerta (de 30 a 120 s en una DS-KD8003), tras la cual la puerta desiste: las opciones rechazan un retardo mayor, y si la duración del timbre se acorta después, el contestador contesta 2 s antes de que termine (el registro lo indica) |
| Voz del saludo | La entidad TTS que dice el saludo (Home Assistant Cloud, Piper, Google Translate...) |
| Saludo | Lo que oye el visitante antes del pitido. Vacío: solo el pitido |

El mensaje, de 30 segundos como máximo, es un WAV en los medios de Home Assistant
(**Medios** > **My media** > `hikvision_virtual_indoor_station` > `voicemail`,
con el nombre del momento en que se grabó), que se guarda 8 semanas
y después se borra. El timbre lo indica con el evento `voicemail`, cuyo
`recording` es el id de la fuente de medios del mensaje
(`media-source://media_source/local/...`, que se puede reproducir en un
reproductor multimedia); los teléfonos reciben una notificación que abre los
medios. Mientras el contestador tiene la llamada, el sensor Llamada está en
`voicemail`, y la visita se cuenta como un mensaje dejado (un visitante que se va
antes del pitido es una llamada perdida).

Home Assistant tiene que poder escribir en su carpeta de medios. En un
contenedor (Docker) esa carpeta es `/media` por defecto: monta en ella una
carpeta del host en la que pueda escribir el usuario con el que se ejecuta Home
Assistant (su `PUID` en la imagen de LinuxServer); sin ella, los mensajes se
rechazan, o se pierden con el contenedor:

```yaml
services:
  homeassistant:
    volumes:
      - ./media:/media
```

Sin montarla, `media_dirs` en `configuration.yaml` puede apuntar en su lugar a
una carpeta de la configuración (`local: /config/media`).

Cuando el mensaje no se puede escribir, el registro indica por qué, y se pierde.

Contestar desde una tarjeta mientras tanto (Contestar, o Hablar una
vez unido) toma la llamada: el saludo o la grabación se detiene, y no se guarda
nada. Una llamada contestada, rechazada o terminada antes del retardo no se toca.

> [!IMPORTANT]
> Grabar a los visitantes puede requerir su consentimiento, o al menos un aviso
> en la puerta, según donde vivas (leyes de privacidad y de protección de datos,
> como el RGPD en la Unión Europea o la LGPD en Brasil). Eres responsable de
> usarlo de forma legal: di en el saludo que el mensaje se graba, y consulta las
> normas locales antes de activarlo. Por eso está desactivado por defecto.

## Tono de retorno de llamada

Mientras la estación de puerta llama, el visitante oye su tono de retorno de
llamada. Dos acciones lo cambian:

| Acción | Campo | Qué hace |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.set_ringback_tone` | `config_entry_id` | La estación de puerta |
| | `file` | El sonido (MP3, WAV, OGG...): un archivo en una carpeta que Home Assistant puede leer (`allowlist_external_dirs`, que incluye `/config/www`) |
| | `name` (opcional) | Su nombre, con letras, números, `-` y `_`; por defecto, el nombre del archivo |
| `hikvision_virtual_indoor_station.remove_ringback_tone` | `config_entry_id` | La estación de puerta, que vuelve a sonar con su propio tono |

Primero el sonido se convierte en el WAV que admite la estación de puerta: mono,
8 kHz, recortado a su tamaño (800 KiB en una DS-KD8003, unos 50 segundos). Una
estación de puerta que no admite tono de retorno de llamada rechaza la acción.

## Desinstalación

**Configuración → Dispositivos y servicios → Hikvision Virtual Indoor Station**:
**Eliminar**, en los tres puntos de la estación de puerta, la quita junto con su
dispositivo y sus entidades. Después dirige la línea VoIP de la estación de
puerta a otro sitio (o desactívala), y desinstala la integración desde el
Marketplace. Una aplicación móvil sola se quita con **Eliminar** en los tres
puntos de su fila, bajo su estación de puerta. Las visitas y el movimiento de una
estación de puerta se olvidan con ella, y también las copias de las imágenes
añadidas a su pantalla táctil.

## Cómo se actualizan los datos

Cómo llega cada parte de la estación de puerta a Home Assistant:

```text
                         Estación de puerta
   ┌───────────────────────┬──────────────┬────────────────────────┐
   │ SIP  UDP 5060         │ RTSP 554     │ ISAPI HTTP 80          │
   │ (la puerta llama)     │ (HA pide)    │ (HA pide)              │
   ▼                       ▼              ▼                        │
┌─────────────── Home Assistant (integración) ──────────────────┐  │
│ sip.py CallServer       live.py (LiveHub)                     │  │
│  ├ sonar/contestar/BYE   └ H.264 + G.711 ─► tarjeta (WebCodecs)│  │
│  ├ audio de la llamada (RTP) ─► tarjeta (door-sound.js)       │  │
│  └ station.py ─► sensor Llamada, evento Timbre, teléfonos,    │  │
│                  contestador, visitas (VisitLog)              │  │
│                                                               │  │
│ GET /ISAPI/Event/notification/alertStream ◄───────────────────┼──┤
│  (una conexión que sigue abierta; la puerta escribe un frame  │  │
│   VMD "active" cada pocos segundos mientras ve movimiento)    │  │
│   └ EventMonitor ─► Movimiento (on; off al cesar los frames)  │  │
│                       └ MotionLog: cuenta cada "on" por 15 min│  │
│                         ─► Eventos de movimiento / hora       │  │
│                                                               │  │
│ Lecturas (ISAPI GET):                                         │  │
│   HealthCoordinator    1 min  salidas, CPU, sesiones ◄────────┼──┤
│   SettingsCoordinator  5 min  ajustes, entradas, puertas, ◄───┼──┤
│                               reloj, página de inicio         │  │
│   AccessCoordinator   10 s    accesos ─► evento Accesos ◄─────┼──┘
└───────────────────────────────────────────────────────────────┘
```

- **Las llamadas llegan al momento**, cuando ocurren: la estación de puerta llama
  a Home Assistant por SIP, y el sensor de la llamada, el evento del timbre y las
  tarjetas cambian en el acto.
- **El movimiento también llega al momento**: Home Assistant mantiene abierto el
  flujo de alertas de la estación de puerta, y el sensor de movimiento no está
  disponible mientras está cerrado.
- **Una vez por minuto** se pregunta a la estación de puerta qué accionan sus
  salidas y lo cargada que está (tres peticiones pequeñas): sus entidades no
  están disponibles mientras no responde. Una puerta cuya salida ya no acciona
  una cerradura pierde su botón, y lo recupera con su cerradura (la entrada se
  recarga).
- **Cada 10 segundos** se lee su registro de accesos en busca de lo que pasó en
  sus puertas (una búsqueda): la estación de puerta no lo envía, y el evento de
  accesos lo muestra dentro de ese plazo.
- **Cada 5 minutos** se leen sus ajustes y sus entradas, si cada puerta se
  mantiene abierta, su reloj, lo que muestra su página de inicio, y las imágenes
  y el texto de su pantalla táctil: una estación de puerta que transmite su vídeo
  tiene la CPU alta, así que lo que rara vez cambia se lee con menos frecuencia.
  Un ajuste cambiado desde Home Assistant se vuelve a leer al momento.
- **El registro**: la estación de puerta se registra cada 10 minutos como máximo,
  y envía un keepalive cada 20 segundos mientras está registrada.
- **La cámara** transmite bajo demanda; su imagen se toma cuando un panel la
  pide.
- **Los teléfonos** reciben aviso cuando suena la puerta, y la notificación se
  retira cuando la llamada se contesta en otro lugar, se pierde o termina.
- **Las visitas** se cuentan al terminar cada llamada, y las de las últimas 12
  semanas se guardan en Home Assistant (cuándo sonó la puerta y cómo terminó la
  llamada, nada sobre quien llamó). Los gráficos se dibujan cuando un panel los
  muestra.
- **El movimiento** se cuenta cada vez que se activa el sensor de movimiento, por
  cuartos de hora, y el de las últimas 12 semanas se guarda en Home Assistant
  (cuántas veces, nunca una imagen).

## Limitaciones conocidas

- **Un servidor SIP, puerto 5060.** No puede funcionar junto a otro servidor SIP
  en el mismo puerto, como la integración Voice over IP. Con las llamadas de todas
  las estaciones de puerta desactivadas, el puerto queda libre.
- **Solo G.711.** El Opus y el G.722.1 de las estaciones de puerta no son
  estándar.
- **El tiempo de conversación de la estación de puerta** termina la llamada (90
  segundos por defecto): auméntalo con su entidad **Duración máxima de llamada**.
- **Semidúplex.** El cancelador de eco de la estación de puerta baja la voz del
  visitante mientras hablas: hablad por turnos. La tarjeta silencia la puerta
  mientras hablas; `mute_while_talking: false` la mantiene audible, con el riesgo
  de eco de un altavoz cercano al micrófono.
- **Para hablar hace falta HTTPS** en el navegador (por el micrófono).
- **Tres botones en Android**: una notificación solo abre la primera puerta con
  cerradura.
- **Las notificaciones necesitan el teléfono conectado**: pasan por el servicio
  push de la aplicación de Home Assistant, que limita cuántas recibe un teléfono
  al día.
- **Las imágenes de la pantalla táctil**: la estación de puerta nunca las
  devuelve, así que solo se pueden ver en Home Assistant las que se añadieron
  desde él. Muestra una cada vez.

## Solución de problemas

- **Al añadirla dice "Config flow could not be loaded: Invalid handler specified".**
  Home Assistant aún no ha cargado la integración: reinícialo después de
  descargar la integración desde el Marketplace (y después de cada
  actualización), y luego añádela. Si lo sigue diciendo, Home Assistant no pudo
  instalar sus bibliotecas o cargarla: en **Configuración → Sistema →
  Registros**, busca `hikvision_virtual_indoor_station` y `aiohikvision`, y
  adjunta esas líneas a una incidencia con tu versión de Home Assistant y tu tipo
  de instalación. Los [diagnósticos](#diagnósticos) necesitan la estación de
  puerta configurada, así que todavía no existen.
- **El registro dice "aiohikvision 0.2.11 is loaded, and this integration needs …".**
  Otra integración instaló su propia versión de aiohikvision, la biblioteca en la
  que se basa esta integración, y Home Assistant ejecuta todas las integraciones
  en un solo proceso de Python, con una versión de cada biblioteca: la que se
  carga primero se queda hasta que se reinicia. Hikvision Bridge 0.9.26 y
  anteriores requieren aiohikvision 0.1.6, y de 0.9.27b1 a 0.9.29 requieren 0.2.11
  o anterior: comparten la de esta integración hasta 2026.12.15b1, no la de las
  versiones siguientes, que requieren aiohikvision 0.3. Actualiza esa integración a
  una versión que acepte la de esta, o desactiva sus entradas, y luego reinicia Home
  Assistant. Ninguna versión de Hikvision Bridge acepta aún aiohikvision 0.3: hasta
  que una lo haga, mantén esta integración en 2026.12.15b1 o anterior junto a ella
  (con Redownload en esa versión, en el Marketplace), o desactiva una de las dos.
- **Una tarjeta muestra un error de configuración tras una actualización o un
  reinicio.** La página se abrió mientras Home Assistant arrancaba, antes de que
  la integración ofreciera su tarjeta, y una página carga las tarjetas de las
  integraciones solo al abrirse: recárgala (en la app de Home Assistant, desliza
  el panel hacia abajo).
- **El botón no suena.** Sus llamadas deben estar activadas en sus opciones
  (**Configurar → Llamada**). Después revisa el sensor **VoIP**. Desactivado: la línea VoIP no
  apunta a Home Assistant (consulta Configuración), o el puerto 5060 está
  bloqueado entre ambos. Una reparación dirige la línea a Home Assistant, o
  indica que ya lo hace.
- **Una reparación dice que la estación de puerta parece llegar a Home Assistant
  desde otra dirección.** Home Assistant solo oye a una estación de puerta desde
  su propia dirección, la de la configuración, e ignora el SIP de cualquier otra.
  Cuando están en redes distintas (subredes, VLAN), un router entre ellas puede
  cambiar la dirección de la estación de puerta (NAT, enmascaramiento): su SIP
  llega entonces desde la del router y se ignora, mientras su vídeo y sus ajustes,
  que Home Assistant pide, siguen funcionando. Haz que el router pase el tráfico
  entre las dos redes sin cambiar la dirección de la estación de puerta, y deja
  pasar el UDP de la estación de puerta a Home Assistant: el puerto 5060 y los
  puertos que elige cada llamada. Con los registros de depuración activados, cada
  datagrama ignorado se registra con su dirección (`Dropped … not a door
  station`). En la máquina que aloja Home Assistant (un host Proxmox, por
  ejemplo), `tcpdump -ni <su interfaz> udp port 5060` muestra si llega el SIP de
  la estación de puerta, y desde qué dirección.
- **La configuración se reintenta, diciendo que el puerto 5060 está ocupado.**
  Otro servidor SIP escucha en él: detenlo, o detén la integración Voice over IP.
- **La estación de puerta pita tres veces y no muestra nada.** Ningún servidor SIP
  respondió: Home Assistant estaba apagado o no se podía alcanzar.
- **No llega sonido a la puerta, o llega entrecortado.** Deja el audio SIP de la
  estación de puerta solo en G.711.
- **La llamada termina sola a los 90 segundos.** Es el tiempo de conversación de
  la estación de puerta: auméntalo con su entidad **Duración máxima de llamada**.
- **La puerta 2 no tiene botón Abrir puerta.** Su salida hace sonar un timbre o no
  acciona nada (mira su sensor **Salida**): ponla en Electric Lock en la página
  web de la estación de puerta (Access Control → I/O Settings), y el botón
  vuelve.
- **Accesos dice No cerrada después de cada apertura.** La entrada del contacto de
  puerta (entrada 1) está activa sin ningún sensor conectado, así que la estación
  de puerta nunca ve cerrarse la puerta: conecta uno, o desactiva la entrada en
  su página web.
- **Un teléfono no suena.** Permite las notificaciones de la aplicación de Home
  Assistant en él, y comprueba que no está en **No molestar** para esta estación
  de puerta. Su aplicación debe tener la sesión iniciada: Home Assistant tiene
  entonces su acción de notificación (`notify.mobile_app_<su nombre>`).
- **El vídeo tarda en arrancar.** Activa **Precargar el flujo de la cámara** en
  los ajustes de la cámara de la estación de puerta: su transmisión está entonces
  siempre lista (mantiene abierta una transmisión de la estación de puerta). O
  baja el **Intervalo de I-frames** de su transmisión (actívalo primero; 60
  fotogramas, 2 segundos, en una DS-KD8003): quien mira espera a la siguiente
  imagen completa, y un intervalo más corto consume ancho de banda.
- **Las capturas en los teléfonos muestran el nombre de la estación de puerta.**
  Su cámara lo escribe sobre su imagen: desactiva **Nombre en el vídeo**
  (actívalo primero).
- **Una reparación dice que el reloj de la estación de puerta no está en hora.**
  Lo usa para fechar su registro de accesos, sus capturas y la fecha sobre su
  vídeo: en su página web, haz que lo ajuste por NTP desde un servidor de hora al
  que llegue, en tu zona horaria. El sensor **Desfase del reloj** (actívalo
  primero) lo sigue.
- **Una reparación dice que la estación de puerta llama tarde a Home Assistant.**
  Su botón llama a sus destinos por prioridad (su **Call Priority**), y su línea
  VoIP no está en la primera: Home Assistant solo suena después de que los
  destinos anteriores queden sin respuesta (60 segundos por defecto). La
  corrección de la reparación pone la línea VoIP en la primera prioridad; los
  destinos que ya estaban allí suenan junto con ella.
- **El vídeo se retrasa o se congela.** Mira **Sesiones de vídeo** y **Uso de
  CPU**: cada cliente que transmite desde la estación de puerta (Home Assistant,
  un grabador, la aplicación Hik-Connect) la carga, y con su CPU cerca del 90 % el
  vídeo se ralentiza (**Uso de CPU** está desactivado por defecto: actívalo para
  seguirlo, consulta la tabla de abajo). Transmítela desde menos sitios, o
  reproduce su cámara **Subtransmisión** (actívala primero): una imagen más
  pequeña, más ligera para la estación de puerta y para el teléfono.
- **Para ver lo que hace la tarjeta.** Abre la consola del navegador (en un
  ordenador, F12; en un teléfono, mediante la depuración remota) y fíltrala por
  `hikvision-indoor-station`. La tarjeta cuenta ahí, una línea por cambio: cómo
  reproduce el vídeo y por qué (WebCodecs o el reproductor de Home Assistant, y
  qué reproductor: WebRTC, HLS), cuánto tardó la primera imagen, su códec y su
  tamaño, por qué falló WebCodecs, cuándo el navegador retiene el sonido o el
  timbre hasta un toque, los estados de la llamada y la conversación. Sin
  direcciones: pégala en una incidencia. En la aplicación de Home Assistant, cuya
  consola está fuera de alcance, las mismas líneas van al registro de Home
  Assistant mientras sus registros de depuración están activados (ver abajo).

Antes de abrir una incidencia, activa los registros de depuración
(**Configuración → Dispositivos y servicios → Hikvision Virtual Indoor Station →
Habilitar el registro de depuración**), reinicia la integración, repite lo que
falla y después desactívalos: Home Assistant descarga el registro. Es breve y
dice, una sola vez, lo que necesita una corrección: cómo se reconoció la estación
de puerta (modelo, firmware, lo que sabe hacer, los comportamientos establecidos
para su modelo), qué se configuró (puertas, entradas, salidas, altavoz, cámaras,
SIP), sus transmisiones y cada petición que falla. Adjúntalo con los
[diagnósticos](#diagnósticos): contienen el informe de la estación de puerta,
leído sin cambiar nada y sin direcciones, nombres ni la cuenta.

## Diagnósticos

Los diagnósticos son un archivo que dice qué es una estación de puerta, cómo se
configuró y qué responde: lo primero que necesita una incidencia sobre ella. Para
descargarlos:

1. **Configuración → Dispositivos y servicios → Hikvision Virtual Indoor
   Station**.
2. En los tres puntos (⋮) de la fila de la estación de puerta, **Descargar
   diagnósticos**. Su página de dispositivo tiene lo mismo, en los tres puntos de
   su información del dispositivo.

Home Assistant guarda un archivo JSON. Cuando algo falla, activa primero los
registros de depuración: **Habilitar el registro de depuración** en el mismo
menú, recarga la integración, repite lo que falla, descarga los diagnósticos, y
después **Deshabilitar el registro de depuración**: Home Assistant descarga el
registro. Adjunta ambos.

Qué contienen:

- La versión de la integración, y la entrada: su puerto, pero no la dirección, la
  cuenta ni la contraseña, que se enmascaran. Sus opciones, sin el saludo del
  contestador (puede nombrar a los de la casa).
- La estación de puerta: modelo, firmware, hardware y tipo de dispositivo; sus
  puertas, altavoz, puerto RTSP y transmisiones (códec, tamaño, fotogramas por
  segundo, tasa de bits, sonido); su registro SIP (si está registrada, su user
  agent, cuándo caduca); cuántos datagramas SIP llegaron de otras direcciones y
  se ignoraron, y cuántos keepalives llegaron (cifras, nunca de dónde); su última llamada (su estado, cómo terminó, sus horas y
  su token, sin el Call-ID SIP, quien llama ni quien recibe la llamada) y los
  paquetes de su sonido; su carga (CPU, sesiones de vídeo), sus entradas y los
  valores de sus ajustes, sin los nombres de sus puertas.
- Los teléfonos: si cada uno está en no molestar, puede abrir la puerta y tiene
  una acción de notificación; no quiénes son.
- Cuántas visitas y detecciones de movimiento se guardan, nunca cuándo.
- El informe de la estación de puerta, hecho por aiohikvision: los documentos que
  responde por ISAPI, leídos solo con GET (qué es, sus capacidades,
  transmisiones, entradas y salidas, eventos, intercomunicador y control de
  acceso), completos, con lo que la biblioteca saca de ellos (los comportamientos
  establecidos para su modelo y firmware, lo que no reconoció, las peticiones que
  fallaron). Están anonimizados: sus direcciones IPv4 se sustituyen por
  direcciones de los rangos de documentación (192.0.2.x, la misma allí donde
  aparezca); la cuenta, los números de serie, las direcciones MAC, los ID de
  dispositivo, los UUID, las direcciones IPv6, los tokens, las claves y las
  contraseñas se enmascaran, y también los nombres que ponen las personas (el
  dispositivo, sus canales, puertas y puertos, su nombre de host, la red Wi-Fi,
  la ubicación y el contacto). El informe nunca lee sus usuarios, tarjetas,
  caras, imágenes, registro de accesos, certificados, Wi-Fi, interfaces de red ni
  hosts de notificación.

Los valores enmascarados se leen `**REDACTED**`. El archivo está pensado para
adjuntarse tal cual a una incidencia, pero échale un vistazo antes: puede que
aún haya en él algún valor que prefieras guardarte. Adjúntalo a una incidencia en
[el gestor de incidencias](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues),
con lo que hiciste, lo que esperabas y lo que pasó.

## Dispositivos compatibles

Estaciones de puerta con vídeo de Hikvision con SIP estándar (una línea VoIP) en
su firmware.

| Modelo | Firmware | Estado |
| --- | --- | --- |
| DS-KD8003-IME1(B) | V3.7.3 | Probado: llamadas, conversación, puertas, vídeo, ajustes |
| DS-KV6113-WPE1(C) | V2.2.65 | Informado por un usuario: llamadas, contestador, vídeo, ajustes |
| Otros modelos de la serie DS-KD8003 | V3.7.1 build250709 o posterior | Compatible, aún no probado |
| Otras estaciones de puerta DS-KD y DS-KV con línea VoIP | Con SIP estándar | Debería funcionar, aún no probado |
| Módulo de pantalla táctil DS-KD-TDM (en una DS-KD8003) | V1.0.3 | Probado: ajustes, imágenes, texto |

El firmware más antiguo de la serie DS-KD8003 solo tiene las llamadas propias de
Hikvision (P2P), que la integración no habla. ¿La has probado en otro modelo?
[Abre una incidencia](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues)
con su modelo y su firmware, haya funcionado o no, y se añadirá a la tabla.

## Entidades

| Entidad | Qué hace |
| --- | --- |
| Transmisión principal (cámara) | La imagen y el sonido de la puerta (RTSP), y las capturas |
| Subtransmisión (cámara, desactivada por defecto) | Lo mismo, más ligero de reproducir (720p en una DS-KD8003); una cámara por cada otra transmisión de la estación de puerta |
| Timbre (evento) | `ring`, `answered`, `rejected`, `missed`, `ended`, con el id de la llamada; `voicemail`, con el mensaje (`recording`) |
| Llamada (sensor) | `idle`, `ringing`, `answered`, `voicemail` |
| VoIP (diagnóstico) | Activado mientras la estación de puerta puede llamar a Home Assistant |
| Movimiento (sensor binario) | Activado mientras la cámara de la estación de puerta ve movimiento; solo cuando la estación de puerta lo notifica |
| Abrir puerta (botón) | Uno por cada puerta cuya salida acciona una cerradura, con el nombre de la puerta cuando la página web de la estación de puerta se lo da (**Abrir Gate**), si no numerado cuando la estación de puerta tiene varias puertas; una puerta cuya salida hace sonar un timbre, o no acciona nada, no tiene |
| Mantener la puerta abierta (interruptor, desactivado por defecto; uno por cada puerta con cerradura, numerado cuando hay varias) | Mantiene la puerta abierta: su cerradura sigue abierta hasta que se apaga el interruptor; solo cuando el control remoto de la estación de puerta lo hace |
| Accesos (evento) | Lo que cuenta el registro de accesos de la estación de puerta, con la puerta: `card`, `password`, `exit_button`, `remote`, `indoor_station` (cómo se abrió una puerta), `held_open`, `forced_open`, `not_closed`, `open_too_long`, `tamper`; quién llevaba la tarjeta queda fuera |
| Salida (diagnóstico) | Qué acciona una salida configurable: `electric_lock`, `doorbell`, `disabled` |
| Entrada (diagnóstico) | Para qué está conectada una entrada configurable: `door_contact`, `exit_button`, `disabled` |
| Uso de CPU, Sesiones de vídeo (diagnóstico) | Lo cargada que está la estación de puerta: su CPU, y cuántos clientes transmiten su vídeo. Uso de CPU está desactivado por defecto: cada lectura de la CPU (cada minuto mientras está activado) escribe una entrada en el registro de accesos de la estación de puerta, que solo guarda sus últimas entradas y perdería las reales |
| Visitas, Visitas contestadas, Visitas con mensaje, Visitas perdidas, Visitas rechazadas (sensores) | Cuántas visitas llegaron, y cuántas terminaron de cada manera (contestada, con un mensaje dejado, perdida, rechazada): contadores cuyas estadísticas dan las visitas de cada día, semana o mes; las cuatro maneras suman todas las visitas |
| Visitas esta hora, Visitas hoy (sensores) | Cuántas visitas llamaron desde que empezó la hora, y el día (en la zona horaria de Home Assistant); una visita cuenta cuando termina su llamada, en la hora en que llamó |
| Visitas por hora (imagen) | Un gráfico: cuándo suena la puerta (24 horas), en el período de las opciones (las últimas 4 semanas por defecto); verde contestada, azul con un mensaje dejado, ámbar perdida, rojo rechazada |
| Eventos de movimiento (sensor) | Cuántas veces la cámara vio empezar un movimiento: un contador cuyas estadísticas dan el movimiento de cada día, semana o mes; solo cuando la estación de puerta notifica el movimiento |
| Movimiento esta hora, Movimiento hoy (sensores) | Cuántas veces la cámara vio empezar un movimiento desde que empezó la hora, y el día (en la zona horaria de Home Assistant); solo cuando la estación de puerta notifica el movimiento |
| Movimiento por hora (imagen) | Un gráfico: cuándo ve movimiento la cámara (24 horas, con su movimiento en cada periodo del día), en el período de las opciones (las últimas 4 semanas por defecto); solo cuando la estación de puerta notifica el movimiento |
| Contestar, Colgar, Rechazar (botones) | Actúan sobre la llamada en curso |
| Reiniciar (botón, configuración, desactivado por defecto) | Reinicia la estación de puerta: queda inaccesible uno o dos minutos, y una llamada en curso termina. Lo nombra Home Assistant, en su idioma |
| Volumen del micrófono, Volumen del altavoz, Volumen de llamada (configuración) | Los volúmenes de la estación de puerta |
| Tiempo de apertura de la puerta (configuración) | Cuánto tiempo queda abierta una puerta, en segundos; uno por puerta |
| Nombre de la puerta (configuración) | El nombre de una puerta, como lo fija la página web de la estación de puerta (de 1 a 32 caracteres en una DS-KD8003); uno por puerta. Un nombre nuevo, aquí o en la página web, nombra el botón **Abrir puerta** de la puerta, su tecla en la tarjeta y las notificaciones de los teléfonos: la integración se recarga para tomarlo |
| Duración máxima de llamada (configuración) | Cuánto dura una llamada contestada antes de que la estación de puerta cuelgue, en segundos (de 90 a 1800 en una DS-KD8003) |
| Detección de movimiento, Sensibilidad de movimiento (configuración) | Si la cámara de la estación de puerta detecta movimiento, y con qué sensibilidad (de 1 a 6 en una DS-KD8003) |
| Retroiluminación de los botones (configuración) | Cuándo se iluminan los botones de llamada: `on`, `off`, `auto` o `custom` (el horario establecido en la página web de la estación de puerta) |
| Número del botón de llamada (configuración, desactivado por defecto; uno por botón, numerado cuando hay varios) | La habitación a la que llama el botón de llamada (de 1 a 9999 en una DS-KD8003), que lleva a un monitor interior o al número SIP que hace sonar Home Assistant: cámbialo solo junto con Number Settings |
| Duración del timbre SIP (configuración) | Cuánto suena una llamada en Home Assistant antes de perderse: el Ring Duration de la prioridad de llamada de su línea SIP, en segundos (de 30 a 120 en una DS-KD8003) |
| Duración máxima del timbre, Duración máxima del mensaje (configuración, desactivadas por defecto) | Cuánto llama la estación de puerta a un monitor interior, y el mensaje más largo que deja un visitante; una llamada a Home Assistant suena durante la duración del timbre SIP |
| Aviso de voz al abrirse una puerta, Aviso de voz de la puerta (configuración) | Si la estación de puerta habla cuando se abre una puerta, y qué dice: `long`, `short`, `doorisopen` |
| Modo día/noche, Brillo, Contraste, Saturación, Nitidez, WDR (configuración) | La imagen de la cámara |
| Brillo, Tema, Página de inicio, Tono de las teclas (pantalla táctil, configuración) | Los ajustes de la pantalla táctil |
| Imagen mostrada (pantalla táctil, selector e imagen) | La imagen que muestra la pantalla en reposo: elígela, y mírala cuando la añadió Home Assistant |
| Texto, Mostrar texto (pantalla táctil, configuración) | El texto sobre las imágenes, y si se muestra |
| Fecha en el vídeo, Nombre en el vídeo (configuración, desactivados por defecto) | Si la cámara de la estación de puerta escribe la fecha y su nombre sobre su vídeo y sus capturas |
| Códec de vídeo, Resolución, Fotogramas por segundo, Control de tasa de bits, Calidad de vídeo, Tasa de bits máxima, Códec de audio de la transmisión principal y de la subtransmisión (configuración) | El vídeo y el sonido de cada transmisión, entre los valores que ofrece la estación de puerta para ella: H.264, MJPEG o H.265; el tamaño de su imagen; sus imágenes por segundo; una tasa de bits variable (con una calidad, hasta su máximo) o constante; en kbit/s; G.711 µ-law o A-law. La tarjeta decodifica H.264 (y H.265 donde lo hace el navegador) |
| Intervalo de I-frames de la transmisión principal, Intervalo de I-frames de la subtransmisión (configuración, desactivados por defecto) | Cada cuánto envía una transmisión una imagen completa, en fotogramas (de 1 a 400 en una DS-KD8003): quien mira espera a la siguiente |
| Desfase del reloj (diagnóstico, desactivado por defecto) | Cuántos segundos va adelantado el reloj de la estación de puerta respecto al de Home Assistant (negativo: atrasado) |
| Personas, Tarjetas, Huellas dactilares, Entradas del registro de accesos (diagnóstico) | Lo que guarda la estación de puerta, tal como lo muestra la página de inicio de su página web (Device Capacity): contadores cuyas estadísticas dan su historial |
| Capacidad de personas, Capacidad de tarjetas, Capacidad de huellas dactilares, Capacidad del registro de accesos (diagnóstico) | Cuántos puede guardar (2000 personas, 6000 tarjetas, 1000 huellas dactilares y 1000 entradas del registro en una DS-KD8003): un registro de accesos lleno sobrescribe sus entradas más antiguas |
| Red cableada, Hik-Connect (diagnóstico) | Su Network Status: si su red cableada está conectada, y si está en línea en Hik-Connect (desactivado cuando no está habilitado) |
| Conexión de eventos (diagnóstico) | Activado mientras el flujo de alertas de la estación de puerta está abierto, del que viene el movimiento: desactivado, el movimiento es desconocido hasta que el flujo se abre de nuevo por sí solo. Solo con el sensor de movimiento |
| Estaciones de puerta vinculadas en línea / sin conexión, Monitores interiores vinculados en línea / sin conexión (diagnóstico) | Cuántos dispositivos tiene vinculados, tal como los muestra la lista Device de su página web |
| Modelo, Número de serie, Firmware (diagnóstico) | Qué es la estación de puerta, como entidades que una tarjeta puede mostrar; se leen cuando se configura |

Los ajustes aparecen cuando la estación de puerta los ofrece, con sus rangos y
sus valores. También están Sensibilidad día/noche, Nivel de WDR, Compensación de
contraluz, su zona y Frecuencia de la red eléctrica, desactivados por defecto.

Los nombres de las entidades siguen el idioma de Home Assistant.

## Ejemplos de automatización

Una notificación cuando alguien llama (cada evento cambia el estado del timbre,
incluso dos timbrazos seguidos):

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
      title: Hay alguien en la puerta
      message: "{{ now().strftime('%H:%M') }}"
```

Rechazar las llamadas cuando no hay nadie en casa:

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

## Contribuir

Consulta [AGENTS.md](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/AGENTS.md)
(en inglés): cómo está organizada la integración, sus comprobaciones y sus
convenciones. El protocolo vive en
[aiohikvision](https://github.com/webysther/aio-hikvision).

## Proyectos relacionados

Esta integración es uno de los muchos proyectos que llevan los dispositivos de
Hikvision a Home Assistant, hechos por gente que comparte lo que construye.
Algunos combinan bien con ella: Hikvision Bridge para tus cámaras y grabadores,
instalada a su lado, y MD Home para un monitor interior de Hikvision en la pared.
Otros siguen un camino distinto, y puede que alguno encaje mejor en tu casa.
¡Échales un vistazo!

- [Hikvision Bridge](https://github.com/yannik2480/hikvision_bridge): cámaras,
  grabadores y estaciones de puerta por ISAPI local (eventos, transmisiones en
  directo, grabaciones, puertas). El código ISAPI de
  [aiohikvision](https://github.com/webysther/aio-hikvision) viene de ella.
- [MD Home](https://github.com/kolczan07/MD-HomeAssistant): una aplicación Android
  que convierte el monitor interior DS-KH9510-WTE1(B) de Hikvision en un panel de
  Home Assistant. Suena, muestra la puerta, permite hablar y la abre a través de
  esta integración, junto a las luces, la calefacción y la música.
- [Hikvision-Addons](https://github.com/pergolafabio/Hikvision-Addons): un
  complemento basado en el SDK de Hikvision que expone el timbre por MQTT, para
  contestar, rechazar y colgar llamadas y abrir las puertas.
- [SIP Indoor Station](https://github.com/arturzx/sip-indoor-station): un
  servidor SIP y un puente de audio WebRTC para estaciones de puerta SIP, con su
  [integración](https://github.com/arturzx/sip-indoor-station-integration), su
  [tarjeta](https://github.com/arturzx/sip-indoor-station-card) y su
  [complemento](https://github.com/arturzx/hass-addons) en repositorios
  separados.
- [Hikvision Doorbell Integration](https://github.com/acardace/hikvision-doorbell-integration):
  audio bidireccional WebRTC por ISAPI, con su
  [servidor](https://github.com/acardace/hikvision-doorbell-server).
- [Hikvision Intercom](https://github.com/schmidt-gabriel/hikvision-intercom-hass-integration):
  detección del timbre y puertas por ISAPI.
- [Hikvision Intercom (2 hilos)](https://github.com/TimLuist1/hikvision-intercom):
  intercomunicadores de 2 hilos mediante el SDK de Hikvision.
- [Hik-Connect](https://github.com/tomasbedrich/home-assistant-hikconnect):
  timbres inteligentes a través de la nube de Hik-Connect, basada en
  [hikconnect](https://github.com/tomasbedrich/hikconnect).
- [Intercom HomeKit](https://github.com/DmytryS/intercom-homekit): un complemento
  que convierte una estación de puerta en un videoportero de Apple HomeKit.

Cámaras y grabadores:

- [Hikvision](https://www.home-assistant.io/integrations/hikvision/), la
  integración que viene con Home Assistant, basada en
  [pyHik](https://github.com/mezz64/pyHik).
- [Hikvision NVR / IP cameras](https://github.com/maciej-or/hikvision_next)
  (`hikvision_next`): sin mantenimiento, migra a [Hikvision
  Bridge](https://github.com/yannik2480/hikvision_bridge).
- [homeassistant_hikvision](https://github.com/corvis/homeassistant_hikvision):
  el flujo de alertas como sensores binarios.
- [`hikvisioncam`](https://www.home-assistant.io/integrations/hikvisioncam/), la
  integración antigua de cámaras de Home Assistant, basada en
  [hikvision](https://github.com/fbradyirl/hikvision).

Centrales de alarma:

- [hikaxpro](https://github.com/petrleocompel/hikaxpro): una biblioteca para la
  central de alarma AX PRO.

## Licencia

El código está bajo la
[Licencia MIT](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE).

Hikvision y Home Assistant son marcas de sus respectivos propietarios, citadas
aquí solo para identificarlas, sin que ello implique su respaldo; este proyecto no
está afiliado a Hikvision. El icono de la integración es una obra original.
