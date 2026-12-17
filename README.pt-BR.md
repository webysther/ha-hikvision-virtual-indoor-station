<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/icon@2x.png" alt="" width="256">
  </picture>
</p>

<h1 align="center">Hikvision Virtual Indoor Station</h1>

<p align="center">O Home Assistant como monitor interno do seu porteiro eletrônico Hikvision: atenda, fale e abra a porta pelos dashboards e celulares</p>

<p align="center">
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/releases/latest"><img alt="Última versão" src="https://img.shields.io/github/v/release/webysther/ha-hikvision-virtual-indoor-station?include_prereleases&label=release&color=41BDF5"></a>
  <a href="https://www.home-assistant.io/integrations/marketplace/"><img alt="Repositório personalizado do Marketplace" src="https://img.shields.io/badge/Marketplace-custom-41BDF5?logo=homeassistant&logoColor=white"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml"><img alt="Testes" src="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml/badge.svg"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE"><img alt="Licença" src="https://img.shields.io/github/license/webysther/ha-hikvision-virtual-indoor-station?color=41BDF5"></a>
</p>

<p align="center"><a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.md">English</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.zh-CN.md">中文</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.es.md">Español</a> · <b>Português (Brasil)</b> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.fr.md">Français</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ar.md">العربية</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ru.md">Русский</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.de.md">Deutsch</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.it.md">Italiano</a></p>

Faça do Home Assistant o monitor interno do seu porteiro eletrônico Hikvision. O
botão do porteiro toca no Home Assistant, nos seus dashboards e celulares: você
atende, fala, desliga ou recusa a chamada, e abre a porta.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card.png" alt="O card de um porteiro, em repouso: a câmera e as teclas embaixo dela" width="600">
</p>

Já são mais de 90 entidades mapeadas.
A página do dispositivo dele no Home Assistant: os controles, sensores e eventos,
as configurações e o diagnóstico do porteiro.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-sensors.png" alt="Os controles, sensores e eventos de um porteiro: atender, desligar, abrir a porta 1 e recusar; a chamada, os streams, as visitas e o movimento, com os gráficos; os acessos e a campainha" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-1.png" alt="As configurações de um porteiro, primeira parte: a imagem, os botões, os volumes, as portas e o stream principal" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-2.png" alt="As configurações de um porteiro, segunda parte: a duração das chamadas, das mensagens e dos toques, o microfone, a detecção de movimento, o alto-falante, o stream secundário, o aviso de voz e o WDR" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-diagnostic.png" alt="O diagnóstico de um porteiro: os registros de acesso, os cartões, a diferença do relógio, as digitais, o firmware, o Hik-Connect, as entradas, os porteiros e monitores internos vinculados, o modelo, a saída, as pessoas, o número de série, as sessões de vídeo, o VoIP e a rede cabeada, e os dispositivos conectados" width="200" align="top">
</p>

## Por que esta integração

- **Tudo em um.** O servidor SIP para onde o porteiro liga, o card e um dashboard
  com a cara da tela de um monitor interno vêm com a integração: nada de add-on,
  servidor SIP, broker MQTT ou conta na nuvem para configurar ao lado.
- **Híbrida, o melhor de cada protocolo.** O SIP leva a chamada, como o porteiro
  espera de um monitor interno; o RTP leva a sua voz até a porta, nos pacotes que
  ela toca melhor, e traz de volta a voz do visitante depois de atendida; o RTSP
  traz a imagem, e o som enquanto você monitora; o ISAPI abre as portas e fala
  pelo alto-falante fora de uma chamada.
