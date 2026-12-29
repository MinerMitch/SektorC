# Sektor C – Game Design Document

Living concept for your open-world game in Unreal Engine: a dark, fictional present-day Chemnitz and the surrounding area of Leipzig, in the noir style of The Saboteur with surveillance elements from 1984.

**Contents**

- [Core Vision](#core-vision)
- [Characters & Antagonists](#characters--antagonists)
- [Forbidden Love Story (1984 Dynamics)](#forbidden-love-story-1984-dynamics)
- [Story in 5 Acts](#story-in-5-acts)
- [Main Missions (M01–M16)](#main-missions-m01m16)
- [Side Missions & Freeplay](#side-missions--freeplay)
- [Progression & Skills System](#progression--skills-system)
- [Fleet & Vehicles](#fleet--vehicles)
- [Companion Pages](#companion-pages)
- [Main Residence & Safe Houses](#main-residence--safe-houses)
- [Game Map](#interactive-game-map-of-sektor-c)
- [Wanted System (Sector Alert 1–5)](#wanted-system-sector-alert-15)
- [Gameplay Mechanics & Atmosphere](#gameplay-mechanics--atmosphere)
- [Implementation in Unreal Engine](#implementation-in-unreal-engine)
- [Project Status & Next Steps](#project-status--next-steps)

## Core Vision

| Item | Content |
| --- | --- |
| **Working title** | Sektor C |
| **Genre** | Open-world action-adventure (running, driving, climbing, sabotage) |
| **Setting** | Dark, fictional present-day Chemnitz extending into the area around Leipzig |
| **Style & influences** | The Saboteur (black-and-white noir with the return of color) meets George Orwell's 1984 |
| **Engine** | Unreal Engine (based on real 3D city and geospatial data) |
| **Protagonist** | Stephan, a former municipal infrastructure technician |
| **Currency** | Digital euro (programmable Apparatus control & Social Score) vs. Bitcoin (freedom currency of the underground) |
| **Target playtime** | Approx. 11–13 hrs. main story, 20–25 hrs. with side missions, 35–40+ hrs. for 100% |

> **Leitmotif**
>
> Controlled sectors are shrouded in dark black and white, with glaring red accents from scanners and screens. Every surveillance node disabled brings real color, music and life back to the world – visible all the way up to the colorful chimney of Chemnitz.

![Long deep-red fabric banner of the Apparatus with a black-and-white surveillance emblem consisting of an eye, transmission waves and monolithic columns](../images/apparat-banner.jpg)

*Faction emblem: the Apparatus banner*

The symbol of the Apparatus: long, deep-red fabric banners bearing the black-and-white surveillance emblem – a watching eye above transmission waves and brutalist monolithic columns. In all unliberated sectors they hang vertically from façades, prefabricated apartment blocks, towers, bridges and monuments, for example in enormous form on the Parteifalte behind the Nischel or on the left and right of the Völkerschlachtdenkmal. Alongside the telescreens, they are the most glaring splash of color in the gray world. When a neighborhood is liberated, the banners fall: they tear away, go up in flames or are painted over by the resistance – in Connewitz they already hang in shreds and covered in graffiti.

## Characters & Antagonists

*Filter by faction to view the resistance and the leadership of the Apparatus separately.*

![Concept art thumbnail of Stephan Richter](../images/thumb-lukas.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Protagonist | **Stephan Richter** | Former infrastructure technician for the municipal utilities. Knows the power, radio and transportation networks inside out, is an excellent driver and skillfully climbs façades. | Chemnitz / Schloßberg – main residence in the attic of Salzstraße 37 | Resistance |

![Concept art thumbnail of Camila Oliveira](../images/thumb-camila.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Lover & insider | **Camila Oliveira** | Brazilian media designer and translator who moved to Chemnitz through an exchange program shortly before the complete lockdown. The ban on leaving keeps her trapped, and she was conscripted into the fact-correction department at the Parteifalte. Having not yet internalized the gray coldness of the Apparatus, she brings genuine warmth, music and color into Stephan's world. | Parteifalte / Küchwald | Secret contact |

![Concept art thumbnail of Maren Richter](../images/thumb-maren.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Trigger | **Maren Richter** | Stephan's sister and an archivist. Before the forced alignment of society, she collected truthful reports about the Apparatus and disappeared after an ordered fact correction. | Abducted and taken toward Leipzig | Missing |

![Concept art thumbnail of Katja Brenner](../images/thumb-katja.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Resistance leader | **Katja Brenner** | Former architect and leader of the Chemnitz group Das Echo. Plans sabotage routes through backyards, across rooftops and through the Küchwald – and is initially deeply distrustful of the newly arrived Camila. | Salzstraße 37 (Schloßberg) | Resistance |

![Concept art thumbnail of Rico Nowak](../images/thumb-rico.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Mechanic & driver | **Rico Nowak** | Gruff mechanic with contacts in the illegal racing scene. Obtains black-market parts, removes the chips from the first getaway cars and provides access to the night races. | Sonnenberg / Sachsenring | Ally |

![Concept art thumbnail of Walter Seidel](../images/thumb-walter.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Radio operator & mentor | **Walter Seidel** | Elderly amateur radio operator and former sound engineer. Keeps the blind spot in Seebenisch stable, runs the secret workshop and broadcasts uncensored music over shortwave. | Seebenisch (Angerstraße 21) | Resistance |

![Concept art thumbnail of Dr. Henrik Kästner](../images/thumb-kaestner.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Director of Sektor C | **Dr. Henrik Kästner** | Cold, educated architect of the surveillance state in the style of O'Brien from 1984. He fights not with anger but with psychology, monitors foreigners particularly strictly and tries to break Stephan through Camila and Maren. | Parteifalte / Karl-Marx-Monument | Apparatus |

![Concept art thumbnail of Commander Sabine Voss](../images/thumb-voss.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Head of the public order authority | **Commander Sabine Voss** | Ruthless tactician who commands plainclothes patrols, raids in Sonnenberg and the roadblocks toward Markranstädt. She personally hunts Stephan across the entire game world. | Chemnitz & rural checkpoints | Apparatus |

![Concept art thumbnail of Ingo Falk](../images/thumb-falk.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Head of fact correction | **Ingo Falk** | The omnipresent, friendly smiling face on every telescreen and the voice on the car radio. Twists Stephan's acts of sabotage into live propaganda and stages the celebration at the Völkerschlachtdenkmal. | Parteifalte / Völkerschlachtdenkmal | Apparatus |

![Concept art thumbnail of Erich Brandt](../images/thumb-brandt.jpg)

| Category | Name | Description | Details | Status |
| --- | --- | --- | --- | --- |
| Head of Technical Section | **Erich Brandt** | Obsessive security engineer behind the car-tracking chips, drones and scanners. He recognizes Stephan's signature as a former municipal utilities technician and sets targeted digital traps. | Leipzig-Grünau / Parteifalte | Apparatus |

## Forbidden Love Story (1984 Dynamics)

Like Winston and Julia in George Orwell's 1984, the secret love between Stephan and Camila Oliveira itself becomes an act of rebellion: as a Brazilian who came to Chemnitz shortly before the lockdown, she embodies precisely the warmth, joie de vivre and color that the Apparatus wants to extinguish.

1. **Trapped in the gray sector** — Camila came to Chemnitz for a project shortly before the lockdown and is no longer allowed to leave the city. At the Parteifalte she must filter foreign archives under Ingo Falk – instead of deleting Stephan's file, she quietly passes him a clue.
2. **Secret meetings in the Küchwald & on the Kaßberg** — In the foggy Küchwald, beyond the reach of Brandt's drones, and later in an old attic room without a telescreen on the Kaßberg, the two experience brief moments of warmth. With small forbidden mementos and music from Brazil, Camila briefly brings color back into the world even before liberation.
3. **Intensified surveillance & distrust** — As a newcomer, Camila is on Sabine Voss' list for cultural deviance, while Katja fears that the Apparatus deliberately assigned her to get close to Stephan. Every meeting and every radio message smuggled through Seebenisch is a walk on a knife's edge.
4. **Exposure & rescue in the finale** — Shortly before Act 5, Dr. Kästner sees through her double life. Rather than being broken as in 1984, Stephan risks a counterattack on the Parteifalte to free Camila and his sister Maren together – and finally restore color to all of Chemnitz.

Two gameplay mechanics are directly tied to this relationship: through Camila's "shadow protocol," she helps Stephan from inside the Parteifalte – but the more often he uses this help, the more Dr. Kästner suspects her. The short, forbidden training scenes with her unlock new counterattacks and movement maneuvers in close combat. See Gameplay Mechanics & Atmosphere for details.

## Story in 5 Acts

1. **Act 1 – Chemnitz: Hiding on the Schloßberg** — Deep winter: Stephan's sister disappears after a false report in the system. He goes into hiding with the resistance in the backyards of Salzstraße 37, sets up his main residence in the attic, uses the Schloßkirche and Küchwald for his first acts of sabotage and finds clues about a registration center in the direction of Leipzig.
2. **Act 2 – Condensed cross-country journey & Sachsenring** — Thaw and first rain: In a car with its chip removed, Stephan escapes locked-down Chemnitz via rain-soaked back roads. Along the way he breaks through checkpoints, disables radio towers and uses illegal races at the Sachsenring to obtain new vehicles and contacts.
3. **Act 3 – Leipzig-Grünau & Völkerschlachtdenkmal** — Spring with rain showers: In the Grünau fortress of prefabricated apartment blocks, Stephan climbs across façades and rooftops past telescreens and drones to steal access credentials. The highlight in the Leipzig area is the major sabotage mission during a celebration held by party officials at the Völkerschlachtdenkmal.
4. **Act 4 – Escape via the lakes, Markranstädt & refuge in Seebenisch** — Early summer: Stephan flees to Seebenisch along the Cospudener See and Zwenkauer See and through Markranstädt. The network's blind spot is at Angerstraße 21: the only place in full color from the start, including a workshop and a secret shortwave transmitter.
5. **Act 5 – Return to Chemnitz & shutdown of the central facility** — High summer and sunshine: With the codes from Grünau and the equipment from Seebenisch, Stephan returns to Chemnitz, breaks into the technical surveillance center in the Parteifalte and Karl-Marx-Monument and shuts down the Apparatus – the entire city shines in color again.

## Main Missions (M01–M16)

*Filter by stage of the game to get an overview of all 16 main missions (approx. 11–13 hours of playtime, comparable in scope to The Saboteur).*

| Category | Name | Description | Details |
| --- | --- | --- | --- |
| M01 · Act 1 | **No Connection** | After being flagged in an alert, Stephan escapes a plainclothes patrol on foot, makes his way through the backyards of Salzstraße 37 and meets Katja and Das Echo there. Mechanics: Running, avoiding camera cones, lying low; tracks in the snow: Stephan's footprints in the snow-covered Schloßberg reveal his escape route if the plainclothes patrol follows them. | Schloßberg & Salzstraße 37 |
| M02 · Act 1 | **Silence over the Pond** | At night, Stephan climbs the walls around the Schloßkirche and disables the first surveillance node. Color returns to the Schloßberg and the first segment of the Lulatsch lights up. Mechanics: Façade climbing, jammers, return of color; lively return of color on the street: After liberation, small shops reopen on the Schloßberg and neighbors warn of patrols; afterward, the dynamic "fact correction" reports a "short circuit on the Schloßberg." | Schloßkirche & Schloßteich |
| M03 · Act 1 | **Blind Spot** | In the foggy Küchwald, Stephan receives secret data beyond Brandt's drone network, drives on to Sonnenberg and has Rico remove the chip from his first getaway car – shortly before Commander Voss launches a raid. Mechanics: Forest stealth, driving, removing vehicle chips; tracks in the snow: The getaway car's tire tracks lead reconnaissance drones toward Sonnenberg until fresh snow covers them; first maintenance job as a disguise: Stephan approaches a distribution cabinet at the Küchwald with a repair order. | Küchwald & Sonnenberg |
| M04 · Act 1 | **Clearing in the Fog** | A secret message leads Stephan back to the Küchwald, where he meets Camila Oliveira from the Parteifalte. As a newly arrived Brazilian, she is under heightened surveillance – despite Katja's distrust, their forbidden relationship begins, and Camila provides Stephan with the first route plans through an attic room on the Kaßberg. Mechanics: Secret meeting, shaking off a tail, climbing; first informants & block wardens in the Küchwald, whom the player lures away from Camila's meeting place with false trails; first forbidden training scene in fluid close combat with Camila. | Küchwald & Kaßberg |
| M05 · Act 1 | **Ghosts at the Brühl** | In the disused arcades at the Brühl, Stephan plants a bug at a secret meeting of Ingo Falk's censors, eavesdrops on them with a directional microphone from a rooftop near the Roter Turm and learns that Maren has been transferred to the Leipzig area. Mechanics: Mini-bugs, directional microphone, façade climbing; informants & block wardens: Using the directional microphone, Stephan exposes a block warden at the Brühl who intends to report the secret meeting. | Brühl & Roter Turm (Chemnitz) |
| M06 · Act 1 | **Steelworks Shadows** | Stephan infiltrates Brandt's drone and weapons depot in the dark brick halls of Altendorf, captures his first portable radio jammer and blows up the supply facility – color returns to the industrial area. Mechanics: C4 sabotage, capturing a jammer, stealth; maintenance as a disguise: A genuine repair order gives Stephan legal access to Brandt's depot; analog camera & dead drops: Advance photos of the shift changes are in a dead drop at the Brühl. | Altendorf / industrial area & freight station |
| M07 · Act 2 | **Night Shift at the Ring** | Breakout from Chemnitz past Voss' roadblocks toward Hohenstein-Ernstthal. Stephan wins an illegal night race at the Sachsenring and captures official documents and a technician's uniform from Brandt's section. Mechanics: Cross-country driving, checkpoints, illegal racing, disguise; weather tactics: Thaw and wet roads change driving behavior during the night race at the Sachsenring. | Cross-country route & Sachsenring |
| M08 · Act 2 | **Silent in the Sector** | Camila tells Stephan where a heavily guarded red Tesla Model S Plaid belonging to the Technical Section is located. Stephan steals the car, escapes the drones and plainclothes patrols while Erich Brandt actively tracks him live, and takes it to Walter in Seebenisch, where the Tesla is completely flashed offline. Mechanics: Infiltration, stealing the Tesla under live tracking, chase, offline flashing; Camila's "shadow protocol": Camila briefly blinds the cameras at the Kaßberg depot – at the cost of increasing Dr. Kästner's suspicion of her. | Kaßberg depot → countryside → Seebenisch |
| M09 · Act 2 | **Frequency Break** | In the silent red Tesla, Stephan returns unnoticed to southern Chemnitz, scales the residential blocks of the Heckert-Gebiet and takes over the main radio tower. Walter's shortwave transmitter, along with Camila's Brazilian music, now reaches the entire sector. Mechanics: Stealth driving in the Tesla, climbing prefabricated apartment blocks, taking over a radio tower; rooftops of the prefabricated apartment blocks: Stephan bypasses checkpoints on the way to the radio tower via rooftops and walkways in the Heckert-Gebiet. | Heckert-Gebiet (Morgenleite / Markersdorf) |
| M10 · Act 3 | **Under the Bridges** | Stephan drives along the foggy lakes to Leipzig-Plagwitz, makes contact with the Leipzig underground at the Karl-Heine-Kanal and tests Walter's new directional EMP rifle against Brandt's patrol drones. Mechanics: Driving along the shore, testing the EMP rifle, climbing at the canal; weather tactics: Rain over the lakes muffles Stephan's footsteps and blurs tracks; trams (LVB) & crowds as cover during the meeting in Plagwitz. | Zwenkauer & Cospudener See → Leipzig-Plagwitz |
| M11 · Act 3 | **Concrete and Eyes** | Disguised as a technician, Stephan infiltrates Brandt's data node in the Grünau fortress of prefabricated apartment blocks, hijacks one of Ingo Falk's telescreens as a distraction and finds Maren's exact whereabouts. Mechanics: Disguise, climbing prefabricated apartment blocks, hacking telescreens; rooftops of the Grünau apartment blocks as an escape route; analog camera & dead drops: Reconnaissance films of the data node are ready for Katja and Walter; Camila's "shadow protocol" briefly redirects drones. | Leipzig-Grünau |
| M12 · Act 3 | **Curfew** | After the data theft, Commander Sabine Voss orders a major raid in Connewitz. Stephan captures a shoulder-fired rocket launcher, breaks through the armored blockade vehicles and secures the escape of the Leipzig informants. Mechanics: Rocket launcher, street fighting, evacuation; trams (LVB) & crowds as cover: During the evacuation, the informants hide aboard an LVB tram. | Leipzig-Connewitz & Clara-Zetkin-Park |
| M13 · Act 4 | **Shadows at the Monument** | During Ingo Falk and Dr. Kästner's pompous celebration for party officials, Stephan climbs the Völkerschlachtdenkmal and blows up its lighting and radio system. He then escapes Voss' blockades in Markranstädt and reaches Walter's colorful refuge at Angerstraße 21. Mechanics: Major sabotage, climbing, chase; analog camera & dead drops for scouting the celebration; noir-style blackout stealth: After the explosion, the area around the monument falls into darkness; forged IDs with an expiration time help get through Voss' blockades in Markranstädt. | Völkerschlachtdenkmal → Markranstädt → Seebenisch |
| M14 · Act 4 | **Convoy on the B173** | Dr. Kästner exposes Camila and has her taken to Chemnitz together with Maren in an armored convoy. Stephan stops the convoy along the way with EMP grenades and the red Tesla – he manages to lure Maren out through the ambush, but Kästner retreats with Camila to the Parteifalte. Mechanics: EMP grenades, convoy raid, chase in the Tesla; forged IDs with an expiration time: A forged official's ID gets Stephan past the checkpoints into position for the ambush, but is valid only for a limited time. | Cross-country route Markranstädt → Chemnitz |
| M15 · Act 5 | **Storming the Lulatsch** | Shortly before the finale, Stephan disables the emergency power and directional radio center at the combined heat and power plant, breaks Sabine Voss' last cordon in Chemnitz and makes the entire Bunter Schornstein glow in full color. Mechanics: Major assault, C4 sabotage, rocket launcher, final battle against Voss; noir-style blackout stealth: The failure of the emergency power center plunges parts of the city center into darkness; lively return of color on the street around the Bunter Schornstein. | Heizkraftwerk / Bunter Schornstein & city center |
| M16 · Act 5 | **Shut Down Sektor C** | With the codes from Grünau and Walter's equipment, Stephan storms the Parteifalte at the Nischel, confronts Dr. Kästner in the surveillance center, frees Camila and Maren and shuts down the Apparatus for good. Mechanics: All mechanics: driving, disguise, climbing, EMP, hacking; fluid close combat in the stairwells of the Parteifalte; liberation from captivity; in the finale, Walter's shortwave transmitter broadcasts the true story instead of the dynamic "fact correction." | Parteifalte & Karl-Marx-Monument (Chemnitz) |

## Side Missions & Freeplay

*Character series and free sabotage targets for around 20–25 hours (or 35–40+ hours for 100%).*

| Category | Name | Description | Details |
| --- | --- | --- | --- |
| Character series | **Rico's underground series** | Illegal night races, time trials and procurement jobs for rare, chip-free cars such as the Trabant 601, Wartburg 353 or BMW E36. New: In time trials during the thaw, weather tactics on wet roads matter; in winter, tire tracks in the snow reveal the route. Reward: New vehicles, analog classics & Tesla tuning. | Sachsenring & Sonnenberg |
| Character series | **Walter's shortwave network** | Installing radio amplifiers on church towers, chimneys and the roofs of prefabricated apartment blocks so that uncensored music and Camila's Brazilian records play everywhere in the sector. New: Stephan reaches the radio amplifiers on top of the prefabricated apartment blocks via their rooftops; after a neighborhood is liberated, Walter's transmitter broadcasts the true story instead of the fact correction. Reward: Full radio coverage & new music stations. | Seebenisch, Schloßberg & countryside |
| Character series | **Camila's forbidden archives** | Secret eavesdropping and smuggling missions with mini-bugs and a directional microphone to secure photos and reports before they are deleted by Ingo Falk's fact correction. New: Informants & block wardens can be exposed with the directional microphone, and Camila supports individual operations through her "shadow protocol." Reward: Backstory, codes & stealth upgrades. | Brühl, Kaßberg & Plagwitz |
| Character series | **Katja's neighborhood liberations** | Multi-part sabotage assignments for each neighborhood (Kaßberg, Sonnenberg, Brühl, Altendorf, Heckert), gradually activating all color segments on the Bunter Schornstein. New: After each liberation, the lively return of color appears on the street – shops open, neighbors warn of patrols, banners are torn down. Reward: Return of color & Lulatsch color segments. | All Chemnitz districts |
| Character series | **Hunting Brandt's prototypes** | Tracking down and disabling Erich Brandt's experimental combat drones and scanner towers with EMP grenades and the Seebenisch EMP rifle. New: A blackout after sabotaging a substation leaves only visors and searchlights glowing and makes it easier to sneak up on scanner towers. Reward: EMP rifle & jammer upgrades. | Altendorf, Grünau & Plagwitz |
| Character series | **Convoy raids** | Intercepting Commander Voss' armored supply transports and prisoner transports using roadblocks, EMPs and explosives. New: Forged IDs with an expiration time help the player take up a position along the route in advance as an inspector. Reward: C4, rocket launcher ammunition & equipment. | Cross-country route, lake district & Markranstädt |
| Freeplay target hunt (like the generals in The Saboteur) | **Eliminating sector commanders & Apparatus officers** | High-ranking Apparatus officers, base commanders and security commissioners appear at propaganda speeches, in guarded convoys, at checkpoints or in sealed-off villas and industrial yards – each permanently protected by 2 heavily armed elite bodyguards, sometimes supplemented by 1–2 control androids in high-security zones. Possible approaches: silently with a sniper rifle from a rooftop, infiltrating in disguise with a throwing knife or silenced weapon, ambushing the convoy with C4 or hacking an escort android. New: Advance reconnaissance with an analog camera & dead drops reveals guard changes; maintenance as a disguise provides access to sealed-off yards; fluid close combat helps against the elite bodyguards. Reward: Weaker Apparatus influence in the district, fewer patrols, further liberation progress & skill progress. | Entire game world: Chemnitz & Leipzig area |
| Freeplay sabotage | **Telescreens & propaganda loudspeakers** | Dozens of telescreens, loudspeaker masts and information boards distributed across the cities, which can be hacked or blown up with C4. New: After each act of sabotage, the dynamic "fact correction" reports a harmless explanation on the remaining telescreens. Reward: Sector influence & bursts of color. | Entire game world |
| Freeplay sabotage | **Checkpoints, scanners & drone pads** | Permanently disabling license plate scanners, checkpoints and drone landing pads for freer travel between Chemnitz and Leipzig. New: Forged IDs with an expiration time open checkpoints only briefly; trams bypass scanners on their roofs. Reward: Safer escape routes & less pursuit. | Countryside, bridges & city borders |
| Freeplay exploration | **Viewpoints & climbing routes** | Scaling distinctive landmarks and tall rooftops to reveal patrols, hidden sabotage targets and secret hiding places on the map. New: In Grünau, Heckert and on the Sonnenberg, climbing routes lead across the rooftops of the prefabricated apartment blocks. Reward: Map discovery & fast travel access. | Schloßkirche, Roter Turm, Grünau, Völkerschlachtdenkmal |
| Character series | **Underground printing press on the Schloßberg** | From Act 1 onward, the resistance sets up a small underground printing press in the basement of Salzstraße 37. Stephan retrieves paper, printing plates and ink from confiscated stores, distributes leaflets and false announcements in gray neighborhoods and reduces loyalty to the Apparatus there, so residents report him less often. If the printing press is discovered, he must evacuate it against the clock and rebuild it in a new location. Reward: Decreasing loyalty to the Apparatus in gray neighborhoods, fewer reports & Bitcoin. | Schloßberg (Salzstraße 37), Kaßberg, Sonnenberg & Brühl |
| Freeplay rescue | **Rescue from registration centers** | Side missions in which Stephan gets people out of the Apparatus' registration centers before they are transferred – quietly through maintenance as a disguise or a forged ID, across the rooftops or during a blackout. Those who are freed later reappear in liberated neighborhoods – as traders, informants or drivers – so helping them brings visible rewards. Reward: New traders, informants & drivers in liberated neighborhoods, Bitcoin & liberation progress. | Altendorf, Heckert-Gebiet, Leipzig-Grünau & countryside |

> **Target hunt: Eliminating sector commanders & Apparatus officers**
>
> Like the generals in The Saboteur, high-ranking Apparatus officers, base commanders and security commissioners are spread across Chemnitz and Leipzig – at propaganda speeches, in guarded convoys, at checkpoints or in sealed-off villas and industrial yards. Each is permanently protected – like the generals with 2 SS soldiers in The Saboteur – by 2 heavily armed elite bodyguards, sometimes supplemented in high-security zones by 1–2 Type O-1 control androids. Intelligence agents of Internal Security (analogous to Gestapo agents) see through Stephan's disguise at close range. Stephan can strike silently with a sniper rifle from a rooftop, infiltrate in disguise and attack with a throwing knife or silenced weapon, stop a convoy with a C4 ambush or hack an escort android and turn it against the escort. Every officer eliminated weakens the Apparatus' influence in that district, reduces patrol density and morale and unlocks further liberation progress.

## Progression & Skills System

*Six skill branches with three tiers each – unlocked through milestones in the player's own playstyle (bronze / silver / gold) and technology upgrades from Seebenisch and Rico's workshop.*

Similar to the perks in The Saboteur, Sektor C rewards the player's playstyle: those who sneak a lot become better at stealth; those who hack a lot break into machines faster. Each branch has three tiers (I / II / III or bronze / silver / gold), unlocked through specific milestones – for example, "X silent takedowns," "X transmission towers sabotaged" or "X androids disabled by EMP." In addition, technology upgrades from Walter's workshop in Seebenisch and Rico's workshop improve individual abilities, such as EMP range, decoder or vehicle tuning.

| Category | Name | Description | Details |
| --- | --- | --- | --- |
| Tier I · Bronze | **Sneaking & camouflage (infiltration): Longer disguise time in an Apparatus uniform – disguises last longer before technicians or control androids become suspicious.** | Unlock: 10 silent takedowns. | Milestone: silent takedowns & undetected infiltrations |
| Tier II · Silver | **Sneaking & camouflage (infiltration): Quieter eliminations with knife and taser – nearby patrols are much less likely to notice the takedown.** | Unlock: 25 silent takedowns. | Milestone: silent takedowns & undetected infiltrations |
| Tier III · Gold | **Sneaking & camouflage (infiltration): Undetected disappearance: On rooftops and in shadowy areas, the Apparatus loses Stephan's trail faster.** | Unlock: 50 silent takedowns. | Milestone: silent takedowns & undetected infiltrations |
| Tier I · Bronze | **Sabotage & explosives: Greater capacity for C4 charges and grenades.** | Unlock: 5 transmission towers or telescreens sabotaged. | Milestone: sabotaged telescreens, transmission towers & blown-up facilities |
| Tier II · Silver | **Sabotage & explosives: Greater explosive damage against facilities, checkpoints and guarded convoys.** | Unlock: 15 telescreens, towers & facilities sabotaged. | Milestone: sabotaged telescreens, transmission towers & blown-up facilities |
| Tier III · Gold | **Sabotage & explosives: Silent remote detonation and faster sabotage of telescreens and towers.** | Unlock: 30 sabotage targets completed. | Milestone: sabotaged telescreens, transmission towers & blown-up facilities |
| Tier I · Bronze | **Hacking & EMP technology: Faster decoding of networks, telescreens and data nodes.** | Unlock: 5 androids disabled by EMP. | Milestone: androids disabled by EMP & hacked networks (Seebenisch technology from Walter) |
| Tier II · Silver | **Hacking & EMP technology: Longer EMP paralysis against machines, drones and control androids.** | Unlock: 15 androids disabled by EMP. | Milestone: androids disabled by EMP & hacked networks (Seebenisch technology from Walter) |
| Tier III · Gold | **Hacking & EMP technology: Temporary takeover of Type O-1 control androids in the middle of combat – the android briefly turns against its own patrol.** | Unlock: 30 androids disabled by EMP or hacked. | Milestone: androids disabled by EMP & hacked networks (Seebenisch technology from Walter) |
| Tier I · Bronze | **Combat & precision: Steadier aiming with silenced weapons and sniper rifle.** | Unlock: 20 precision hits. | Milestone: precision hits & weak-point hits |
| Tier II · Silver | **Combat & precision: Faster reloading of all firearms.** | Unlock: 50 precision hits. | Milestone: precision hits & weak-point hits |
| Tier III · Gold | **Combat & precision: Increased damage to weak points: android visors and batteries as well as security forces' helmets.** | Unlock: 25 weak-point hits. | Milestone: precision hits & weak-point hits |
| Tier I · Bronze | **Parkour & climbing: Faster climbing on Gründerzeit façades and prefabricated apartment blocks.** | Unlock: 10 rooftops or viewpoints climbed. | Milestone: rooftops, towers & viewpoints climbed |
| Tier II · Silver | **Parkour & climbing: Greatly reduced fall damage when jumping from rooftops.** | Unlock: 25 climbing objectives reached. | Milestone: rooftops, towers & viewpoints climbed |
| Tier III · Gold | **Parkour & climbing: Silent rooftop takedowns from above on patrolling soldiers.** | Unlock: All viewpoints climbed. | Milestone: rooftops, towers & viewpoints climbed |
| Tier I · Bronze | **Driving & escape: Better handling and nitro boost through Rico's workshop tuning.** | Unlock: 5 pursuits escaped. | Milestone: escaped pursuits & Rico's tuning jobs |
| Tier II · Silver | **Driving & escape: Shaking off pursuers and search drones faster.** | Unlock: 15 pursuits escaped. | Milestone: escaped pursuits & Rico's tuning jobs |
| Tier III · Gold | **Driving & escape: Stronger offline concealment and EMP pulse in the getaway vehicle – including for the red Tesla Model S Plaid.** | Unlock: 30 pursuits escaped & Rico's tuning series completed. | Milestone: escaped pursuits & Rico's tuning jobs |

## Fleet & Vehicles

*Compact overview – all 17 vehicle classes with concept art, including motorcycles, are on the dedicated fleet page.*

In the surveillance state, vehicles are not merely a means of transportation but a direct part of the 1984 mechanics: modern cars transmit to Erich Brandt's network by default, while old analog vehicles and getaway cars with their chips removed offer their own tactical strengths. The Apparatus has its own fleet – including military vehicles and garbage collection trucks. New additions are motorcycles: combustion bikes ranging from East German cult classics (Simson, MZ) to superbikes, as well as whisper-quiet electric stealth bikes.

| Category | Name | Description |
| --- | --- | --- |
| Everyday & commercial vehicles | **Everyday cars, East German classics, trucks, agricultural and construction vehicles** | From an inconspicuous Golf to the Trabant and Wartburg, all the way to semi-trucks at the freight station, tractors around Seebenisch and excavators in front of the prefabricated apartment blocks – disguise, ramming, smuggling. |
| Hidden sports cars & EVs | **Finding sports cars and electric sports cars on the map** | Combustion sports cars and hyper-EVs are hidden in barns, industrial halls, underground parking garages and depots or captured in missions; electric sports cars must first be flashed offline. The Sachsenring race cars are also included. |
| Motorcycles | **Combustion bikes, East German cult classics & electric stealth bikes** | Simson S51 and MZ ETZ 250 as well as BMW S 1000 RR, Ducati Panigale V4, Yamaha MT-09 and KTM 1290 Super Duke – agile through alleys and backyards. Also electric bikes such as Zero SR/F, Energica Ego+, LiveWire One and Stark VARG, which ride silently and invisibly after offline flashing. |
| Apparatus & military | **Pursuit cars, vans, officers' limousines, military vehicles & garbage collection** | The Apparatus fleet ranges from intelligence cruisers to armored 6x6 transporters and wheeled armored vehicles, all the way to the sector cleanup garbage trucks, which destroy files, conceal restricted zones and can be hijacked as cover for smuggling. |
| Special & story | **Red Tesla Model S Plaid & official/undercover vehicles** | The stealth flagship from M08 – a silent getaway car after offline flashing at Angerstraße 21 – as well as municipal utilities vans and unmarked patrol cars for access to restricted zones. |

- [Sektor C – Fleet & Special Vehicles](04_Fuhrpark.md) — All 17 vehicle classes with concept art, motorcycles, makes & models and category filter

## Companion Pages

*Because of the image limit per page, locations, weapons, NPCs and the fleet have been moved to separate, linked pages.*

- [Sektor C – Interactive Satellite Game Map](03_Satellitenkarte.md) — Game map on real satellite images and OSM geospatial data, with 3 zoom levels
- [Sektor C – World & District Atlas](02_Weltatlas.md) — 19 locations based on real photos, with Apparatus banners
- [Sektor C – Weapons & Technology Catalog](05_Waffen_Technik.md) — 20 weapons & gadgets incl. unconventional homemade weapons, plus a weapon modification system
- [Sektor C – NPCs, Enemies & Robots](06_NPCs_Gegner_Roboter.md) — 14 NPC types with concept art: civilians, law enforcement, humanoid robots
- [Sektor C – Fleet & Special Vehicles](04_Fuhrpark.md) — 17 vehicle classes, tuning system, gas stations & charging hubs, paint shops with wanted-level reset

## Main Residence & Safe Houses

Stephan's main residence is the attic of Salzstraße 37 in Chemnitz-Schloßberg – directly above Katja's resistance cell, with roof access for parkour escapes across the rooftops, a workbench and planning table, and a view over the Schloßteich. There are also other safe houses to be found and unlocked across the entire map. In every safe house, the player reduces the alert level, changes equipment and disguise, stores found vehicles and saves.

| Category | Name | Description | Details |
| --- | --- | --- | --- |
| Headquarters | **Attic of Salzstraße 37 (Chemnitz-Schloßberg)** | Stephan's main residence from the beginning: workbench, mission planning table, wardrobe for disguises and roof access as an escape route. | From Act I |
| Workshop | **Rico's workshop in Sonnenberg** | Removing chips from, tuning and storing vehicles; equipment upgrades. | After unlocking in Act I |
| Hideout | **Shed in Altendorf / Küchwald** | Remote retreats with a weapons stash – ideal for reducing the alert level after sabotage in the industrial area or in the forest. | Discoverable |
| Hideout | **Hideout in Leipzig-Plagwitz** | Safe house on an old factory floor, serving as a base for operations in Grünau and at the Völkerschlachtdenkmal. | From Act III |
| Refuge | **Seebenisch, Angerstraße 21** | The network's blind spot with Walter's workshop and shortwave transmitter – a safe place for offline flashing and saving. | From Act IV |

## Interactive Game Map of Sektor C

*Game map on real OpenStreetMap geospatial data: three zoom views from the entire region down to Chemnitz and Leipzig with Seebenisch. Filter the layers and tap a marker for details.*

The game map is now built with real geospatial data: lakes, rivers, highways, federal roads, main city streets, railway lines, built-up areas and the Sachsenring track come from OpenStreetMap, and all locations, gas stations, charging hubs and missions are at their real coordinates. Use the zoom switch to change between the entire region (Leipzig to Chemnitz, scale 10 km), Chemnitz (2 km) and Leipzig with Neuseenland and Seebenisch (3 km). Clicking a badge shows the course of events and location, and for driving missions also the route along the real highways. Red-outlined circles are Apparatus zones; Seebenisch glows golden because color returns there first.

- [Sektor C – Interactive Satellite Game Map](03_Satellitenkarte.md) — The same map perfectly aligned over real noir satellite images (3 zoom levels)

### Map views

| View | Area (WGS84) | Locations & missions |
| --- | --- | --- |
| Entire region (Leipzig – Chemnitz) | 50,765–51,400° N · 12,150–13,020° E | 61 of 61 locations & missions in this view |
| Zoom Chemnitz | 50,778–50,886° N · 12,835–13,005° E | 31 of 61 locations & missions in this view |
| Zoom Leipzig & Seebenisch | 51,190–51,372° N · 12,170–12,540° E | 18 of 61 locations & missions in this view |

**Layers & filters:** All (61) · Main missions (16) · Side missions (6) · Districts & story (19) · Safe houses (5) · Gas stations & charging hubs (18) · Paint shops & tuning (5) · Black market (3)

**Show/hide elements:** Mission badges in "All" · Street & waterway names

**Legend:** District / story location · Safe house · Apparatus station (digital euro, score) · Underground fuel pump / charging point (Bitcoin) · Paint shop & tuning · Black market (Bitcoin) · Main mission M01–M16 · Side mission N01–N06 · Apparatus zone · Highway (A4 · A72 · A38) · Federal road (B2 · B95 · B173 · B175) · City street / main road network (OSM) · Main railway line · Rivers & lakes (OSM outlines) · Built-up area / city border

Geospatial data basis: OpenStreetMap · real projection (north at top)

### Locations

| Location | Region | Category | Location (WGS84) | Status | Currency & function | In game |
| --- | --- | --- | --- | --- | --- | --- |
| Salzstraße 37 (Schloßberg) | Chemnitz | Safe houses, gas stations & charging hubs | 50,8440° N · 12,9107° E | Safe haven | Bitcoin · Main residence, workbench for weapon mods, underground fuel pump | Stephan's main residence in the attic above Katja's resistance cell: save, reduce the alert level, change equipment, modify weapons at the workbench and escape across the rooftops. A hidden underground fuel pump is located nearby. |
| Schloßkirche & Schloßteich | Chemnitz | Districts & story | 50,8454° N · 12,9152° E | Contested | – · Viewpoint | Moral counterpoint and viewpoint over the city: climbing highlight, spying on patrols and secret meetings. |
| City center: Nischel & Parteifalte | Chemnitz | Districts & story | 50,8361° N · 12,9233° E | Occupied | Digital euro · High-security zone | Technical center of surveillance around the Karl-Marx-Monument and Parteifalte: telescreen hacks, densest patrols and grand finale. |
| Lulatsch (Bunter Schornstein) | Chemnitz | Districts & story | 50,8560° N · 12,9217° E | Occupied | – · Progress indicator | For each liberated Chemnitz district, another color segment lights up on the Lulatsch – the visible sign of the return of color. |
| Kaßberg | Chemnitz | Districts & story | 50,8324° N · 12,9040° E | Occupied | Digital euro | Gründerzeit neighborhood of party officials and plainclothes patrols – eavesdropping, tailing and infiltration. |
| Altendorf / Küchwald shed | Chemnitz | Safe houses, gas stations & charging hubs | 50,8525° N · 12,9050° E | Safe haven | Bitcoin · Hideout, underground fuel pump & offline charging point | Remote retreat with a weapons stash and a hidden fuel pump – ideal for reducing the alert level and refueling after sabotage in the industrial area or in the forest. |
| Altendorf (industrial) | Chemnitz | Districts & story | 50,8367° N · 12,8807° E | Contested | – · Industrial area | Disused industrial halls with hidden sports cars and old transformers – this is where the arc launcher "Blitzbogen" is created. |
| Paint shop at the Brühl | Chemnitz | Paint shops & tuning | 50,8436° N · 12,9262° E | Contested | Bitcoin · Repainting & wanted-level reset | Converted workshop in an underground parking garage at the Brühl: new paint, new license plate, deleted wanted markers – quickly reachable from the city center. |
| Sonnenberg | Chemnitz | Districts & story | 50,8377° N · 12,9444° E | Contested | Underground Bitcoin | Rough neighborhood of old buildings and heart of the Chemnitz underground: black market, Rico's workshop, paint shop and underground artists. |
| Rico's workshop | Chemnitz-Sonnenberg | Safe houses, paint shops & tuning, gas stations & charging hubs | 50,8408° N · 12,9488° E | Safe haven | Bitcoin · Tuning, chip removal, paint booth, fuel pump & charging point | Chip removal, offline flashing, tuning in all four areas, paint booth with wanted-level reset and vehicle storage – including an underground fuel pump and offline charging point. |
| Sonnenberg black market | Chemnitz-Sonnenberg | Black market | 50,8343° N · 12,9400° E | Contested | Bitcoin · Weapons, mods & ammunition | Dealer in weapons, mods, special ammunition and color capsules – no digital euro, no questions asked. |
| Sonnenberg paint shop | Chemnitz-Sonnenberg | Paint shops & tuning | 50,8352° N · 12,9535° E | Contested | Bitcoin · Repainting & wanted-level reset | Hidden among old buildings, meeting place of underground artists: matte black, camouflage patterns, new rims and automatic license plate changes. |
| Apparatus charging hub Sachsen-Allee | Chemnitz | Gas stations & charging hubs, districts & story | 50,8452° N · 12,9373° E | Occupied | Digital euro · Social Score check | Apparatus fast-charging hub at the shopping center: charging only with a valid Social Score. When wanted, the chargers lock or trigger a silent alarm – transformers can be blown up during combat. |
| Apparatus gas station city center | Chemnitz | Gas stations & charging hubs | 50,8318° N · 12,9262° E | Occupied | Digital euro · Social Score check | Monitored gas station with a license plate scanner. Can be bypassed with a hacking module – or used as an explosive trap during combat. |
| Fritz-Heckert-Gebiet | Chemnitz | Districts & story | 50,7925° N · 12,8930° E | Occupied | Digital euro | Prefabricated apartment complex in the south with telescreens and dense checkpoints – stairwell fights and façade climbing. |
| Sachsenring (Hohenstein-Ernstthal) | West of Chemnitz | Districts & story, paint shops & tuning | 50,7915° N · 12,6878° E | Contested | Bitcoin · Night races & asphalt setup | Illegal night races for Bitcoin prize money and clues about hidden sports cars; perfect test track for the Sachsenring asphalt setup. |
| Apparatus checkpoint A72 | Countryside | Districts & story | 50,9030° N · 12,7375° E | Occupied | Digital euro · License plate scanner | Checkpoint with scanners and spike strips on the highway feeder road – bypass it via field tracks, break through with armor or deceive it with the license plate changer. |
| Apparatus checkpoint B95 | Countryside | Districts & story | 50,8601° N · 12,8662° E | Occupied | Digital euro · License plate scanner | Roadblock on the B95 toward Leipzig – classic spot for convoy raids and escape drives. |
| Countryside & fields | Countryside | Districts & story | 51,0000° N · 12,6400° E | Contested | – | Country roads, fields and villages between Chemnitz and Leipzig: shortcuts with off-road suspension, smuggling and chases. |
| Smugglers' barn on the Zwickauer Mulde | Countryside | Black market, gas stations & charging hubs | 50,9547° N · 12,7553° E | Contested | Bitcoin · Fuel, jerrycans & emergency batteries | Remote transfer point by the river: gasoline cans, emergency battery boosters and contraband for the journey across the countryside. |
| Apparatus fast-charging hub A72 service area | Countryside | Gas stations & charging hubs | 51,0775° N · 12,5524° E | Occupied | Digital euro · Social Score check | Largest fast-charging hub in the region with a gas station – fast, but full of cameras and patrols. Bypass chargers by hacking or tactically blow up transformers. |
| Open-pit mining tracks | Countryside (south of Leipzig) | Districts & story | 51,1500° N · 12,4000° E | Contested | – | Dusty tracks and spoil heaps of former open-pit mines – off-road shortcuts away from the checkpoints. |
| Leipzig city center | Leipzig | Districts & story | 51,3403° N · 12,3750° E | Occupied | Digital euro | Second power center of the Apparatus with telescreens, checks and pursuit cars. |
| Apparatus gas station Leipzig city center | Leipzig | Gas stations & charging hubs | 51,3452° N · 12,3925° E | Occupied | Digital euro · Social Score check | Monitored gas station with charging points on the city ring – locks when the score is low or the player is actively wanted. |
| Grünau | Leipzig | Districts & story | 51,3195° N · 12,2840° E | Occupied | Digital euro | Sea of prefabricated apartment blocks with telescreens and rooftops for sniper operations. |
| Leipzig-Plagwitz hideout | Leipzig | Safe houses, paint shops & tuning, gas stations & charging hubs | 51,3282° N · 12,3383° E | Safe haven | Bitcoin · Hideout, paint shop & offline charging point | Safe house on an old factory floor with a paint shop, underground fuel pump and offline charging point – base for operations in Grünau and at the Völkerschlachtdenkmal. |
| Connewitz | Leipzig | Districts & story, black market | 51,3033° N · 12,3720° E | Contested | Underground Bitcoin | The banner already hangs torn: resistance stronghold with underground dealers in ammunition and mods. |
| Völkerschlachtdenkmal | Leipzig | Districts & story | 51,3123° N · 12,4133° E | Occupied | Digital euro · High security | Monumental lighting installation of the Apparatus – target of major sabotage operations. |
| Cospudener See | South of Leipzig | Districts & story | 51,2690° N · 12,3470° E | Contested | – | Lakes without banners: quiet retreat, boat smuggling and shore paths for escapes. |
| Markranstädt | West of Leipzig | Districts & story | 51,3026° N · 12,2205° E | Occupied | Digital euro | Apparatus barricades on the way to Seebenisch – scene of heavy fighting in Acts 4–5. |
| Seebenisch, Angerstraße 21 | Southwest of Leipzig | Safe houses, gas stations & charging hubs | 51,2676° N · 12,2321° E | Safe haven | Bitcoin · Solar storage & wallbox (offline) | The network's blind spot: Walter's workshop and shortwave transmitter, offline flashing, offline charging point with solar and battery storage – color returns here first. |
| Apparatus fast-charging hub Chemnitz-Nord (A4) | Chemnitz | Gas stations & charging hubs | 50,8741° N · 12,9080° E | Occupied | Digital euro · Social Score check · 24 fast chargers | Fast-charging hub right at the Chemnitz-Nord interchange: anyone charging without a valid score is reported by the license plate scanner at the entrance ramp. Transformer station can be blown up to slow down pursuers on the A4. |
| Apparatus gas station Leipziger Straße (Kaßberg) | Chemnitz | Gas stations & charging hubs | 50,8481° N · 12,8979° E | Occupied | Digital euro · Social Score check | Party officials' gas station on the edge of the Kaßberg: payment only with programmed digital euro, fuel quotas depending on Social Score. Meeting place of plainclothes patrols – ideal for eavesdropping. |
| Apparatus gas station Gablenz / Südring | Chemnitz | Gas stations & charging hubs | 50,8158° N · 12,9623° E | Occupied | Digital euro · Social Score check | Large ring-road gas station with a car wash and checkpoint on the Südring – fuel pumps locked when wanted, fuel tanks serve as an explosive trap in combat. |
| Schloßberg hacked charging station | Chemnitz | Gas stations & charging hubs | 50,8462° N · 12,9083° E | Contested | Bitcoin · Hacked Apparatus charging point | An Apparatus charging station reprogrammed by Katja's cell a few steps from Salzstraße 37: charges anonymously for Bitcoin as long as the hack remains undiscovered – too many charging sessions risk a raid. |
| Gas station & fast charger Hohenstein-Ernstthal | West of Chemnitz | Gas stations & charging hubs | 50,8030° N · 12,7150° E | Contested | Digital euro · Social Score check · bypassed at night by Rico's crew | Apparatus gas station with fast charger at the Sachsenring. Social Score checks during the day; at night Rico's crew bypasses the chargers for the illegal races – starting point of the Sachsenring night races. |
| Apparatus gas station Borna (B95) | Countryside | Gas stations & charging hubs | 51,1225° N · 12,4985° E | Occupied | Digital euro · Social Score check | Last gas station before the Leipzig cordon on the B95 – with license plate scanner, drone pad and convoy refueling stop. Perfect place for ambushes on supply trucks. |
| Apparatus charging hub Grünau | Leipzig | Gas stations & charging hubs | 51,3148° N · 12,2958° E | Occupied | Digital euro · Social Score check | Charging hub between rows of prefabricated apartment blocks and Lützner Straße – electric cars charge only with score authorization. The charging cable masts also carry telescreens and cameras. |
| Apparatus gas station Markkleeberg (Cospudener See) | South of Leipzig | Gas stations & charging hubs | 51,2788° N · 12,3712° E | Occupied | Digital euro · Social Score check | Gas station with a boat landing shop on the B2 between Markkleeberger See and Cospudener See – checkpoint for access to the lakes in mission M10. |

### Main missions

| Mission | Act | Location | Location (WGS84) | Mechanics | Course of events |
| --- | --- | --- | --- | --- | --- |
| M01 – No Connection | Act 1 | Schloßberg & Salzstraße 37 | 50,8452° N · 12,9128° E | Running, avoiding camera cones, lying low | After being flagged in an alert, Stephan escapes a plainclothes patrol on foot, makes his way through the backyards of Salzstraße 37 and meets Katja and Das Echo there. |
| M02 – Silence over the Pond | Act 1 | Schloßkirche & Schloßteich | 50,8408° N · 12,9165° E | Façade climbing, jammers, return of color | At night, Stephan climbs the walls around the Schloßkirche and disables the first surveillance node. Color returns to the Schloßberg and the first segment of the Lulatsch lights up. |
| M03 – Blind Spot | Act 1 | Küchwald & Sonnenberg | 50,8485° N · 12,9345° E | Forest stealth, driving, removing vehicle chips | In the foggy Küchwald, Stephan receives secret data beyond Brandt's drone network, drives on to Sonnenberg and has Rico remove the chip from his first getaway car – shortly before Commander Voss launches a raid. |
| M04 – Clearing in the Fog | Act 1 | Küchwald & Kaßberg | 50,8500° N · 12,8975° E | Secret meeting, shaking off a tail, climbing | A secret message leads Stephan back to the Küchwald, where he meets Camila Oliveira from the Parteifalte. As a newly arrived Brazilian, she is under heightened surveillance – despite Katja's distrust, their forbidden relationship begins, and Camila provides Stephan with the first route plans through an attic room on the Kaßberg. |
| M05 – Ghosts at the Brühl | Act 1 | Brühl & Roter Turm (Chemnitz) | 50,8395° N · 12,9218° E | Mini-bugs, directional microphone, façade climbing | In the disused arcades at the Brühl, Stephan plants a bug at a secret meeting of Ingo Falk's censors, eavesdrops on them with a directional microphone from a rooftop near the Roter Turm and learns that Maren has been transferred to the Leipzig area. |
| M06 – Steelworks Shadows | Act 1 | Altendorf / industrial area & freight station | 50,8328° N · 12,8735° E | C4 sabotage, capturing a jammer, stealth | Stephan infiltrates Brandt's drone and weapons depot in the dark brick halls of Altendorf, captures his first portable radio jammer and blows up the supply facility – color returns to the industrial area. |
| M07 – Night Shift at the Ring | Act 2 | Cross-country route & Sachsenring | 50,8050° N · 12,7050° E | Cross-country driving, checkpoints, illegal racing, disguise | Breakout from Chemnitz past Voss' roadblocks toward Hohenstein-Ernstthal. Stephan wins an illegal night race at the Sachsenring and captures official documents and a technician's uniform from Brandt's section. |
| M08 – Silent in the Sector | Act 2 | Kaßberg depot → countryside → Seebenisch | 50,8285° N · 12,8985° E | Infiltration, stealing the Tesla under live tracking, chase, offline flashing | Camila tells Stephan where a heavily guarded red Tesla Model S Plaid belonging to the Technical Section is located. Stephan steals the car, escapes the drones and plainclothes patrols while Erich Brandt actively tracks him live, and takes it to Walter in Seebenisch, where the Tesla is completely flashed offline. |
| M09 – Frequency Break | Act 2 | Heckert-Gebiet (Morgenleite / Markersdorf) | 50,7955° N · 12,8985° E | Stealth driving in the Tesla, climbing prefabricated apartment blocks, taking over a radio tower | In the silent red Tesla, Stephan returns unnoticed to southern Chemnitz, scales the residential blocks of the Heckert-Gebiet and takes over the main radio tower. Walter's shortwave transmitter, along with Camila's Brazilian music, now reaches the entire sector. |
| M10 – Under the Bridges | Act 3 | Zwenkauer & Cospudener See → Leipzig-Plagwitz | 51,2930° N · 12,3395° E | Driving along the shore, testing the EMP rifle, climbing at the canal | Stephan drives along the foggy lakes to Leipzig-Plagwitz, makes contact with the Leipzig underground at the Karl-Heine-Kanal and tests Walter's new directional EMP rifle against Brandt's patrol drones. |
| M11 – Concrete and Eyes | Act 3 | Leipzig-Grünau | 51,3245° N · 12,2770° E | Disguise, climbing prefabricated apartment blocks, hacking telescreens | Disguised as a technician, Stephan infiltrates Brandt's data node in the Grünau fortress of prefabricated apartment blocks, hijacks one of Ingo Falk's telescreens as a distraction and finds Maren's exact whereabouts. |
| M12 – Curfew | Act 3 | Leipzig-Connewitz & Clara-Zetkin-Park | 51,3170° N · 12,3630° E | Rocket launcher, street fighting, evacuation | After the data theft, Commander Sabine Voss orders a major raid in Connewitz. Stephan captures a shoulder-fired rocket launcher, breaks through the armored blockade vehicles and secures the escape of the Leipzig informants. |
| M13 – Shadows at the Monument | Act 4 | Völkerschlachtdenkmal → Markranstädt → Seebenisch | 51,3185° N · 12,4215° E | Major sabotage, climbing, chase | During Ingo Falk and Dr. Kästner's pompous celebration for party officials, Stephan climbs the Völkerschlachtdenkmal and blows up its lighting and radio system. He then escapes Voss' blockades in Markranstädt and reaches Walter's colorful refuge at Angerstraße 21. |
| M14 – Convoy on the B173 | Act 4 | Cross-country route Markranstädt → Chemnitz | 51,1300° N · 12,5300° E | EMP grenades, convoy raid, chase in the Tesla | Dr. Kästner exposes Camila and has her taken to Chemnitz together with Maren in an armored convoy. Stephan stops the convoy along the way with EMP grenades and the red Tesla – he manages to lure Maren out through the ambush, but Kästner retreats with Camila to the Parteifalte. |
| M15 – Storming the Lulatsch | Act 5 | Heizkraftwerk / Bunter Schornstein & city center | 50,8522° N · 12,9262° E | Major assault, C4 sabotage, rocket launcher, final battle against Voss | Shortly before the finale, Stephan disables the emergency power and directional radio center at the combined heat and power plant, breaks Sabine Voss' last cordon in Chemnitz and makes the entire Bunter Schornstein glow in full color. |
| M16 – Shut Down Sektor C | Act 5 | Parteifalte & Karl-Marx-Monument (Chemnitz) | 50,8375° N · 12,9258° E | All mechanics: driving, disguise, climbing, EMP, hacking | With the codes from Grünau and Walter's equipment, Stephan storms the Parteifalte at the Nischel, confronts Dr. Kästner in the surveillance center, frees Camila and Maren and shuts down the Apparatus for good. |

### Side missions

| Mission | Series | Location | Location (WGS84) | Reward | Course of events |
| --- | --- | --- | --- | --- | --- |
| N01 – Sector Commander Hunt | Freeplay target hunt (like the generals in The Saboteur) | Kaßberg villas & entire game world | 50,8295° N · 12,9085° E | weaker Apparatus influence, fewer patrols, skill progress | High-ranking Apparatus officers and sector commanders appear at propaganda speeches, in convoys and in sealed-off villas on the Kaßberg – always with 2 elite bodyguards. Eliminate them silently with a sniper rifle, in disguise with a throwing knife or through a C4 ambush. |
| N02 – Black Market Convoy | Convoy series (Bitcoin) | Mulde barn → B95 → Sonnenberg black market | 50,9250° N · 12,7950° E | Bitcoin, discounts from black market dealers | Escort a smugglers' convoy carrying jerrycans, emergency batteries and chip-free spare parts from the smugglers' barn on the Zwickauer Mulde via the B95 to the black market in Sonnenberg – past checkpoint B95 and drone patrols. |
| N03 – Radio Relay Sabotage | Walter's shortwave network | Seebenisch, open-pit mining spoil heaps & countryside | 51,2540° N · 12,2510° E | full radio coverage & new music stations | Blow up Apparatus jammers on power pylons and spoil heaps and install Walter's radio relays on church towers and chimneys – so that uncensored music and Bitcoin transactions get through despite network censorship. |
| N04 – Sachsenring Night Race | Rico's underground series | Sachsenring (Hohenstein-Ernstthal) | 50,7870° N · 12,6790° E | new vehicles, analog classics & Tesla tuning | Illegal night races and time trials on the closed racetrack – starting at the bypassed Hohenstein-Ernstthal gas station, while Apparatus patrols seal off the access roads from the A4. |
| N05 – Hideout Liberation | Katja's liberation series | Markranstädt (Apparatus zone) | 51,2905° N · 12,2150° E | new safe house, return of color in the neighborhood | The Apparatus uses a raided resistance hideout in Markranstädt as a trap: disable the guards, free the prisoners and take them to Seebenisch along the country road in cars with their chips removed. |
| N06 – Telescreen Hijack | Freeplay sabotage | Leipzig city center (Augustusplatz & Innenstadtring) | 51,3392° N · 12,3830° E | Sector influence & bursts of color | Hijack the large telescreens on the Innenstadtring with the network decoder and broadcast Camila's forbidden archive images instead of fact correction – afterward a wave of pursuit breaks out. |

### Other map labels

| Item | Content |
| --- | --- |
| Place names | LEIPZIG · CHEMNITZ · COUNTRYSIDE · SACHSENRING · SEEBENISCH · BORNA · HOHENSTEIN-ER. · PENIG · ROCHLITZ · GLAUCHAU · MARKKLEEBERG · MARKRANSTÄDT · ZWENKAU · KASSBERG · SONNENBERG · ALTENDORF · KÜCHWALD · GABLENZ · HECKERT-GEBIET · SCHLOSSBERG |
| Roads | A4 · A72 · A38 · B95 · B2 · B173 · B175 · Brückenstraße · Straße der Nationen · Theaterstraße · Leipziger Straße · Salzstraße · Südring · Zwickauer Straße · Dresdner Straße · Annaberger Straße · Bahnhofstraße (Chemnitz) · Innenstadtring · Jahnallee · Lützner Straße · Karl-Liebknecht-Straße · Prager Straße · Karl-Heine-Straße · Straße des 18. Oktober · Bornaische Straße · Antonienstraße |
| Lakes | Schloßteich · Kulkwitzer See · Markkleeberger See · Cospudener See · Störmthaler See · Zwenkauer See |
| Rivers | Karl-Heine-Kanal · Weiße Elster · Zwickauer Mulde · Chemnitz (river) · Pleiße |

## Wanted System (Sector Alert 1–5)

*Combines GTA escalation, the red alert circle from The Saboteur and witness/license plate mechanics from Mafia with the Apparatus and Social Score.*

Every offense in the surveillance state – from a traffic violation in front of a camera to a stolen car with a chip to large-scale sabotage – escalates through five clearly defined alert levels. Unlike pure arcade mode, the system remembers (as in Mafia) the license plate, vehicle color and clothing, while a red alert circle (as in The Saboteur) shows how far the search radius extends.

### Level 1 · Suspicion

> **Level 1 · Mafia style (minor offense & witnesses)**
>
> Plainclothes detectives and foot patrols approach, demand a digital euro ID / identification and attempt an arrest without immediately using firearms.

| Category | Name | Description |
| --- | --- | --- |
| Trigger | **What triggers this level** | Running a red light or speeding in front of Apparatus cameras, entering a restricted zone, driving a stolen car with a chip or having a blocked Social Score at an Apparatus gas station. |
| Escape & de-escalation | **How Stephan gets rid of the pursuit** | Calmly disappear from view, use a dark alley or rooftop, change disguise or inconspicuously switch vehicles. |

### Level 2 · District

> **Level 2 · GTA & The Saboteur (district-wide pursuit & red alert circle)**
>
> A red alert circle (as in The Saboteur) surrounds the scene. Patrol cars, mixed patrols (soldiers + Type O-1 control androids) and reconnaissance drones fan out; license plate scanners are triggered.

| Category | Name | Description |
| --- | --- | --- |
| Trigger | **What triggers this level** | Open sabotage, shootout, shooting down a reconnaissance drone or fleeing from a check. |
| Escape & de-escalation | **How Stephan gets rid of the pursuit** | Escape the red alert circle and break line of sight (rooftops, Küchwald, Plagwitz canals), activate the license plate changer or drive into a paint shop. |

### Level 3 · Intelligence service

> **Level 3 · Intelligence service alert (Gestapo/pursuit escalation)**
>
> Intelligence agents in matte-black Apparatus pursuit cars (they see through weak disguises!), armored personnel carriers, roadblocks with spike strips and immediate blocking of the Social Score in the district.

| Category | Name | Description |
| --- | --- | --- |
| Trigger | **What triggers this level** | Serious sabotage (telescreen tower, blowing up a checkpoint, convoy raid) or multiple patrols eliminated. |
| Escape & de-escalation | **How Stephan gets rid of the pursuit** | Underground paint shop in exchange for Bitcoin (repainting + license plate change), EMP against pursuers or reaching a safe house unseen. |

### Level 4 · Lockdown

> **Level 4 · Sector lockdown (Voss' commandos)**
>
> Commander Voss sends elite commandos, Vollstrecker androids Type V-4, robodogs and searchlight drones; bridges and arterial roads out of the city (A72/B95) are sealed off.

| Category | Name | Description |
| --- | --- | --- |
| Trigger | **What triggers this level** | Eliminating a sector commander, major explosions or raiding Apparatus depots. |
| Escape & de-escalation | **How Stephan gets rid of the pursuit** | Off-road shortcuts (countryside, open-pit mining tracks), escape in the silent red Tesla Model S Plaid, retreat into liberated colorful districts or directly to Seebenisch. |

### Level 5 · State of emergency

> **Level 5 · State of emergency (total Apparatus crackdown)**
>
> Military Apparatus special vehicles (Boxer wheeled armored vehicles, Dingo 2, Fennek), total roadblocks throughout the city and relentless drone pursuit.

| Category | Name | Description |
| --- | --- | --- |
| Trigger | **What triggers this level** | Frontal attack on the Parteifalte, Lulatsch, Völkerschlachtdenkmal or Kästner's command staff. |
| Escape & de-escalation | **How Stephan gets rid of the pursuit** | Normal fighting on the open street no longer makes sense – break through with armor/EMP/rocket launcher to a safe hideout, a liberated sector or the blind spot in Seebenisch. |
| The Saboteur | **Red alert circle & rooftop escape** | As soon as Stephan breaks line of sight (via rooftops, backyards, Küchwald or canals) and leaves the red search zone, the alert slowly subsides – unless a reconnaissance drone or camera detects him again. |
| Mafia | **Witnesses, license plates & changing clothes** | Apparatus cameras, scanners and loyal citizens report license plates and appearance. Anyone who stops witnesses or radio operators in time, blinds cameras (e.g. with Röster or Karmesin-Brecher) or changes car and clothes unseen loses pursuers much faster. |
| GTA | **Paint shops & safe houses (Bitcoin)** | The four hidden paint shops (Brühl, Sonnenberg, Rico's workshop, Plagwitz) repaint vehicles, change license plates and delete wanted markers in exchange for Bitcoin. Reaching a safe house or liberated, colorful neighborhoods unseen also ends the search. |
| Sektor C | **Social Score & digital euro when wanted** | From levels 2–3 onward, the Apparatus freezes Stephan's official profile in the district: Apparatus gas stations and fast-charging hubs lock immediately or send a silent alarm – only hacked chargers and the Bitcoin underground remain open. |

## Gameplay Mechanics & Atmosphere

| Category | Name | Description |
| --- | --- | --- |
| Time of day | **Dynamic day-night cycle** | Day, dusk and night transition smoothly. At night, searchlights and red android visors scan the streets, but darkness and shadows offer much stronger stealth advantages; during the day, streets are more crowded and disguises are more important. |
| Weather | **Sun, rain and snow** | Rain turns the streets into wet, reflective noir backdrops and muffles footsteps; heavy snowfall reduces visibility while red banners and visors glow through the swirling snow; sunshine provides long-range visibility for snipers and drones. |
| Seasons | **From winter to summer – according to mission progress** | Act I begins in deep winter with snow, cold and maximally stark black and white. In Acts II–III, thaw and spring set in with lots of rain, and as progress continues toward the finale in Act V, the world reaches high summer with sunshine – in parallel with the return of color to the liberated city. |
| Visuals | **Return of color & Bunter Schornstein (Lulatsch)** | Liberated neighborhoods dynamically change from black-and-white noir to full color. Another color segment lights up on the Lulatsch for each liberated Chemnitz district. |
| Audio | **Car radio: propaganda vs. Seebenisch shortwave transmitter** | Cold 1984-style announcements and fact corrections play in gray zones. Expanding the transmitter at Angerstraße 21 unlocks uncensored underground music – including Brazilian rhythms and songs that Camila secretly passes on to Walter. |
| Vehicles | **Cars with chips removed & workshop** | Normal road vehicles have tracking chips and give you away after a short time. In Seebenisch and at Salzstraße 37, cars have their chips removed, are disguised and are tuned for the Sachsenring. |
| Stealth | **Disguises & deviation alert** | Technician and public order authority clothing provides access to restricted zones. Running or climbing inside a camera cone triggers a deviation report to drones and plainclothes patrols. |
| Sabotage | **Hacking telescreens & climbing façades** | In addition to blowing them up, telescreens at the Parteifalte, at the Nischel or in Grünau can be hijacked to briefly broadcast real images and color as a distraction. |
| Currency | **Digital euro (Social Score) vs. Bitcoin (underground)** | The Apparatus forces the population to use the programmable digital euro: every purchase is logged, balances are linked to the Social Score and can be blocked immediately by region, by product category or in the event of deviance. The underground, by contrast, pays exclusively in Bitcoin as a symbol of freedom and independence – with black market dealers, mechanics and for equipment upgrades, as well as a reward for acts of sabotage and eliminated officers (usable even against network censorship via offline wallets and Walter's radio relays in Seebenisch). |
| Tuning | **Vehicle tuning in Rico's workshop (Bitcoin)** | Four tuning areas: engine & drivetrain (turbo, exhaust system, transmission, fuel injection or software unlock, dual-motor boost, regenerative braking, high-performance battery), armor & protection, camouflage & electronics (offline flashing, license plate changer, jammer, disguised appearance) and suspension & tires (winter, Sachsenring and off-road setups). Details on the fleet page. |
| Damage | **Adjustable vehicle damage model (4 levels)** | From GTA arcade through GTA VI balance to BeamNG-like simulation – implemented in UE5 with Chaos Vehicles, real-time deformation and component damage (engine, tires, battery, steering). Details on the fleet page. |
| Energy | **Gas stations, charging stations & fast-charging hubs** | Combustion vehicles consume fuel; electric vehicles have a battery range that decreases in winter cold and at full throttle. Apparatus stations accept only the digital euro with a valid Social Score and lock or raise an alert when the player is wanted – they can be bypassed by hacking or blown up in combat. Underground fuel pumps and offline charging points in hideouts run on Bitcoin. |
| Pursuit | **Paint shops & wanted-level reset** | Hidden paint shops at the Brühl, in Sonnenberg, at Rico's workshop and in Leipzig-Plagwitz repaint vehicles, change license plates and delete visual wanted markers – reducing or clearing the wanted level in exchange for Bitcoin. |
| Weapon mods | **Modifications at the workbench (Bitcoin & Apparatus technology)** | In the attic of Salzstraße 37, in hideouts and at black market dealers, barrel & muzzle, optics, magazine & ammunition and grip & stock can be modified – including EMP induction coils, color capsules and overload capacitors for unconventional weapons such as "Tacker-9," "Blitzbogen," "Röster," "Stahlseil" and "Karmesin-Brecher." Details in the weapons & technology catalog. |
| Patrols | **Mixed Apparatus patrols: soldiers & humanoid robots** | In unliberated sectors, Apparatus soldiers and law enforcement troops regularly patrol streets, squares and checkpoints – with mixed support from humanoid robots depending on the district's security level and the alert level. The standard is 2–3 soldiers plus 1 Type O-1 control android; during high alert or in high-security zones, robodogs, drones or Vollstrecker Type V-4 are added. Tactically, the soldiers provide cover, report suspects and flank, while O-1 androids act as the armored vanguard. This very vanguard can be specifically disabled by EMP, hacking or sabotage or briefly turned against its own patrol. |
| Risk | **Camila's "shadow protocol" (risk-reward from the Parteifalte)** | From the Parteifalte, Camila can actively support Stephan in the open world: she briefly blinds cameras in a district, reroutes patrol routes or clears his Social Score for about 10 minutes. Risk: The more frequently and conspicuously Stephan uses this help in the same district, the higher Dr. Kästner's suspicion meter against Camila rises. The player must constantly weigh tactical advantage against protecting Camila. |
| Propaganda | **Dynamic real-time "fact correction"** | Immediately after major missions and acts of sabotage, the telescreens and Apparatus radio report the censored, rewritten version of Stephan's own deed – for example, "routine maintenance at the Völkerschlachtdenkmal," "gas leak in the Küchwald" or "short circuit on the Schloßberg." Only when the neighborhood is liberated does Walter's shortwave transmitter from Seebenisch broadcast the true story. In this way, the propaganda world responds directly and noticeably to every action by the player. |
| Blackout | **Noir-style blackout stealth** | Targeted sabotage of local substations or transformer stations plunges an entire district into complete darkness at night. Visual and gameplay highlight in noir style: only the cold red visors of the control androids (Type O-1), drone searchlights, emergency-powered telescreens and individual flashlights glow through fog and shadows – ideal for silent infiltrations and escapes. |
| Camouflage | **Trams (CVAG & LVB) & crowds as cover** | Working trams in Chemnitz (CVAG) and Leipzig (LVB) travel through the city on fixed routes. At a low wanted level, Stephan can board amid the crowd and blend in inconspicuously – or ride on the roof using parkour to bypass checkpoints, street barricades and scanners. |
| Close combat | **Fluid, mobile close combat (evasion & counterattack style)** | Instead of sluggish brawling, Stephan uses a fast, mobile close-combat style with dodges, counters and momentum-based takedowns – inspired by Sifu and Sleeping Dogs and optimized for narrow backyards, stairwells and rooftops. Short, forbidden training scenes with Camila (for example in the backyard or in the attic room on the Kaßberg) unlock new counterattacks and movement maneuvers and directly link the combat system to their relationship. |
| Paranoia | **Informants & block wardens (1984 paranoia in the neighborhood)** | In unliberated neighborhoods, Stephan does not immediately know which neighbor in the backyard is loyal to the Apparatus and which secretly helps. Informants can be exposed with the directional microphone or clues from Seebenisch – or they can be deliberately fed false leads to lure patrols away from a target. |
| World response | **Lively return of color on the street (world reactivity)** | As soon as a district is liberated, not only the color palette changes but all of street life: small shops reopen, neighbors warn Stephan of approaching patrols, residents themselves tear down the red Apparatus banners, and uncensored music plays from open windows through Walter's transmitter in Seebenisch. |
| Reconnaissance | **Analog camera & dead drops (reconnaissance before major operations)** | Before approaching high-security targets – such as the Parteifalte, the Altendorf depot or the Völkerschlachtdenkmal – Stephan scouts weaknesses, camera angles and shift changes with an old, unconnected analog camera. He leaves the exposed films in dead drops (for example at the Brühl or the Schloßteich) so that Katja and Walter can prepare the operation plan. |
| Weather tactics | **Tracks in the snow & weather tactics** | In the deep winter of Act 1, Stephan and his vehicles leave real footprints and tire tracks in the snow, which patrols and reconnaissance drones can follow. During the thaw and rain of Acts 2–3, by contrast, the pattering rain muffles Stephan's footsteps and blurs tracks, while wet roads noticeably change driving behavior. |
| Camouflage | **Maintenance as a disguise** | As a former infrastructure technician, Stephan can accept genuine repair orders from the Apparatus. This gives him legal access to restricted technical rooms, radio towers and transformer stations without having to steal a uniform. If he sabotages something there, suspicion only falls on him later. |
| Forgery | **Forged IDs with an expiration time** | Party officials' IDs forged in the underground in exchange for Bitcoin open checkpoints and government offices. Each ID is valid only for a certain time and only in one district. Afterward, the scanner reports it as invalid and the sector alert increases. |
| Parkour | **Rooftops of the prefabricated apartment blocks** | In Grünau, Heckert and on the Sonnenberg, rooftops, walkways and disused elevator shafts connect entire city blocks. This creates a second level above the streets, where Stephan bypasses checks and escapes across the rooftops when pursued. |
| Resistance | **Underground printing press** | The resistance sets up a small printing press that produces leaflets and false announcements. If Stephan distributes them in a gray neighborhood, loyalty to the Apparatus decreases there and residents report him less often. If the printing press is discovered, he must evacuate it. |
| Side missions | **Rescue from registration centers** | Side missions in which Stephan gets people out of the registration centers before they are transferred. Those who are freed later reappear in liberated neighborhoods – as traders, informants or drivers – so helping them brings visible rewards. |

## Implementation in Unreal Engine

Because the game is set in present-day Chemnitz and the Leipzig area, you can use freely available 3D building data (e.g. OpenStreetMap or Saxon LoD2 data) as a basic framework and control the noir effect through a post-process material.

| Category | Name | Description |
| --- | --- | --- |
| World building | **World Partition & condensed cross-country route** | Chemnitz, the cross-country route, Sachsenring, lake district, Grünau, Markranstädt and Seebenisch are loaded as seamless zones, without having to build 80 km of real-world emptiness. |
| Shader | **Zone-based noir post-process shader** | Automatically desaturates unliberated areas, but selectively retains red and signal colors for scanners, warning lights and screens. |
| Prototype | **First playable section on the Schloßberg** | Salzstraße 37, Schloßkirche and Schloßteich form an ideal, manageable starting area for initially testing running, driving, climbing and the noir shader. |

## Project Status & Next Steps

*As of: December 17, 2026*

- [x] Setting, atmosphere (The Saboteur + 1984) and 5-act story defined
- [x] Locations from Chemnitz to Seebenisch and Sachsenring defined
- [x] Core mechanics (return of color, radio, chip removal, disguise, hacking) collected
- [x] Characters, antagonists, 1984 love story, fleet (incl. red Tesla Model S Plaid), weapons & knife list, NPC/robot concept, as well as 16 main missions, side missions and expanded districts worked out
- [x] Mixed Apparatus patrols, officer target hunts as a freeplay type and progression & skills system with 6 branches added
- [x] Fleet page with special vehicles, safe house system, day-night cycle, weather and changing seasons added; protagonist is now named Stephan Richter
- [x] Vehicle tuning, gas stations & charging hubs, paint shops, weapon modification system, five unconventional weapons and interactive game map added
- [x] Five new gameplay mechanics added: Camila's "shadow protocol," dynamic "fact correction," blackout stealth, trams & crowds as cover and fluid close combat with training scenes with Camila
- [x] Four more gameplay mechanics added: informants & block wardens, lively return of color on the street, analog camera & dead drops and tracks in the snow & weather tactics
- [x] Five more gameplay mechanics added: maintenance as a disguise, forged IDs with an expiration time, rooftops of the prefabricated apartment blocks, underground printing press and rescue from registration centers
- [x] The 14 new gameplay mechanics incorporated into main missions (M01–M16) and side missions & freeplay; new side missions "Underground printing press on the Schloßberg" and "Rescue from registration centers" added
- [ ] Set up the Unreal Engine project and import the first 3D city model of the Schloßberg
- [ ] Build the first prototype (running, driving, climbing, noir shader)
