# Sektor C

![Fahrt über die Salzstraße](media/screenshots/01_fahrt_salzstrasse.jpg)

Sektor C ist ein Open-World-Actionspiel in einem dystopischen, abgeriegelten Chemnitz der Gegenwart, das bis ins Leipziger Umland reicht – im Noir-Stil von The Saboteur.

## Setting und Handlung

Laut Game-Design-Dokument spielt Sektor C in einem düsteren, fiktiven Chemnitz von heute bis ins Leipziger Umland. Der Stil verbindet The Saboteur (Schwarz-Weiß-Noir mit Farbrückkehr) mit Überwachungselementen aus George Orwells 1984: Kontrollierte Sektoren liegen in düsterem Schwarz-Weiß mit grellen roten Scanner- und Bildschirm-Akzenten, und jeder gekappte Überwachungsknoten holt echte Farbe, Musik und Leben zurück. Protagonist ist Stephan Richter, ehemaliger Infrastruktur-Techniker der Stadtwerke; nach einer falschen Meldung im System verschwindet seine Schwester Maren, und er taucht beim Widerstand unter. Die Handlung führt von der Sabotage im abgeriegelten Chemnitz über die Überlandfahrt und den Raum Leipzig bis zur Abschaltung der Überwachungszentrale, damit die Stadt wieder in Farbe erstrahlt.

Das Spiel wird mit **Grok** produziert (KI-gestützte Entwicklung über Grok Bot und Grok Build) und mit **Unreal Engine 5.9**.

## Inhalt des Repositories

- `Source/` – C++-Spielmodul inklusive Gameplay-Code sowie Build- und Target-Dateien
- `Config/` – Unreal-Engine-Konfigurationsdateien (`.ini`)
- `Scripts/` – Hilfsskripte für den Editor (Python und PowerShell)
- `SektorC.uproject` – Unreal-Projektdatei
- `PLUGINS_LIST.txt` – Liste der `.uplugin`-Dateien aus dem lokalen `Plugins/`-Ordner
- `docs/` – dreisprachiges Spielkonzept mit Index, Texten und Bildern
  - [Konzept-Index](docs/README.md)
  - Deutsch: [Game-Design-Dokument](docs/de/01_Game_Design_Document.md), [Weltatlas](docs/de/02_Weltatlas.md), [Satellitenkarte](docs/de/03_Satellitenkarte.md), [Fuhrpark](docs/de/04_Fuhrpark.md), [Waffen & Technik](docs/de/05_Waffen_Technik.md), [NPCs, Gegner & Roboter](docs/de/06_NPCs_Gegner_Roboter.md)
  - Português: [Documento de Design](docs/pt/01_Game_Design_Document.md), [Atlas](docs/pt/02_Weltatlas.md), [Mapa de satélite](docs/pt/03_Satellitenkarte.md), [Frota](docs/pt/04_Fuhrpark.md), [Armas e tecnologia](docs/pt/05_Waffen_Technik.md), [NPCs, inimigos e robôs](docs/pt/06_NPCs_Gegner_Roboter.md)
  - English: [Game Design Document](docs/en/01_Game_Design_Document.md), [World atlas](docs/en/02_Weltatlas.md), [Satellite map](docs/en/03_Satellitenkarte.md), [Fleet](docs/en/04_Fuhrpark.md), [Weapons & tech](docs/en/05_Waffen_Technik.md), [NPCs, enemies & robots](docs/en/06_NPCs_Gegner_Roboter.md)

## Screenshots

In-Engine-Screenshots aus Unreal Engine 5.9 liegen in [`media/screenshots/`](media/screenshots/).

## Nicht im Repository

`Content/` (Assets) und `Plugins/` sind absichtlich nicht in diesem Repository enthalten.

## English

Sektor C is an open-world action game set in a dystopian, locked-down present-day Chemnitz that extends into the Leipzig region, in the noir style of The Saboteur. The Game Design Document describes a dark, fictional present-day Chemnitz: controlled sectors stay in black and white until surveillance nodes are cut and color returns. The protagonist is Stephan Richter, a former municipal infrastructure technician whose sister Maren disappears after a false report in the system. The game is produced with Grok (AI-assisted development via Grok Bot and Grok Build) and Unreal Engine 5.9. Concept documents: [index](docs/README.md), [English Game Design Document](docs/en/01_Game_Design_Document.md).

## Português

Sektor C é um jogo de ação em mundo aberto ambientado numa Chemnitz atual, distópica e bloqueada, que se estende até a região de Leipzig, no estilo noir de The Saboteur. O documento de design descreve uma Chemnitz atual, sombria e fictícia: os setores controlados ficam em preto e branco até que os nós de vigilância sejam derrubados e a cor volte. O protagonista é Stephan Richter, ex-técnico de infraestrutura urbana, cuja irmã Maren desaparece depois de um registro falso no sistema. O jogo é produzido com Grok (desenvolvimento assistido por IA via Grok Bot e Grok Build) e Unreal Engine 5.9. Documentos de conceito: [índice](docs/README.md), [Documento de Design em português](docs/pt/01_Game_Design_Document.md).