- **Platinum desde o primeiro dia.** Segue todas as regras do nível mais alto da
  [escala de qualidade de integrações](https://www.home-assistant.io/docs/quality_scale/):
  assíncrona, tipada, toda testada, traduzida, com reparos, reautenticação e
  diagnóstico. O protocolo fica numa biblioteca própria no PyPI, o
  [aiohikvision](https://pypi.org/project/aiohikvision/).
- **Testada em hardware real.** Cada comportamento de que ela depende foi medido
  num porteiro de verdade (um DS-KD8003-IME1(B)), e as chamadas são atendidas,
  recusadas e desligadas nele.

## Recursos

- **A campainha toca no Home Assistant.** A linha VoIP do porteiro se registra no
  Home Assistant e liga para ele: o visitante ouve chamar, e o evento da
  campainha dispara.
- **Atenda, desligue ou recuse** pelos botões, por automações ou pelos cards;
  todo comando leva o id da sua chamada, então um toque atrasado nunca atinge o
  próximo visitante.
- **Fale com o visitante.** Durante uma chamada, o seu microfone vai para a porta
  junto com a chamada; fora dela, pelo alto-falante do porteiro.
- **Veja e ouça o visitante**: a câmera do porteiro, tocada por WebRTC, e a voz
  do visitante pela própria chamada depois de atendida, em qualquer navegador
  (inclusive no iPad).
- **Abra as portas** ligadas ao porteiro, um botão para cada uma.
- **Ajuste o porteiro** pelo Home Assistant: a imagem da câmera, os volumes, o
  tempo que cada porta fica aberta, quanto uma chamada pode durar e o aviso de
  voz, a data e o nome escritos sobre o vídeo e de quanto em quanto tempo os
  fluxos mandam uma imagem inteira, dentro das faixas que ele informa.
- **Veja o movimento** na frente da porta: um sensor de movimento, que o porteiro
  avisa na hora, e a detecção de movimento dele ligada e ajustada pelo Home
  Assistant; cada movimento é contado, aparece num gráfico por hora e, por dia,
  num gráfico de estatísticas, como as visitas.
- **Gerencie a tela touch dele** (um módulo DS-KD-TDM): brilho, tema, página
  inicial e som das teclas; as fotos que ela mostra quando ninguém a usa
  (adicione uma a partir de um arquivo, escolha a exibida e veja-a no Home
  Assistant); e o texto sobre elas.
- **Caixa postal**, se você quiser (desligada por padrão): um toque que
  ninguém atende é atendido depois de um atraso, uma saudação é dita por uma
  entidade TTS, e o recado do visitante é gravado na mídia do Home Assistant.
- **Os seus celulares tocam junto com a porta**: uma notificação com a foto da
  porta, mesmo em modo foco, com **Atender**, **Abrir porta** e **Recusar**.
- **Sabe quando a porta não consegue chamar**: um sensor VoIP (o registro SIP) e um
  reparo que aponta a linha VoIP do porteiro para o Home Assistant.
- **Diz como as portas dele abrem**: por cartão, senha, botão de saída ou
  remotamente, e os alarmes dele (arrombada, não fechada, violado), como um
  evento; uma porta pode ser mantida aberta.
- **Mostra o quanto ele está carregado**: a CPU e quantos clientes transmitem o
  vídeo dele, e para que serve cada entrada e cada saída; e a diferença entre o
  relógio dele e o do Home Assistant, com um reparo quando ela passa de minutos.
- **Mostra o que a página inicial dele mostra**: quantas pessoas, cartões,
  digitais e registros de acesso ele guarda e consegue guardar, a rede cabeada e
  o Hik-Connect, os dispositivos vinculados; e o modelo, o número de série e o
  firmware, como entidades.
- **Veja quando as visitas chegam**: cada visita é contada (atendida, um
  recado deixado, perdida, recusada); um relógio de 24 horas mostra as horas em
  que a porta toca, nas últimas 4 semanas (as opções escolhem de 1 semana a 1
  trimestre), e as estatísticas do Home Assistant mostram num gráfico as visitas
  de cada dia, empilhadas pelo jeito como terminaram.

## Casos de uso

- Um tablet na parede ou os celulares da casa como monitor interno, sem monitor
  Hikvision e sem conta na nuvem.
- Uma notificação com a foto do visitante quando alguém toca, e a porta aberta
  por ela.
- Automações: acender a luz da entrada quando tocar à noite, recusar as chamadas
  quando não houver ninguém em casa, abrir o portão para um visitante conhecido.

## Instalação

Pelo [Marketplace](https://www.home-assistant.io/integrations/marketplace/) do
Home Assistant:

[![Abra o Home Assistant e abra o Hikvision Virtual Indoor Station no Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=webysther&repository=ha-hikvision-virtual-indoor-station&category=integration)

1. Abra o link acima, ou **Configurações → Marketplace → Adicionar por link**, e
   adicione `https://github.com/webysther/ha-hikvision-virtual-indoor-station`.
2. Abra **Hikvision Virtual Indoor Station** e instale.

Home Assistant 2026.10 ou mais novo.

## Configuração

**Configurações → Dispositivos e serviços → Adicionar integração → Hikvision
Virtual Indoor Station**, e então:

| Campo | O que informar |
| --- | --- |
| Host | O endereço IP ou o nome do porteiro na sua rede |
| Usuário | Uma conta da página web dele (a conta admin serve) |
| Senha | A senha dessa conta |
| Tocar no Home Assistant | Desligado se não for marcado: o botão dele toca no Home Assistant, que atende e fala. Sem isso, as portas, a câmera, o movimento e o acesso funcionam, e o resto desta seção não é necessário |

Para as chamadas dele, aponte o porteiro para o Home Assistant, na página web
dele:

1. **System and Maintenance → System Configuration → Network → Device Access →
   VoIP**, linha **VoIP1**:
   - ligue **Enable VoIP Gateway**;
   - **Server IP Address**: o endereço do Home Assistant; **Server Port**: 5060;
   - **Register User Name** e **Number**: um número para o porteiro, como `100`
     (o Home Assistant não confere a **Registration Password**);
   - **Display User Name**: um nome para o porteiro;
   - **Expiry Time** pode ficar em 60 minutos: o Home Assistant reduz para 10;
   - deixe **Enable P2P** desligado.

   Depois de salvar, **Registration Status** mostra **Registered**.

   ![A linha VoIP do porteiro, registrada no Home Assistant](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/voip.png)

2. **Video Intercom → Call Parameters → Number Settings**: ligue a sala do botão
   de chamada (sala 1) à linha SIP. A tela do porteiro mostra o nome dela durante
   as chamadas.

   ![A sala 1 ligada à linha SIP](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/number-settings.png)

3. **Video Intercom → Call Parameters → Call Priority**: **Telephone Gateway**
   como **Priority1**, para o botão ligar para o Home Assistant. O **Ring
   Duration** é quanto tempo a chamada toca até ser perdida (a entidade **SIP
   ring duration** muda ele depois).

   ![Telephone Gateway como primeira prioridade de chamada](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/call-priority.png)

4. Deixe o áudio SIP só em G.711.

O sensor **VoIP** liga quando o porteiro se registra. Se ele ficar
desligado, um reparo aparece depois de dez minutos: mostra onde a linha VoIP se
registra hoje e, em **Enviar**, aponta-a para o Home Assistant (o passo 1, menos o
número, o nome e a senha, que ficam como estão; ela é relida). Os passos 2 a 4
continuam com você. O endereço, a conta e a senha podem ser trocados depois em
**Reconfigurar**.

### Opções

**Configurar** na entrada do porteiro abre um menu das opções dele, cada uma
salva à parte: **Chamada** (se o botão dele toca no Home Assistant, e como as chamadas dele são lidas), a
[**Caixa postal**](#caixa-postal) (desligada por padrão), os **Gráficos**, os
padrões dos **Cards** e as [**Entidades**](#grupos-de-entidades) mostradas. O padrão usa o que vem com o Home Assistant; uma mudança
vale a partir da próxima chamada, e uma chamada em andamento continua.

| Opção | Escolhas |
| --- | --- |
| Tocar no Home Assistant | Se o botão dele toca no Home Assistant (desligado por padrão; ligado em um porteiro adicionado antes desta opção). Desligado, sai do Home Assistant o que só as chamadas trazem: a chamada, a campainha, as visitas, a caixa postal, o sensor VoIP e os botões da chamada; os telefones não tocam, e a porta 5060 não é aberta, a menos que outro porteiro chame. O porteiro é recarregado para aplicar a mudança, o que encerra uma chamada em andamento |
| Som da chamada | O que lê o som da porta durante uma chamada: a biblioteca padrão do Python (padrão) ou o aiortc |
| Vídeo da chamada | O que recebe o vídeo da porta numa chamada, quando um card o pede ao atender (`video: sip`): PyAV (padrão) ou aiortc |
| Período | Os dias que os gráficos das visitas e do movimento cobrem (os relógios deles e os dias do dashboard), o de hoje por último: 1 semana, 2 semanas, 1 mês (4 semanas, o padrão), 2 meses ou 1 trimestre (12 semanas) |
| Períodos de movimento | Quanto dura cada período do dia do gráfico do movimento, contado a partir da meia-noite: 4, 6 (padrão), 8 ou 12 horas |
| Cards | Os padrões dos cards do porteiro, aplicados na hora: cada card os segue no que a sua própria configuração deixa de fora |

O aiortc não vem instalado com o Home Assistant: escolhê-lo o instala, como o
Home Assistant instala os requisitos de uma integração, e as opções o recusam
quando ele não pode ser instalado (o log diz o porquê). Ele não é um requisito
da integração, porque segura o PyAV numa versão antiga: um Home Assistant mais
novo não conseguiria instalá-lo, e aí nem carregaria a integração. Se ele sumir
depois (numa atualização do Home Assistant), é instalado de novo quando o
porteiro carrega, e um aviso de reparo diz quando não pode ser; as chamadas são
lidas com o padrão enquanto isso.

### Grupos de entidades

**Configurar → Entidades** escolhe os grupos de entidades que o porteiro mostra:
enquanto não são escolhidos, Status do dispositivo, Sistema, Visitas e Histórico
de movimento, o que o dashboard mostra (um porteiro configurado antes da
2026.12.8 mantém todos).
Cada grupo segue uma seção da página web do porteiro, ou um histórico que o Home
Assistant guarda. Desmarcar um grupo remove as entidades dele do Home Assistant,
e marcar de novo as traz de volta; o porteiro é recarregado para aplicar a
mudança, o que encerra uma chamada em andamento. O que é a razão de ser do
porteiro não está em grupo nenhum e aparece sempre: a chamada, a campainha, o
acesso, o movimento, as câmeras, o VoIP e os botões das portas e da chamada. Com
as chamadas dele desligadas, o que elas trazem não aparece, nem as visitas.

| Grupo | Entidades | Imagem |
| --- | --- | --- |
| Imagem | Modo dia/noite, Sensibilidade dia/noite, Brilho, Contraste, Saturação, Nitidez, WDR, Nível do WDR, Compensação de contraluz, Área da compensação de contraluz, Frequência da rede elétrica, Data no vídeo, Nome no vídeo | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/image.png" alt="As entidades do grupo Imagem" width="240"> |
| Vídeo | Codec de vídeo do fluxo principal, Resolução do fluxo principal, Taxa de quadros do fluxo principal, Controle de bitrate do fluxo principal, Qualidade de vídeo do fluxo principal, Bitrate máximo do fluxo principal, Intervalo de I-frame do fluxo principal (o mesmo de cada outro stream) | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/video.png" alt="As entidades do grupo Vídeo" width="240"> |
| Áudio | Codec de áudio do fluxo principal (o mesmo de cada outro stream); Volume do microfone, Volume do alto-falante, Volume na chamada | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/audio.png" alt="As entidades do grupo Áudio" width="240"> |
| Configurações de chamada | Duração máxima da chamada, Duração máxima da mensagem, Duração máxima do toque | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_settings.png" alt="As entidades do grupo Configurações de chamada" width="240"> |
| Prioridade de chamada | Duração do toque SIP | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_priority.png" alt="As entidades do grupo Prioridade de chamada" width="240"> |
| Botão de chamada | Número do botão de chamada, Luz de fundo dos botões | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_buttons.png" alt="As entidades do grupo Botão de chamada" width="240"> |
| Portas | Tempo de abertura da porta, Nome da porta, Manter porta aberta (uma por porta); Aviso de voz ao abrir uma porta, Aviso de voz da porta | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/doors.png" alt="As entidades do grupo Portas" width="240"> |
| Detecção de movimento | Detecção de movimento, Sensibilidade ao movimento | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_detection.png" alt="As entidades do grupo Detecção de movimento" width="240"> |
| Status do dispositivo | Pessoas, Capacidade de pessoas, Cartões, Capacidade de cartões, Digitais, Capacidade de digitais, Registros de acesso, Capacidade do registro de acesso, Porteiros vinculados online, Porteiros vinculados offline, Monitores internos vinculados online, Monitores internos vinculados offline, Rede cabeada, Hik-Connect | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/status.png" alt="As entidades do grupo Status do dispositivo" width="240"> |
| Sistema | Modelo, Número de série, Firmware, Diferença do relógio, Uso da CPU, Sessões de vídeo, Entrada N, Saída N, Conexão de eventos, Reiniciar | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/system.png" alt="As entidades do grupo Sistema" width="240"> |
| Visitas | Visitas, Visitas atendidas, Visitas com recado, Visitas perdidas, Visitas recusadas, Visitas nesta hora, Visitas hoje, Visitas por hora | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/visits.png" alt="As entidades do grupo Visitas" width="240"> |
| Histórico de movimento | Eventos de movimento, Movimento nesta hora, Movimento hoje, Movimento por hora | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_history.png" alt="As entidades do grupo Histórico de movimento" width="240"> |

Passo a passo, do porteiro ao dashboard e aos celulares:
[o tutorial](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/docs/tutorial.md) (em inglês).

## Dashboard e card

A integração traz o próprio card e o próprio dashboard: não há mais nada para
instalar.

- **O dashboard**: **Configurações → Painéis → Adicionar painel → Hikvision
  Virtual Indoor Station**. Ele tem uma aba para cada porteiro: o card e, ao
  lado, o que o porteiro vê agora (as visitas e o movimento desta hora e de hoje)
  e se ele está acessível (VoIP, a conexão de eventos, a rede cabeada, o
  Hik-Connect); depois o movimento e as visitas, lado a lado numa tela larga, um
  embaixo do outro no celular. O movimento, em azul, aparece num porteiro que
  o avisa: quando a câmera o vê, o movimento de cada período do dia (de 6 horas, por padrão), e quantos em
  cada dia. As visitas: quando a porta toca (um relógio de 24 horas) e as
  visitas de cada dia, empilhadas pelo jeito como terminaram, os dois no período
  das opções (4 semanas, por padrão). Verde é atendida, azul um recado deixado, âmbar perdida e vermelho
  recusada, como as teclas do card. Os dias são um gráfico de estatísticas do
  Home Assistant, feito com as estatísticas de longo prazo dos contadores. O
  Home Assistant as começa no dia em que um contador chega; os dias que o
  registro dele já guardava (até 12 semanas) são preenchidos uma hora depois.
- **O card**: **Hikvision Virtual Indoor Station** no seletor de cards de
  qualquer dashboard, com editor visual. Ele tem a cara da tela de um monitor
  interno:
  - a câmera da porta, ao vivo enquanto a porta toca, durante uma chamada ou
    enquanto você monitora, e a foto dela no resto do tempo; em cima dela, o
    nome do porteiro e o estado da chamada, quando há uma;
  - **Atender** e **Recusar** enquanto a porta toca, **Desligar** depois de
    atender, **Monitorar** com a porta livre, e **Silenciar campainha** neste
    navegador;
  - **Falar**: segure o botão (ou a barra de espaço com ele em
    foco). A sua voz vai com a chamada, ou pelo alto-falante da porta quando ela
    está livre, e o som da porta fica mudo enquanto você fala, a menos que o
    card esteja configurado para falar por cima dele;
  - à direita, na mesma linha, uma chave para cada porta que abre, com o nome
    da porta (o que o porteiro dá a ela, ou o dado ao botão dela), e os seus
    atalhos;
  - a tela fica acesa enquanto o porteiro toca, durante uma chamada e enquanto
    você monitora (em HTTPS, onde o navegador permite).

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/visits.png" alt="As visitas de um porteiro: quando a porta toca, e as visitas de cada dia pelo jeito como terminaram" width="360">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/motion.png" alt="O movimento de um porteiro: quando é visto, e o movimento de cada dia" width="360">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card-editor.png" alt="O editor visual do card" width="440">
</p>

```yaml
type: custom:hikvision-indoor-station-card
# O porteiro (o dispositivo dele); sem ele, o primeiro
device_id: 0123456789abcdef0123456789abcdef
# hold (o padrão) ou toggle: aperte uma vez para falar, outra para parar
talk_mode: hold
# false: a porta continua sendo ouvida enquanto você fala (os dois lados ao
# mesmo tempo). Melhor com fone, ou num aparelho que cancela o próprio eco
# (celulares, iPads)
mute_while_talking: true
# O vídeo com a porta tocando e na chamada: webcodecs (o padrão, decodificado
# pelo navegador, o que começa mais rápido), player (o player da câmera,
# WebRTC ou HLS) ou sip (o vídeo da própria chamada, depois de atender). Cada
# um cai para o seguinte. Monitorar sempre decodifica o stream com o som
video: webcodecs
# true: a câmera fica ao vivo com a linha livre (uma tela na parede), sem
# som, com Monitorar aceso; tocar em Monitorar desliga até a próxima chamada
always_live: false
# Outras entidades: botões são pressionados, cenas e scripts ligados,
# automações disparadas, o resto alternado
shortcuts:
  - light.porch
  - entity: scene.welcome
    name: Bem-vindo
    icon: mdi:hand-wave
# false: as teclas mostram só os ícones
show_name: true
# false: sem o nome e o estado da chamada em cima da câmera
show_state: true
# false: esconde essa tecla
show_answer: true
show_hang_up: true
show_monitor: true
show_talk: true
show_ringer: true
# Teclas por linha (1 a 12), ou linhas de teclas (1 a 4); sem eles, uma
# linha enquanto couberem. Uma última linha com menos teclas fica centralizada
# columns: 3
# rows: 2
```

As opções do porteiro (**Configurar → Cards**) definem os padrões de todos os
cards dele: tudo acima, menos `device_id`. Um card os segue no que a sua
configuração deixa de fora, então vários cards compartilham uma configuração, e
um card trocado num dashboard a mantém. O editor visual os mostra e grava só o
que difere. `columns` e `rows` andam juntos: um card que define um deles não
pega nenhum dos dois dos padrões (`columns: auto` mantém o layout automático).

Os navegadores seguram o som de uma página até alguém tocar nela: o card pede um
toque quando a porta toca antes disso. Os celulares também só tocam o som da porta
a partir de um toque: **Atender** e **Monitorar** ligam o som, e quando a chamada
é atendida pela notificação o card pede um toque para ouvir a porta. O próprio
card toca o som da porta, não o player da câmera: na chamada, ele vem da chamada,
e ao monitorar, do stream da porta. Assim, um navegador cujo player da câmera não
tem o som G.711 (o iPad, que toca a câmera por HLS) também ouve a porta. Monitorar
faz isso qualquer que seja o `video`, já que o player da câmera fica mudo quando
toca por HLS (o que os apps do Home Assistant muitas vezes fazem). Uma chamada
só é ouvida no aparelho que a atendeu: as outras telas abertas no mesmo porteiro
a mostram sem som, e o **Atender** delas entra na chamada ali também. Para
falar, o Home Assistant precisa estar aberto por HTTPS.

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/media-flow.pt-BR.svg" alt="Como o vídeo e o som da porta chegam até você: a câmera e o som do porteiro vão ao Home Assistant, que manda os dois ao card; o navegador decodifica o vídeo e o card toca o som">
</p>

## Aplicativos móveis

Cada celular ou tablet com o app do Home Assistant (**Aplicativo móvel**, como o
Home Assistant o chama) pode tocar junto com um porteiro: **Configurações →
Dispositivos e serviços → Hikvision Virtual Indoor Station**, e **Adicionar
aplicativo móvel** no porteiro.

| Campo | O que faz |
| --- | --- |
| Aplicativo móvel | Um dispositivo do app do Home Assistant (Aplicativo móvel) |
| Não perturbe | O aplicativo móvel não é avisado quando este porteiro toca |
| Pode abrir a porta | A notificação tem um botão que abre a porta |

Os dois últimos podem ser mudados depois (**Reconfigurar** no aplicativo móvel);
adicionar ou mudar um não interrompe uma chamada. Cada aplicativo móvel também é
um dispositivo, **<aplicativo móvel> em <porteiro>**, com um switch **Não
perturbe**, para um dashboard ou uma automação (silêncio à noite). Quando a porta toca, cada
aplicativo móvel recebe uma notificação com a foto da porta, entregue na hora
(time-sensitive no iOS, prioridade alta no Android), com:

- **Atender**: abre o painel do monitor interno, uma página com o card do
  porteiro, que atende aquela chamada;
- **Abrir porta**: abre a primeira porta com fechadura, em segundo plano (o
  iPhone pede para ser desbloqueado antes);
- **Recusar**: o porteiro mostra ocupado.

Os botões só funcionam enquanto dura a chamada deles, e a notificação some quando
a chamada é atendida em outro lugar, perdida ou encerrada. Um toque na
notificação abre o painel sem atender. Um aplicativo móvel que sai do Home
Assistant ganha um reparo, que o remove do porteiro.

## Tela touch

Um porteiro com módulo de tela touch (DS-KD-TDM) tem um segundo dispositivo, a
**tela touch** dele, ligado ao do porteiro. As configurações dela são entidades:
**Brightness**, **Theme** (`dark`, `light`), **Home page** (`dial`, `contacts`,
`callbutton`, `card`) e **Key tone**.

**Configurar → Sub módulos** lista os módulos ligados ao porteiro, como a página
web dele os lista (modelo e id), e lê os marcados: nenhum, por padrão (um
porteiro configurado antes da 2026.12.8 continua lendo a tela touch). Marcar o
da tela touch a traz para o Home Assistant, com as entidades dela; desmarcado, o
porteiro deixa de lê-la.

Enquanto ninguém a usa, a tela mostra uma das fotos JPG que o porteiro guarda (no
máximo 5 num DS-KD8003). **Picture shown** (um select) escolhe qual delas;
**Picture shown** (uma imagem) a mostra no Home Assistant, quando foi o Home
Assistant que a adicionou: o porteiro nunca devolve as fotos dele. Enquanto a
tela mostra uma foto adicionada pela página web do porteiro, a imagem fica
indisponível: adicione essa foto pelo Home Assistant (`add_screen_picture`) para
vê-la. **Text** e
**Show text** são o texto sobre as fotos (no máximo 64 caracteres).

Duas ações adicionam e removem as fotos:

| Ação | Campo | O que faz |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.add_screen_picture` | `config_entry_id` | O porteiro |
| | `file` | A foto: um arquivo numa pasta que o Home Assistant pode ler (`allowlist_external_dirs`, que inclui `/config/www`) |
| | `name` (opcional) | O nome dela, em letras e números; por padrão, o nome do arquivo |
| | `show` (opcional) | Mostrá-la na hora (`true` por padrão) |
| `hikvision_virtual_indoor_station.remove_screen_picture` | `config_entry_id` | O porteiro |
| | `picture` | O nome dela, como **Picture shown** lista (`welcome.jpg`) |

Antes, a foto é ajustada à tela: girada como foi tirada, reduzida para caber na
janela dela (600 × 1024 num DS-KD8003) e salva como um JPG pequeno o bastante
para o porteiro (1 MB). Por exemplo, uma foto de Natal em dezembro:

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

## Caixa postal

Quando ninguém atende, o Home Assistant pode atender: depois de um atraso ele
atende o toque, diz uma saudação com uma entidade de texto para fala (TTS), toca
um bipe e grava o que o visitante diz, depois desliga. Vem desligada; ligue-a
nas opções do porteiro (**Configurar → Caixa postal**):

| Opção | O que faz |
| --- | --- |
| Caixa postal | Ligada ou desligada (desligada por padrão) |
| Atender depois de | Segundos que o porteiro toca antes de o Home Assistant atender, de 5 a 118 (30 por padrão). Deve ficar abaixo da **duração do toque SIP** do porteiro (de 30 a 120 s num DS-KD8003), depois da qual a porta desiste: as opções recusam um atraso maior, e se a duração do toque for encurtada depois, a caixa postal atende 2 s antes do fim (o log diz isso) |
| Voz da saudação | A entidade TTS que diz a saudação (Home Assistant Cloud, Piper, Google Translate...) |
| Saudação | O que o visitante ouve antes do bipe. Vazia: só o bipe |

O recado, de no máximo 30 segundos, é um WAV na mídia do Home Assistant
(**Mídia** > **My media** > `hikvision_virtual_indoor_station` > `voicemail`,
com o nome de quando foi gravado), guardado por 8 semanas e
depois apagado. A campainha o informa com o evento `voicemail`, cujo `recording`
é o id da fonte de mídia do recado (`media-source://media_source/local/...`,
que um media player toca); os celulares recebem uma notificação que abre a
mídia. Enquanto a caixa postal segura a chamada, o sensor Call fica em
`voicemail`, e a visita é contada como um recado deixado (um visitante que vai
embora antes do bipe é uma chamada perdida).

O Home Assistant precisa poder escrever na pasta de mídia dele. Num contêiner
(Docker) essa pasta é `/media` por padrão: monte nela uma pasta do host em que o
usuário com que o Home Assistant roda possa escrever (o `PUID` dele na imagem da
LinuxServer); sem isso, os recados são recusados, ou se perdem com o contêiner:

```yaml
services:
  homeassistant:
    volumes:
      - ./media:/media
```

Sem montar, o `media_dirs` do `configuration.yaml` pode apontar para uma pasta
da configuração (`local: /config/media`).

Quando o recado não pode ser gravado, o log diz por quê, e ele se perde.

Atender de um card enquanto isso (Atender, ou Falar depois de
entrar) assume a chamada: a saudação ou a gravação para, e nada é guardado. Uma
chamada atendida, recusada ou encerrada antes do atraso fica como está.

> [!IMPORTANT]
> Gravar visitantes pode exigir o consentimento deles, ou ao menos um aviso na
> porta, onde você mora (leis de privacidade e de proteção de dados, como a LGPD
> no Brasil ou o GDPR na União Europeia). Você é responsável por usá-la dentro da
> lei: diga na saudação que o recado é gravado, e confira as regras locais antes
> de ligá-la. Por isso ela vem desligada.

## Tom de chamada

Enquanto o porteiro chama, o visitante ouve o tom de chamada dele. Duas ações o
mudam:

| Ação | Campo | O que faz |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.set_ringback_tone` | `config_entry_id` | O porteiro |
| | `file` | O som (MP3, WAV, OGG...): um arquivo numa pasta que o Home Assistant pode ler (`allowlist_external_dirs`, que inclui `/config/www`) |
| | `name` (opcional) | O nome dele, em letras, números, `-` e `_`; por padrão, o nome do arquivo |
| `hikvision_virtual_indoor_station.remove_ringback_tone` | `config_entry_id` | O porteiro, que volta a chamar com o tom dele |

Antes, o som vira o WAV que o porteiro aceita: mono, 8 kHz, cortado no tamanho
dele (800 KiB num DS-KD8003, uns 50 segundos). Um porteiro que não aceita tom de
chamada recusa a ação.

## Remoção

**Configurações → Dispositivos e serviços → Hikvision Virtual Indoor Station**:
**Excluir**, nos três pontinhos do porteiro, remove o porteiro com o dispositivo
e as entidades dele. Depois aponte a linha VoIP do porteiro para outro lugar (ou
desligue-a) e desinstale a integração pelo Marketplace. Um aplicativo móvel
sozinho é removido com **Excluir** nos três pontinhos da linha dele, debaixo do
porteiro. As visitas e o movimento de um porteiro são esquecidos junto com ele,
e as cópias das fotos adicionadas à tela touch dele.

## Como os dados são atualizados

Como cada parte do porteiro chega ao Home Assistant:

```text
                              Porteiro
   ┌───────────────────────┬──────────────┬────────────────────────┐
   │ SIP  UDP 5060         │ RTSP 554     │ ISAPI HTTP 80          │
   │ (o porteiro liga)     │ (HA pede)    │ (HA pede)              │
   ▼                       ▼              ▼                        │
┌─────────────── Home Assistant (integração) ───────────────────┐  │
│ sip.py CallServer       live.py (LiveHub)                     │  │
│  ├ toque/atender/BYE     └ H.264 + G.711 ─► card (WebCodecs)  │  │
│  ├ áudio da chamada (RTP) ─► card (door-sound.js)             │  │
│  └ station.py ─► sensor Call, evento Doorbell, celulares,     │  │
│                  caixa postal, visitas (VisitLog)             │  │
│                                                               │  │
│ GET /ISAPI/Event/notification/alertStream ◄───────────────────┼──┤
│  (uma conexão sempre aberta: o porteiro escreve um frame      │  │
│   VMD "active" a cada poucos segundos enquanto vê movimento)  │  │
│   └ EventMonitor ─► Motion (on; off quando os frames param)   │  │
│                       └ MotionLog: conta cada "on" por 15 min │  │
│                         ─► Motion events / por hora           │  │
│                                                               │  │
│ Leituras (ISAPI GET):                                         │  │
│   HealthCoordinator    1 min  saídas, CPU, sessões ◄──────────┼──┤
│   SettingsCoordinator  5 min  configurações, entradas, ◄──────┼──┤
│                               portas, relógio, pág. inicial   │  │
│   AccessCoordinator   10 s    acessos ─► evento Access ◄──────┼──┘
└───────────────────────────────────────────────────────────────┘
```

- **As chamadas chegam na hora**: o porteiro liga para o Home Assistant por SIP,
  e o sensor de chamada, o evento da campainha e os cards mudam no mesmo
  instante.
- **O movimento também chega na hora**: o Home Assistant mantém aberto o fluxo
  de alertas do porteiro, e o sensor de movimento fica indisponível enquanto ele
  está fechado.
- **Uma vez por minuto** o porteiro é perguntado o que as saídas dele acionam e
  o quanto ele está carregado (três requisições pequenas): as entidades dele
  ficam indisponíveis enquanto ele não responde. Uma porta cuja saída deixou de
  acionar uma fechadura perde o botão, e o recupera com a fechadura (a entrada
  recarrega).
- **A cada 10 segundos** o log de acesso dele é lido atrás do que aconteceu nas
  portas (uma busca): o porteiro não o envia, e o evento de acessos mostra isso
  dentro desse tempo.
- **A cada 5 minutos** as configurações e as entradas dele são lidas, se cada
  porta está mantida aberta, o relógio dele, o que a página inicial dele mostra, e as fotos e o texto da tela touch: um porteiro transmitindo o vídeo fica com a CPU alta,
  então o que muda pouco é lido com menos frequência. Uma configuração alterada
  pelo Home Assistant é relida na hora.
- **O registro**: o porteiro se registra a cada 10 minutos no máximo, e manda um
  keepalive a cada 20 segundos enquanto está registrado.
- **A câmera** transmite sob demanda; a foto dela é tirada quando um dashboard
  pede.
- **Os celulares** são avisados quando a porta toca, e a notificação é retirada
  quando a chamada é atendida em outro lugar, perdida ou encerrada.
- **As visitas** são contadas quando cada chamada termina, e as das últimas 12
  semanas ficam guardadas no Home Assistant (quando a porta tocou e como a
  chamada terminou, nada sobre quem tocou). Os gráficos são desenhados quando um
  dashboard os mostra.
- **O movimento** é contado cada vez que o sensor de movimento liga, por quarto
  de hora, e o das últimas 12 semanas fica guardado no Home Assistant (quantas
  vezes, nunca uma imagem).

## Limitações conhecidas

- **Um servidor SIP, porta 5060.** A integração não roda ao lado de outro
  servidor SIP na mesma porta, como a integração Voice over IP. Com as chamadas de
  todos os porteiros desligadas, a porta fica livre.
- **Só G.711.** O Opus e o G.722.1 dos porteiros não seguem o padrão.
- **O tempo de conversa do porteiro** encerra a chamada (90 segundos por padrão):
  aumente-o pela entidade **Maximum call duration** dele.
- **Half duplex.** O cancelador de eco do porteiro abaixa a voz do visitante
  enquanto você fala: falem um de cada vez. O card silencia o porteiro enquanto
  você fala; `mute_while_talking: false` o mantém audível, com o risco de eco
  de um alto-falante perto do microfone.
- **Para falar, é preciso HTTPS** no navegador (por causa do microfone).
- **Três botões no Android**: uma notificação só abre a primeira porta com
  fechadura.
- **As notificações precisam do celular online**: elas passam pelo serviço de
  push do app do Home Assistant, que limita quantas um celular recebe por dia.
- **As fotos da tela touch**: o porteiro nunca as devolve, então no Home
  Assistant só se veem as adicionadas por ele. A tela mostra uma de cada vez.

## Solução de problemas

- **Ao adicionar, diz "Config flow could not be loaded: Invalid handler specified".**
  O Home Assistant ainda não carregou a integração: reinicie-o depois de baixá-la
  do Marketplace (e depois de cada atualização), e então adicione. Se ainda disser
  isso, o Home Assistant não conseguiu instalar as bibliotecas dela ou carregá-la:
  em **Configurações → Sistema → Logs**, procure `hikvision_virtual_indoor_station`
  e `aiohikvision`, e anexe essas linhas a uma issue com a versão e o tipo de
  instalação do Home Assistant. O [diagnóstico](#diagnóstico) precisa do porteiro
  configurado, então ainda não existe.
- **O log diz "aiohikvision 0.2.11 is loaded, and this integration needs …".**
  Outra integração instalou a própria versão da aiohikvision, a biblioteca em que
  esta integração se baseia, e o Home Assistant roda todas as integrações num só
  processo Python, com uma versão de cada biblioteca: a carregada primeiro fica
  até ele reiniciar. O Hikvision Bridge 0.9.26 e anteriores exigem a aiohikvision
  0.1.6, e do 0.9.27b1 ao 0.9.29 exigem a 0.2.11 ou anterior: usam a mesma desta
  integração até a 2026.12.15b1, não a das versões seguintes, que exigem a
  aiohikvision 0.3. Atualize aquela integração para uma versão que aceite a desta, ou
  desative as entradas dela, e então reinicie o Home Assistant. Nenhuma versão do
  Hikvision Bridge aceita a aiohikvision 0.3 ainda: até que uma aceite, mantenha esta
  integração na 2026.12.15b1 ou anterior ao lado dele (baixe-a de novo nessa versão
  pelo Marketplace, em Redownload), ou desative uma das duas.
- **Um card mostra um erro de configuração depois de uma atualização ou
  reinício.** A página abriu enquanto o Home Assistant iniciava, antes de a
  integração oferecer o card, e uma página só carrega os cards das integrações ao
  abrir: recarregue-a (no app do Home Assistant, puxe o painel para baixo).
- **O botão não toca.** As chamadas dele precisam estar ligadas nas opções
  (**Configurar → Chamada**). Depois veja o sensor **VoIP**. Desligado: a linha
  VoIP não aponta para o Home Assistant (veja Configuração), ou a porta 5060 está
  bloqueada entre eles. Um reparo aponta a linha para o Home Assistant, ou diz
  que ela já aponta.
- **Um reparo diz que o porteiro parece chegar ao Home Assistant por outro
  endereço.** O Home Assistant só ouve um porteiro pelo endereço dele, o da
  configuração, e ignora SIP de qualquer outro. Quando eles estão em redes
  diferentes (sub-redes, VLANs), um roteador entre eles pode mudar o endereço do
  porteiro (NAT, mascaramento): o SIP dele chega então pelo endereço do roteador
  e é ignorado, enquanto o vídeo e as configurações, que o Home Assistant pede,
  continuam funcionando. Faça o roteador passar o tráfego entre as duas redes sem
  mudar o endereço do porteiro, e deixe passar o UDP do porteiro para o Home
  Assistant: a porta 5060 e as portas que cada chamada escolhe. Com o log de
  depuração ligado, cada datagrama ignorado aparece com o endereço dele
  (`Dropped … not a door station`). Na máquina que hospeda o Home Assistant (um
  host Proxmox, por exemplo), `tcpdump -ni <a interface dele> udp port 5060`
  mostra se o SIP do porteiro chega, e de qual endereço.
- **A configuração é tentada de novo, dizendo que a porta 5060 está ocupada.**
  Outro servidor SIP escuta nela: pare-o, ou pare a integração Voice over IP.
- **O porteiro apita três vezes e não mostra nada.** Nenhum servidor SIP
  respondeu: o Home Assistant estava desligado ou inacessível.
- **Sem som na porta, ou com som picotado.** Deixe o áudio SIP do porteiro só em
  G.711.
- **A chamada cai sozinha depois de 90 segundos.** É o tempo de conversa do
  porteiro: aumente-o pela entidade **Maximum call duration** dele.
- **A porta 2 não tem o botão Open door.** A saída dela aciona uma campainha ou
  nada (veja o sensor **Output** dela): mude para Electric Lock na página web do
  porteiro (Access Control → I/O Settings), e o botão volta.
- **Acessos diz Não fechada depois de cada abertura.** A entrada do contato da
  porta (entrada 1) está ligada sem um sensor nela, então o porteiro nunca vê a
  porta fechar: ligue um sensor, ou desligue a entrada na página web dele.
- **Um celular não toca.** Permita as notificações do app do Home Assistant nele,
  e veja se ele não está em **Não perturbe** para este porteiro. O app dele
  precisa estar conectado: aí o Home Assistant tem a ação de notificação dele
  (`notify.mobile_app_<nome dele>`).
- **O vídeo demora a começar.** Ligue **Pré-carregar o fluxo da câmera** nas
  configurações da câmera do porteiro: o fluxo dela fica sempre pronto (ele
  mantém um fluxo do porteiro aberto). Ou diminua o **I-frame interval** do fluxo
  (ative-o antes; 60 quadros, 2 segundos, num DS-KD8003): quem assiste espera a
  próxima imagem inteira, e um intervalo menor gasta mais banda.
- **As fotos nos celulares mostram o nome do porteiro.** A câmera dele escreve o
  nome sobre a imagem: desligue **Name on video** (ative-o antes).
- **Um reparo diz que o relógio do porteiro está errado.** O porteiro marca com
  ele o registro de acesso, as fotos e a data sobre o vídeo: na página web dele,
  faça-o acertar por NTP com um servidor de hora que ele alcance, no seu fuso
  horário. O sensor **Clock offset** (ative-o antes) acompanha a diferença.
- **Um reparo diz que o porteiro chama o Home Assistant com atraso.** O botão dele
  chama os destinos por prioridade (a **Call Priority** dele), e a linha VoIP não
  está na primeira: o Home Assistant só toca depois que os destinos antes dela
  ficaram sem resposta (60 segundos por padrão). A correção do reparo põe a linha
  VoIP na primeira prioridade; os destinos que já estão lá tocam junto com ela.
- **O vídeo atrasa ou trava.** Veja **Video sessions** e **CPU usage**: cada
  cliente que transmite o porteiro (o Home Assistant, um gravador, o app
  Hik-Connect) pesa nele, e com a CPU perto de 90% o vídeo fica lento (o **CPU
  usage** vem desativado: ative-o para acompanhar, veja a tabela abaixo). Transmita
  de menos lugares, ou toque a câmera **Fluxo secundário** (ative-a antes): uma
  imagem menor, mais leve para o porteiro e para o celular.
- **Para ver o que o card faz.** Abra o console do navegador (no computador, F12;
  no celular, pela depuração remota) e filtre por `hikvision-indoor-station`. O
  card conta ali, uma linha por mudança: como toca o vídeo e por quê (WebCodecs
  ou o player do Home Assistant, e qual player: WebRTC, HLS), quanto a primeira
  imagem demorou, o codec e o tamanho, por que o WebCodecs falhou, quando o
  navegador segura o som ou o toque até um toque na tela, os estados da chamada
  e a fala. Sem endereços: pode colar numa issue. No app do Home Assistant, cujo
  console fica fora de alcance, as mesmas linhas vão para o log do Home Assistant
  enquanto os logs de depuração estiverem ligados (veja abaixo).

Antes de abrir uma issue, ative os logs de depuração (**Configurações →
Dispositivos e serviços → Hikvision Virtual Indoor Station → Habilitar registro de
depuração**), recarregue a integração, repita o que falha e desative-os: o Home
Assistant baixa o log. Ele é curto e diz uma vez o que uma correção precisa: como o
porteiro foi reconhecido (modelo, firmware, o que ele sabe fazer, os comportamentos
definidos para o modelo dele), o que foi montado (portas, entradas, saídas,
alto-falante, câmeras, SIP), os streams e cada requisição que falha. Anexe-o com o
[diagnóstico](#diagnóstico): ele traz o relatório do porteiro, lido sem mudar nada
e sem endereços, nomes nem a conta.

## Diagnóstico

O diagnóstico é um arquivo que diz o que um porteiro é, como foi configurado e o
que ele responde: a primeira coisa de que uma issue sobre ele precisa. Para
baixá-lo:

1. **Configurações → Dispositivos e serviços → Hikvision Virtual Indoor Station**.
2. Nos três pontinhos (⋮) da linha do porteiro, **Baixar diagnóstico**. A página
   do dispositivo dele tem o mesmo, nos três pontinhos das informações do
   dispositivo.

O Home Assistant salva um arquivo JSON. Quando algo falha, ligue antes os logs de
depuração: **Habilitar registro de depuração** no mesmo menu, recarregue a
integração, repita o que falha, baixe o diagnóstico, e então **Desabilitar
registro de depuração**: o Home Assistant baixa o log. Anexe os dois.

O que ele traz:

- A versão da integração, e a entrada: a porta, mas não o endereço, a conta, a
  senha, que são mascarados. As opções, sem a saudação da caixa postal (ela pode
  citar a família).
- O porteiro: modelo, firmware, hardware e tipo de dispositivo; as portas, o
  alto-falante, a porta RTSP e os streams (codec, tamanho, taxa de quadros,
  bitrate, som); o registro SIP (se está registrado, o user agent, quando
  expira); quantos datagramas SIP vieram de outros endereços e foram ignorados,
  e quantos keepalives chegaram (contagens, nunca de onde); a última chamada (o estado, como terminou, os horários e o token, sem
  o Call-ID SIP, quem chamou nem quem foi chamado) e os pacotes do som dela; a
  carga (CPU, sessões de vídeo), as entradas e os valores das configurações, sem os nomes das portas.
- Os celulares: se cada um está em não perturbe, pode abrir a porta e tem uma
  ação de notificação; não quem eles são.
- Quantas visitas e detecções de movimento estão guardadas, nunca quando.
- O relatório do porteiro, feito pela aiohikvision: os documentos que ele
  responde por ISAPI, lidos só com GET (o que ele é, as capacidades, streams,
  entradas e saídas, eventos, interfone e controle de acesso), inteiros, com o
  que a biblioteca entende deles (os comportamentos definidos para o modelo e o
  firmware dele, o que ela não reconheceu, as requisições que falharam). Eles são
  anonimizados: os endereços IPv4 dele são trocados por endereços das faixas de
  documentação (192.0.2.x, o mesmo em todo lugar onde aparece); a conta, os
  números de série, os endereços MAC, os IDs do dispositivo, UUIDs, endereços
  IPv6, tokens, chaves e senhas são mascarados, e também os nomes que as pessoas
  dão (o dispositivo, os canais, portas, entradas e saídas, o nome do host, a
  rede Wi-Fi, o local e o contato). O relatório nunca lê os usuários, cartões,
  rostos, fotos, log de acesso, certificados, Wi-Fi, interfaces de rede nem os
  hosts de notificação dele.

Os valores mascarados aparecem como `**REDACTED**`. O arquivo é feito para ser
anexado a uma issue do jeito que está, mas dê uma olhada antes: um valor que você
prefira guardar pode ainda estar em algum lugar. Anexe-o a uma issue no
[rastreador de issues](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues),
com o que você fez, o que esperava e o que aconteceu.

## Dispositivos suportados

Porteiros eletrônicos Hikvision com SIP padrão (uma linha VoIP) no firmware.

| Modelo | Firmware | Situação |
| --- | --- | --- |
| DS-KD8003-IME1(B) | V3.7.3 | Testado: chamadas, conversa, portas, vídeo, ajustes |
| DS-KV6113-WPE1(C) | V2.2.65 | Relatado por um usuário: chamadas, caixa postal, vídeo, ajustes |
| Outros modelos da série DS-KD8003 | V3.7.1 build250709 ou mais novo | Suportado, ainda não testado |
| Outros porteiros DS-KD e DS-KV com linha VoIP | Com SIP padrão | Deve funcionar, ainda não testado |
| Módulo de tela touch DS-KD-TDM (num DS-KD8003) | V1.0.3 | Testado: configurações, fotos, texto |

Firmwares mais antigos da série DS-KD8003 só têm as chamadas próprias da Hikvision
(P2P), que a integração não fala. Testou em outro modelo? Por favor,
[abra uma issue](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues)
com o modelo e o firmware, tendo funcionado ou não, e ele entra na tabela.

## Entidades

| Entidade | O que faz |
| --- | --- |
| Fluxo principal (câmera) | A imagem e o som da porta (RTSP), e as fotos |
| Fluxo secundário (câmera, desativada por padrão) | O mesmo, mais leve de tocar (720p num DS-KD8003); uma câmera para cada outro fluxo do porteiro |
| Doorbell (evento) | `ring`, `answered`, `rejected`, `missed`, `ended`, com o id da chamada; `voicemail`, com o recado (`recording`) |
| Call (sensor) | `idle`, `ringing`, `answered`, `voicemail` |
| VoIP (diagnóstico) | Ligado enquanto o porteiro consegue chamar o Home Assistant |
| Motion (sensor binário) | Ligado enquanto a câmera do porteiro vê movimento; só quando o porteiro avisa o movimento |
| Open door (botão) | Um por porta cuja saída aciona uma fechadura, com o nome da porta quando a página web do porteiro dá um a ela (**Open Gate**), senão numerado quando o porteiro tem mais de uma porta; uma porta cuja saída toca uma campainha, ou não aciona nada, não tem |
| Hold door open (interruptor, desativado por padrão; um por porta com fechadura, numerado quando há mais de uma) | Mantém a porta aberta: a fechadura dela fica aberta até o interruptor ser desligado; só quando o controle remoto do porteiro faz isso |
| Access (evento) | O que o log de acesso do porteiro diz, com a porta: `card`, `password`, `exit_button`, `remote`, `indoor_station` (como uma porta abriu), `held_open`, `forced_open`, `not_closed`, `open_too_long`, `tamper`; quem estava com o cartão fica de fora |
| Output (diagnóstico) | O que uma saída configurável aciona: `electric_lock`, `doorbell`, `disabled` |
| Input (diagnóstico) | Para que serve uma entrada configurável: `door_contact`, `exit_button`, `disabled` |
| CPU usage, Video sessions (diagnóstico) | O quanto o porteiro está carregado: a CPU, e quantos clientes transmitem o vídeo dele. O CPU usage vem desativado: cada leitura da CPU (a cada minuto enquanto ele estiver ativo) grava uma entrada no registro de acessos do porteiro, que guarda só as últimas e perderia as de verdade |
| Visits, Answered visits, Visits with a message, Missed visits, Rejected visits (sensores) | Quantas visitas chegaram, e quantas terminaram de cada jeito (atendida, um recado deixado, perdida, recusada): contadores cujas estatísticas dão as visitas de cada dia, semana ou mês; os quatro jeitos somam todas as visitas |
| Visits this hour, Visits today (sensores) | Quantas visitas tocaram desde o início da hora, e do dia (no fuso horário do Home Assistant); uma visita conta quando a chamada termina, na hora em que tocou |
| Visits by hour (imagem) | Um gráfico: quando a porta toca (24 horas), no período das opções (as últimas 4 semanas, por padrão); verde atendida, azul recado deixado, âmbar perdida, vermelho recusada |
| Motion events (sensor) | Quantas vezes a câmera viu um movimento começar: um contador cujas estatísticas dão o movimento de cada dia, semana ou mês; só quando o porteiro avisa o movimento |
| Motion this hour, Motion today (sensores) | Quantas vezes a câmera viu um movimento começar desde o início da hora, e do dia (no fuso horário do Home Assistant); só quando o porteiro avisa o movimento |
| Motion by hour (imagem) | Um gráfico: quando a câmera vê movimento (24 horas, com o movimento de cada período do dia), no período das opções (as últimas 4 semanas, por padrão); só quando o porteiro avisa o movimento |
| Answer, Hang up, Reject (botões) | Agem na chamada atual |
| Reiniciar (botão, configuração, desativado por padrão) | Reinicia o porteiro: ele fica fora do ar por um ou dois minutos, e uma chamada em andamento termina. O nome vem do Home Assistant, no idioma dele |
| Microphone volume, Speaker volume, Call volume (configuração) | Os volumes do porteiro |
| Door open time (configuração) | Quanto tempo uma porta fica aberta, em segundos; uma por porta |
| Door name (configuração) | O nome de uma porta, como a página web do porteiro o define (1 a 32 caracteres num DS-KD8003); uma por porta. Um nome novo, aqui ou na página web, dá nome ao botão **Open door** da porta, à chave dela no card e às notificações dos celulares: a integração recarrega para pegá-lo |
| Maximum call duration (configuração) | Quanto dura uma chamada atendida até o porteiro desligar, em segundos (de 90 a 1800 num DS-KD8003) |
| Motion detection, Motion sensitivity (configuração) | Se a câmera do porteiro detecta movimento, e com que sensibilidade (de 1 a 6 num DS-KD8003) |
| Button backlight (configuração) | Quando os botões de chamada acendem: `on`, `off`, `auto` ou `custom` (o horário definido na página web do porteiro) |
| Call button number (configuração, desativada por padrão; uma por botão, numeradas quando há vários) | O apartamento que o botão de chamada chama (de 1 a 9999 num DS-KD8003), que leva a um monitor interno ou ao número SIP que toca no Home Assistant: só mude junto com o Number Settings |
| SIP ring duration (configuração) | Quanto tempo uma chamada toca no Home Assistant até ser perdida: o Ring Duration da prioridade de chamada da linha SIP dele, em segundos (de 30 a 120 num DS-KD8003) |
| Maximum ring duration, Maximum message duration (configuração, desativadas por padrão) | Quanto tempo o porteiro chama um monitor interno, e a mensagem mais longa que um visitante deixa; uma chamada para o Home Assistant toca pelo SIP ring duration |
| Voice prompt when a door opens, Door voice prompt (configuração) | Se o porteiro fala quando uma porta abre, e o quê: `long`, `short`, `doorisopen` |
| Day/night mode, Brightness, Contrast, Saturation, Sharpness, WDR (configuração) | A imagem da câmera |
| Brightness, Theme, Home page, Key tone (tela touch, configuração) | As configurações da tela touch |
| Picture shown (tela touch, select e imagem) | A foto que a tela mostra em repouso: escolha-a, e veja-a quando o Home Assistant a adicionou |
| Text, Show text (tela touch, configuração) | O texto sobre as fotos, e se ele aparece |
| Date on video, Name on video (configuração, desativados por padrão) | Se a câmera do porteiro escreve a data e o nome dele sobre o vídeo e as fotos |
| Codec de vídeo, Resolução, Taxa de quadros, Controle de bitrate, Qualidade de vídeo, Bitrate máximo, Codec de áudio do fluxo principal e do fluxo secundário (configuração) | O vídeo e o som de cada fluxo, entre as opções que o porteiro oferece: H.264, MJPEG ou H.265; o tamanho da imagem; as imagens por segundo; um bitrate variável (numa qualidade, até o seu máximo) ou constante; em kbit/s; G.711 µ-law ou A-law. O card decodifica H.264 (e H.265 onde o navegador decodifica) |
| Main stream I-frame interval, Sub stream I-frame interval (configuração, desativados por padrão) | De quanto em quanto tempo um fluxo manda uma imagem inteira, em quadros (de 1 a 400 num DS-KD8003): quem assiste espera a próxima |
| Clock offset (diagnóstico, desativado por padrão) | Quantos segundos o relógio do porteiro está adiantado em relação ao do Home Assistant (negativo: atrasado) |
| Persons, Cards, Fingerprints, Access log entries (diagnóstico) | O que o porteiro guarda, como a página inicial da página web dele mostra (Device Capacity): contadores cujas estatísticas dão o histórico |
| Person capacity, Card capacity, Fingerprint capacity, Access log capacity (diagnóstico) | Quantos ele consegue guardar (2000 pessoas, 6000 cartões, 1000 digitais e 1000 registros de acesso num DS-KD8003): um registro de acesso cheio sobrescreve os mais antigos |
| Wired network, Hik-Connect (diagnóstico) | O Network Status dele: se a rede cabeada está conectada, e se ele está online no Hik-Connect (desligado quando não está ativado) |
| Conexão de eventos (diagnóstico) | Ligado enquanto o fluxo de alertas do porteiro está aberto, de onde vem o movimento: desligado, o movimento fica desconhecido até o fluxo abrir de novo sozinho. Só com o sensor de movimento |
| Linked door stations online / offline, Linked indoor stations online / offline (diagnóstico) | Quantos dispositivos estão vinculados a ele, como a lista Device da página web dele mostra |
| Model, Serial number, Firmware (diagnóstico) | O que o porteiro é, como entidades que um card pode mostrar; lidos quando ele é configurado |

As configurações aparecem quando o porteiro as oferece, com as faixas e as
opções dele. Também há Day/night sensitivity, WDR level, Backlight compensation,
a área dela e Power line frequency, desativadas por padrão.

Os nomes das entidades seguem o idioma do Home Assistant.

## Exemplos de automação

Uma notificação quando alguém toca (cada evento muda o estado da campainha, até
dois toques seguidos):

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
      title: Tem alguém na porta
      message: "{{ now().strftime('%H:%M') }}"
```

Recusar as chamadas quando não houver ninguém em casa:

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

## Como contribuir

Veja o [AGENTS.md](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/AGENTS.md)
(em inglês): como a integração é organizada, as verificações e as convenções. O
protocolo fica no [aiohikvision](https://github.com/webysther/aio-hikvision).

## Projetos relacionados

Esta integração é um dos muitos projetos que levam aparelhos Hikvision ao Home
Assistant, feitos por gente que compartilha o que constrói. Alguns combinam bem
com ela: a Hikvision Bridge para suas câmeras e gravadores, instalada lado a lado,
e o MD Home para um monitor interno Hikvision na parede. Outros seguem um caminho
diferente, e um deles pode servir melhor para a sua casa. Dê uma olhada!

- [Hikvision Bridge](https://github.com/yannik2480/hikvision_bridge): câmeras,
  gravadores e porteiros por ISAPI local (eventos, transmissões ao vivo,
  gravações, portas). O código ISAPI do
  [aiohikvision](https://github.com/webysther/aio-hikvision) vem dela.
- [MD Home](https://github.com/kolczan07/MD-HomeAssistant): um app Android que
  transforma o monitor interno DS-KH9510-WTE1(B) da Hikvision num painel do Home
  Assistant. Ele toca, mostra a porta, fala e abre por meio desta integração, ao
  lado das luzes, do aquecimento e da música.
- [Hikvision-Addons](https://github.com/pergolafabio/Hikvision-Addons): um add-on
  feito sobre o SDK da Hikvision que expõe a campainha por MQTT, para atender,
  recusar e desligar chamadas e abrir as portas.
- [SIP Indoor Station](https://github.com/arturzx/sip-indoor-station): um
  servidor SIP e uma ponte de áudio WebRTC para porteiros SIP, com a
  [integração](https://github.com/arturzx/sip-indoor-station-integration), o
  [card](https://github.com/arturzx/sip-indoor-station-card) e o
  [add-on](https://github.com/arturzx/hass-addons) em repositórios separados.
- [Hikvision Doorbell Integration](https://github.com/acardace/hikvision-doorbell-integration):
  áudio bidirecional por WebRTC sobre ISAPI, com o
  [servidor](https://github.com/acardace/hikvision-doorbell-server) dela.
- [Hikvision Intercom](https://github.com/schmidt-gabriel/hikvision-intercom-hass-integration):
  detecção da campainha e portas por ISAPI.
- [Hikvision Intercom (2 fios)](https://github.com/TimLuist1/hikvision-intercom):
  interfones de 2 fios pelo SDK da Hikvision.
- [Hik-Connect](https://github.com/tomasbedrich/home-assistant-hikconnect):
  campainhas inteligentes pela nuvem Hik-Connect, feita sobre o
  [hikconnect](https://github.com/tomasbedrich/hikconnect).
- [Intercom HomeKit](https://github.com/DmytryS/intercom-homekit): um add-on que
  transforma o porteiro numa campainha com vídeo do Apple HomeKit.

Câmeras e gravadores:

- [Hikvision](https://www.home-assistant.io/integrations/hikvision/), a
  integração que vem com o Home Assistant, feita sobre o
  [pyHik](https://github.com/mezz64/pyHik).
- [Hikvision NVR / IP cameras](https://github.com/maciej-or/hikvision_next)
  (`hikvision_next`): sem manutenção, migre para a [Hikvision
  Bridge](https://github.com/yannik2480/hikvision_bridge).
- [homeassistant_hikvision](https://github.com/corvis/homeassistant_hikvision):
  o fluxo de alertas como sensores binários.
- [`hikvisioncam`](https://www.home-assistant.io/integrations/hikvisioncam/), a
  integração antiga de câmeras do Home Assistant, feita sobre o
  [hikvision](https://github.com/fbradyirl/hikvision).

Centrais de alarme:

- [hikaxpro](https://github.com/petrleocompel/hikaxpro): uma biblioteca para a
  central de alarme AX PRO.

## Licença

O código está sob a
[Licença MIT](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE).

Hikvision e Home Assistant são marcas dos seus donos, citadas aqui só para
identificá-las, sem sugerir o apoio delas; este projeto não tem vínculo com a
Hikvision. O ícone da integração é arte original.
