# Sektor C – Game-Design-Dokument

Lebendes Konzept für dein Open-World-Spiel in Unreal Engine: ein düsteres, fiktives Chemnitz und Leipziger Umland von heute im Noir-Stil von The Saboteur mit 1984-Überwachungselementen.

**Inhalt**

- [Kernvision](#kernvision)
- [Charaktere & Gegenspieler](#charaktere--gegenspieler)
- [Verbotene Liebesstory (1984-Dynamik)](#verbotene-liebesstory-1984-dynamik)
- [Story-Verlauf in 5 Akten](#story-verlauf-in-5-akten)
- [Hauptmissionen (M01–M16)](#hauptmissionen-m01m16)
- [Nebenmissionen & Freeplay](#nebenmissionen--freeplay)
- [Entwicklungs- & Fähigkeitssystem](#entwicklungs---fähigkeitssystem)
- [Fuhrpark & Fahrzeuge](#fuhrpark--fahrzeuge)
- [Begleitseiten](#begleitseiten)
- [Hauptunterkunft & Unterschlüpfe](#hauptunterkunft--unterschlüpfe)
- [Spielkarte](#interaktive-spielkarte-von-sektor-c)
- [Fahndungssystem (Sektor-Alarm 1–5)](#fahndungssystem-sektor-alarm-15)
- [Spielmechaniken & Atmosphäre](#spielmechaniken--atmosphäre)
- [Unreal-Engine-Umsetzung](#unreal-engine-umsetzung)
- [Projektstatus & nächste Schritte](#projektstatus--nächste-schritte)

## Kernvision

| Merkmal | Inhalt |
| --- | --- |
| **Arbeitstitel** | Sektor C |
| **Genre** | Open-World Action-Adventure (Laufen, Fahren, Klettern, Sabotage) |
| **Setting** | Düsteres, fiktives Chemnitz von heute bis ins Leipziger Umland |
| **Stil & Vorbilder** | The Saboteur (Schwarz-Weiß-Noir mit Farbrückkehr) trifft George Orwells 1984 |
| **Engine** | Unreal Engine (mit echten 3D-Stadt- und Geodaten als Basis) |
| **Protagonist** | Stephan, ehemaliger Techniker für städtische Infrastruktur |
| **Währung** | Digitaler Euro (programmierbare Apparat-Kontrolle & Social Score) vs. Bitcoin (Freiheitswährung im Untergrund) |
| **Ziel-Spielzeit** | Ca. 11–13 Std. Hauptstory, 20–25 Std. mit Nebenmissionen, 35–40+ Std. für 100 % |

> **Leitmotiv**
>
> Kontrollierte Sektoren liegen in düsterem Schwarz-Weiß mit grellen roten Scanner- und Bildschirm-Akzenten. Jeder gekappte Überwachungsknoten holt echte Farbe, Musik und Leben zurück in die Welt – sichtbar bis hinauf zum bunten Schornstein von Chemnitz.

![Langer tiefroter Stoffbanner des Apparats mit schwarz-weißem Überwachungs-Emblem aus Auge, Sendewellen und Monolith-Säulen](../images/apparat-banner.jpg)

*Fraktions-Emblem: das Apparat-Banner*

Das Zeichen des Apparats: lange, tiefrote Stoffbanner mit dem schwarz-weißen Überwachungs-Emblem – ein wachendes Auge über Sendewellen und brutalistischen Monolith-Säulen. In allen unbefreiten Sektoren hängen sie senkrecht von Fassaden, Plattenbauten, Türmen, Brücken und Monumenten, etwa riesig an der Parteifalte hinter dem Nischel oder links und rechts am Völkerschlachtdenkmal. Sie sind neben den Teleschirmen der grellste Farbakzent der grauen Welt. Wird ein Viertel befreit, fallen die Banner: Sie reißen ab, gehen in Flammen auf oder werden vom Widerstand übermalt – in Connewitz hängen sie schon heute zerfetzt und beschmiert.

## Charaktere & Gegenspieler

*Filtere nach Seite, um den Widerstand und die Führungsspitze des Apparats getrennt zu betrachten.*

![Concept-Art-Thumbnail von Stephan Richter](../images/thumb-lukas.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Protagonist | **Stephan Richter** | Ehemaliger Infrastruktur-Techniker der Stadtwerke. Kennt Strom-, Funk- und Verkehrsnetze in- und auswendig, fährt hervorragend und klettert routiniert über Fassaden. | Chemnitz / Schloßberg – Hauptunterkunft im Dachgeschoss der Salzstraße 37 | Widerstand |

![Concept-Art-Thumbnail von Camila Oliveira](../images/thumb-camila.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Geliebte & Insiderin | **Camila Oliveira** | Brasilianische Mediengestalterin und Übersetzerin, die kurz vor der vollständigen Abriegelung über ein Austauschprogramm nach Chemnitz zog. Durch die Ausreisesperre sitzt sie fest und wurde in die Abteilung Faktenkorrektur der Parteifalte zwangsverpflichtet. Weil sie die graue Kälte des Apparats noch nicht verinnerlicht hat, bringt sie echte Wärme, Musik und Farbe in Stephans Welt. | Parteifalte / Küchwald | Geheimer Kontakt |

![Concept-Art-Thumbnail von Maren Richter](../images/thumb-maren.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Auslöser | **Maren Richter** | Stephans Schwester und Archivarin. Sie sammelte vor der Gleichschaltung echte Berichte über den Apparat und verschwand nach einer angeordneten Faktenkorrektur. | Verschleppt Richtung Leipzig | Vermisst |

![Concept-Art-Thumbnail von Katja Brenner](../images/thumb-katja.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Widerstandsleitung | **Katja Brenner** | Ehemalige Architektin und Kopf der Chemnitzer Gruppe Das Echo. Plant Sabotage-Routen über Hinterhöfe, Dächer und den Küchwald – und misstraut der neu zugezogenen Camila anfangs zutiefst. | Salzstraße 37 (Schloßberg) | Widerstand |

![Concept-Art-Thumbnail von Rico Nowak](../images/thumb-rico.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Mechaniker & Fahrer | **Rico Nowak** | Rauer Schrauber mit Kontakten in die illegale Rennszene. Besorgt Schwarzmarkt-Teile, entchippt die ersten Fluchtwagen und öffnet den Zugang zu den Nachtrennen. | Sonnenberg / Sachsenring | Verbündeter |

![Concept-Art-Thumbnail von Walter Seidel](../images/thumb-walter.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Funker & Mentor | **Walter Seidel** | Älterer Funkamateur und früherer Tontechniker. Hält den blinden Fleck in Seebenisch stabil, betreibt die geheime Werkstatt und sendet freie Musik über Kurzwelle. | Seebenisch (Angerstraße 21) | Widerstand |

![Concept-Art-Thumbnail von Dr. Henrik Kästner](../images/thumb-kaestner.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Direktor von Sektor C | **Dr. Henrik Kästner** | Kühler, gebildeter Architekt des Überwachungsstaats im Stil von O'Brien aus 1984. Er kämpft nicht mit Wut, sondern mit Psychologie, überwacht Ausländer besonders streng und versucht, Stephan über Camila und Maren zu brechen. | Parteifalte / Karl-Marx-Monument | Apparat |

![Concept-Art-Thumbnail von Kommandantin Sabine Voss](../images/thumb-voss.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Chefin der Ordnungsbehörde | **Kommandantin Sabine Voss** | Gnadenlose Taktikerin, die Zivilstreifen, Razzien auf dem Sonnenberg und die Straßensperren Richtung Markranstädt befehligt. Sie jagt Stephan persönlich durch die ganze Spielwelt. | Chemnitz & Überland-Checkpoints | Apparat |

![Concept-Art-Thumbnail von Ingo Falk](../images/thumb-falk.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Chef der Faktenkorrektur | **Ingo Falk** | Das allgegenwärtige, freundlich lächelnde Gesicht auf allen Teleschirmen und die Stimme im Autoradio. Verdreht Stephans Sabotageakte live in Propaganda und inszeniert die Feier am Völkerschlachtdenkmal. | Parteifalte / Völkerschlachtdenkmal | Apparat |

![Concept-Art-Thumbnail von Erich Brandt](../images/thumb-brandt.jpg)

| Kategorie | Bezeichnung | Beschreibung | Details | Status |
| --- | --- | --- | --- | --- |
| Leiter Technische Sektion | **Erich Brandt** | Besessener Sicherheitsingenieur hinter den Auto-Tracking-Chips, Drohnen und Scannern. Er erkennt Stephans Handschrift als ehemaliger Stadtwerke-Techniker und legt gezielte digitale Fallen. | Leipzig-Grünau / Parteifalte | Apparat |

## Verbotene Liebesstory (1984-Dynamik)

Wie Winston und Julia in George Orwells 1984 wird die heimliche Liebe zwischen Stephan und Camila Oliveira selbst zu einem Akt der Rebellion: Als Brasilianerin, die kurz vor dem Lockdown nach Chemnitz kam, verkörpert sie genau die Wärme, Lebensfreude und Farbe, die der Apparat auslöschen will.

1. **Gefangen im grauen Sektor** — Camila kam kurz vor der Abriegelung für ein Projekt nach Chemnitz und darf die Stadt nicht mehr verlassen. In der Parteifalte muss sie unter Ingo Falk ausländische Archive filtern – statt Stephans Akte zu löschen, steckt sie ihm einen stillen Hinweis zu.
2. **Heimliche Treffen im Küchwald & am Kaßberg** — Im nebligen Küchwald, außerhalb von Brandts Drohnen, und später in einem alten Dachzimmer ohne Teleschirm am Kaßberg erleben die beiden kurze Momente voller Wärme. Mit kleinen verbotenen Erinnerungen und Musik aus Brasilien bringt Camila die Farbe schon vor der Befreiung kurzzeitig in die Welt zurück.
3. **Verschärfte Beobachtung & Misstrauen** — Als neu Zugezogene steht Camila auf Sabine Voss' Liste für kulturelle Abweichung, während Katja befürchtet, der Apparat habe sie gezielt auf Stephan angesetzt. Jedes Treffen und jede über Seebenisch geschmuggelte Funknachricht ist ein Tanz auf Messers Schneide.
4. **Enttarnung & Rettung im Finale** — Kurz vor Akt 5 durchschaut Dr. Kästner ihr Doppelleben. Statt wie in 1984 gebrochen zu werden, wagt Stephan den Gegenschlag auf die Parteifalte, um Camila und seine Schwester Maren gemeinsam zu befreien – und ganz Chemnitz endlich wieder Farbe zu geben.

Zwei Spielmechaniken knüpfen direkt an diese Beziehung an: Über Camilas „Schattenprotokoll“ hilft sie Stephan aus der Parteifalte heraus – doch je öfter er diese Hilfe nutzt, desto höher steigt Dr. Kästners Verdacht gegen sie. Die kleinen, verbotenen Trainingsszenen mit ihr schalten neue Konter- und Bewegungsmanöver im Nahkampf frei. Details unter Spielmechaniken & Atmosphäre.

## Story-Verlauf in 5 Akten

1. **Akt 1 – Chemnitz: Untertauchen am Schloßberg** — Tiefer Winter: Nach einer falschen Meldung im System verschwindet Stephans Schwester. Er taucht in den Hinterhöfen der Salzstraße 37 beim Widerstand unter, richtet im Dachgeschoss seine Hauptunterkunft ein, nutzt Schloßkirche und Küchwald für erste Sabotageakte und findet Hinweise auf ein Erfassungszentrum Richtung Leipzig.
2. **Akt 2 – Komprimierte Überlandfahrt & Sachsenring** — Tauwetter und erster Regen: Mit einem entchippten Wagen entkommt Stephan über regennasse Schleichwege aus dem abgeriegelten Chemnitz. Unterwegs durchbricht er Checkpoints, schaltet Funkmasten aus und nutzt illegale Rennen am Sachsenring für neue Fahrzeuge und Kontakte.
3. **Akt 3 – Leipzig-Grünau & Völkerschlachtdenkmal** — Frühling mit Regenschauern: In der Plattenbau-Festung Grünau klettert Stephan über Fassaden und Dächer an Teleschirmen und Drohnen vorbei, um Zugangsdaten zu stehlen. Höhepunkt im Raum Leipzig ist die große Sabotage-Mission während einer Funktionärs-Feier am Völkerschlachtdenkmal.
4. **Akt 4 – Flucht über Seen, Markranstädt & Zuflucht in Seebenisch** — Frühsommer: Entlang von Cospudener und Zwenkauer See sowie durch Markranstädt flieht Stephan nach Seebenisch. In der Angerstraße 21 liegt der blinde Fleck des Netzwerks: der einzige Ort mit voller Farbe von Anfang an, inklusive Werkstatt und geheimem Kurzwellensender.
5. **Akt 5 – Rückkehr nach Chemnitz & Abschaltung der Zentrale** — Voller Sommer mit Sonne: Mit den Codes aus Grünau und der Ausrüstung aus Seebenisch kehrt Stephan nach Chemnitz zurück, bricht in die technische Überwachungszentrale in Parteifalte und Karl-Marx-Monument ein und schaltet den Apparat ab – die gesamte Stadt erstrahlt wieder in Farbe.

## Hauptmissionen (M01–M16)

*Filtere nach Spielabschnitt, um alle 16 Hauptmissionen (ca. 11–13 Stunden Spielzeit im Umfang von The Saboteur) zu überblicken.*

| Kategorie | Bezeichnung | Beschreibung | Details |
| --- | --- | --- | --- |
| M01 · Akt 1 | **Kein Anschluss** | Nach der Fahndungsmeldung entkommt Stephan zu Fuß einer Zivilstreife, schlägt sich durch die Hinterhöfe der Salzstraße 37 und trifft dort auf Katja und Das Echo. Mechaniken: Laufen, Kamerakegel meiden, Untertauchen; Spuren im Schnee: Stephans Fußspuren im verschneiten Schloßberg verraten seine Fluchtroute, wenn die Zivilstreife ihnen folgt. | Schloßberg & Salzstraße 37 |
| M02 · Akt 1 | **Stille über dem Teich** | Stephan klettert nachts an den Mauern rund um die Schloßkirche nach oben und legt den ersten Überwachungsknoten lahm. Der Schloßberg bekommt Farbe zurück und am Lulatsch leuchtet das erste Segment auf. Mechaniken: Fassadenklettern, Störsender, Farbrückkehr; Lebendige Farbrückkehr auf der Straße: Nach der Befreiung öffnen am Schloßberg wieder kleine Läden und Nachbarn warnen vor Streifen; danach meldet die dynamische „Faktenkorrektur“ einen „Kurzschluss am Schloßberg“. | Schloßkirche & Schloßteich |
| M03 · Akt 1 | **Blinder Winkel** | Im nebligen Küchwald übernimmt Stephan geheime Daten außerhalb von Brandts Drohnen-Netz, fährt weiter zum Sonnenberg und lässt bei Rico seinen ersten Fluchtwagen entchippen – kurz bevor Kommandantin Voss eine Razzia startet. Mechaniken: Stealth im Wald, Autofahren, Fahrzeug entchippen; Spuren im Schnee: Reifenspuren des Fluchtwagens führen Spähdrohnen Richtung Sonnenberg, bis Neuschnee sie verdeckt; erste Wartung als Tarnung: Stephan kommt mit einem Reparaturauftrag an einen Verteilerkasten am Küchwald. | Küchwald & Sonnenberg |
| M04 · Akt 1 | **Lichtung im Nebel** | Eine geheime Botschaft führt Stephan zurück in den Küchwald, wo er Camila Oliveira aus der Parteifalte trifft. Als neu zugezogene Brasilianerin steht sie unter verschärfter Beobachtung – trotz Katjas Misstrauen beginnt ihre verbotene Beziehung, und Camila liefert Stephan über ein Dachzimmer am Kaßberg die ersten Routenpläne. Mechaniken: Heimliches Treffen, Beschattung abschütteln, Klettern; Erste Spitzel & Blockwarte im Küchwald, die man mit falschen Fährten von Camilas Treffpunkt weglockt; erste verbotene Trainingsszene im flüssigen Nahkampf mit Camila. | Küchwald & Kaßberg |
| M05 · Akt 1 | **Geister am Brühl** | In den stillgelegten Passagen am Brühl verwanzt Stephan ein Geheimtreffen von Ingo Falks Zensoren, belauscht sie über das Richtmikrofon vom Dach nahe dem Roten Turm und erfährt von Marens Verlegung in den Raum Leipzig. Mechaniken: Mini-Wanzen, Richtmikrofon, Fassadenklettern; Spitzel & Blockwarte: Mit dem Richtmikrofon enttarnt Stephan einen Blockwart am Brühl, der das Geheimtreffen melden will. | Brühl & Roter Turm (Chemnitz) |
| M06 · Akt 1 | **Stahlwerk-Schatten** | Stephan infiltriert Brandts Drohnen- und Waffendepot in den dunklen Backsteinhallen von Altendorf, erbeutet seinen ersten tragbaren Funk-Störsender und sprengt die Versorgungsanlage – das Industriegebiet gewinnt Farbe zurück. Mechaniken: C4-Sabotage, Störsender erbeuten, Stealth; Wartung als Tarnung: Ein echter Reparaturauftrag bringt Stephan legal in Brandts Depot; Analogkamera & tote Briefkästen: Vorab-Fotos der Schichtwechsel liegen in einem toten Briefkasten am Brühl. | Altendorf / Industriegebiet & Güterbahnhof |
| M07 · Akt 2 | **Nachtschicht am Ring** | Ausbruch aus Chemnitz vorbei an Voss' Straßensperren Richtung Hohenstein-Ernstthal. Stephan gewinnt ein illegales Nachtrennen am Sachsenring und erbeutet Dienstpapiere sowie eine Techniker-Uniform von Brandts Sektion. Mechaniken: Überlandfahrt, Checkpoints, illegales Rennen, Verkleidung; Wetter-Taktik: Tauwetter und nasse Straßen verändern das Fahrverhalten beim Nachtrennen am Sachsenring. | Überlandstrecke & Sachsenring |
| M08 · Akt 2 | **Lautlos im Sektor** | Camila verrät Stephan den Standort eines streng bewachten roten Tesla Model S Plaid der Technischen Sektion. Stephan stiehlt den Wagen, entkommt unter Erich Brandts aktivem Live-Tracking den Drohnen und Zivilstreifen und bringt ihn zu Walter nach Seebenisch, wo der Tesla komplett offline geflasht wird. Mechaniken: Infiltration, Tesla-Diebstahl unter Live-Tracking, Verfolgungsjagd, Offline-Flash; Camilas „Schattenprotokoll“: Camila schaltet die Kameras am Kaßberg-Depot kurz blind – auf Kosten von Dr. Kästners steigendem Verdacht gegen sie. | Kaßberg-Depot → Überland → Seebenisch |
| M09 · Akt 2 | **Frequenzbruch** | Im lautlosen roten Tesla kehrt Stephan unbemerkt nach Süd-Chemnitz zurück, erklimmt die Wohnblöcke des Heckert-Gebiets und kapert den Haupt-Funkmast. Walters Kurzwellensender samt Camilas brasilianischer Musik erreicht nun den ganzen Sektor. Mechaniken: Stealth-Fahrt im Tesla, Plattenbau-Klettern, Funkmast kapern; Dachlandschaft der Plattenbauten: Über Dächer und Laufstege im Heckert-Gebiet umgeht Stephan die Kontrollen auf dem Weg zum Funkmast. | Heckert-Gebiet (Morgenleite / Markersdorf) |
| M10 · Akt 3 | **Unter den Brücken** | Entlang der nebligen Seen fährt Stephan nach Leipzig-Plagwitz, knüpft am Karl-Heine-Kanal Kontakte zum Leipziger Untergrund und testet Walters neues gerichtetes EMP-Gewehr gegen Brandts Patrouillen-Drohnen. Mechaniken: Ufer-Fahrt, EMP-Gewehr-Test, Klettern am Kanal; Wetter-Taktik: Regen über den Seen dämpft Stephans Schritte und verwischt Spuren; Straßenbahnen (LVB) & Menschenmengen als Tarnung beim Kontakt in Plagwitz. | Zwenkauer & Cospudener See → Leipzig-Plagwitz |
| M11 · Akt 3 | **Beton und Augen** | In Techniker-Verkleidung infiltriert Stephan Brandts Datenknoten in der Plattenbau-Festung Grünau, kapert einen von Ingo Falks Teleschirmen zur Ablenkung und findet Marens genauen Aufenthaltsort. Mechaniken: Verkleidung, Klettern an Plattenbauten, Teleschirm hacken; Dachlandschaft der Plattenbauten in Grünau als Fluchtweg über die Dächer; Analogkamera & tote Briefkästen: Aufklärungsfilme des Datenknotens liegen für Katja und Walter bereit; Camilas „Schattenprotokoll“ leitet Drohnen kurz um. | Leipzig-Grünau |
| M12 · Akt 3 | **Ausgangssperre** | Kommandantin Sabine Voss verhängt nach dem Datenraub eine Großrazzia in Connewitz. Stephan erbeutet einen schultergestützten Raketenwerfer, durchbricht die gepanzerten Sperrfahrzeuge und sichert die Flucht der Leipziger Informanten. Mechaniken: Raketenwerfer, Straßenkampf, Evakuierung; Straßenbahnen (LVB) & Menschenmengen als Tarnung: Die Informanten tauchen bei der Evakuierung in einer LVB-Bahn unter. | Leipzig-Connewitz & Clara-Zetkin-Park |
| M13 · Akt 4 | **Schatten am Monument** | Während Ingo Falks und Dr. Kästners pompöser Funktionärs-Feier klettert Stephan das Völkerschlachtdenkmal hinauf und sprengt die Licht- und Funkanlage. Anschließend entkommt er Voss' Blockaden in Markranstädt bis in Walters farbige Zuflucht in der Angerstraße 21. Mechaniken: Große Sabotage, Klettern, Verfolgungsjagd; Analogkamera & tote Briefkästen zur Auskundschaftung der Feier; Blackout-Schleichen im Noir-Look: Nach der Sprengung fällt die Umgebung des Denkmals in Dunkelheit; gefälschte Ausweise mit Ablaufzeit helfen durch Voss' Blockaden in Markranstädt. | Völkerschlachtdenkmal → Markranstädt → Seebenisch |
| M14 · Akt 4 | **Konvoi auf der B173** | Dr. Kästner enttarnt Camila und lässt sie gemeinsam mit Maren in einem gepanzerten Konvoi nach Chemnitz bringen. Stephan stoppt den Konvoi unterwegs mit EMP-Granaten und dem roten Tesla – kann Maren aus dem Hinterhalt locken, doch Kästner zieht sich mit Camila in die Parteifalte zurück. Mechaniken: EMP-Granaten, Konvoi-Überfall, Verfolgungsjagd im Tesla; Gefälschte Ausweise mit Ablaufzeit: Ein gefälschter Funktionärs-Ausweis bringt Stephan an den Kontrollposten vorbei in Position für den Hinterhalt, gilt aber nur begrenzt. | Überlandstrecke Markranstädt → Chemnitz |
| M15 · Akt 5 | **Sturm auf den Lulatsch** | Kurz vor dem Finale schaltet Stephan die Notstrom- und Richtfunk-Zentrale am Heizkraftwerk aus, bricht Sabine Voss' letzten Sperrring in Chemnitz und lässt den gesamten Bunten Schornstein in voller Farbe aufleuchten. Mechaniken: Großangriff, C4-Sabotage, Raketenwerfer, Endkampf gegen Voss; Blackout-Schleichen im Noir-Look: Der Ausfall der Notstrom-Zentrale verdunkelt Teile der Innenstadt; lebendige Farbrückkehr auf der Straße rund um den Bunten Schornstein. | Heizkraftwerk / Bunter Schornstein & Innenstadt |
| M16 · Akt 5 | **Sektor C abschalten** | Mit den Codes aus Grünau und Walters Ausrüstung stürmt Stephan die Parteifalte am Nischel, stellt Dr. Kästner in der Überwachungszentrale, befreit Camila und Maren und schaltet den Apparat endgültig ab. Mechaniken: Alle Mechaniken: Fahren, Verkleidung, Klettern, EMP, Hacking; Flüssiger Nahkampf in den Treppenhäusern der Parteifalte; Befreiung aus der Gefangenschaft; im Finale sendet Walters Kurzwellensender statt der dynamischen „Faktenkorrektur“ die echte Geschichte. | Parteifalte & Karl-Marx-Monument (Chemnitz) |

## Nebenmissionen & Freeplay

*Charakter-Reihen und freie Sabotageziele für rund 20–25 Stunden (bzw. 35–40+ Stunden für 100 %).*

| Kategorie | Bezeichnung | Beschreibung | Details |
| --- | --- | --- | --- |
| Charakter-Reihe | **Ricos Untergrund-Serie** | Illegale Nachtrennen, Zeitfahrten und Beschaffungsaufträge für seltene, chipfreie Wagen wie Trabant 601, Wartburg 353 oder BMW E36. Neu: Bei Zeitfahrten im Tauwetter zählt die Wetter-Taktik auf nassen Straßen, im Winter verraten Reifenspuren im Schnee die Strecke. Belohnung: Neue Fahrzeuge, Analog-Klassiker & Tesla-Tuning. | Sachsenring & Sonnenberg |
| Charakter-Reihe | **Walters Kurzwellen-Netz** | Anbringen von Funkverstärkern auf Kirchtürmen, Schornsteinen und Plattenbau-Dächern, damit freie Musik und Camilas brasilianische Platten überall im Sektor laufen. Neu: Die Funkverstärker auf Plattenbau-Dächern erreicht Stephan über die Dachlandschaft der Plattenbauten; nach der Befreiung eines Viertels sendet Walters Sender statt der Faktenkorrektur die echte Geschichte. Belohnung: Volle Radio-Reichweite & neue Musiksender. | Seebenisch, Schloßberg & Überland |
| Charakter-Reihe | **Camilas verbotene Archive** | Heimliche Abhör- und Schmuggelmissionen mit Mini-Wanzen und Richtmikrofon, um vor Ingo Falks Faktenkorrektur gelöschte Fotos und Berichte zu sichern. Neu: Mit dem Richtmikrofon lassen sich Spitzel & Blockwarte enttarnen, und Camila unterstützt einzelne Einsätze über ihr „Schattenprotokoll“. Belohnung: Hintergrundstory, Codes & Tarn-Upgrades. | Brühl, Kaßberg & Plagwitz |
| Charakter-Reihe | **Katjas Stadtteil-Befreiungen** | Mehrteilige Sabotage-Aufträge pro Viertel (Kaßberg, Sonnenberg, Brühl, Altendorf, Heckert), die Schritt für Schritt alle Farbsegmente am Bunten Schornstein aktivieren. Neu: Nach jeder Befreiung zeigt sich die lebendige Farbrückkehr auf der Straße – Läden öffnen, Nachbarn warnen vor Streifen, Banner werden heruntergerissen. Belohnung: Farbrückkehr & Lulatsch-Farbsegmente. | Alle Chemnitzer Stadtteile |
| Charakter-Reihe | **Jagd auf Brandts Prototypen** | Aufspüren und Ausschalten experimenteller Kampfdrohnen und Scanner-Türme von Erich Brandt mit EMP-Granaten und dem Seebenisch-EMP-Gewehr. Neu: Ein Blackout nach Sabotage eines Umspannwerks lässt nur noch Visiere und Suchscheinwerfer leuchten und erleichtert das Anschleichen an Scanner-Türme. Belohnung: EMP-Gewehr- & Jammer-Upgrades. | Altendorf, Grünau & Plagwitz |
| Charakter-Reihe | **Konvoi-Überfälle** | Abfangen gepanzerter Versorgungs- und Gefangenentransporte von Kommandantin Voss mithilfe von Straßensperren, EMPs und Sprengstoff. Neu: Gefälschte Ausweise mit Ablaufzeit helfen, sich vorab als Kontrolleur an die Route zu stellen. Belohnung: C4, Raketenwerfer-Munition & Ausrüstung. | Überlandstrecke, Seenland & Markranstädt |
| Freeplay-Zieljagd (wie Generäle in The Saboteur) | **Sektorkommandanten & Apparat-Offiziere ausschalten** | Hochrangige Apparat-Offiziere, Standort-Kommandanten und Sicherheitskommissare treten bei Propaganda-Ansprachen, in bewachten Konvois, an Sperrposten oder in abgesperrten Villen und Industriehöfen auf – jeweils permanent geschützt von 2 schwer gerüsteten Elite-Leibwächtern, in Hochsicherheitszonen teils ergänzt durch 1–2 Kontroll-Androiden. Mögliche Wege: leise per Scharfschützengewehr vom Dach, verkleidet infiltriert mit Wurfmesser oder Schalldämpfer, per C4-Hinterhalt auf den Konvoi oder durch Hacken eines Begleit-Androiden. Neu: Vorab-Aufklärung mit Analogkamera & toten Briefkästen zeigt Wachwechsel; Wartung als Tarnung verschafft Zugang zu abgesperrten Höfen; flüssiger Nahkampf hilft gegen die Elite-Leibwächter. Belohnung: Schwächerer Apparat-Einfluss im Bezirk, weniger Patrouillen, weiterer Befreiungsfortschritt & Skill-Fortschritt. | Gesamte Spielwelt: Chemnitz & Raum Leipzig |
| Freeplay-Sabotage | **Teleschirme & Propagandalautsprecher** | Dutzende über die Städte verteilte Teleschirme, Lautsprecher-Masten und Infotafeln, die gehackt oder mit C4 gesprengt werden können. Neu: Nach jeder Sabotage meldet die dynamische „Faktenkorrektur“ auf den übrigen Teleschirmen eine harmlose Erklärung. Belohnung: Sektor-Einfluss & Farbschübe. | Gesamte Spielwelt |
| Freeplay-Sabotage | **Checkpoints, Scanner & Drohnen-Pads** | Dauerhaftes Ausschalten von Kennzeichen-Scannern, Kontrollposten und Drohnen-Landepads für freiere Fahrten zwischen Chemnitz und Leipzig. Neu: Gefälschte Ausweise mit Ablaufzeit öffnen Checkpoints nur für kurze Zeit; Straßenbahnen umgehen Scanner auf dem Dach. Belohnung: Sicherere Fluchtrouten & weniger Fahndung. | Überland, Brücken & Stadtgrenzen |
| Freeplay-Erkundung | **Aussichtspunkte & Kletterrouten** | Erklimmen markanter Wahrzeichen und hoher Dächer, um Patrouillen, versteckte Sabotageziele und Geheimverstecke auf der Karte freizuschalten. Neu: In Grünau, Heckert und auf dem Sonnenberg führen die Kletterrouten über die Dachlandschaft der Plattenbauten. Belohnung: Karten-Aufdeckung & Schnellreise-Zugänge. | Schloßkirche, Roter Turm, Grünau, Völkerschlachtdenkmal |
| Charakter-Reihe | **Untergrunddruckerei am Schloßberg** | Ab Akt 1 baut der Widerstand im Keller der Salzstraße 37 eine kleine Untergrunddruckerei auf. Stephan holt Papier, Druckplatten und Farbe aus beschlagnahmten Lagern, verteilt Flugblätter und falsche Durchsagen in grauen Vierteln und senkt dort die Loyalität zum Apparat, sodass Bewohner ihn seltener melden. Wird die Druckerei entdeckt, muss er sie unter Zeitdruck evakuieren und an einem neuen Ort wieder aufbauen. Belohnung: Sinkende Apparat-Loyalität in grauen Vierteln, weniger Meldungen & Bitcoin. | Schloßberg (Salzstraße 37), Kaßberg, Sonnenberg & Brühl |
| Freeplay-Rettung | **Befreiung aus Erfassungszentren** | Nebenmissionen, in denen Stephan Menschen aus den Erfassungszentren des Apparats holt, bevor sie verlegt werden – leise per Wartung als Tarnung oder gefälschtem Ausweis, über die Dächer oder im Blackout. Wer befreit wird, taucht später in freien Vierteln wieder auf – als Händler, Informant oder Fahrer –, sodass sich die Hilfe sichtbar auszahlt. Belohnung: Neue Händler, Informanten & Fahrer in freien Vierteln, Bitcoin & Befreiungsfortschritt. | Altendorf, Heckert-Gebiet, Leipzig-Grünau & Überland |

> **Zieljagd: Sektorkommandanten & Apparat-Offiziere ausschalten**
>
> Wie die Generäle in The Saboteur sind hochrangige Apparat-Offiziere, Standort-Kommandanten und Sicherheitskommissare über Chemnitz und Leipzig verteilt – bei Propaganda-Ansprachen, in bewachten Konvois, an Sperrposten oder in abgesperrten Villen und Industriehöfen. Jeder wird – wie die Generäle mit 2 SS-Soldaten in The Saboteur – permanent von 2 schwer gerüsteten Elite-Leibwächtern geschützt, in Hochsicherheitszonen teils zusätzlich von 1–2 Kontroll-Androiden Typ O-1. Geheimdienst-Agenten der Inneren Sicherheit (analog zu Gestapo-Agenten) durchschauen Stephans Verkleidung aus kurzer Distanz. Stephan kann leise per Scharfschützengewehr vom Dach zuschlagen, verkleidet infiltrieren und mit Wurfmesser oder Schalldämpfer zuschlagen, per C4-Hinterhalt einen Konvoi stoppen oder einen Begleit-Androiden hacken und gegen die Eskorte wenden. Jeder ausgeschaltete Offizier schwächt den Apparat-Einfluss im jeweiligen Bezirk, senkt Patrouillen-Dichte und Moral und schaltet weitere Befreiungsfortschritte frei.

## Entwicklungs- & Fähigkeitssystem

*Sechs Fähigkeitszweige mit je drei Stufen – freigeschaltet durch Meilensteine im eigenen Spielstil (Bronze / Silber / Gold) und Technik-Upgrades aus Seebenisch und Ricos Werkstatt.*

Ähnlich wie die Perks in The Saboteur belohnt Sektor C den Spielstil des Spielers: Wer viel schleicht, wird besser im Tarnen; wer viel hackt, knackt Maschinen schneller. Jeder Zweig hat drei Stufen (I / II / III bzw. Bronze / Silber / Gold), die durch konkrete Meilensteine freigeschaltet werden – zum Beispiel „X lautlose Takedowns“, „X Sendemasten sabotiert“ oder „X Androiden per EMP deaktiviert“. Ergänzend verbessern Technik-Upgrades aus Walters Werkstatt in Seebenisch und Ricos Werkstatt einzelne Fähigkeiten, etwa EMP-Reichweite, Decoder oder Fahrzeug-Tuning.

| Kategorie | Bezeichnung | Beschreibung | Details |
| --- | --- | --- | --- |
| Stufe I · Bronze | **Schleichen & Tarnung (Infiltration): Längere Tarnzeit in Apparat-Uniform – Verkleidungen halten länger, bevor Techniker oder Kontroll-Androiden misstrauisch werden.** | Freischaltung: 10 lautlose Takedowns. | Meilenstein: lautlose Takedowns & unentdeckte Infiltrationen |
| Stufe II · Silber | **Schleichen & Tarnung (Infiltration): Leiseres Ausschalten mit Messer und Taser – nahe Patrouillen bemerken den Takedown deutlich seltener.** | Freischaltung: 25 lautlose Takedowns. | Meilenstein: lautlose Takedowns & unentdeckte Infiltrationen |
| Stufe III · Gold | **Schleichen & Tarnung (Infiltration): Unentdecktes Abtauchen: In Dach- und Schattenzonen verliert der Apparat Stephans Spur schneller.** | Freischaltung: 50 lautlose Takedowns. | Meilenstein: lautlose Takedowns & unentdeckte Infiltrationen |
| Stufe I · Bronze | **Sabotage & Sprengstoff: Höhere Kapazität für C4-Ladungen und Granaten.** | Freischaltung: 5 Sendemasten oder Teleschirme sabotiert. | Meilenstein: sabotierte Teleschirme, Sendemasten & gesprengte Anlagen |
| Stufe II · Silber | **Sabotage & Sprengstoff: Stärkere Sprengwirkung gegen Anlagen, Sperrposten und bewachte Konvois.** | Freischaltung: 15 Teleschirme, Masten & Anlagen sabotiert. | Meilenstein: sabotierte Teleschirme, Sendemasten & gesprengte Anlagen |
| Stufe III · Gold | **Sabotage & Sprengstoff: Lautlose Fernzündung und schnelleres Sabotieren von Teleschirmen und Masten.** | Freischaltung: 30 Sabotageziele erledigt. | Meilenstein: sabotierte Teleschirme, Sendemasten & gesprengte Anlagen |
| Stufe I · Bronze | **Hacking & EMP-Technik: Schnelleres Decodieren von Netzwerken, Teleschirmen und Datenknoten.** | Freischaltung: 5 Androiden per EMP deaktiviert. | Meilenstein: per EMP deaktivierte Androiden & gehackte Netzwerke (Seebenisch-Technik von Walter) |
| Stufe II · Silber | **Hacking & EMP-Technik: Längere EMP-Lähmung gegen Maschinen, Drohnen und Kontroll-Androiden.** | Freischaltung: 15 Androiden per EMP deaktiviert. | Meilenstein: per EMP deaktivierte Androiden & gehackte Netzwerke (Seebenisch-Technik von Walter) |
| Stufe III · Gold | **Hacking & EMP-Technik: Kurzzeit-Übernahme von Kontroll-Androiden Typ O-1 mitten im Gefecht – der Androide wendet sich kurz gegen die eigene Patrouille.** | Freischaltung: 30 Androiden per EMP deaktiviert oder gehackt. | Meilenstein: per EMP deaktivierte Androiden & gehackte Netzwerke (Seebenisch-Technik von Walter) |
| Stufe I · Bronze | **Kampf & Präzision: Ruhigeres Zielen mit Schalldämpfer-Waffen und Scharfschützengewehr.** | Freischaltung: 20 Präzisionstreffer. | Meilenstein: Präzisionstreffer & Schwachstellen-Treffer |
| Stufe II · Silber | **Kampf & Präzision: Schnelleres Nachladen aller Schusswaffen.** | Freischaltung: 50 Präzisionstreffer. | Meilenstein: Präzisionstreffer & Schwachstellen-Treffer |
| Stufe III · Gold | **Kampf & Präzision: Erhöhter Schaden an Schwachstellen: Visiere und Akkus von Androiden sowie Helme von Einsatzkräften.** | Freischaltung: 25 Schwachstellen-Treffer. | Meilenstein: Präzisionstreffer & Schwachstellen-Treffer |
| Stufe I · Bronze | **Parkour & Klettern: Schnelleres Klettern an Gründerzeit-Fassaden und Plattenbauten.** | Freischaltung: 10 Dächer oder Aussichtspunkte erklommen. | Meilenstein: erklommene Dächer, Türme & Aussichtspunkte |
| Stufe II · Silber | **Parkour & Klettern: Stark reduzierter Fallschaden bei Sprüngen von Dächern.** | Freischaltung: 25 Kletterziele erreicht. | Meilenstein: erklommene Dächer, Türme & Aussichtspunkte |
| Stufe III · Gold | **Parkour & Klettern: Lautlose Dach-Takedowns von oben auf patrouillierende Soldaten.** | Freischaltung: Alle Aussichtspunkte erklommen. | Meilenstein: erklommene Dächer, Türme & Aussichtspunkte |
| Stufe I · Bronze | **Fahren & Flucht: Besseres Handling und Nitro-Schub durch Ricos Tuning in der Werkstatt.** | Freischaltung: 5 Verfolgungen abgeschüttelt. | Meilenstein: abgeschüttelte Verfolgungen & Ricos Tuning-Aufträge |
| Stufe II · Silber | **Fahren & Flucht: Schnelleres Abschütteln von Verfolgern und Suchdrohnen.** | Freischaltung: 15 Verfolgungen abgeschüttelt. | Meilenstein: abgeschüttelte Verfolgungen & Ricos Tuning-Aufträge |
| Stufe III · Gold | **Fahren & Flucht: Stärkere Offline-Tarnung und EMP-Impuls im Fluchtfahrzeug – unter anderem für den roten Tesla Model S Plaid.** | Freischaltung: 30 Verfolgungen abgeschüttelt & Ricos Tuning-Serie abgeschlossen. | Meilenstein: abgeschüttelte Verfolgungen & Ricos Tuning-Aufträge |

## Fuhrpark & Fahrzeuge

*Kompakte Übersicht – alle 17 Fahrzeugklassen mit Concept-Art, inklusive Motorrädern, stehen auf der eigenen Fuhrpark-Page.*

Fahrzeuge sind im Überwachungsstaat nicht nur Fortbewegungsmittel, sondern ein direkter Teil der 1984-Mechanik: Moderne Wagen funken standardmäßig an Erich Brandts Netz, während alte Analog-Fahrzeuge und entchippte Fluchtwagen eigene taktische Stärken ausspielen. Der Apparat verfügt über eine eigene Flotte – bis hin zu Militärfahrzeugen und der Müllabfuhr. Neu dabei sind Motorräder: Verbrenner-Bikes vom Ost-Kult (Simson, MZ) bis zu Superbikes sowie flüsterleise Elektro-Stealth-Bikes.

| Kategorie | Bezeichnung | Beschreibung |
| --- | --- | --- |
| Alltag & Nutzfahrzeuge | **Alltagswagen, Ost-Klassiker, LKW, Landwirtschafts- und Baufahrzeuge** | Vom unauffälligen Golf über Trabant und Wartburg bis zu Sattelzügen am Güterbahnhof, Traktoren rund um Seebenisch und Baggern vor den Plattenbauten – Tarnung, Rammen, Schmuggel. |
| Versteckte Sportwagen & EVs | **Sportwagen und Elektro-Sportwagen auf der Karte finden** | Verbrenner-Sportwagen und Hyper-EVs sind in Scheunen, Industriehallen, Tiefgaragen und Depots versteckt oder werden in Missionen erbeutet; Elektro-Sportwagen müssen erst offline geflasht werden. Dazu kommen die Sachsenring-Boliden. |
| Motorräder | **Verbrenner-Bikes, Ost-Kult & Elektro-Stealth-Bikes** | Simson S51 und MZ ETZ 250 sowie BMW S 1000 RR, Ducati Panigale V4, Yamaha MT-09 und KTM 1290 Super Duke – wendig durch Gassen und Hinterhöfe. Dazu Elektro-Bikes wie Zero SR/F, Energica Ego+, LiveWire One und Stark VARG, die nach dem Offline-Flashing lautlos und unsichtbar fahren. |
| Apparat & Militär | **Fahndungswagen, Transporter, Offizierslimousinen, Militärfahrzeuge & Müllabfuhr** | Die Flotte des Apparats reicht vom Geheimdienst-Cruiser über gepanzerte 6x6-Transporter und Radpanzer bis zur Müllabfuhr der Sektor-Bereinigung, die Akten vernichtet, Sperrzonen tarnt und als Schmuggel-Tarnung gekapert werden kann. |
| Spezial & Story | **Roter Tesla Model S Plaid & Dienst-/Tarnfahrzeuge** | Das Stealth-Flaggschiff aus M08 – nach dem Offline-Flashing in der Angerstraße 21 ein lautloser Fluchtwagen – sowie Stadtwerke-Transporter und Zivilstreifen für den Zugang zu Sperrzonen. |

- [Sektor C – Fuhrpark & Sonderfahrzeuge](04_Fuhrpark.md) — Alle 17 Fahrzeugklassen mit Concept-Art, Motorrädern, Marken & Typen und Kategorie-Filter

## Begleitseiten

*Wegen des Bildlimits pro Seite sind Schauplätze, Waffen, NPCs und der Fuhrpark auf eigene, verlinkte Seiten ausgelagert.*

- [Sektor C – Interaktive Satelliten-Spielkarte](03_Satellitenkarte.md) — Spielkarte auf echten Satellitenbildern und OSM-Geodaten, mit 3 Zoom-Stufen
- [Sektor C – Welt- & Stadtteil-Atlas](02_Weltatlas.md) — 19 Schauplätze nach echten Fotos, mit Apparat-Bannern
- [Sektor C – Waffen- & Technik-Katalog](05_Waffen_Technik.md) — 20 Waffen & Gadgets inkl. unkonventioneller Eigenbau-Waffen, plus Waffen-Modifikationssystem
- [Sektor C – NPCs, Gegner & Roboter](06_NPCs_Gegner_Roboter.md) — 14 NPC-Typen mit Concept-Art: Zivilisten, Ordnungskräfte, humanoide Roboter
- [Sektor C – Fuhrpark & Sonderfahrzeuge](04_Fuhrpark.md) — 17 Fahrzeugklassen, Tuning-System, Tankstellen & Ladeparks, Lackierereien mit Fahndungs-Reset

## Hauptunterkunft & Unterschlüpfe

Stephans Hauptunterkunft ist das Dachgeschoss der Salzstraße 37 in Chemnitz-Schloßberg – direkt über Katjas Widerstandszelle, mit Dachzugang fürs Parkour-Entkommen über die Dächer, Werkbank und Planungstisch sowie Blick über den Schloßteich. Dazu kommen weitere Unterschlüpfe, die über die ganze Karte verteilt gefunden und freigeschaltet werden. In jedem Unterschlupf baut man Alarm ab, wechselt Ausrüstung und Verkleidung, lagert gefundene Fahrzeuge ein und speichert.

| Kategorie | Bezeichnung | Beschreibung | Details |
| --- | --- | --- | --- |
| Hauptquartier | **Dachgeschoss Salzstraße 37 (Chemnitz-Schloßberg)** | Stephans Hauptunterkunft von Beginn an: Werkbank, Planungstisch für Missionen, Garderobe für Verkleidungen und Dachzugang als Fluchtweg. | Ab Akt I |
| Werkstatt | **Ricos Werkstatt am Sonnenberg** | Entchippen, Tunen und Einlagern von Fahrzeugen; Ausrüstungs-Upgrades. | Nach Freischaltung in Akt I |
| Versteck | **Schuppen in Altendorf / Küchwald** | Abgelegene Rückzugsorte mit Waffenlager – ideal, um nach Sabotage im Industriegebiet oder im Wald Alarm abzubauen. | Auffindbar |
| Versteck | **Versteck in Leipzig-Plagwitz** | Unterschlupf in einer alten Fabriketage als Basis für die Einsätze in Grünau und am Völkerschlachtdenkmal. | Ab Akt III |
| Zuflucht | **Seebenisch, Angerstraße 21** | Der blinde Fleck des Netzwerks mit Walters Werkstatt und Kurzwellensender – sicherer Ort zum Offline-Flashen und Speichern. | Ab Akt IV |

## Interaktive Spielkarte von Sektor C

*Spielkarte auf echten OpenStreetMap-Geodaten: drei Zoom-Ansichten von der Gesamtregion bis zu Chemnitz und Leipzig mit Seebenisch. Filtere die Ebenen und tippe auf einen Marker für Details.*

Die Spielkarte ist jetzt mit echten Geodaten aufgebaut: Seen, Flüsse, Autobahnen, Bundesstraßen, Stadtachsen, Bahnstrecken, Siedlungsflächen und die Sachsenring-Strecke stammen aus OpenStreetMap, alle Orte, Tankstellen, Ladeparks und Missionen liegen an ihren echten Koordinaten. Über den Zoom-Umschalter wechselst du zwischen der Gesamtregion (Leipzig bis Chemnitz, Maßstab 10 km), Chemnitz (2 km) und Leipzig mit Neuseenland und Seebenisch (3 km). Ein Klick auf einen Badge zeigt Ablauf und Lage, bei Fahrmissionen auch die Route auf den echten Autobahnen. Rot umrandete Kreise sind Apparat-Zonen; Seebenisch leuchtet golden, weil dort die Farbe zuerst zurückkehrt.

- [Sektor C – Interaktive Satelliten-Spielkarte](03_Satellitenkarte.md) — Dieselbe Karte deckungsgleich auf echten Noir-Satellitenbildern (3 Zoom-Stufen)

### Kartenansichten

| Ansicht | Ausschnitt (WGS84) | Orte & Missionen |
| --- | --- | --- |
| Gesamtregion (Leipzig – Chemnitz) | 50,765–51,400° N · 12,150–13,020° E | 61 von 61 Orten & Missionen in dieser Ansicht |
| Zoom Chemnitz | 50,778–50,886° N · 12,835–13,005° E | 31 von 61 Orten & Missionen in dieser Ansicht |
| Zoom Leipzig & Seebenisch | 51,190–51,372° N · 12,170–12,540° E | 18 von 61 Orten & Missionen in dieser Ansicht |

**Ebenen & Filter:** Alle (61) · Hauptmissionen (16) · Nebenmissionen (6) · Bezirke & Story (19) · Unterschlüpfe (5) · Tankstellen & Ladeparks (18) · Lackierereien & Tuning (5) · Schwarzmarkt (3)

**Ein-/ausblendbare Elemente:** Missions-Badges in „Alle“ · Straßen- & Gewässernamen

**Legende:** Bezirk / Story-Ort · Unterschlupf · Apparat-Station (Digitaler Euro, Score) · Untergrund-Zapfsäule / Ladepunkt (Bitcoin) · Lackiererei & Tuning · Schwarzmarkt (Bitcoin) · Hauptmission M01–M16 · Nebenmission N01–N06 · Apparat-Zone · Autobahn (A4 · A72 · A38) · Bundesstraße (B2 · B95 · B173 · B175) · Stadtstraße / Hauptstraßennetz (OSM) · Bahn-Hauptstrecke · Flüsse & Seen (OSM-Umrisse) · Siedlungsfläche / Stadtgrenze

Geodaten-Basis: OpenStreetMap · echte Projektion (Nord oben)

### Orte

| Ort | Region | Kategorie | Lage (WGS84) | Status | Währung & Funktion | Im Spiel |
| --- | --- | --- | --- | --- | --- | --- |
| Salzstraße 37 (Schloßberg) | Chemnitz | Unterschlüpfe, Tankstellen & Ladeparks | 50,8440° N · 12,9107° E | Sicherer Hafen | Bitcoin · Hauptunterkunft, Werkbank für Waffen-Mods, Untergrund-Zapfsäule | Stephans Hauptunterkunft im Dachgeschoss über Katjas Widerstandszelle: speichern, Alarm abbauen, Ausrüstung wechseln, Waffen an der Werkbank modifizieren und über die Dächer fliehen. In der Umgebung liegt eine versteckte Zapfsäule des Untergrunds. |
| Schloßkirche & Schloßteich | Chemnitz | Bezirke & Story | 50,8454° N · 12,9152° E | Umkämpft | – · Aussichtspunkt | Moralischer Gegenpol und Aussichtspunkt über die Stadt: Kletter-Highlight, Ausspähen von Patrouillen und geheime Treffen. |
| Innenstadt: Nischel & Parteifalte | Chemnitz | Bezirke & Story | 50,8361° N · 12,9233° E | Besetzt | Digitaler Euro · Hochsicherheitszone | Technische Zentrale der Überwachung rund um Karl-Marx-Monument und Parteifalte: Teleschirm-Hacks, dichteste Patrouillen und großes Finale. |
| Lulatsch (Bunter Schornstein) | Chemnitz | Bezirke & Story | 50,8560° N · 12,9217° E | Besetzt | – · Fortschrittsanzeige | Pro befreitem Chemnitzer Stadtteil leuchtet am Lulatsch ein weiteres Farbsegment auf – das sichtbare Zeichen der Farbrückkehr. |
| Kaßberg | Chemnitz | Bezirke & Story | 50,8324° N · 12,9040° E | Besetzt | Digitaler Euro | Gründerzeitviertel der Funktionäre und Zivilstreifen – Abhören, Beschatten und Infiltration. |
| Schuppen Altendorf / Küchwald | Chemnitz | Unterschlüpfe, Tankstellen & Ladeparks | 50,8525° N · 12,9050° E | Sicherer Hafen | Bitcoin · Versteck, Untergrund-Zapfsäule & Offline-Ladepunkt | Abgelegener Rückzugsort mit Waffenlager und versteckter Zapfsäule – ideal, um nach Sabotage im Industriegebiet oder im Wald Alarm abzubauen und aufzutanken. |
| Altendorf (Industrie) | Chemnitz | Bezirke & Story | 50,8367° N · 12,8807° E | Umkämpft | – · Industriegebiet | Stillgelegte Industriehallen mit versteckten Sportwagen und alten Trafos – hier entsteht der Lichtbogen-Werfer „Blitzbogen“. |
| Lackiererei am Brühl | Chemnitz | Lackierereien & Tuning | 50,8436° N · 12,9262° E | Umkämpft | Bitcoin · Neulackierung & Fahndungs-Reset | Umgerüstete Werkstatt in einer Tiefgarage am Brühl: neue Farbe, neues Kennzeichen, gelöschte Fahndungsmarker – schnell erreichbar aus der Innenstadt. |
| Sonnenberg | Chemnitz | Bezirke & Story | 50,8377° N · 12,9444° E | Umkämpft | Bitcoin im Untergrund | Raues Altbauviertel und Herz des Chemnitzer Untergrunds: Schwarzmarkt, Ricos Werkstatt, Lackiererei und Untergrund-Künstler. |
| Ricos Werkstatt | Chemnitz-Sonnenberg | Unterschlüpfe, Lackierereien & Tuning, Tankstellen & Ladeparks | 50,8408° N · 12,9488° E | Sicherer Hafen | Bitcoin · Tuning, Entchippen, Lackierkabine, Zapfsäule & Ladepunkt | Entchippen, Offline-Flashing, Tuning aller vier Bereiche, Lackierkabine mit Fahndungs-Reset und Einlagern von Fahrzeugen – inklusive Untergrund-Zapfsäule und Offline-Ladepunkt. |
| Schwarzmarkt Sonnenberg | Chemnitz-Sonnenberg | Schwarzmarkt | 50,8343° N · 12,9400° E | Umkämpft | Bitcoin · Waffen, Mods & Munition | Händler für Waffen, Mods, Spezialmunition und Farbkapseln – kein Digitaler Euro, keine Fragen. |
| Lackiererei Sonnenberg | Chemnitz-Sonnenberg | Lackierereien & Tuning | 50,8352° N · 12,9535° E | Umkämpft | Bitcoin · Neulackierung & Fahndungs-Reset | Versteckt zwischen Altbauten, Treffpunkt der Untergrund-Künstler: Mattschwarz, Tarnmuster, neue Felgen und automatischer Kennzeichenwechsel. |
| Apparat-Ladepark Sachsen-Allee | Chemnitz | Tankstellen & Ladeparks, Bezirke & Story | 50,8452° N · 12,9373° E | Besetzt | Digitaler Euro · Social-Score-Prüfung | Apparat-Schnellladepark am Einkaufszentrum: Laden nur mit gültigem Social Score. Bei Fahndung sperren die Säulen oder lösen stillen Alarm aus – Trafos lassen sich im Gefecht sprengen. |
| Apparat-Tankstelle Innenstadt | Chemnitz | Tankstellen & Ladeparks | 50,8318° N · 12,9262° E | Besetzt | Digitaler Euro · Social-Score-Prüfung | Überwachte Tankstelle mit Kennzeichen-Scanner. Per Hacking-Modul überbrückbar – oder im Gefecht als Sprengfalle nutzbar. |
| Fritz-Heckert-Gebiet | Chemnitz | Bezirke & Story | 50,7925° N · 12,8930° E | Besetzt | Digitaler Euro | Plattenbau-Siedlung im Süden mit Teleschirmen und dichten Kontrollen – Treppenhaus-Gefechte und Fassadenklettern. |
| Sachsenring (Hohenstein-Ernstthal) | Westlich von Chemnitz | Bezirke & Story, Lackierereien & Tuning | 50,7915° N · 12,6878° E | Umkämpft | Bitcoin · Nachtrennen & Asphalt-Setup | Illegale Nachtrennen gegen Bitcoin-Preisgeld und Hinweise auf versteckte Sportwagen; perfekte Teststrecke für das Sachsenring-Asphalt-Setup. |
| Apparat-Checkpoint A72 | Überland | Bezirke & Story | 50,9030° N · 12,7375° E | Besetzt | Digitaler Euro · Kennzeichen-Scanner | Kontrollpunkt mit Scannern und Nagelketten am Autobahn-Zubringer – umfahren über Feldwege, durchbrechen mit Panzerung oder täuschen mit dem Kennzeichen-Wechsler. |
| Apparat-Checkpoint B95 | Überland | Bezirke & Story | 50,8601° N · 12,8662° E | Besetzt | Digitaler Euro · Kennzeichen-Scanner | Straßensperre auf der B95 Richtung Leipzig – klassischer Punkt für Konvoi-Überfälle und Fluchtfahrten. |
| Überland & Felder | Überland | Bezirke & Story | 51,0000° N · 12,6400° E | Umkämpft | – | Landstraßen, Felder und Dörfer zwischen Chemnitz und Leipzig: Abkürzungen mit Offroad-Fahrwerk, Schmuggel und Verfolgungsjagden. |
| Schmuggler-Scheune an der Zwickauer Mulde | Überland | Schwarzmarkt, Tankstellen & Ladeparks | 50,9547° N · 12,7553° E | Umkämpft | Bitcoin · Treibstoff, Kanister & Not-Akkus | Abgelegener Umschlagplatz am Fluss: Benzinkanister, Not-Akku-Booster und Schmuggelware für die Fahrt über Land. |
| Apparat-Schnellladepark Rasthof A72 | Überland | Tankstellen & Ladeparks | 51,0775° N · 12,5524° E | Besetzt | Digitaler Euro · Social-Score-Prüfung | Größter Schnellladepark der Region mit Tankstelle – schnell, aber voller Kameras und Patrouillen. Säulen per Hacking überbrücken oder Trafos taktisch sprengen. |
| Tagebau-Pisten | Überland (südlich von Leipzig) | Bezirke & Story | 51,1500° N · 12,4000° E | Umkämpft | – | Staubige Pisten und Abraumhalden ehemaliger Tagebaue – Offroad-Abkürzungen abseits der Checkpoints. |
| Leipzig-Zentrum | Leipzig | Bezirke & Story | 51,3403° N · 12,3750° E | Besetzt | Digitaler Euro | Zweites Machtzentrum des Apparats mit Teleschirmen, Kontrollen und Fahndungswagen. |
| Apparat-Tankstelle Leipzig-Zentrum | Leipzig | Tankstellen & Ladeparks | 51,3452° N · 12,3925° E | Besetzt | Digitaler Euro · Social-Score-Prüfung | Überwachte Tankstelle mit Ladesäulen am Stadtring – sperrt bei niedrigem Score oder aktiver Fahndung. |
| Grünau | Leipzig | Bezirke & Story | 51,3195° N · 12,2840° E | Besetzt | Digitaler Euro | Plattenbau-Meer mit Teleschirmen und Dächern für Scharfschützen-Einsätze. |
| Versteck Leipzig-Plagwitz | Leipzig | Unterschlüpfe, Lackierereien & Tuning, Tankstellen & Ladeparks | 51,3282° N · 12,3383° E | Sicherer Hafen | Bitcoin · Versteck, Lackiererei & Offline-Ladepunkt | Unterschlupf in einer alten Fabriketage mit Lackiererei, Untergrund-Zapfsäule und Offline-Ladepunkt – Basis für Einsätze in Grünau und am Völkerschlachtdenkmal. |
| Connewitz | Leipzig | Bezirke & Story, Schwarzmarkt | 51,3033° N · 12,3720° E | Umkämpft | Bitcoin im Untergrund | Das Banner hängt bereits zerrissen: Widerstandsnest mit Untergrund-Händlern für Munition und Mods. |
| Völkerschlachtdenkmal | Leipzig | Bezirke & Story | 51,3123° N · 12,4133° E | Besetzt | Digitaler Euro · Hochsicherheit | Monumentale Lichtanlage des Apparats – Ziel großer Sabotage-Einsätze. |
| Cospudener See | Südlich von Leipzig | Bezirke & Story | 51,2690° N · 12,3470° E | Umkämpft | – | Seenlandschaft ohne Banner: ruhiger Rückzugsraum, Bootsschmuggel und Uferwege für Fluchten. |
| Markranstädt | Westlich von Leipzig | Bezirke & Story | 51,3026° N · 12,2205° E | Besetzt | Digitaler Euro | Barrikaden des Apparats am Weg nach Seebenisch – Schauplatz schwerer Gefechte in Akt 4–5. |
| Seebenisch, Angerstraße 21 | Südwestlich von Leipzig | Unterschlüpfe, Tankstellen & Ladeparks | 51,2676° N · 12,2321° E | Sicherer Hafen | Bitcoin · Solar-Speicher & Wallbox (offline) | Der blinde Fleck des Netzwerks: Walters Werkstatt und Kurzwellensender, Offline-Flashing, Offline-Ladepunkt mit Solar- und Batteriespeicher – hier kehrt die Farbe zuerst zurück. |
| Apparat-Schnellladepark Chemnitz-Nord (A4) | Chemnitz | Tankstellen & Ladeparks | 50,8741° N · 12,9080° E | Besetzt | Digitaler Euro · Social-Score-Prüfung · 24 Schnelllader | Schnellladepark direkt an der Anschlussstelle Chemnitz-Nord: Wer ohne gültigen Score lädt, wird am Kennzeichen-Scanner der Auffahrt gemeldet. Trafo-Station sprengbar, um Verfolger auf der A4 auszubremsen. |
| Apparat-Tankstelle Leipziger Straße (Kaßberg) | Chemnitz | Tankstellen & Ladeparks | 50,8481° N · 12,8979° E | Besetzt | Digitaler Euro · Social-Score-Prüfung | Funktionärs-Tankstelle am Rand des Kaßbergs: Bezahlung nur mit programmiertem Digitalem Euro, Kraftstoff-Kontingente je nach Social Score. Treffpunkt der Zivilstreifen – ideal zum Abhören. |
| Apparat-Tankstelle Gablenz / Südring | Chemnitz | Tankstellen & Ladeparks | 50,8158° N · 12,9623° E | Besetzt | Digitaler Euro · Social-Score-Prüfung | Große Ring-Tankstelle mit Waschstraße und Kontrollposten am Südring – gesperrte Zapfsäulen bei Fahndung, Kraftstofftanks als explosive Falle im Gefecht. |
| Gehackte Ladesäule Schloßberg | Chemnitz | Tankstellen & Ladeparks | 50,8462° N · 12,9083° E | Umkämpft | Bitcoin · gehackter Apparat-Ladepunkt | Eine von Katjas Zelle umprogrammierte Apparat-Ladesäule wenige Schritte von der Salzstraße 37: lädt anonym gegen Bitcoin, solange der Hack nicht entdeckt wird – nach zu vielen Ladevorgängen droht eine Razzia. |
| Tankstelle & Schnelllader Hohenstein-Ernstthal | Westlich von Chemnitz | Tankstellen & Ladeparks | 50,8030° N · 12,7150° E | Umkämpft | Digitaler Euro · Social-Score-Prüfung · nachts von Ricos Crew überbrückt | Apparat-Tankstelle mit Schnelllader am Sachsenring. Tagsüber Social-Score-Prüfung, nachts überbrückt Ricos Crew die Säulen für die illegalen Rennen – Startpunkt der Sachsenring-Nachtrennen. |
| Apparat-Tankstelle Borna (B95) | Überland | Tankstellen & Ladeparks | 51,1225° N · 12,4985° E | Besetzt | Digitaler Euro · Social-Score-Prüfung | Letzte Tankstelle vor dem Leipziger Sperrgürtel an der B95 – mit Kennzeichen-Scanner, Drohnen-Pad und Konvoi-Tankstopp. Perfekter Ort für Hinterhalte auf Versorgungs-Lkw. |
| Apparat-Ladepark Grünau | Leipzig | Tankstellen & Ladeparks | 51,3148° N · 12,2958° E | Besetzt | Digitaler Euro · Social-Score-Prüfung | Ladepark zwischen Plattenbauzeilen und Lützner Straße – E-Autos laden nur mit Score-Freigabe. Die Ladekabel-Masten tragen zugleich Teleschirme und Kameras. |
| Apparat-Tankstelle Markkleeberg (Cospudener See) | Südlich von Leipzig | Tankstellen & Ladeparks | 51,2788° N · 12,3712° E | Besetzt | Digitaler Euro · Social-Score-Prüfung | Tankstelle mit Bootsanleger-Shop an der B2 zwischen Markkleeberger und Cospudener See – Kontrollpunkt für den Seen-Zugang in Mission M10. |

### Hauptmissionen

| Mission | Akt | Ort | Lage (WGS84) | Mechaniken | Ablauf |
| --- | --- | --- | --- | --- | --- |
| M01 – Kein Anschluss | Akt 1 | Schloßberg & Salzstraße 37 | 50,8452° N · 12,9128° E | Laufen, Kamerakegel meiden, Untertauchen | Nach der Fahndungsmeldung entkommt Stephan zu Fuß einer Zivilstreife, schlägt sich durch die Hinterhöfe der Salzstraße 37 und trifft dort auf Katja und Das Echo. |
| M02 – Stille über dem Teich | Akt 1 | Schloßkirche & Schloßteich | 50,8408° N · 12,9165° E | Fassadenklettern, Störsender, Farbrückkehr | Stephan klettert nachts an den Mauern rund um die Schloßkirche nach oben und legt den ersten Überwachungsknoten lahm. Der Schloßberg bekommt Farbe zurück und am Lulatsch leuchtet das erste Segment auf. |
| M03 – Blinder Winkel | Akt 1 | Küchwald & Sonnenberg | 50,8485° N · 12,9345° E | Stealth im Wald, Autofahren, Fahrzeug entchippen | Im nebligen Küchwald übernimmt Stephan geheime Daten außerhalb von Brandts Drohnen-Netz, fährt weiter zum Sonnenberg und lässt bei Rico seinen ersten Fluchtwagen entchippen – kurz bevor Kommandantin Voss eine Razzia startet. |
| M04 – Lichtung im Nebel | Akt 1 | Küchwald & Kaßberg | 50,8500° N · 12,8975° E | Heimliches Treffen, Beschattung abschütteln, Klettern | Eine geheime Botschaft führt Stephan zurück in den Küchwald, wo er Camila Oliveira aus der Parteifalte trifft. Als neu zugezogene Brasilianerin steht sie unter verschärfter Beobachtung – trotz Katjas Misstrauen beginnt ihre verbotene Beziehung, und Camila liefert Stephan über ein Dachzimmer am Kaßberg die ersten Routenpläne. |
| M05 – Geister am Brühl | Akt 1 | Brühl & Roter Turm (Chemnitz) | 50,8395° N · 12,9218° E | Mini-Wanzen, Richtmikrofon, Fassadenklettern | In den stillgelegten Passagen am Brühl verwanzt Stephan ein Geheimtreffen von Ingo Falks Zensoren, belauscht sie über das Richtmikrofon vom Dach nahe dem Roten Turm und erfährt von Marens Verlegung in den Raum Leipzig. |
| M06 – Stahlwerk-Schatten | Akt 1 | Altendorf / Industriegebiet & Güterbahnhof | 50,8328° N · 12,8735° E | C4-Sabotage, Störsender erbeuten, Stealth | Stephan infiltriert Brandts Drohnen- und Waffendepot in den dunklen Backsteinhallen von Altendorf, erbeutet seinen ersten tragbaren Funk-Störsender und sprengt die Versorgungsanlage – das Industriegebiet gewinnt Farbe zurück. |
| M07 – Nachtschicht am Ring | Akt 2 | Überlandstrecke & Sachsenring | 50,8050° N · 12,7050° E | Überlandfahrt, Checkpoints, illegales Rennen, Verkleidung | Ausbruch aus Chemnitz vorbei an Voss' Straßensperren Richtung Hohenstein-Ernstthal. Stephan gewinnt ein illegales Nachtrennen am Sachsenring und erbeutet Dienstpapiere sowie eine Techniker-Uniform von Brandts Sektion. |
| M08 – Lautlos im Sektor | Akt 2 | Kaßberg-Depot → Überland → Seebenisch | 50,8285° N · 12,8985° E | Infiltration, Tesla-Diebstahl unter Live-Tracking, Verfolgungsjagd, Offline-Flash | Camila verrät Stephan den Standort eines streng bewachten roten Tesla Model S Plaid der Technischen Sektion. Stephan stiehlt den Wagen, entkommt unter Erich Brandts aktivem Live-Tracking den Drohnen und Zivilstreifen und bringt ihn zu Walter nach Seebenisch, wo der Tesla komplett offline geflasht wird. |
| M09 – Frequenzbruch | Akt 2 | Heckert-Gebiet (Morgenleite / Markersdorf) | 50,7955° N · 12,8985° E | Stealth-Fahrt im Tesla, Plattenbau-Klettern, Funkmast kapern | Im lautlosen roten Tesla kehrt Stephan unbemerkt nach Süd-Chemnitz zurück, erklimmt die Wohnblöcke des Heckert-Gebiets und kapert den Haupt-Funkmast. Walters Kurzwellensender samt Camilas brasilianischer Musik erreicht nun den ganzen Sektor. |
| M10 – Unter den Brücken | Akt 3 | Zwenkauer & Cospudener See → Leipzig-Plagwitz | 51,2930° N · 12,3395° E | Ufer-Fahrt, EMP-Gewehr-Test, Klettern am Kanal | Entlang der nebligen Seen fährt Stephan nach Leipzig-Plagwitz, knüpft am Karl-Heine-Kanal Kontakte zum Leipziger Untergrund und testet Walters neues gerichtetes EMP-Gewehr gegen Brandts Patrouillen-Drohnen. |
| M11 – Beton und Augen | Akt 3 | Leipzig-Grünau | 51,3245° N · 12,2770° E | Verkleidung, Klettern an Plattenbauten, Teleschirm hacken | In Techniker-Verkleidung infiltriert Stephan Brandts Datenknoten in der Plattenbau-Festung Grünau, kapert einen von Ingo Falks Teleschirmen zur Ablenkung und findet Marens genauen Aufenthaltsort. |
| M12 – Ausgangssperre | Akt 3 | Leipzig-Connewitz & Clara-Zetkin-Park | 51,3170° N · 12,3630° E | Raketenwerfer, Straßenkampf, Evakuierung | Kommandantin Sabine Voss verhängt nach dem Datenraub eine Großrazzia in Connewitz. Stephan erbeutet einen schultergestützten Raketenwerfer, durchbricht die gepanzerten Sperrfahrzeuge und sichert die Flucht der Leipziger Informanten. |
| M13 – Schatten am Monument | Akt 4 | Völkerschlachtdenkmal → Markranstädt → Seebenisch | 51,3185° N · 12,4215° E | Große Sabotage, Klettern, Verfolgungsjagd | Während Ingo Falks und Dr. Kästners pompöser Funktionärs-Feier klettert Stephan das Völkerschlachtdenkmal hinauf und sprengt die Licht- und Funkanlage. Anschließend entkommt er Voss' Blockaden in Markranstädt bis in Walters farbige Zuflucht in der Angerstraße 21. |
| M14 – Konvoi auf der B173 | Akt 4 | Überlandstrecke Markranstädt → Chemnitz | 51,1300° N · 12,5300° E | EMP-Granaten, Konvoi-Überfall, Verfolgungsjagd im Tesla | Dr. Kästner enttarnt Camila und lässt sie gemeinsam mit Maren in einem gepanzerten Konvoi nach Chemnitz bringen. Stephan stoppt den Konvoi unterwegs mit EMP-Granaten und dem roten Tesla – kann Maren aus dem Hinterhalt locken, doch Kästner zieht sich mit Camila in die Parteifalte zurück. |
| M15 – Sturm auf den Lulatsch | Akt 5 | Heizkraftwerk / Bunter Schornstein & Innenstadt | 50,8522° N · 12,9262° E | Großangriff, C4-Sabotage, Raketenwerfer, Endkampf gegen Voss | Kurz vor dem Finale schaltet Stephan die Notstrom- und Richtfunk-Zentrale am Heizkraftwerk aus, bricht Sabine Voss' letzten Sperrring in Chemnitz und lässt den gesamten Bunten Schornstein in voller Farbe aufleuchten. |
| M16 – Sektor C abschalten | Akt 5 | Parteifalte & Karl-Marx-Monument (Chemnitz) | 50,8375° N · 12,9258° E | Alle Mechaniken: Fahren, Verkleidung, Klettern, EMP, Hacking | Mit den Codes aus Grünau und Walters Ausrüstung stürmt Stephan die Parteifalte am Nischel, stellt Dr. Kästner in der Überwachungszentrale, befreit Camila und Maren und schaltet den Apparat endgültig ab. |

### Nebenmissionen

| Mission | Reihe | Ort | Lage (WGS84) | Belohnung | Ablauf |
| --- | --- | --- | --- | --- | --- |
| N01 – Sektorkommandanten-Jagd | Freeplay-Zieljagd (wie Generäle in The Saboteur) | Kaßberg-Villen & gesamte Spielwelt | 50,8295° N · 12,9085° E | schwächerer Apparat-Einfluss, weniger Patrouillen, Skill-Fortschritt | Hochrangige Apparat-Offiziere und Sektorkommandanten zeigen sich bei Propaganda-Ansprachen, in Konvois und in abgesperrten Villen auf dem Kaßberg – stets mit 2 Elite-Leibwächtern. Leise per Scharfschützengewehr, verkleidet mit Wurfmesser oder per C4-Hinterhalt ausschalten. |
| N02 – Schwarzmarkt-Konvoi | Konvoi-Reihe (Bitcoin) | Mulde-Scheune → B95 → Schwarzmarkt Sonnenberg | 50,9250° N · 12,7950° E | Bitcoin, Rabatte bei Schwarzmarkt-Händlern | Begleite einen Schmuggler-Konvoi mit Kanistern, Not-Akkus und chipfreien Ersatzteilen von der Schmuggler-Scheune an der Zwickauer Mulde über die B95 bis zum Schwarzmarkt am Sonnenberg – vorbei am Checkpoint B95 und an Drohnen-Patrouillen. |
| N03 – Funk-Relay-Sabotage | Walters Kurzwellen-Netz | Seebenisch, Tagebau-Halden & Überland | 51,2540° N · 12,2510° E | volle Radio-Reichweite & neue Musiksender | Sprenge Apparat-Störsender auf Strommasten und Abraumhalden und montiere Walters Funk-Relays auf Kirchtürmen und Schornsteinen – damit freie Musik und Bitcoin-Transaktionen auch gegen die Netzzensur durchkommen. |
| N04 – Sachsenring-Nachtrennen | Ricos Untergrund-Serie | Sachsenring (Hohenstein-Ernstthal) | 50,7870° N · 12,6790° E | neue Fahrzeuge, Analog-Klassiker & Tesla-Tuning | Illegale Nachtrennen und Zeitfahrten auf der gesperrten Rennstrecke – Start an der überbrückten Tankstelle Hohenstein-Ernstthal, während Apparat-Streifen die Zufahrten von der A4 abriegeln. |
| N05 – Versteck-Befreiung | Katjas Befreiungs-Reihe | Markranstädt (Apparat-Zone) | 51,2905° N · 12,2150° E | neuer Unterschlupf, Farbrückkehr im Viertel | Ein ausgehobenes Widerstandsversteck in Markranstädt wird vom Apparat als Falle genutzt: Wachen ausschalten, Gefangene befreien und mit entchippten Wagen über die Landstraße nach Seebenisch bringen. |
| N06 – Teleschirm-Hijack | Freeplay-Sabotage | Leipzig-Zentrum (Augustusplatz & Innenstadtring) | 51,3392° N · 12,3830° E | Sektor-Einfluss & Farbschübe | Kapere die großen Teleschirme am Innenstadtring mit dem Netz-Decoder und sende Camilas verbotene Archivbilder statt Faktenkorrektur – danach bricht eine Fahndungswelle los. |

### Weitere Kartenbeschriftungen

| Merkmal | Inhalt |
| --- | --- |
| Ortsnamen | LEIPZIG · CHEMNITZ · ÜBERLAND · SACHSENRING · SEEBENISCH · BORNA · HOHENSTEIN-ER. · PENIG · ROCHLITZ · GLAUCHAU · MARKKLEEBERG · MARKRANSTÄDT · ZWENKAU · KASSBERG · SONNENBERG · ALTENDORF · KÜCHWALD · GABLENZ · HECKERT-GEBIET · SCHLOSSBERG |
| Straßen | A4 · A72 · A38 · B95 · B2 · B173 · B175 · Brückenstraße · Straße der Nationen · Theaterstraße · Leipziger Straße · Salzstraße · Südring · Zwickauer Straße · Dresdner Straße · Annaberger Straße · Bahnhofstraße (Chemnitz) · Innenstadtring · Jahnallee · Lützner Straße · Karl-Liebknecht-Straße · Prager Straße · Karl-Heine-Straße · Straße des 18. Oktober · Bornaische Straße · Antonienstraße |
| Seen | Schloßteich · Kulkwitzer See · Markkleeberger See · Cospudener See · Störmthaler See · Zwenkauer See |
| Flüsse | Karl-Heine-Kanal · Weiße Elster · Zwickauer Mulde · Chemnitz (Fluss) · Pleiße |

## Fahndungssystem (Sektor-Alarm 1–5)

*Verbindet GTA-Eskalation, den roten Alarmkreis aus The Saboteur und Zeugen-/Kennzeichen-Mechaniken aus Mafia mit dem Apparat und Social Score.*

Jedes Vergehen im Überwachungsstaat – vom Verkehrsverstoß vor einer Kamera über ein gechipptes Diebstahlfahrzeug bis zur Großsabotage – eskaliert über fünf klar abgestufte Alarmstufen. Anders als im reinen Arcade-Modus merkt sich das System (wie in Mafia) Kennzeichen, Fahrzeugfarbe und Kleidung, während ein roter Alarmkreis (wie in The Saboteur) anzeigt, wie weit der Suchradius reicht.

### Stufe 1 · Verdacht

> **Stufe 1 · Mafia-Stil (Ordnungswidrigkeit & Zeugen)**
>
> Zivilfahnder und Fußstreifen nähern sich, fordern Digital-Euro-ID / Ausweis und versuchen eine Festnahme ohne sofortigen Schusswaffengebrauch.

| Kategorie | Bezeichnung | Beschreibung |
| --- | --- | --- |
| Auslöser | **Wodurch diese Stufe startet** | Rote Ampel oder Rasen vor Apparat-Kameras, Betreten einer Sperrzone, Fahren eines gechippten Diebstahlwagens oder gesperrter Social Score an einer Apparat-Tankstelle. |
| Flucht & Abbau | **Wie Stephan die Fahndung loswird** | Ruhig aus dem Sichtfeld verschwinden, dunkle Gasse oder Dach nutzen, Verkleidung wechseln oder unauffällig das Fahrzeug tauschen. |

### Stufe 2 · Bezirk

> **Stufe 2 · GTA & The Saboteur (Bezirksfahndung & roter Alarmkreis)**
>
> Ein roter Alarmkreis (wie in The Saboteur) legt sich um den Tatort. Streifenwagen, gemischte Patrouillen (Soldaten + Kontroll-Androiden Typ O-1) und Spähdrohnen schwärmen aus; Kennzeichen-Scanner schlagen an.

| Kategorie | Bezeichnung | Beschreibung |
| --- | --- | --- |
| Auslöser | **Wodurch diese Stufe startet** | Offene Sabotage, Schusswechsel, Abschuss einer Spähdrohne oder Flucht vor einer Kontrolle. |
| Flucht & Abbau | **Wie Stephan die Fahndung loswird** | Aus dem roten Alarmkreis entkommen und Sichtlinie brechen (Dächer, Küchwald, Plagwitzer Kanäle), Kennzeichen-Wechsler aktivieren oder in eine Lackiererei fahren. |

### Stufe 3 · Geheimdienst

> **Stufe 3 · Geheimdienst-Alarm (Gestapo-/Fahndungs-Eskalation)**
>
> Geheimdienst-Agenten in mattschwarzen Apparat-Fahndungswagen (durchschauen schwache Verkleidungen!), gepanzerte Mannschaftstransporter, Straßensperren mit Nagelketten und sofortige Social-Score-Sperre im Bezirk.

| Kategorie | Bezeichnung | Beschreibung |
| --- | --- | --- |
| Auslöser | **Wodurch diese Stufe startet** | Schwere Sabotage (Teleschirm-Turm, Checkpoint-Sprengung, Konvoi-Überfall) oder mehrere ausgeschaltete Streifen. |
| Flucht & Abbau | **Wie Stephan die Fahndung loswird** | Untergrund-Lackiererei gegen Bitcoin (Umlackieren + Kennzeichenwechsel), EMP gegen Verfolger oder ungesehen einen Unterschlupf erreichen. |

### Stufe 4 · Abriegelung

> **Stufe 4 · Sektor-Abriegelung (Voss' Einsatzkommandos)**
>
> Kommandantin Voss schickt Elite-Einsatzkommandos, Vollstrecker-Androiden Typ V-4, Robodogs und Suchscheinwerfer-Drohnen; Brücken und Ausfallstraßen (A72/B95) werden abgeriegelt.

| Kategorie | Bezeichnung | Beschreibung |
| --- | --- | --- |
| Auslöser | **Wodurch diese Stufe startet** | Ausschalten eines Sektorkommandanten, Großsprengungen oder Überfall auf Apparat-Depots. |
| Flucht & Abbau | **Wie Stephan die Fahndung loswird** | Offroad-Abkürzungen (Überland, Tagebau-Pisten), Flucht in den lautlosen roten Tesla Model S Plaid, Rückzug in befreite bunte Stadtteile oder direkt nach Seebenisch. |

### Stufe 5 · Ausnahmezustand

> **Stufe 5 · Ausnahmezustand (Totaler Apparat-Zugriff)**
>
> Militärische Apparat-Sonderfahrzeuge (Boxer-Radpanzer, Dingo 2, Fennek), totale Straßensperren in der gesamten Stadt und dauerhafte Drohnen-Hetzjagd.

| Kategorie | Bezeichnung | Beschreibung |
| --- | --- | --- |
| Auslöser | **Wodurch diese Stufe startet** | Frontalangriff auf Parteifalte, Lulatsch, Völkerschlachtdenkmal oder Kästners Führungsstab. |
| Flucht & Abbau | **Wie Stephan die Fahndung loswird** | Kein normaler Kampf auf offener Straße mehr sinnvoll – Durchbruch mit Panzerung/EMP/Raketenwerfer in ein sicheres Versteck, einen befreiten Sektor oder den blinden Fleck in Seebenisch. |
| The Saboteur | **Roter Alarmkreis & Dach-Flucht** | Sobald Stephan die Sichtlinie bricht (über Dächer, Hinterhöfe, Küchwald oder Kanäle) und die rote Suchzone verlässt, klingt der Alarm langsam ab – es sei denn, eine Spähdrohne oder Kamera erfasst ihn erneut. |
| Mafia | **Zeugen, Kennzeichen & Kleidungswechsel** | Apparat-Kameras, Scanner und treue Bürger melden Kennzeichen und Aussehen. Wer Zeugen oder Funker rechtzeitig stoppt, Kameras blendet (z. B. mit Röster oder Karmesin-Brecher) oder ungesehen Auto und Kleidung wechselt, verliert Verfolger deutlich schneller. |
| GTA | **Lackierereien & Unterschlüpfe (Bitcoin)** | Die vier versteckten Lackierereien (Brühl, Sonnenberg, Ricos Werkstatt, Plagwitz) lackieren um, wechseln das Kennzeichen und löschen Fahndungsmarker gegen Bitcoin. Ungesehen einen Unterschlupf oder befreite, farbige Viertel zu erreichen, bricht die Suche ebenfalls ab. |
| Sektor C | **Social Score & Digitaler Euro bei Fahndung** | Ab Stufe 2–3 friert der Apparat Stephans offizielles Profil im Bezirk ein: Apparat-Tankstellen und Schnellladeparks sperren sofort oder senden stillen Alarm – nur gehackte Säulen und der Bitcoin-Untergrund bleiben offen. |

## Spielmechaniken & Atmosphäre

| Kategorie | Bezeichnung | Beschreibung |
| --- | --- | --- |
| Tageszeit | **Dynamischer Tag-Nacht-Zyklus** | Tag, Dämmerung und Nacht wechseln fließend. Nachts suchen Suchscheinwerfer und rote Androiden-Visiere die Straßen ab, dafür bieten Dunkelheit und Schatten deutlich stärkere Stealth-Vorteile; tagsüber sind Straßen voller, Verkleidungen wichtiger. |
| Wetter | **Sonne, Regen und Schnee** | Regen verwandelt die Straßen in nasse, spiegelnde Noir-Kulissen und dämpft Schritte; dichter Schneefall reduziert die Sicht, während rote Banner und Visiere durch das Treiben glühen; Sonne bringt weite Sicht für Scharfschützen und Drohnen. |
| Jahreszeiten | **Vom Winter zum Sommer – nach Missionsfortschritt** | Akt I beginnt im tiefen Winter mit Schnee, Kälte und maximaler Schwarz-Weiß-Härte. In Akt II–III setzen Tauwetter und Frühling mit viel Regen ein, und mit dem Fortschritt bis zum Finale in Akt V erreicht die Welt den vollen Sommer mit Sonne – parallel zur Farbrückkehr der befreiten Stadt. |
| Visuals | **Farbrückkehr & Bunter Schornstein (Lulatsch)** | Befreite Viertel wechseln dynamisch von Schwarz-Weiß-Noir zu voller Farbe. Am Lulatsch leuchtet pro befreitem Chemnitzer Stadtteil ein weiteres Farbsegment auf. |
| Audio | **Autoradio: Propaganda vs. Kurzwellensender Seebenisch** | In grauen Zonen laufen kühle 1984-Durchsagen und Faktenkorrekturen. Der Ausbau des Senders in der Angerstraße 21 schaltet freie Untergrund-Musik frei – inklusive brasilianischer Rhythmen und Stücke, die Camila heimlich an Walter weitergibt. |
| Fahrzeuge | **Entchippte Wagen & Werkstatt** | Normale Straßenfahrzeuge haben Tracking-Chips und verraten dich nach kurzer Zeit. In Seebenisch und der Salzstraße 37 werden Autos entchippt, getarnt und für den Sachsenring getunt. |
| Stealth | **Verkleidungen & Abweichungs-Alarm** | Techniker- und Ordnungsbehörden-Kleidung ermöglicht Zugang zu Sperrzonen. Rennen oder Klettern im Kamerakegel löst eine Abweichungsmeldung für Drohnen und Zivilstreifen aus. |
| Sabotage | **Teleschirme hacken & Fassadenklettern** | Neben Sprengungen lassen sich Teleschirme an der Parteifalte, am Nischel oder in Grünau kapern, um kurzzeitig echte Bilder und Farbe als Ablenkung zu senden. |
| Währung | **Digitaler Euro (Social Score) vs. Bitcoin (Untergrund)** | Der Apparat zwingt die Bevölkerung in den programmierbaren Digitalen Euro: Jeder Einkauf wird protokolliert, Guthaben sind an den Social Score gekoppelt und können regional, nach Warengruppe oder bei Abweichung sofort gesperrt werden. Der Untergrund zahlt dagegen ausschließlich in Bitcoin als Zeichen für Freiheit und Unabhängigkeit – bei Schwarzmarkt-Händlern, Mechanikern und für Ausrüstungs-Upgrades sowie als Belohnung für Sabotageakte und ausgeschaltete Offiziere (über Offline-Wallets und Walters Funk-Relays in Seebenisch auch gegen Netzzensur nutzbar). |
| Tuning | **Fahrzeug-Tuning in Ricos Werkstatt (Bitcoin)** | Vier Tuning-Bereiche: Motor & Antrieb (Turbo, Abgasanlage, Getriebe, Einspritzung bzw. Software-Unlock, Dual-Motor-Boost, Rekuperation, Hochleistungs-Akku), Panzerung & Schutz, Tarnung & Elektronik (Offline-Flashing, Kennzeichen-Wechsler, Jammer, Tarn-Optik) sowie Fahrwerk & Bereifung (Winter-, Sachsenring- und Offroad-Setup). Details auf der Fuhrpark-Page. |
| Schaden | **Einstellbares Fahrzeug-Schadensmodell (4 Stufen)** | Von GTA-Arcade über GTA-VI-Balance bis zur BeamNG-nahen Simulation – umgesetzt in UE5 mit Chaos Vehicles, Echtzeit-Deformation und Komponentenschäden (Motor, Reifen, Akku, Lenkung). Details auf der Fuhrpark-Page. |
| Energie | **Tankstellen, Ladesäulen & Schnellladeparks** | Verbrenner verbrauchen Kraftstoff, E-Fahrzeuge haben Akku-Reichweite, die bei Winterkälte und Vollgas sinkt. Apparat-Stationen akzeptieren nur Digitalen Euro mit gültigem Social Score und sperren oder melden bei Fahndung – sie lassen sich per Hacking überbrücken oder im Gefecht sprengen. Untergrund-Zapfsäulen und Offline-Ladepunkte in den Verstecken laufen über Bitcoin. |
| Fahndung | **Lackierereien & Fahndungs-Reset** | Versteckte Lackierereien am Brühl, am Sonnenberg, in Ricos Werkstatt und in Leipzig-Plagwitz lackieren neu, wechseln das Kennzeichen und löschen visuelle Fahndungsmarker – das senkt oder löscht das Fahndungslevel gegen Bitcoin. |
| Waffen-Mods | **Modifikationen an der Werkbank (Bitcoin & Apparat-Technik)** | Im Dachgeschoss der Salzstraße 37, in Verstecken und bei Schwarzmarkt-Händlern lassen sich Lauf & Mündung, Optik, Magazin & Munition sowie Griff & Schaft umbauen – bis hin zu EMP-Induktionsspulen, Farbkapseln und Überladungs-Kondensatoren für unkonventionelle Waffen wie „Tacker-9“, „Blitzbogen“, „Röster“, „Stahlseil“ und „Karmesin-Brecher“. Details im Waffen- & Technik-Katalog. |
| Patrouillen | **Gemischte Apparat-Patrouillen: Soldaten & humanoide Roboter** | In unbefreiten Sektoren patrouillieren Apparat-Soldaten und Ordnungstruppen regelmäßig durch Straßen, Plätze und Checkpoints – je nach Sicherheitsstufe des Bezirks und Alarmstufe gemischt unterstützt durch humanoide Roboter. Standard sind 2–3 Soldaten plus 1 Kontroll-Androide Typ O-1; bei hohem Alarm oder in Hochsicherheitszonen kommen Robodogs, Drohnen oder Vollstrecker Typ V-4 hinzu. Taktisch geben die Soldaten Deckung, melden Verdächtige und flankieren, während O-1-Androiden als gepanzerte Spitze agieren. Genau diese Spitze lässt sich per EMP, Hacking oder Sabotage gezielt ausschalten oder kurzzeitig gegen die eigene Patrouille wenden. |
| Risiko | **Camilas „Schattenprotokoll“ (Risiko-Belohnung aus der Parteifalte)** | Aus der Parteifalte kann Camila Stephan aktiv in der Open World unterstützen: Sie schaltet Kameras in einem Bezirk kurzzeitig blind, leitet Patrouillen-Routen um oder wäscht seinen Social Score für etwa 10 Minuten weiß. Risiko: Je häufiger und auffälliger Stephan diese Hilfe im selben Bezirk nutzt, desto höher steigt Dr. Kästners Verdachts-Meter gegen Camila. Der Spieler muss ständig abwägen zwischen taktischem Vorteil und Camilas Schutz. |
| Propaganda | **Dynamische „Faktenkorrektur“ in Echtzeit** | Direkt nach größeren Missionen und Sabotageakten berichten die Teleschirme und das Apparat-Radio sofort die zensierte, umgeschriebene Version von Stephans eigener Tat – etwa „Routine-Wartung am Völkerschlachtdenkmal“, „Gasleck im Küchwald“ oder „Kurzschluss am Schloßberg“. Erst wenn das Viertel befreit ist, sendet Walters Kurzwellensender aus Seebenisch die echte Geschichte. So reagiert die Propaganda-Welt direkt und spürbar auf jede Aktion des Spielers. |
| Blackout | **Blackout-Schleichen im Noir-Look** | Durch gezielte Sabotage lokaler Umspannwerke oder Trafostationen fällt ein ganzer Stadtteil nachts in komplette Dunkelheit. Visuelles und spielerisches Highlight im Noir-Stil: Nur noch die kalt-roten Visiere der Kontroll-Androiden (Typ O-1), Drohnen-Suchscheinwerfer, Notstrom-Teleschirme und einzelne Taschenlampen leuchten durch Nebel und Schatten – ideal für lautlose Infiltrationen und Fluchten. |
| Tarnung | **Straßenbahnen (CVAG & LVB) & Menschenmengen als Tarnung** | Funktionierende Straßenbahnen in Chemnitz (CVAG) und Leipzig (LVB) fahren auf festen Linien durch die Stadt. Bei niedriger Fahndungsstufe kann Stephan in der Menge einsteigen und unauffällig untertauchen – oder per Parkour auf dem Dach mitfahren, um Kontrollpunkte, Straßenbarrikaden und Scanner zu umgehen. |
| Nahkampf | **Flüssiger, beweglicher Nahkampf (Ausweich- & Konter-Stil)** | Statt schwerfälligem Prügeln nutzt Stephan einen schnellen, beweglichen Nahkampfstil mit Ausweichen, Kontern und Schwung-Takedowns – inspiriert von Sifu und Sleeping Dogs und optimiert für enge Hinterhöfe, Treppenhäuser und Dächer. Kleine, verbotene Trainingsszenen mit Camila (etwa im Hinterhof oder im Dachzimmer am Kaßberg) schalten neue Konter- und Bewegungsmanöver frei und verbinden das Kampfsystem direkt mit ihrer Beziehung. |
| Paranoia | **Spitzel & Blockwarte (1984-Paranoia in der Nachbarschaft)** | In unbefreiten Vierteln weiß Stephan nicht sofort, welcher Nachbar im Hinterhof loyal zum Apparat ist und welcher insgeheim hilft. Mit dem Richtmikrofon oder Hinweisen aus Seebenisch lassen sich Spitzel enttarnen – oder man spielt ihnen gezielt falsche Fährten zu, um Patrouillen von einem Ziel wegzulocken. |
| Weltreaktion | **Lebendige Farbrückkehr auf der Straße (World-Reactivity)** | Sobald ein Stadtteil befreit ist, verändert sich nicht nur die Farbpalette, sondern das ganze Straßenleben: Kleine Läden öffnen wieder, Nachbarn warnen Stephan vor anrückenden Streifen, Anwohner reißen selbst die roten Apparat-Banner herunter, und aus offenen Fenstern läuft freie Musik über Walters Sender aus Seebenisch. |
| Aufklärung | **Analogkamera & tote Briefkästen (Aufklärung vor großen Einsätzen)** | Vor Hochsicherheitszielen – etwa der Parteifalte, dem Altendorf-Depot oder dem Völkerschlachtdenkmal – kundschaftet Stephan Schwachstellen, Kamerawinkel und Schichtwechsel mit einer alten, nicht vernetzten Analogkamera aus. Die belichteten Filme legt er in toten Briefkästen ab (etwa am Brühl oder am Schloßteich), damit Katja und Walter den Einsatzplan vorbereiten können. |
| Wetter-Taktik | **Spuren im Schnee & Wetter-Taktik** | Im tiefen Winter von Akt 1 hinterlassen Stephan und seine Fahrzeuge echte Fuß- und Reifenspuren im Schnee, denen Patrouillen und Spähdrohnen folgen können. Im Tauwetter und Regen von Akt 2–3 hingegen dämpft das Prasseln Stephans Schritte und verwischt Spuren, während nasse Straßen das Fahrverhalten spürbar verändern. |
| Tarnung | **Wartung als Tarnung** | Als früherer Infrastruktur-Techniker kann Stephan echte Reparaturaufträge des Apparats annehmen. So kommt er legal in gesperrte Technikräume, an Funkmasten und Trafostationen, ohne eine Uniform stehlen zu müssen. Sabotiert er dort etwas, fällt der Verdacht erst später auf ihn. |
| Fälschung | **Gefälschte Ausweise mit Ablaufzeit** | Im Untergrund gegen Bitcoin gefälschte Funktionärs-Ausweise öffnen Checkpoints und Behörden. Jeder Ausweis gilt nur eine gewisse Zeit und nur in einem Bezirk. Danach meldet der Scanner ihn als ungültig und der Sektor-Alarm steigt. |
| Parkour | **Dachlandschaft der Plattenbauten** | In Grünau, Heckert und auf dem Sonnenberg verbinden Dächer, Laufstege und stillgelegte Aufzugsschächte ganze Häuserblocks. Daraus entsteht eine zweite Ebene über den Straßen, auf der Stephan Kontrollen umgeht und bei Fahndung über die Dächer flieht. |
| Widerstand | **Untergrunddruckerei** | Im Widerstand wird eine kleine Druckerei aufgebaut, die Flugblätter und falsche Durchsagen herstellt. Verteilt Stephan sie in einem grauen Viertel, sinkt dort die Loyalität zum Apparat und die Bewohner melden ihn seltener. Wird die Druckerei entdeckt, muss er sie evakuieren. |
| Nebenmissionen | **Befreiung aus Erfassungszentren** | Nebenmissionen, in denen Stephan Menschen aus den Erfassungszentren holt, bevor sie verlegt werden. Wer befreit wird, taucht später in freien Vierteln wieder auf – als Händler, Informant oder Fahrer –, sodass sich die Hilfe sichtbar auszahlt. |

## Unreal-Engine-Umsetzung

Weil das Spiel im heutigen Chemnitz und Raum Leipzig spielt, kannst du frei verfügbare 3D-Gebäudedaten (z. B. OpenStreetMap oder sächsische LoD2-Daten) als Grundgerüst nutzen und den Noir-Effekt über ein Post-Process-Material steuern.

| Kategorie | Bezeichnung | Beschreibung |
| --- | --- | --- |
| Weltbau | **World Partition & komprimierte Überlandstrecke** | Chemnitz, Überlandstrecke, Sachsenring, Seenland, Grünau, Markranstädt und Seebenisch werden als nahtlose Zonen geladen, ohne 80 km reale Leere bauen zu müssen. |
| Shader | **Zonenbasierter Noir-Post-Process-Shader** | Entsättigt unbefreite Gebiete automatisch, behält aber gezielt Rot- und Signaltöne für Scanner, Warnlichter und Bildschirme bei. |
| Prototyp | **Erster spielbarer Ausschnitt am Schloßberg** | Salzstraße 37, Schloßkirche und Schloßteich bilden einen idealen, überschaubaren Startbereich, um Laufen, Fahren, Klettern und den Noir-Shader zuerst zu testen. |

## Projektstatus & nächste Schritte

*Stand: 17.12.2026*

- [x] Setting, Atmosphäre (The Saboteur + 1984) und 5-Akte-Story festgelegt
- [x] Schauplätze von Chemnitz bis Seebenisch und Sachsenring definiert
- [x] Kernmechaniken (Farbrückkehr, Radio, Entchippen, Verkleidung, Hacking) gesammelt
- [x] Charaktere, Gegenspieler, 1984-Liebesstory, Fuhrpark (inkl. rotem Tesla Model S Plaid), Waffen- & Messerliste, NPC-/Roboter-Konzept sowie 16 Hauptmissionen, Nebenmissionen und erweiterte Stadtteile ausgearbeitet
- [x] Gemischte Apparat-Patrouillen, Offiziers-Zieljagd als Freeplay-Typ und Entwicklungs- & Fähigkeitssystem mit 6 Zweigen ergänzt
- [x] Fuhrpark-Page mit Sonderfahrzeugen, Unterschlupf-System, Tag-Nacht-Zyklus, Wetter und Jahreszeiten-Wandel ergänzt; Protagonist heißt jetzt Stephan Richter
- [x] Fahrzeug-Tuning, Tankstellen & Ladeparks, Lackierereien, Waffen-Modifikationssystem, fünf unkonventionelle Waffen und interaktive Spielkarte ergänzt
- [x] Fünf neue Spielmechaniken ergänzt: Camilas „Schattenprotokoll“, dynamische „Faktenkorrektur“, Blackout-Schleichen, Straßenbahnen & Menschenmengen als Tarnung sowie flüssiger Nahkampf mit Trainingsszenen mit Camila
- [x] Vier weitere Spielmechaniken ergänzt: Spitzel & Blockwarte, lebendige Farbrückkehr auf der Straße, Analogkamera & tote Briefkästen sowie Spuren im Schnee & Wetter-Taktik
- [x] Fünf weitere Spielmechaniken ergänzt: Wartung als Tarnung, gefälschte Ausweise mit Ablaufzeit, Dachlandschaft der Plattenbauten, Untergrunddruckerei sowie Befreiung aus Erfassungszentren
- [x] Die 14 neuen Spielmechaniken in Hauptmissionen (M01–M16) und Nebenmissionen & Freeplay eingebaut; neue Nebenmissionen „Untergrunddruckerei am Schloßberg“ und „Befreiung aus Erfassungszentren“ ergänzt
- [ ] Unreal-Engine-Projekt aufsetzen und erstes 3D-Stadtmodell vom Schloßberg importieren
- [ ] Ersten Prototyp (Laufen, Fahren, Klettern, Noir-Shader) bauen
