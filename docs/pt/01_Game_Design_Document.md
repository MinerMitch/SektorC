# Sektor C – Documento de Design do Jogo (PT)

Conceito vivo para o seu jogo de mundo aberto na Unreal Engine: uma Chemnitz atual, sombria e fictícia, e o entorno de Leipzig, no estilo noir de The Saboteur com elementos de vigilância de 1984.

**Conteúdo**

- [Visão central](#visão-central)
- [Personagens & antagonistas](#personagens--antagonistas)
- [História de amor proibida (dinâmica de 1984)](#história-de-amor-proibida-dinâmica-de-1984)
- [Linha da história em 5 atos](#linha-da-história-em-5-atos)
- [Missões principais (M01–M16)](#missões-principais-m01m16)
- [Missões secundárias & jogo livre](#missões-secundárias--jogo-livre)
- [Sistema de progressão & habilidades](#sistema-de-progressão--habilidades)
- [Frota & veículos](#frota--veículos)
- [Páginas complementares](#páginas-complementares)
- [Abrigo principal & esconderijos](#abrigo-principal--esconderijos)
- [Mapa do jogo](#mapa-interativo-do-sektor-c)
- [Sistema de procura (alerta do setor 1–5)](#sistema-de-procura-alerta-do-setor-15)
- [Mecânicas de jogo & atmosfera](#mecânicas-de-jogo--atmosfera)
- [Implementação na Unreal Engine](#implementação-na-unreal-engine)
- [Status do projeto & próximos passos](#status-do-projeto--próximos-passos)

## Visão central

| Item | Conteúdo |
| --- | --- |
| **Título provisório** | Sektor C |
| **Gênero** | Ação e aventura em mundo aberto (correr, dirigir, escalar, sabotar) |
| **Ambientação** | Uma Chemnitz atual, sombria e fictícia, até o entorno de Leipzig |
| **Estilo & referências** | The Saboteur (noir em preto e branco com retorno das cores) encontra 1984 de George Orwell |
| **Engine** | Unreal Engine (com dados reais de cidade 3D e geodados como base) |
| **Protagonista** | Stephan, ex-técnico de infraestrutura urbana |
| **Moeda** | Euro Digital (controle programável do Aparato & Social Score) vs. Bitcoin (moeda da liberdade no submundo) |
| **Duração-alvo** | Cerca de 11–13 h de história principal, 20–25 h com missões secundárias, 35–40+ h para 100 % |

> **Leitmotiv**
>
> Os setores controlados ficam num preto e branco sombrio, com acentos berrantes em vermelho de scanners e telas. Cada nó de vigilância derrubado traz de volta cor de verdade, música e vida ao mundo – visível até a chaminé colorida de Chemnitz.

![Longo banner de tecido vermelho-escuro do Aparato com emblema de vigilância em preto e branco: olho, ondas de transmissão e colunas monolíticas](../images/apparat-banner.jpg)

*Emblema da facção: o banner do Aparato*

O símbolo do Aparato: longos banners de tecido vermelho-escuro com o emblema de vigilância em preto e branco – um olho vigilante sobre ondas de transmissão e colunas monolíticas brutalistas. Em todos os setores não libertados eles pendem na vertical de fachadas, prédios pré-fabricados, torres, pontes e monumentos, por exemplo gigantescos na Parteifalte atrás do Nischel ou à esquerda e à direita do Völkerschlachtdenkmal. Ao lado das teletelas, são o acento de cor mais berrante do mundo cinzento. Quando um bairro é libertado, os banners caem: são arrancados, pegam fogo ou são pintados por cima pela resistência – em Connewitz eles já hoje pendem rasgados e pichados.

## Personagens & antagonistas

*Filtre por lado para ver separadamente a resistência e a cúpula do Aparato.*

![Miniatura de concept art de Stephan Richter](../images/thumb-lukas.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Protagonista | **Stephan Richter** | Ex-técnico de infraestrutura da companhia municipal. Conhece as redes de energia, rádio e trânsito de cor e salteado, dirige muito bem e escala fachadas com rotina. | Chemnitz / Schloßberg – abrigo principal no sótão da Salzstraße 37 | Resistência |

![Miniatura de concept art de Camila Oliveira](../images/thumb-camila.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Amada & informante interna | **Camila Oliveira** | Designer de mídia e tradutora brasileira que se mudou para Chemnitz por um programa de intercâmbio pouco antes do bloqueio total. Presa pela proibição de saída do país, foi convocada à força para o departamento de Correção de Fatos da Parteifalte. Como ainda não internalizou a frieza cinzenta do Aparato, ela traz calor de verdade, música e cor ao mundo de Stephan. | Parteifalte / Küchwald | Contato secreto |

![Miniatura de concept art de Maren Richter](../images/thumb-maren.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Gatilho | **Maren Richter** | Irmã de Stephan e arquivista. Antes da uniformização ela reunia reportagens verdadeiras sobre o Aparato e desapareceu depois de uma Correção de Fatos ordenada. | Levada à força rumo a Leipzig | Desaparecida |

![Miniatura de concept art de Katja Brenner](../images/thumb-katja.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Liderança da resistência | **Katja Brenner** | Ex-arquiteta e líder do grupo de Chemnitz Das Echo. Planeja rotas de sabotagem por quintais, telhados e pelo Küchwald – e no começo desconfia profundamente da recém-chegada Camila. | Salzstraße 37 (Schloßberg) | Resistência |

![Miniatura de concept art de Rico Nowak](../images/thumb-rico.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Mecânico & piloto | **Rico Nowak** | Mecânico casca-grossa com contatos no cenário de rachas ilegais. Arranja peças do mercado negro, tira o chip dos primeiros carros de fuga e abre o acesso aos rachas noturnos. | Sonnenberg / Sachsenring | Aliado |

![Miniatura de concept art de Walter Seidel](../images/thumb-walter.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Radioamador & mentor | **Walter Seidel** | Radioamador veterano e ex-técnico de som. Mantém estável o ponto cego em Seebenisch, cuida da oficina secreta e transmite música livre em ondas curtas. | Seebenisch (Angerstraße 21) | Resistência |

![Miniatura de concept art de Dr. Henrik Kästner](../images/thumb-kaestner.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Diretor do Sektor C | **Dr. Henrik Kästner** | Arquiteto frio e culto do Estado de vigilância, no estilo de O'Brien em 1984. Não luta com raiva, e sim com psicologia, vigia estrangeiros com rigor especial e tenta quebrar Stephan através de Camila e Maren. | Parteifalte / Monumento a Karl Marx | Aparato |

![Miniatura de concept art de Comandante Sabine Voss](../images/thumb-voss.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Chefe da autoridade de ordem | **Comandante Sabine Voss** | Estrategista implacável que comanda as patrulhas à paisana, as batidas no Sonnenberg e as barreiras rumo a Markranstädt. Caça Stephan pessoalmente por todo o mundo do jogo. | Chemnitz & checkpoints de Überland | Aparato |

![Miniatura de concept art de Ingo Falk](../images/thumb-falk.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Chefe da Correção de Fatos | **Ingo Falk** | O rosto onipresente e sorridente em todas as teletelas e a voz no rádio do carro. Distorce ao vivo as sabotagens de Stephan em propaganda e encena a celebração no Völkerschlachtdenkmal. | Parteifalte / Völkerschlachtdenkmal | Aparato |

![Miniatura de concept art de Erich Brandt](../images/thumb-brandt.jpg)

| Categoria | Nome | Descrição | Detalhes | Status |
| --- | --- | --- | --- | --- |
| Chefe da Seção Técnica | **Erich Brandt** | Engenheiro de segurança obcecado por trás dos chips de rastreamento de carros, drones e scanners. Reconhece a assinatura de Stephan como ex-técnico da companhia municipal e arma armadilhas digitais certeiras. | Leipzig-Grünau / Parteifalte | Aparato |

## História de amor proibida (dinâmica de 1984)

Como Winston e Julia em 1984 de George Orwell, o amor secreto entre Stephan e Camila Oliveira se torna em si um ato de rebeldia: brasileira que chegou a Chemnitz pouco antes do lockdown, ela encarna justamente o calor, a alegria de viver e a cor que o Aparato quer apagar.

1. **Presos no setor cinzento** — Camila veio a Chemnitz para um projeto pouco antes do bloqueio e não pode mais sair da cidade. Na Parteifalte, sob as ordens de Ingo Falk, ela precisa filtrar arquivos estrangeiros – em vez de apagar a ficha de Stephan, passa para ele uma pista discreta.
2. **Encontros secretos no Küchwald & no Kaßberg** — No nebuloso Küchwald, longe dos drones de Brandt, e depois num velho quartinho de sótão sem teletela no Kaßberg, os dois vivem breves momentos cheios de calor. Com pequenas lembranças proibidas e música do Brasil, Camila traz a cor de volta ao mundo por instantes, antes mesmo da libertação.
3. **Vigilância redobrada & desconfiança** — Como recém-chegada, Camila está na lista de desvio cultural de Sabine Voss, enquanto Katja teme que o Aparato a tenha colocado de propósito no caminho de Stephan. Cada encontro e cada mensagem de rádio contrabandeada via Seebenisch é uma dança no fio da navalha.
4. **Desmascaramento & resgate no final** — Pouco antes do Ato 5, o Dr. Kästner descobre a vida dupla dela. Em vez de ser quebrado como em 1984, Stephan ousa o contra-ataque à Parteifalte para libertar Camila e sua irmã Maren juntas – e finalmente devolver a cor a toda Chemnitz.

Duas mecânicas se ligam diretamente a esse relacionamento: com o „Protocolo Sombra“, Camila ajuda Stephan a partir da Parteifalte – mas quanto mais vezes ele usa essa ajuda, mais cresce a suspeita do Dr. Kästner contra ela. As pequenas sessões de treino proibidas com ela liberam novos contra-ataques e manobras de movimento no combate corpo a corpo. Detalhes em Mecânicas de jogo & atmosfera.

## Linha da história em 5 atos

1. **Ato 1 – Chemnitz: sumir do mapa no Schloßberg** — Inverno rigoroso: depois de um registro falso no sistema, a irmã de Stephan desaparece. Ele mergulha na clandestinidade com a resistência nos quintais da Salzstraße 37, monta seu abrigo principal no sótão, usa a Schloßkirche e o Küchwald para as primeiras sabotagens e encontra pistas de um centro de registro rumo a Leipzig.
2. **Ato 2 – Viagem compacta pelo interior & Sachsenring** — Degelo e primeiras chuvas: num carro sem chip, Stephan escapa da Chemnitz bloqueada por atalhos molhados de chuva. No caminho rompe checkpoints, derruba antenas de rádio e aproveita os rachas ilegais no Sachsenring para conseguir novos veículos e contatos.
3. **Ato 3 – Leipzig-Grünau & Völkerschlachtdenkmal** — Primavera com pancadas de chuva: na fortaleza de concreto de Grünau, Stephan escala fachadas e telhados passando por teletelas e drones para roubar credenciais de acesso. O ápice na região de Leipzig é a grande missão de sabotagem durante uma festa de funcionários no Völkerschlachtdenkmal.
4. **Ato 4 – Fuga pelos lagos, Markranstädt & refúgio em Seebenisch** — Início do verão: ao longo do Cospudener See e do Zwenkauer See e passando por Markranstädt, Stephan foge para Seebenisch. Na Angerstraße 21 fica o ponto cego da rede: o único lugar com cor plena desde o início, com oficina e transmissor secreto de ondas curtas.
5. **Ato 5 – Volta a Chemnitz & desligamento da central** — Pleno verão com sol: com os códigos de Grünau e o equipamento de Seebenisch, Stephan volta a Chemnitz, invade a central técnica de vigilância na Parteifalte e no Monumento a Karl Marx e desliga o Aparato – a cidade inteira volta a brilhar em cores.

## Missões principais (M01–M16)

*Filtre por fase do jogo para ter uma visão geral das 16 missões principais (cerca de 11–13 horas de jogo, no porte de The Saboteur).*

| Categoria | Nome | Descrição | Detalhes |
| --- | --- | --- | --- |
| M01 · Ato 1 | **Número inexistente** | Depois do alerta de procurado, Stephan foge a pé de uma patrulha à paisana, atravessa os quintais da Salzstraße 37 e lá encontra Katja e Das Echo. Mecânicas: Correr, evitar cones de câmera, sumir do mapa; Pegadas na neve: as pegadas de Stephan no Schloßberg coberto de neve entregam sua rota de fuga se a patrulha à paisana segui-las. | Schloßberg & Salzstraße 37 |
| M02 · Ato 1 | **Silêncio sobre o lago** | À noite, Stephan escala os muros ao redor da Schloßkirche e derruba o primeiro nó de vigilância. O Schloßberg recupera a cor e o primeiro segmento acende no Lulatsch. Mecânicas: Escalada de fachada, jammer, retorno das cores; Retorno vivo das cores nas ruas: depois da libertação, pequenas lojas reabrem no Schloßberg e vizinhos avisam sobre patrulhas; em seguida, a „Correção de Fatos“ dinâmica anuncia um „curto-circuito no Schloßberg“. | Schloßkirche & Schloßteich |
| M03 · Ato 1 | **Ângulo cego** | No nebuloso Küchwald, Stephan recebe dados secretos fora da rede de drones de Brandt, segue até o Sonnenberg e manda o Rico tirar o chip do seu primeiro carro de fuga – pouco antes de a comandante Voss iniciar uma batida. Mecânicas: Furtividade na floresta, direção, tirar o chip do carro; Pegadas na neve: as marcas de pneu do carro de fuga levam os drones de reconhecimento até o Sonnenberg, até que a neve nova as cubra; primeira manutenção como disfarce: Stephan chega a uma caixa de distribuição no Küchwald com uma ordem de reparo. | Küchwald & Sonnenberg |
| M04 · Ato 1 | **Clareira na névoa** | Uma mensagem secreta leva Stephan de volta ao Küchwald, onde ele encontra Camila Oliveira, da Parteifalte. Como brasileira recém-chegada, ela está sob vigilância redobrada – apesar da desconfiança da Katja começa o romance proibido dos dois, e Camila entrega a Stephan os primeiros mapas de rotas através de um quartinho no sótão no Kaßberg. Mecânicas: Encontro secreto, despistar a vigilância, escalada; Primeiros informantes e vigias de quarteirão no Küchwald, que dá para afastar do ponto de encontro da Camila com pistas falsas; primeira sessão proibida de treino de combate corpo a corpo fluido com Camila. | Küchwald & Kaßberg |
| M05 · Ato 1 | **Fantasmas no Brühl** | Nas galerias abandonadas do Brühl, Stephan grampeia uma reunião secreta dos censores de Ingo Falk, escuta tudo com o microfone direcional de um telhado perto do Roter Turm e descobre a transferência de Maren para a região de Leipzig. Mecânicas: Microescutas, microfone direcional, escalada de fachada; Informantes e vigias de quarteirão: com o microfone direcional, Stephan desmascara um vigia no Brühl que pretende denunciar a reunião secreta. | Brühl & Roter Turm (Chemnitz) |
| M06 · Ato 1 | **Sombras da siderúrgica** | Stephan se infiltra no depósito de drones e armas de Brandt nos galpões escuros de tijolos de Altendorf, captura seu primeiro jammer de rádio portátil e explode a usina de abastecimento – a zona industrial recupera a cor. Mecânicas: Sabotagem com C4, capturar jammer, furtividade; Manutenção como disfarce: uma ordem de reparo real leva Stephan legalmente ao depósito de Brandt; câmera analógica e pontos mortos de entrega: fotos prévias das trocas de turno ficam num ponto morto de entrega no Brühl. | Altendorf / zona industrial & pátio ferroviário de cargas |
| M07 · Ato 2 | **Turno da noite no anel** | Fuga de Chemnitz passando pelas barreiras de Voss rumo a Hohenstein-Ernstthal. Stephan vence um racha noturno ilegal no Sachsenring e consegue papéis de serviço e um uniforme de técnico da seção de Brandt. Mecânicas: Viagem pela estrada, checkpoints, racha ilegal, disfarce; Tática climática: o degelo e as ruas molhadas mudam o comportamento do carro no racha noturno no Sachsenring. | Estrada interurbana & Sachsenring |
| M08 · Ato 2 | **Silêncio no setor** | Camila revela a Stephan onde está um Tesla Model S Plaid vermelho fortemente vigiado da Seção Técnica. Stephan rouba o carro, escapa dos drones e das patrulhas à paisana sob o rastreamento ao vivo de Erich Brandt e o leva até Walter em Seebenisch, onde o Tesla é totalmente reprogramado offline. Mecânicas: Infiltração, roubo do Tesla sob rastreamento ao vivo, perseguição, flash offline; „Protocolo Sombra“ da Camila: Camila deixa as câmeras do depósito do Kaßberg cegas por um instante – ao custo da suspeita crescente do Dr. Kästner contra ela. | Depósito do Kaßberg → Überland → Seebenisch |
| M09 · Ato 2 | **Ruptura de frequência** | No silencioso Tesla vermelho, Stephan volta sem ser notado ao sul de Chemnitz, escala os blocos residenciais do Heckert-Gebiet e toma a antena principal de rádio. O transmissor de ondas curtas do Walter, com a música brasileira da Camila, agora alcança todo o setor. Mecânicas: Direção furtiva no Tesla, escalada de prédios pré-fabricados, tomar a antena de rádio; Paisagem de telhados dos prédios pré-fabricados: pelos telhados e passarelas do Heckert-Gebiet, Stephan contorna os controles no caminho até a antena de rádio. | Heckert-Gebiet (Morgenleite / Markersdorf) |
| M10 · Ato 3 | **Sob as pontes** | Ao longo dos lagos enevoados, Stephan segue até Leipzig-Plagwitz, faz contato com o submundo de Leipzig no Karl-Heine-Kanal e testa o novo fuzil EMP direcional do Walter contra os drones de patrulha de Brandt. Mecânicas: Viagem pela margem, teste do fuzil EMP, escalada no canal; Tática climática: a chuva sobre os lagos abafa os passos de Stephan e apaga rastros; bondes (LVB) e multidões como disfarce no contato em Plagwitz. | Zwenkauer & Cospudener See → Leipzig-Plagwitz |
| M11 · Ato 3 | **Concreto e olhos** | Disfarçado de técnico, Stephan se infiltra no nó de dados de Brandt na fortaleza de concreto de Grünau, sequestra uma das teletelas de Ingo Falk para distrair e descobre o paradeiro exato de Maren. Mecânicas: Disfarce, escalada de prédios pré-fabricados, hackear teletela; Paisagem de telhados dos prédios pré-fabricados de Grünau como rota de fuga pelos telhados; câmera analógica e pontos mortos de entrega: os filmes de reconhecimento do nó de dados ficam prontos para Katja e Walter; o „Protocolo Sombra“ da Camila desvia drones por um instante. | Leipzig-Grünau |
| M12 · Ato 3 | **Toque de recolher** | Depois do roubo de dados, a comandante Sabine Voss ordena uma grande batida em Connewitz. Stephan captura um lança-foguetes de ombro, rompe os blindados de bloqueio e garante a fuga dos informantes de Leipzig. Mecânicas: Lança-foguetes, combate de rua, evacuação; Bondes (LVB) e multidões como disfarce: na evacuação, os informantes se misturam aos passageiros de um bonde da LVB. | Leipzig-Connewitz & Clara-Zetkin-Park |
| M13 · Ato 4 | **Sombras no monumento** | Durante a pomposa festa de funcionários de Ingo Falk e do Dr. Kästner, Stephan escala o Völkerschlachtdenkmal e explode o sistema de luz e rádio. Depois escapa dos bloqueios de Voss em Markranstädt até o refúgio colorido do Walter na Angerstraße 21. Mecânicas: Grande sabotagem, escalada, perseguição; Câmera analógica e pontos mortos de entrega para reconhecer a festa; furtividade em blecaute no estilo noir: depois da explosão, os arredores do monumento ficam às escuras; documentos falsificados com prazo de validade ajudam a passar pelos bloqueios de Voss em Markranstädt. | Völkerschlachtdenkmal → Markranstädt → Seebenisch |
| M14 · Ato 4 | **Comboio na B173** | O Dr. Kästner desmascara Camila e manda levá-la junto com Maren num comboio blindado para Chemnitz. Stephan para o comboio no caminho com granadas EMP e o Tesla vermelho – consegue tirar Maren da emboscada, mas Kästner recua com Camila para a Parteifalte. Mecânicas: Granadas EMP, assalto a comboio, perseguição no Tesla; Documentos falsificados com prazo de validade: um documento de funcionário falsificado leva Stephan além do posto de controle até a posição da emboscada, mas vale só por tempo limitado. | Estrada interurbana Markranstädt → Chemnitz |
| M15 · Ato 5 | **Ataque ao Lulatsch** | Pouco antes do final, Stephan desliga a central de energia de emergência e de rádio direcional da usina termelétrica, rompe o último cerco de Sabine Voss em Chemnitz e faz a Chaminé Colorida inteira brilhar em cores plenas. Mecânicas: Grande ofensiva, sabotagem com C4, lança-foguetes, duelo final contra Voss; Furtividade em blecaute no estilo noir: a queda da central de energia de emergência escurece partes do centro; retorno vivo das cores nas ruas ao redor da Chaminé Colorida. | Usina termelétrica / Chaminé Colorida & centro |
| M16 · Ato 5 | **Desligar o Sektor C** | Com os códigos de Grünau e o equipamento do Walter, Stephan invade a Parteifalte junto ao Nischel, encurrala o Dr. Kästner na central de vigilância, liberta Camila e Maren e desliga o Aparato de vez. Mecânicas: Todas as mecânicas: direção, disfarce, escalada, EMP, hacking; Combate corpo a corpo fluido nas escadas da Parteifalte; libertação dos prisioneiros; no final, o transmissor de ondas curtas do Walter conta a história verdadeira no lugar da „Correção de Fatos“ dinâmica. | Parteifalte & Monumento a Karl Marx (Chemnitz) |

## Missões secundárias & jogo livre

*Séries de personagens e alvos livres de sabotagem para cerca de 20–25 horas (ou 35–40+ horas para 100 %).*

| Categoria | Nome | Descrição | Detalhes |
| --- | --- | --- | --- |
| Série de personagem | **Série clandestina do Rico** | Rachas noturnos ilegais, contrarrelógios e encomendas de carros raros e sem chip como Trabant 601, Wartburg 353 ou BMW E36. Novo: nos contrarrelógios durante o degelo, a tática climática em ruas molhadas é decisiva; no inverno, as marcas de pneu na neve entregam o trajeto. Recompensa: Veículos novos, clássicos analógicos & tuning do Tesla. | Sachsenring & Sonnenberg |
| Série de personagem | **Rede de ondas curtas do Walter** | Instalar amplificadores de rádio em torres de igreja, chaminés e telhados de prédios pré-fabricados, para que a música livre e os discos brasileiros da Camila toquem em todo o setor. Novo: Stephan chega aos amplificadores nos telhados dos prédios pré-fabricados pela paisagem de telhados; depois que um bairro é libertado, o transmissor do Walter conta a história verdadeira no lugar da Correção de Fatos. Recompensa: Alcance total do rádio & novas estações de música. | Seebenisch, Schloßberg & Überland |
| Série de personagem | **Os arquivos proibidos da Camila** | Missões secretas de escuta e contrabando com microescutas e microfone direcional, para salvar fotos e reportagens apagadas antes da Correção de Fatos de Ingo Falk. Novo: com o microfone direcional dá para desmascarar informantes e vigias de quarteirão, e Camila apoia algumas missões com o „Protocolo Sombra“. Recompensa: História de fundo, códigos & melhorias de camuflagem. | Brühl, Kaßberg & Plagwitz |
| Série de personagem | **Libertação dos bairros com a Katja** | Missões de sabotagem em várias etapas por bairro (Kaßberg, Sonnenberg, Brühl, Altendorf, Heckert), que ativam passo a passo todos os segmentos coloridos da Chaminé Colorida. Novo: depois de cada libertação aparece o retorno vivo das cores nas ruas – lojas reabrem, vizinhos avisam sobre patrulhas, faixas são arrancadas. Recompensa: Retorno das cores & segmentos coloridos do Lulatsch. | Todos os bairros de Chemnitz |
| Série de personagem | **Caçada aos protótipos de Brandt** | Rastrear e eliminar drones de combate experimentais e torres de scanner de Erich Brandt com granadas EMP e o fuzil EMP de Seebenisch. Novo: um blecaute depois da sabotagem de uma subestação deixa acesos só os visores e os holofotes, facilitando a aproximação às torres de scanner. Recompensa: Melhorias do fuzil EMP & do jammer. | Altendorf, Grünau & Plagwitz |
| Série de personagem | **Assaltos a comboios** | Interceptar transportes blindados de suprimentos e de prisioneiros da comandante Voss com barreiras, EMPs e explosivos. Novo: documentos falsificados com prazo de validade ajudam a se posicionar antes na rota, fingindo ser um fiscal. Recompensa: C4, munição de lança-foguetes & equipamento. | Estrada interurbana, região dos lagos & Markranstädt |
| Caçada livre a alvos (como os generais em The Saboteur) | **Eliminar comandantes de setor & oficiais do Aparato** | Oficiais de alto escalão do Aparato, comandantes locais e comissários de segurança aparecem em discursos de propaganda, em comboios escoltados, em postos de bloqueio ou em mansões e pátios industriais isolados – sempre protegidos por 2 guarda-costas de elite fortemente armados, em zonas de alta segurança às vezes reforçados por 1–2 androides de controle. Caminhos possíveis: em silêncio com o fuzil de precisão do telhado, infiltrado e disfarçado com faca de arremesso ou silenciador, com uma emboscada de C4 no comboio ou hackeando um androide de escolta. Novo: o reconhecimento prévio com câmera analógica e pontos mortos de entrega mostra as trocas de guarda; a manutenção como disfarce dá acesso a pátios isolados; o combate corpo a corpo fluido ajuda contra os guarda-costas de elite. Recompensa: Menos influência do Aparato no distrito, menos patrulhas, mais progresso de libertação & de habilidades. | Mundo inteiro do jogo: Chemnitz & região de Leipzig |
| Sabotagem livre | **Teletelas & alto-falantes de propaganda** | Dezenas de teletelas, postes de alto-falantes e painéis informativos espalhados pelas cidades, que podem ser hackeados ou explodidos com C4. Novo: depois de cada sabotagem, a „Correção de Fatos“ dinâmica dá uma explicação inofensiva nas teletelas restantes. Recompensa: Influência no setor & ondas de cor. | Mundo inteiro do jogo |
| Sabotagem livre | **Checkpoints, scanners & plataformas de drones** | Desativar de vez scanners de placas, postos de controle e plataformas de pouso de drones, para circular com mais liberdade entre Chemnitz e Leipzig. Novo: documentos falsificados com prazo de validade abrem checkpoints só por pouco tempo; bondes permitem passar pelos scanners pelo teto. Recompensa: Rotas de fuga mais seguras & menos procura. | Überland, pontes & limites da cidade |
| Exploração livre | **Mirantes & rotas de escalada** | Escalar marcos famosos e telhados altos para revelar no mapa patrulhas, alvos de sabotagem escondidos e esconderijos secretos. Novo: em Grünau, Heckert e no Sonnenberg, as rotas de escalada passam pela paisagem de telhados dos prédios pré-fabricados. Recompensa: Revelação do mapa & acessos de viagem rápida. | Schloßkirche, Roter Turm, Grünau, Völkerschlachtdenkmal |
| Série de personagem | **Gráfica clandestina no Schloßberg** | A partir do Ato 1, a resistência monta uma pequena gráfica clandestina no porão da Salzstraße 37. Stephan busca papel, chapas de impressão e tinta em depósitos confiscados, distribui panfletos e comunicados falsos nos bairros cinzentos e reduz ali a lealdade ao Aparato, fazendo com que os moradores o denunciem menos. Se a gráfica for descoberta, ele precisa evacuá-la contra o tempo e montá-la de novo em outro lugar. Recompensa: Menos lealdade ao Aparato nos bairros cinzentos, menos denúncias & Bitcoin. | Schloßberg (Salzstraße 37), Kaßberg, Sonnenberg & Brühl |
| Resgate livre | **Libertação dos centros de registro** | Missões secundárias nas quais Stephan tira pessoas dos centros de registro do Aparato antes que sejam transferidas – em silêncio, com manutenção como disfarce ou documento falsificado, pelos telhados ou durante um blecaute. Quem é libertado reaparece depois nos bairros livres – como comerciante, informante ou motorista –, e a ajuda compensa de forma visível. Recompensa: Novos comerciantes, informantes & motoristas nos bairros livres, Bitcoin & progresso de libertação. | Altendorf, Heckert-Gebiet, Leipzig-Grünau & estrada interurbana |

> **Caçada a alvos: eliminar comandantes de setor & oficiais do Aparato**
>
> Como os generais em The Saboteur, oficiais de alto escalão do Aparato, comandantes locais e comissários de segurança estão espalhados por Chemnitz e Leipzig – em discursos de propaganda, em comboios escoltados, em postos de bloqueio ou em mansões e pátios industriais isolados. Cada um – como os generais com 2 soldados da SS em The Saboteur – é protegido o tempo todo por 2 guarda-costas de elite fortemente armados, em zonas de alta segurança às vezes também por 1–2 androides de controle tipo O-1. Agentes do serviço secreto da Segurança Interna (equivalentes aos agentes da Gestapo) enxergam através do disfarce de Stephan a curta distância. Stephan pode atacar em silêncio com o fuzil de precisão do telhado, infiltrar-se disfarçado e agir com faca de arremesso ou silenciador, parar um comboio com uma emboscada de C4 ou hackear um androide de escolta e virá-lo contra a escolta. Cada oficial eliminado enfraquece a influência do Aparato no respectivo distrito, reduz a densidade das patrulhas e o moral e libera mais progresso de libertação.

## Sistema de progressão & habilidades

*Seis ramos de habilidade com três níveis cada – desbloqueados por marcos no seu próprio estilo de jogo (Bronze / Prata / Ouro) e por melhorias técnicas de Seebenisch e da oficina do Rico.*

Assim como os perks em The Saboteur, o Sektor C recompensa o estilo de quem joga: quem se esgueira muito fica melhor em se camuflar; quem hackeia muito quebra máquinas mais rápido. Cada ramo tem três níveis (I / II / III ou Bronze / Prata / Ouro), desbloqueados por marcos concretos – por exemplo „X abates silenciosos“, „X antenas sabotadas“ ou „X androides desativados por EMP“. Além disso, melhorias técnicas da oficina do Walter em Seebenisch e da oficina do Rico aprimoram habilidades específicas, como o alcance do EMP, o decodificador ou o tuning de veículos.

| Categoria | Nome | Descrição | Detalhes |
| --- | --- | --- | --- |
| Nível I · Bronze | **Furtividade & Camuflagem (infiltração): Mais tempo de camuflagem com o uniforme do Aparato – os disfarces duram mais antes que técnicos ou androides de controle desconfiem.** | Desbloqueio: 10 abates silenciosos. | Marco: abates silenciosos & infiltrações sem ser detectado |
| Nível II · Prata | **Furtividade & Camuflagem (infiltração): Abates mais silenciosos com faca e taser – patrulhas próximas percebem o abate bem mais raramente.** | Desbloqueio: 25 abates silenciosos. | Marco: abates silenciosos & infiltrações sem ser detectado |
| Nível III · Ouro | **Furtividade & Camuflagem (infiltração): Sumiço sem rastro: em zonas de telhado e de sombra o Aparato perde a pista de Stephan mais rápido.** | Desbloqueio: 50 abates silenciosos. | Marco: abates silenciosos & infiltrações sem ser detectado |
| Nível I · Bronze | **Sabotagem & Explosivos: Maior capacidade para cargas de C4 e granadas.** | Desbloqueio: 5 antenas ou teletelas sabotadas. | Marco: teletelas e antenas sabotadas & instalações explodidas |
| Nível II · Prata | **Sabotagem & Explosivos: Efeito explosivo maior contra instalações, postos de bloqueio e comboios escoltados.** | Desbloqueio: 15 teletelas, antenas & instalações sabotadas. | Marco: teletelas e antenas sabotadas & instalações explodidas |
| Nível III · Ouro | **Sabotagem & Explosivos: Detonação remota silenciosa e sabotagem mais rápida de teletelas e antenas.** | Desbloqueio: 30 alvos de sabotagem cumpridos. | Marco: teletelas e antenas sabotadas & instalações explodidas |
| Nível I · Bronze | **Hacking & Tecnologia EMP: Decodificação mais rápida de redes, teletelas e nós de dados.** | Desbloqueio: 5 androides desativados por EMP. | Marco: androides desativados por EMP & redes hackeadas (tecnologia de Seebenisch do Walter) |
| Nível II · Prata | **Hacking & Tecnologia EMP: Paralisia de EMP mais longa contra máquinas, drones e androides de controle.** | Desbloqueio: 15 androides desativados por EMP. | Marco: androides desativados por EMP & redes hackeadas (tecnologia de Seebenisch do Walter) |
| Nível III · Ouro | **Hacking & Tecnologia EMP: Controle temporário de androides de controle tipo O-1 no meio do combate – o androide se volta brevemente contra a própria patrulha.** | Desbloqueio: 30 androides desativados por EMP ou hackeados. | Marco: androides desativados por EMP & redes hackeadas (tecnologia de Seebenisch do Walter) |
| Nível I · Bronze | **Combate & Precisão: Mira mais estável com armas com silenciador e fuzil de precisão.** | Desbloqueio: 20 tiros de precisão. | Marco: tiros de precisão & tiros em pontos fracos |
| Nível II · Prata | **Combate & Precisão: Recarga mais rápida de todas as armas de fogo.** | Desbloqueio: 50 tiros de precisão. | Marco: tiros de precisão & tiros em pontos fracos |
| Nível III · Ouro | **Combate & Precisão: Dano maior em pontos fracos: visores e baterias de androides e capacetes das forças de intervenção.** | Desbloqueio: 25 tiros em pontos fracos. | Marco: tiros de precisão & tiros em pontos fracos |
| Nível I · Bronze | **Parkour & Escalada: Escalada mais rápida em fachadas da Gründerzeit e prédios de painéis pré-fabricados.** | Desbloqueio: 10 telhados ou mirantes escalados. | Marco: telhados, torres & mirantes escalados |
| Nível II · Prata | **Parkour & Escalada: Dano de queda muito reduzido em saltos de telhados.** | Desbloqueio: 25 alvos de escalada alcançados. | Marco: telhados, torres & mirantes escalados |
| Nível III · Ouro | **Parkour & Escalada: Abates silenciosos do alto dos telhados sobre soldados em patrulha.** | Desbloqueio: Todos os mirantes escalados. | Marco: telhados, torres & mirantes escalados |
| Nível I · Bronze | **Direção & Fuga: Dirigibilidade melhor e impulso de nitro graças ao tuning do Rico na oficina.** | Desbloqueio: 5 perseguições despistadas. | Marco: perseguições despistadas & encomendas de tuning do Rico |
| Nível II · Prata | **Direção & Fuga: Despiste mais rápido de perseguidores e drones de busca.** | Desbloqueio: 15 perseguições despistadas. | Marco: perseguições despistadas & encomendas de tuning do Rico |
| Nível III · Ouro | **Direção & Fuga: Camuflagem offline mais forte e pulso EMP no carro de fuga – inclusive para o Tesla Model S Plaid vermelho.** | Desbloqueio: 30 perseguições despistadas & série de tuning do Rico concluída. | Marco: perseguições despistadas & encomendas de tuning do Rico |

## Frota & veículos

*Visão geral compacta – as 17 classes de veículos com concept art, incluindo motos, estão na página própria da frota.*

No Estado de vigilância, veículos não são só meio de transporte, mas parte direta da mecânica de 1984: os carros modernos transmitem por padrão para a rede de Erich Brandt, enquanto os velhos veículos analógicos e os carros de fuga sem chip têm suas próprias vantagens táticas. O Aparato tem frota própria – até veículos militares e a coleta de lixo. A novidade são as motos: motos a combustão, do cult do Leste (Simson, MZ) às superbikes, além de motos elétricas furtivas e silenciosíssimas.

| Categoria | Nome | Descrição |
| --- | --- | --- |
| Dia a dia & utilitários | **Carros do dia a dia, clássicos do Leste, caminhões, veículos agrícolas e de construção** | Do discreto Golf ao Trabant e ao Wartburg, passando por carretas no pátio de cargas, tratores ao redor de Seebenisch e escavadeiras diante dos prédios pré-fabricados – camuflagem, abalroamento, contrabando. |
| Carros esportivos & EVs escondidos | **Encontrar carros esportivos e esportivos elétricos no mapa** | Esportivos a combustão e hiper-EVs estão escondidos em celeiros, galpões industriais, garagens subterrâneas e depósitos ou são capturados em missões; os esportivos elétricos precisam primeiro de flash offline. Além deles, os bólidos do Sachsenring. |
| Motos | **Motos a combustão, cult do Leste & motos elétricas furtivas** | Simson S51 e MZ ETZ 250, além de BMW S 1000 RR, Ducati Panigale V4, Yamaha MT-09 e KTM 1290 Super Duke – ágeis por becos e quintais. E ainda motos elétricas como Zero SR/F, Energica Ego+, LiveWire One e Stark VARG, que depois do flash offline rodam silenciosas e invisíveis. |
| Aparato & militares | **Viaturas de caça, transportadores, limusines de oficiais, veículos militares & coleta de lixo** | A frota do Aparato vai do cruiser do serviço secreto, passando por transportadores blindados 6x6 e blindados sobre rodas, até a coleta de lixo da Limpeza do Setor, que destrói arquivos, disfarça zonas proibidas e pode ser sequestrada como fachada para contrabando. |
| Especiais & história | **Tesla Model S Plaid vermelho & veículos de serviço/disfarce** | O carro-chefe furtivo da M08 – depois do flash offline na Angerstraße 21, um carro de fuga silencioso – além das vans da companhia municipal e das viaturas à paisana para entrar em zonas proibidas. |

- [Sektor C – Frota e Veículos Especiais](04_Fuhrpark.md) — Todas as 17 classes de veículos com concept art, motos, marcas & modelos e filtro por categoria

## Páginas complementares

*Por causa do limite de imagens por página, locais, armas, NPCs e a frota ficam em páginas próprias, interligadas.*

- [Versão original em alemão](../de/01_Game_Design_Document.md) — Sektor C – Game-Design-Dokument (DE)
- [Sektor C – Mapa Interativo de Satélite](03_Satellitenkarte.md) — Mapa do jogo sobre imagens reais de satélite e geodados OSM, com 3 níveis de zoom
- [Sektor C – Atlas do Mundo e dos Bairros](02_Weltatlas.md) — 19 locais baseados em fotos reais, com banners do Aparato
- [Sektor C – Catálogo de Armas e Tecnologia](05_Waffen_Technik.md) — 20 armas & gadgets incl. armas caseiras não convencionais, mais o sistema de modificação de armas
- [Sektor C – NPCs, Inimigos e Robôs](06_NPCs_Gegner_Roboter.md) — 14 tipos de NPC com concept art: civis, forças de ordem, robôs humanoides
- [Sektor C – Frota e Veículos Especiais](04_Fuhrpark.md) — 17 classes de veículos, sistema de tuning, postos & eletropostos, oficinas de pintura com reset de procura

## Abrigo principal & esconderijos

O abrigo principal de Stephan é o sótão da Salzstraße 37 em Chemnitz-Schloßberg – logo acima da célula de resistência da Katja, com acesso ao telhado para fugas de parkour pelos telhados, bancada e mesa de planejamento, e vista sobre o Schloßteich. Além dele há outros esconderijos, espalhados pelo mapa inteiro, que podem ser encontrados e desbloqueados. Em cada esconderijo dá para baixar o alerta, trocar de equipamento e de disfarce, guardar veículos encontrados e salvar.

| Categoria | Nome | Descrição | Detalhes |
| --- | --- | --- | --- |
| Quartel-general | **Sótão da Salzstraße 37 (Chemnitz-Schloßberg)** | Abrigo principal de Stephan desde o início: bancada, mesa de planejamento de missões, guarda-roupa de disfarces e acesso ao telhado como rota de fuga. | A partir do Ato I |
| Oficina | **Oficina do Rico no Sonnenberg** | Remoção de chip, tuning e garagem de veículos; melhorias de equipamento. | Após desbloqueio no Ato I |
| Esconderijo | **Galpão em Altendorf / Küchwald** | Refúgios isolados com depósito de armas – ideais para baixar o alerta depois de sabotagens na zona industrial ou na floresta. | Encontrável |
| Esconderijo | **Esconderijo em Leipzig-Plagwitz** | Abrigo num antigo andar de fábrica, base para as missões em Grünau e no Völkerschlachtdenkmal. | A partir do Ato III |
| Refúgio | **Seebenisch, Angerstraße 21** | O ponto cego da rede, com a oficina e o transmissor de ondas curtas do Walter – lugar seguro para flash offline e para salvar. | A partir do Ato IV |

## Mapa interativo do Sektor C

*Mapa do jogo sobre geodados reais do OpenStreetMap: três visões de zoom, da região inteira até Chemnitz e Leipzig com Seebenisch. Filtre as camadas e toque num marcador para ver detalhes.*

O mapa do jogo agora é construído com geodados reais: lagos, rios, autobahns, rodovias federais, eixos urbanos, ferrovias, áreas urbanizadas e o traçado do Sachsenring vêm do OpenStreetMap, e todos os locais, postos, eletropostos e missões estão em suas coordenadas reais. Com o seletor de zoom você alterna entre a região inteira (Leipzig até Chemnitz, escala de 10 km), Chemnitz (2 km) e Leipzig com o Neuseenland e Seebenisch (3 km). Um clique num selo mostra a sequência e a localização e, nas missões de direção, também a rota pelas autobahns reais. Círculos com borda vermelha são zonas do Aparato; Seebenisch brilha em dourado porque é lá que a cor volta primeiro.

- [Sektor C – Mapa Interativo de Satélite](03_Satellitenkarte.md) — O mesmo mapa, perfeitamente sobreposto a imagens reais de satélite em estilo noir (3 níveis de zoom)

### Visões do mapa

| Visão | Recorte (WGS84) | Locais & missões |
| --- | --- | --- |
| Região inteira (Leipzig – Chemnitz) | 50,765–51,400° N · 12,150–13,020° E | 61 de 61 locais & missões nesta visão |
| Zoom em Chemnitz | 50,778–50,886° N · 12,835–13,005° E | 31 de 61 locais & missões nesta visão |
| Zoom em Leipzig & Seebenisch | 51,190–51,372° N · 12,170–12,540° E | 18 de 61 locais & missões nesta visão |

**Camadas & filtros:** Todos (61) · Missões principais (16) · Missões secundárias (6) · Distritos & história (19) · Esconderijos (5) · Postos & eletropostos (18) · Oficinas de pintura & tuning (5) · Mercado negro (3)

**Elementos exibíveis ou ocultáveis:** Selos de missão em „Todos“ · Nomes de ruas & corpos d'água

**Legenda:** Distrito / local da história · Esconderijo · Estação do Aparato (Euro Digital, Score) · Bomba clandestina / ponto de recarga (Bitcoin) · Oficina de pintura & tuning · Mercado negro (Bitcoin) · Missão principal M01–M16 · Missão secundária N01–N06 · Zona do Aparato · Autobahn (A4 · A72 · A38) · Rodovia federal (B2 · B95 · B173 · B175) · Rua urbana / malha viária principal (OSM) · Linha ferroviária principal · Rios & lagos (contornos OSM) · Área urbanizada / limite da cidade

Base de geodados: OpenStreetMap · projeção real (norte para cima)

### Locais

| Local | Região | Categoria | Localização (WGS84) | Status | Moeda & função | No jogo |
| --- | --- | --- | --- | --- | --- | --- |
| Salzstraße 37 (Schloßberg) | Chemnitz | Esconderijos, Postos & eletropostos | 50,8440° N · 12,9107° E | Porto seguro | Bitcoin · abrigo principal, bancada para mods de armas, bomba clandestina | Abrigo principal de Stephan no sótão, acima da célula de resistência da Katja: salvar, baixar o alerta, trocar de equipamento, modificar armas na bancada e fugir pelos telhados. Nos arredores há uma bomba de combustível clandestina escondida. |
| Schloßkirche & Schloßteich | Chemnitz | Distritos & história | 50,8454° N · 12,9152° E | Em disputa | – · Mirante | Contraponto moral e mirante sobre a cidade: destaque de escalada, observação de patrulhas e encontros secretos. |
| Centro: Nischel & Parteifalte | Chemnitz | Distritos & história | 50,8361° N · 12,9233° E | Ocupado | Euro Digital · zona de alta segurança | Central técnica da vigilância em torno do Monumento a Karl Marx e da Parteifalte: hacks de teletelas, as patrulhas mais densas e o grande final. |
| Lulatsch (Chaminé Colorida) | Chemnitz | Distritos & história | 50,8560° N · 12,9217° E | Ocupado | – · Indicador de progresso | A cada bairro de Chemnitz libertado, mais um segmento colorido acende no Lulatsch – o sinal visível do retorno das cores. |
| Kaßberg | Chemnitz | Distritos & história | 50,8324° N · 12,9040° E | Ocupado | Euro Digital | Bairro Gründerzeit dos funcionários e das patrulhas à paisana – escuta, vigilância e infiltração. |
| Galpão Altendorf / Küchwald | Chemnitz | Esconderijos, Postos & eletropostos | 50,8525° N · 12,9050° E | Porto seguro | Bitcoin · esconderijo, bomba clandestina & ponto de recarga offline | Refúgio isolado com depósito de armas e bomba de combustível escondida – ideal para baixar o alerta e reabastecer depois de uma sabotagem na zona industrial ou na floresta. |
| Altendorf (indústria) | Chemnitz | Distritos & história | 50,8367° N · 12,8807° E | Em disputa | – · Zona industrial | Galpões industriais abandonados com carros esportivos escondidos e transformadores velhos – aqui nasce o lançador de arco elétrico „Blitzbogen“. |
| Oficina de pintura no Brühl | Chemnitz | Oficinas de pintura & tuning | 50,8436° N · 12,9262° E | Em disputa | Bitcoin · repintura & reset de procura | Oficina adaptada numa garagem subterrânea no Brühl: cor nova, placa nova, marcadores de procura apagados – acesso rápido a partir do centro. |
| Sonnenberg | Chemnitz | Distritos & história | 50,8377° N · 12,9444° E | Em disputa | Bitcoin no submundo | Bairro antigo e casca-grossa, coração do submundo de Chemnitz: mercado negro, oficina do Rico, oficina de pintura e artistas clandestinos. |
| Oficina do Rico | Chemnitz-Sonnenberg | Esconderijos, Oficinas de pintura & tuning, Postos & eletropostos | 50,8408° N · 12,9488° E | Porto seguro | Bitcoin · tuning, remoção de chip, cabine de pintura, bomba & ponto de recarga | Remoção de chip, flash offline, tuning nas quatro áreas, cabine de pintura com reset de procura e garagem para veículos – incluindo bomba clandestina e ponto de recarga offline. |
| Mercado negro Sonnenberg | Chemnitz-Sonnenberg | Mercado negro | 50,8343° N · 12,9400° E | Em disputa | Bitcoin · armas, mods & munição | Vendedores de armas, mods, munição especial e cápsulas de tinta – sem Euro Digital, sem perguntas. |
| Oficina de pintura Sonnenberg | Chemnitz-Sonnenberg | Oficinas de pintura & tuning | 50,8352° N · 12,9535° E | Em disputa | Bitcoin · repintura & reset de procura | Escondida entre prédios antigos, ponto de encontro dos artistas clandestinos: preto fosco, padrões de camuflagem, rodas novas e troca automática de placa. |
| Eletroposto do Aparato Sachsen-Allee | Chemnitz | Postos & eletropostos, Distritos & história | 50,8452° N · 12,9373° E | Ocupado | Euro Digital · verificação do Social Score | Eletroposto rápido do Aparato no shopping: recarga só com Social Score válido. Se você estiver sendo procurado, os carregadores bloqueiam ou disparam um alarme silencioso – os transformadores podem ser explodidos no combate. |
| Posto do Aparato no centro | Chemnitz | Postos & eletropostos | 50,8318° N · 12,9262° E | Ocupado | Euro Digital · verificação do Social Score | Posto vigiado com scanner de placas. Dá para burlar com o módulo de hacking – ou usar como armadilha explosiva no combate. |
| Fritz-Heckert-Gebiet | Chemnitz | Distritos & história | 50,7925° N · 12,8930° E | Ocupado | Euro Digital | Conjunto de prédios pré-fabricados no sul, com teletelas e controles cerrados – tiroteios em escadarias e escalada de fachadas. |
| Sachsenring (Hohenstein-Ernstthal) | A oeste de Chemnitz | Distritos & história, Oficinas de pintura & tuning | 50,7915° N · 12,6878° E | Em disputa | Bitcoin · rachas noturnos & acerto para asfalto | Rachas noturnos ilegais valendo prêmios em Bitcoin e pistas de carros esportivos escondidos; pista de testes perfeita para o acerto de asfalto do Sachsenring. |
| Checkpoint do Aparato A72 | Überland | Distritos & história | 50,9030° N · 12,7375° E | Ocupado | Euro Digital · scanner de placas | Posto de controle com scanners e correntes de pregos no acesso à autobahn – contorne por estradas de terra, rompa com blindagem ou engane com o trocador de placas. |
| Checkpoint do Aparato B95 | Überland | Distritos & história | 50,8601° N · 12,8662° E | Ocupado | Euro Digital · scanner de placas | Barreira na B95 rumo a Leipzig – ponto clássico para assaltos a comboios e fugas de carro. |
| Überland & campos | Überland | Distritos & história | 51,0000° N · 12,6400° E | Em disputa | – | Estradas vicinais, campos e vilarejos entre Chemnitz e Leipzig: atalhos com suspensão off-road, contrabando e perseguições. |
| Celeiro dos contrabandistas no Zwickauer Mulde | Überland | Mercado negro, Postos & eletropostos | 50,9547° N · 12,7553° E | Em disputa | Bitcoin · combustível, galões & baterias de emergência | Entreposto isolado à beira do rio: galões de gasolina, boosters de bateria de emergência e contrabando para a viagem pelo interior. |
| Eletroposto rápido do Aparato, área de serviço A72 | Überland | Postos & eletropostos | 51,0775° N · 12,5524° E | Ocupado | Euro Digital · verificação do Social Score | Maior eletroposto rápido da região, com posto de gasolina – rápido, mas cheio de câmeras e patrulhas. Burle os carregadores com hacking ou exploda os transformadores taticamente. |
| Pistas da mina | Überland (ao sul de Leipzig) | Distritos & história | 51,1500° N · 12,4000° E | Em disputa | – | Pistas poeirentas e pilhas de rejeito de antigas minas a céu aberto – atalhos off-road longe dos checkpoints. |
| Leipzig-Zentrum | Leipzig | Distritos & história | 51,3403° N · 12,3750° E | Ocupado | Euro Digital | Segundo centro de poder do Aparato, com teletelas, controles e viaturas de caça. |
| Posto do Aparato Leipzig-Zentrum | Leipzig | Postos & eletropostos | 51,3452° N · 12,3925° E | Ocupado | Euro Digital · verificação do Social Score | Posto vigiado com carregadores no anel viário – bloqueia com Social Score baixo ou procura ativa. |
| Grünau | Leipzig | Distritos & história | 51,3195° N · 12,2840° E | Ocupado | Euro Digital | Mar de prédios pré-fabricados com teletelas e telhados para missões de franco-atirador. |
| Esconderijo Leipzig-Plagwitz | Leipzig | Esconderijos, Oficinas de pintura & tuning, Postos & eletropostos | 51,3282° N · 12,3383° E | Porto seguro | Bitcoin · esconderijo, oficina de pintura & ponto de recarga offline | Abrigo num antigo andar de fábrica com oficina de pintura, bomba clandestina e ponto de recarga offline – base para missões em Grünau e no Völkerschlachtdenkmal. |
| Connewitz | Leipzig | Distritos & história, Mercado negro | 51,3033° N · 12,3720° E | Em disputa | Bitcoin no submundo | O banner já está rasgado: ninho da resistência com vendedores clandestinos de munição e mods. |
| Völkerschlachtdenkmal | Leipzig | Distritos & história | 51,3123° N · 12,4133° E | Ocupado | Euro Digital · alta segurança | Sistema monumental de iluminação do Aparato – alvo de grandes missões de sabotagem. |
| Cospudener See | Ao sul de Leipzig | Distritos & história | 51,2690° N · 12,3470° E | Em disputa | – | Paisagem de lagos sem banners: refúgio tranquilo, contrabando de barco e trilhas à beira d'água para fugas. |
| Markranstädt | A oeste de Leipzig | Distritos & história | 51,3026° N · 12,2205° E | Ocupado | Euro Digital | Barricadas do Aparato no caminho para Seebenisch – palco de combates pesados nos Atos 4–5. |
| Seebenisch, Angerstraße 21 | A sudoeste de Leipzig | Esconderijos, Postos & eletropostos | 51,2676° N · 12,2321° E | Porto seguro | Bitcoin · bateria solar & wallbox (offline) | O ponto cego da rede: a oficina e o transmissor de ondas curtas do Walter, flash offline, ponto de recarga offline com energia solar e bateria – é aqui que a cor volta primeiro. |
| Eletroposto rápido do Aparato Chemnitz-Nord (A4) | Chemnitz | Postos & eletropostos | 50,8741° N · 12,9080° E | Ocupado | Euro Digital · verificação do Social Score · 24 carregadores rápidos | Eletroposto rápido bem no trevo de Chemnitz-Nord: quem carrega sem Social Score válido é denunciado pelo scanner de placas da rampa de acesso. A subestação pode ser explodida para frear perseguidores na A4. |
| Posto do Aparato Leipziger Straße (Kaßberg) | Chemnitz | Postos & eletropostos | 50,8481° N · 12,8979° E | Ocupado | Euro Digital · verificação do Social Score | Posto dos funcionários na borda do Kaßberg: pagamento só com Euro Digital programado, cotas de combustível conforme o Social Score. Ponto de encontro das patrulhas à paisana – ideal para escutas. |
| Posto do Aparato Gablenz / Südring | Chemnitz | Postos & eletropostos | 50,8158° N · 12,9623° E | Ocupado | Euro Digital · verificação do Social Score | Grande posto no anel com lava-rápido e posto de controle no Südring – bombas bloqueadas quando há procura, tanques de combustível como armadilha explosiva no combate. |
| Carregador hackeado Schloßberg | Chemnitz | Postos & eletropostos | 50,8462° N · 12,9083° E | Em disputa | Bitcoin · ponto de recarga do Aparato hackeado | Um carregador do Aparato reprogramado pela célula da Katja, a poucos passos da Salzstraße 37: carrega anonimamente em troca de Bitcoin enquanto o hack não for descoberto – carregamentos demais atraem uma batida. |
| Posto & carregador rápido Hohenstein-Ernstthal | A oeste de Chemnitz | Postos & eletropostos | 50,8030° N · 12,7150° E | Em disputa | Euro Digital · verificação do Social Score · à noite burlado pela equipe do Rico | Posto do Aparato com carregador rápido no Sachsenring. De dia, verificação do Social Score; à noite, a equipe do Rico burla os carregadores para os rachas ilegais – ponto de largada dos rachas noturnos do Sachsenring. |
| Posto do Aparato Borna (B95) | Überland | Postos & eletropostos | 51,1225° N · 12,4985° E | Ocupado | Euro Digital · verificação do Social Score | Último posto antes do cinturão de bloqueio de Leipzig na B95 – com scanner de placas, plataforma de drones e parada de abastecimento de comboios. Lugar perfeito para emboscar caminhões de suprimentos. |
| Eletroposto do Aparato Grünau | Leipzig | Postos & eletropostos | 51,3148° N · 12,2958° E | Ocupado | Euro Digital · verificação do Social Score | Eletroposto entre fileiras de prédios pré-fabricados e a Lützner Straße – carros elétricos só carregam com liberação do Social Score. Os postes dos carregadores também sustentam teletelas e câmeras. |
| Posto do Aparato Markkleeberg (Cospudener See) | Ao sul de Leipzig | Postos & eletropostos | 51,2788° N · 12,3712° E | Ocupado | Euro Digital · verificação do Social Score | Posto com loja de píer na B2, entre o Markkleeberger See e o Cospudener See – posto de controle do acesso aos lagos na missão M10. |

### Missões principais

| Missão | Ato | Local | Localização (WGS84) | Mecânicas | Sequência |
| --- | --- | --- | --- | --- | --- |
| M01 – Número inexistente | Ato 1 | Schloßberg & Salzstraße 37 | 50,8452° N · 12,9128° E | Correr, evitar cones de câmera, sumir do mapa | Depois do alerta de procurado, Stephan foge a pé de uma patrulha à paisana, atravessa os quintais da Salzstraße 37 e lá encontra Katja e Das Echo. |
| M02 – Silêncio sobre o lago | Ato 1 | Schloßkirche & Schloßteich | 50,8408° N · 12,9165° E | Escalada de fachada, jammer, retorno das cores | À noite, Stephan escala os muros ao redor da Schloßkirche e derruba o primeiro nó de vigilância. O Schloßberg recupera a cor e o primeiro segmento acende no Lulatsch. |
| M03 – Ângulo cego | Ato 1 | Küchwald & Sonnenberg | 50,8485° N · 12,9345° E | Furtividade na floresta, direção, tirar o chip do carro | No nebuloso Küchwald, Stephan recebe dados secretos fora da rede de drones de Brandt, segue até o Sonnenberg e manda o Rico tirar o chip do seu primeiro carro de fuga – pouco antes de a comandante Voss iniciar uma batida. |
| M04 – Clareira na névoa | Ato 1 | Küchwald & Kaßberg | 50,8500° N · 12,8975° E | Encontro secreto, despistar a vigilância, escalada | Uma mensagem secreta leva Stephan de volta ao Küchwald, onde ele encontra Camila Oliveira, da Parteifalte. Como brasileira recém-chegada, ela está sob vigilância redobrada – apesar da desconfiança da Katja começa o romance proibido dos dois, e Camila entrega a Stephan os primeiros mapas de rotas através de um quartinho no sótão no Kaßberg. |
| M05 – Fantasmas no Brühl | Ato 1 | Brühl & Roter Turm (Chemnitz) | 50,8395° N · 12,9218° E | Microescutas, microfone direcional, escalada de fachada | Nas galerias abandonadas do Brühl, Stephan grampeia uma reunião secreta dos censores de Ingo Falk, escuta tudo com o microfone direcional de um telhado perto do Roter Turm e descobre a transferência de Maren para a região de Leipzig. |
| M06 – Sombras da siderúrgica | Ato 1 | Altendorf / zona industrial & pátio ferroviário de cargas | 50,8328° N · 12,8735° E | Sabotagem com C4, capturar jammer, furtividade | Stephan se infiltra no depósito de drones e armas de Brandt nos galpões escuros de tijolos de Altendorf, captura seu primeiro jammer de rádio portátil e explode a usina de abastecimento – a zona industrial recupera a cor. |
| M07 – Turno da noite no anel | Ato 2 | Estrada interurbana & Sachsenring | 50,8050° N · 12,7050° E | Viagem pela estrada, checkpoints, racha ilegal, disfarce | Fuga de Chemnitz passando pelas barreiras de Voss rumo a Hohenstein-Ernstthal. Stephan vence um racha noturno ilegal no Sachsenring e consegue papéis de serviço e um uniforme de técnico da seção de Brandt. |
| M08 – Silêncio no setor | Ato 2 | Depósito do Kaßberg → Überland → Seebenisch | 50,8285° N · 12,8985° E | Infiltração, roubo do Tesla sob rastreamento ao vivo, perseguição, flash offline | Camila revela a Stephan onde está um Tesla Model S Plaid vermelho fortemente vigiado da Seção Técnica. Stephan rouba o carro, escapa dos drones e das patrulhas à paisana sob o rastreamento ao vivo de Erich Brandt e o leva até Walter em Seebenisch, onde o Tesla é totalmente reprogramado offline. |
| M09 – Ruptura de frequência | Ato 2 | Heckert-Gebiet (Morgenleite / Markersdorf) | 50,7955° N · 12,8985° E | Direção furtiva no Tesla, escalada de prédios pré-fabricados, tomar a antena de rádio | No silencioso Tesla vermelho, Stephan volta sem ser notado ao sul de Chemnitz, escala os blocos residenciais do Heckert-Gebiet e toma a antena principal de rádio. O transmissor de ondas curtas do Walter, com a música brasileira da Camila, agora alcança todo o setor. |
| M10 – Sob as pontes | Ato 3 | Zwenkauer & Cospudener See → Leipzig-Plagwitz | 51,2930° N · 12,3395° E | Viagem pela margem, teste do fuzil EMP, escalada no canal | Ao longo dos lagos enevoados, Stephan segue até Leipzig-Plagwitz, faz contato com o submundo de Leipzig no Karl-Heine-Kanal e testa o novo fuzil EMP direcional do Walter contra os drones de patrulha de Brandt. |
| M11 – Concreto e olhos | Ato 3 | Leipzig-Grünau | 51,3245° N · 12,2770° E | Disfarce, escalada de prédios pré-fabricados, hackear teletela | Disfarçado de técnico, Stephan se infiltra no nó de dados de Brandt na fortaleza de concreto de Grünau, sequestra uma das teletelas de Ingo Falk para distrair e descobre o paradeiro exato de Maren. |
| M12 – Toque de recolher | Ato 3 | Leipzig-Connewitz & Clara-Zetkin-Park | 51,3170° N · 12,3630° E | Lança-foguetes, combate de rua, evacuação | Depois do roubo de dados, a comandante Sabine Voss ordena uma grande batida em Connewitz. Stephan captura um lança-foguetes de ombro, rompe os blindados de bloqueio e garante a fuga dos informantes de Leipzig. |
| M13 – Sombras no monumento | Ato 4 | Völkerschlachtdenkmal → Markranstädt → Seebenisch | 51,3185° N · 12,4215° E | Grande sabotagem, escalada, perseguição | Durante a pomposa festa de funcionários de Ingo Falk e do Dr. Kästner, Stephan escala o Völkerschlachtdenkmal e explode o sistema de luz e rádio. Depois escapa dos bloqueios de Voss em Markranstädt até o refúgio colorido do Walter na Angerstraße 21. |
| M14 – Comboio na B173 | Ato 4 | Estrada interurbana Markranstädt → Chemnitz | 51,1300° N · 12,5300° E | Granadas EMP, assalto a comboio, perseguição no Tesla | O Dr. Kästner desmascara Camila e manda levá-la junto com Maren num comboio blindado para Chemnitz. Stephan para o comboio no caminho com granadas EMP e o Tesla vermelho – consegue tirar Maren da emboscada, mas Kästner recua com Camila para a Parteifalte. |
| M15 – Ataque ao Lulatsch | Ato 5 | Usina termelétrica / Chaminé Colorida & centro | 50,8522° N · 12,9262° E | Grande ofensiva, sabotagem com C4, lança-foguetes, duelo final contra Voss | Pouco antes do final, Stephan desliga a central de energia de emergência e de rádio direcional da usina termelétrica, rompe o último cerco de Sabine Voss em Chemnitz e faz a Chaminé Colorida inteira brilhar em cores plenas. |
| M16 – Desligar o Sektor C | Ato 5 | Parteifalte & Monumento a Karl Marx (Chemnitz) | 50,8375° N · 12,9258° E | Todas as mecânicas: direção, disfarce, escalada, EMP, hacking | Com os códigos de Grünau e o equipamento do Walter, Stephan invade a Parteifalte junto ao Nischel, encurrala o Dr. Kästner na central de vigilância, liberta Camila e Maren e desliga o Aparato de vez. |

### Missões secundárias

| Missão | Série | Local | Localização (WGS84) | Recompensa | Sequência |
| --- | --- | --- | --- | --- | --- |
| N01 – Caçada aos comandantes de setor | Caçada livre a alvos (como os generais em The Saboteur) | Mansões do Kaßberg & mundo inteiro do jogo | 50,8295° N · 12,9085° E | menos influência do Aparato, menos patrulhas, progresso de habilidades | Oficiais de alto escalão do Aparato e comandantes de setor aparecem em discursos de propaganda, em comboios e em mansões isoladas no Kaßberg – sempre com 2 guarda-costas de elite. Elimine-os em silêncio com o fuzil de precisão, disfarçado com faca de arremesso ou numa emboscada de C4. |
| N02 – Comboio do mercado negro | Série de comboios (Bitcoin) | Celeiro do Mulde → B95 → mercado negro Sonnenberg | 50,9250° N · 12,7950° E | Bitcoin, descontos com vendedores do mercado negro | Escolte um comboio de contrabandistas com galões, baterias de emergência e peças sem chip, do celeiro dos contrabandistas no Zwickauer Mulde pela B95 até o mercado negro no Sonnenberg – passando pelo checkpoint B95 e por patrulhas de drones. |
| N03 – Sabotagem de relés de rádio | Rede de ondas curtas do Walter | Seebenisch, pilhas da mina & Überland | 51,2540° N · 12,2510° E | alcance total do rádio & novas estações de música | Exploda os jammers do Aparato em torres de energia e pilhas de rejeito e instale os relés de rádio do Walter em torres de igreja e chaminés – para que a música livre e as transações em Bitcoin passem apesar da censura da rede. |
| N04 – Rachas noturnos do Sachsenring | Série clandestina do Rico | Sachsenring (Hohenstein-Ernstthal) | 50,7870° N · 12,6790° E | veículos novos, clássicos analógicos & tuning do Tesla | Rachas noturnos ilegais e contrarrelógios no autódromo interditado – largada no posto burlado de Hohenstein-Ernstthal, enquanto patrulhas do Aparato bloqueiam os acessos vindos da A4. |
| N05 – Libertação do esconderijo | Série de libertação da Katja | Markranstädt (zona do Aparato) | 51,2905° N · 12,2150° E | novo esconderijo, retorno das cores ao bairro | Um esconderijo da resistência desmantelado em Markranstädt é usado pelo Aparato como armadilha: elimine os guardas, liberte os prisioneiros e leve-os em carros sem chip pela estrada até Seebenisch. |
| N06 – Sequestro de teletela | Sabotagem livre | Leipzig-Zentrum (Augustusplatz & anel do centro) | 51,3392° N · 12,3830° E | influência no setor & ondas de cor | Sequestre as grandes teletelas do anel do centro com o decodificador de rede e transmita as imagens proibidas do arquivo da Camila no lugar da Correção de Fatos – depois disso começa uma onda de buscas. |

### Outros nomes no mapa

| Item | Conteúdo |
| --- | --- |
| Nomes de lugares | LEIPZIG · CHEMNITZ · ÜBERLAND · SACHSENRING · SEEBENISCH · BORNA · HOHENSTEIN-ER. · PENIG · ROCHLITZ · GLAUCHAU · MARKKLEEBERG · MARKRANSTÄDT · ZWENKAU · KASSBERG · SONNENBERG · ALTENDORF · KÜCHWALD · GABLENZ · HECKERT-GEBIET · SCHLOSSBERG |
| Ruas e estradas | A4 · A72 · A38 · B95 · B2 · B173 · B175 · Brückenstraße · Straße der Nationen · Theaterstraße · Leipziger Straße · Salzstraße · Südring · Zwickauer Straße · Dresdner Straße · Annaberger Straße · Bahnhofstraße (Chemnitz) · Innenstadtring · Jahnallee · Lützner Straße · Karl-Liebknecht-Straße · Prager Straße · Karl-Heine-Straße · Straße des 18. Oktober · Bornaische Straße · Antonienstraße |
| Lagos | Schloßteich · Kulkwitzer See · Markkleeberger See · Cospudener See · Störmthaler See · Zwenkauer See |
| Rios | Karl-Heine-Kanal · Weiße Elster · Zwickauer Mulde · Chemnitz (rio) · Pleiße |

## Sistema de procura (alerta do setor 1–5)

*Une a escalada de GTA, o círculo vermelho de alerta de The Saboteur e as mecânicas de testemunhas/placas de Mafia com o Aparato e o Social Score.*

Toda infração no Estado de vigilância – de uma infração de trânsito diante de uma câmera a um carro roubado com chip ou uma grande sabotagem – escala por cinco níveis de alerta bem definidos. Diferente do modo puramente arcade, o sistema (como em Mafia) memoriza placa, cor do veículo e roupa, enquanto um círculo vermelho de alerta (como em The Saboteur) mostra até onde vai o raio de busca.

### Nível 1 · Suspeita

> **Nível 1 · Estilo Mafia (infração & testemunhas)**
>
> Agentes à paisana e patrulhas a pé se aproximam, exigem a ID de Euro Digital / documento e tentam uma prisão sem uso imediato de armas de fogo.

| Categoria | Nome | Descrição |
| --- | --- | --- |
| Gatilho | **O que dispara este nível** | Avançar o sinal vermelho ou correr diante das câmeras do Aparato, entrar numa zona proibida, dirigir um carro roubado com chip ou ter o Social Score bloqueado num posto do Aparato. |
| Fuga & redução | **Como Stephan se livra da procura** | Sumir com calma do campo de visão, usar um beco escuro ou um telhado, trocar de disfarce ou trocar de veículo sem chamar atenção. |

### Nível 2 · Distrito

> **Nível 2 · GTA & The Saboteur (busca no distrito & círculo vermelho de alerta)**
>
> Um círculo vermelho de alerta (como em The Saboteur) se forma ao redor da cena do crime. Viaturas, patrulhas mistas (soldados + androides de controle tipo O-1) e drones espiões se espalham; os scanners de placas disparam.

| Categoria | Nome | Descrição |
| --- | --- | --- |
| Gatilho | **O que dispara este nível** | Sabotagem aberta, tiroteio, abate de um drone espião ou fuga de uma blitz. |
| Fuga & redução | **Como Stephan se livra da procura** | Escapar do círculo vermelho de alerta e quebrar a linha de visão (telhados, Küchwald, canais de Plagwitz), ativar o trocador de placas ou entrar numa oficina de pintura. |

### Nível 3 · Serviço Secreto

> **Nível 3 · Alerta do Serviço Secreto (escalada estilo Gestapo)**
>
> Agentes do serviço secreto em viaturas de caça pretas foscas do Aparato (enxergam através de disfarces fracos!), blindados de transporte de tropas, barreiras com correntes de pregos e bloqueio imediato do Social Score no distrito.

| Categoria | Nome | Descrição |
| --- | --- | --- |
| Gatilho | **O que dispara este nível** | Sabotagem pesada (torre de teletela, explosão de checkpoint, assalto a comboio) ou várias patrulhas neutralizadas. |
| Fuga & redução | **Como Stephan se livra da procura** | Oficina de pintura clandestina paga em Bitcoin (repintura + troca de placa), EMP contra os perseguidores ou chegar a um esconderijo sem ser visto. |

### Nível 4 · Bloqueio

> **Nível 4 · Bloqueio do setor (comandos de intervenção de Voss)**
>
> A comandante Voss envia comandos de intervenção de elite, androides executores tipo V-4, robodogs e drones com holofotes; pontes e vias de saída (A72/B95) são bloqueadas.

| Categoria | Nome | Descrição |
| --- | --- | --- |
| Gatilho | **O que dispara este nível** | Eliminar um comandante de setor, grandes explosões ou assalto a depósitos do Aparato. |
| Fuga & redução | **Como Stephan se livra da procura** | Atalhos off-road (Überland, pistas da mina a céu aberto), fuga no silencioso Tesla Model S Plaid vermelho, recuo para bairros libertados e coloridos ou direto para Seebenisch. |

### Nível 5 · Estado de Exceção

> **Nível 5 · Estado de Exceção (controle total do Aparato)**
>
> Veículos militares especiais do Aparato (blindado Boxer, Dingo 2, Fennek), bloqueios totais em toda a cidade e caçada permanente de drones.

| Categoria | Nome | Descrição |
| --- | --- | --- |
| Gatilho | **O que dispara este nível** | Ataque frontal à Parteifalte, ao Lulatsch, ao Völkerschlachtdenkmal ou ao estado-maior de Kästner. |
| Fuga & redução | **Como Stephan se livra da procura** | Combate normal em plena rua já não faz sentido – romper com blindagem/EMP/lança-foguetes até um esconderijo seguro, um setor libertado ou o ponto cego em Seebenisch. |
| The Saboteur | **Círculo vermelho de alerta & fuga pelos telhados** | Assim que Stephan quebra a linha de visão (pelos telhados, quintais, Küchwald ou canais) e sai da zona vermelha de busca, o alerta vai diminuindo – a não ser que um drone espião ou uma câmera o detecte de novo. |
| Mafia | **Testemunhas, placas & troca de roupa** | Câmeras do Aparato, scanners e cidadãos leais denunciam placas e aparência. Quem para testemunhas ou radioperadores a tempo, cega câmeras (por exemplo com o Röster ou o Karmesin-Brecher) ou troca de carro e de roupa sem ser visto despista os perseguidores bem mais rápido. |
| GTA | **Oficinas de pintura & esconderijos (Bitcoin)** | As quatro oficinas de pintura escondidas (Brühl, Sonnenberg, oficina do Rico, Plagwitz) repintam, trocam a placa e apagam marcadores de procura em troca de Bitcoin. Chegar sem ser visto a um esconderijo ou a bairros libertados e coloridos também encerra a busca. |
| Sektor C | **Social Score & Euro Digital durante a procura** | A partir do nível 2–3, o Aparato congela o perfil oficial de Stephan no distrito: postos e eletropostos rápidos do Aparato bloqueiam na hora ou disparam um alarme silencioso – só os carregadores hackeados e o submundo do Bitcoin continuam abertos. |

## Mecânicas de jogo & atmosfera

| Categoria | Nome | Descrição |
| --- | --- | --- |
| Hora do dia | **Ciclo dinâmico de dia e noite** | Dia, crepúsculo e noite se alternam de forma fluida. À noite, holofotes e visores vermelhos de androides varrem as ruas, mas a escuridão e as sombras dão vantagens furtivas bem maiores; de dia as ruas ficam mais cheias e os disfarces, mais importantes. |
| Clima | **Sol, chuva e neve** | A chuva transforma as ruas em cenários noir molhados e espelhados e abafa os passos; a neve densa reduz a visão, enquanto banners vermelhos e visores brilham através da nevasca; o sol traz visão ampla para franco-atiradores e drones. |
| Estações do ano | **Do inverno ao verão – conforme o progresso das missões** | O Ato I começa em pleno inverno, com neve, frio e a máxima dureza do preto e branco. Nos Atos II–III chegam o degelo e a primavera com muita chuva, e com o progresso até o final no Ato V o mundo alcança o pleno verão com sol – em paralelo ao retorno das cores na cidade libertada. |
| Visual | **Retorno das cores & Chaminé Colorida (Lulatsch)** | Bairros libertados passam dinamicamente do noir em preto e branco para cores plenas. No Lulatsch, a cada bairro de Chemnitz libertado acende mais um segmento colorido. |
| Audio | **Rádio do carro: propaganda vs. transmissor de ondas curtas de Seebenisch** | Nas zonas cinzentas tocam frios comunicados de 1984 e correções de fatos. A expansão do transmissor na Angerstraße 21 libera música clandestina livre – incluindo ritmos brasileiros e faixas que Camila passa às escondidas para o Walter. |
| Veículos | **Carros sem chip & oficina** | Veículos comuns têm chips de rastreamento e te entregam depois de pouco tempo. Em Seebenisch e na Salzstraße 37 os carros perdem o chip, são camuflados e preparados para o Sachsenring. |
| Furtividade | **Disfarces & alarme de desvio** | Roupas de técnico e da autoridade de ordem dão acesso a zonas proibidas. Correr ou escalar dentro do cone de uma câmera dispara um alerta de desvio para drones e patrulhas à paisana. |
| Sabotagem | **Hackear teletelas & escalar fachadas** | Além das explosões, dá para sequestrar teletelas na Parteifalte, no Nischel ou em Grünau para transmitir por instantes imagens verdadeiras e cor como distração. |
| Moeda | **Euro Digital (Social Score) vs. Bitcoin (submundo)** | O Aparato força a população a usar o Euro Digital programável: cada compra é registrada, os saldos estão atrelados ao Social Score e podem ser bloqueados na hora por região, por categoria de produto ou em caso de desvio. O submundo, por sua vez, paga exclusivamente em Bitcoin, como símbolo de liberdade e independência – com vendedores do mercado negro, mecânicos e em melhorias de equipamento, além de ser a recompensa por sabotagens e oficiais eliminados (via carteiras offline e os relés de rádio do Walter em Seebenisch, utilizável até contra a censura da rede). |
| Tuning | **Tuning de veículos na oficina do Rico (Bitcoin)** | Quatro áreas de tuning: motor & tração (turbo, escapamento, câmbio, injeção ou desbloqueio de software, boost de motor duplo, regeneração, bateria de alto desempenho), blindagem & proteção, camuflagem & eletrônica (flash offline, trocador de placas, jammer, óptica de camuflagem) e suspensão & pneus (acerto para inverno, Sachsenring e off-road). Detalhes na página da frota. |
| Dano | **Modelo de dano de veículos ajustável (4 níveis)** | Do arcade de GTA, passando pelo equilíbrio de GTA VI, até uma simulação próxima do BeamNG – implementado na UE5 com Chaos Vehicles, deformação em tempo real e danos por componente (motor, pneus, bateria, direção). Detalhes na página da frota. |
| Energia | **Postos, carregadores & eletropostos rápidos** | Carros a combustão gastam combustível, veículos elétricos têm autonomia de bateria, que cai com o frio do inverno e com o pé no fundo. As estações do Aparato só aceitam Euro Digital com Social Score válido e bloqueiam ou denunciam quando há procura – podem ser burladas com hacking ou explodidas no combate. As bombas clandestinas e os pontos de recarga offline nos esconderijos funcionam com Bitcoin. |
| Procura | **Oficinas de pintura & reset de procura** | Oficinas de pintura escondidas no Brühl, no Sonnenberg, na oficina do Rico e em Leipzig-Plagwitz repintam, trocam a placa e apagam marcadores visuais de procura – isso reduz ou zera o nível de procura em troca de Bitcoin. |
| Mods de armas | **Modificações na bancada (Bitcoin & tecnologia do Aparato)** | No sótão da Salzstraße 37, nos esconderijos e com vendedores do mercado negro dá para modificar cano & boca, óptica, carregador & munição e empunhadura & coronha – até bobinas de indução EMP, cápsulas de tinta e capacitores de sobrecarga para armas não convencionais como „Tacker-9“, „Blitzbogen“, „Röster“, „Stahlseil“ e „Karmesin-Brecher“. Detalhes no Catálogo de Armas e Tecnologia. |
| Patrulhas | **Patrulhas mistas do Aparato: soldados & robôs humanoides** | Nos setores não libertados, soldados do Aparato e tropas de ordem patrulham regularmente ruas, praças e checkpoints – conforme o nível de segurança do distrito e o nível de alerta, com apoio misto de robôs humanoides. O padrão são 2–3 soldados mais 1 androide de controle tipo O-1; em alerta alto ou em zonas de alta segurança entram robodogs, drones ou executores tipo V-4. Taticamente, os soldados dão cobertura, denunciam suspeitos e flanqueiam, enquanto os androides O-1 atuam como ponta de lança blindada. Justamente essa ponta pode ser eliminada com EMP, hacking ou sabotagem, ou virada por pouco tempo contra a própria patrulha. |
| Risco | **„Protocolo Sombra“ da Camila (risco e recompensa a partir da Parteifalte)** | Da Parteifalte, Camila pode apoiar Stephan ativamente no mundo aberto: deixar as câmeras de um distrito cegas por pouco tempo, desviar rotas de patrulha ou limpar temporariamente o Social Score dele (cerca de 10 min.). Risco: quanto mais vezes e de forma mais chamativa Stephan usar essa ajuda no mesmo distrito, mais sobe o medidor de suspeita do Dr. Kästner contra Camila. O jogador precisa pesar o tempo todo entre a vantagem tática e a proteção de Camila. |
| Propaganda | **„Correção de Fatos“ dinâmica em tempo real** | Logo depois de missões maiores e sabotagens, as teletelas e o rádio do Aparato relatam na hora a versão censurada e reescrita do próprio ato de Stephan – por exemplo „manutenção de rotina no Völkerschlachtdenkmal“, „vazamento de gás no Küchwald“ ou „curto-circuito no Schloßberg“. Só quando o bairro é libertado o transmissor de ondas curtas do Walter em Seebenisch conta a história verdadeira. Assim, o mundo da propaganda reage de forma direta e perceptível a cada ação do jogador. |
| Blecaute | **Furtividade em blecaute no estilo noir** | Com a sabotagem direcionada de subestações ou transformadores locais, um bairro inteiro mergulha à noite em escuridão total. Destaque visual e jogável no estilo noir: só os visores de um vermelho frio dos androides de controle (tipo O-1), os holofotes dos drones, as teletelas de emergência e lanternas isoladas brilham através da névoa e das sombras – ideal para infiltrações e fugas silenciosas. |
| Disfarce | **Bondes (CVAG & LVB) e multidões como disfarce** | Bondes em funcionamento em Chemnitz (CVAG) e Leipzig (LVB) circulam em linhas fixas pela cidade. Com nível de procura baixo, Stephan pode embarcar no meio da multidão e sumir sem chamar atenção – ou seguir no teto, via parkour, para contornar checkpoints, barricadas nas ruas e scanners. |
| Corpo a corpo | **Combate corpo a corpo fluido e ágil (estilo esquiva & contra-ataque)** | Em vez de brigas pesadas e lentas, Stephan usa um estilo de combate corpo a corpo rápido e ágil, com esquivas, contra-ataques e finalizações em movimento – inspirado em Sifu e Sleeping Dogs e otimizado para pátios internos estreitos, escadarias e telhados. Pequenas sessões de treino proibidas com Camila (por exemplo no pátio ou no quartinho de sótão no Kaßberg) liberam novos contra-ataques e manobras de movimento e ligam o sistema de combate diretamente ao relacionamento dos dois. |
| Paranoia | **Informantes e vigias de quarteirão (paranoia estilo 1984)** | Nos bairros não libertados, Stephan não sabe de imediato qual vizinho no pátio interno é leal ao Aparato e qual ajuda em segredo. Com o microfone direcional ou com pistas vindas de Seebenisch, é possível desmascarar informantes – ou plantar neles pistas falsas de propósito para afastar as patrulhas de um alvo. |
| Reação do mundo | **Retorno vivo das cores nas ruas (reatividade do mundo)** | Assim que um bairro é libertado, muda não só a paleta de cores, mas a vida inteira nas ruas: pequenas lojas reabrem, vizinhos avisam Stephan sobre patrulhas que se aproximam, moradores arrancam eles mesmos os estandartes vermelhos do Aparato, e pelas janelas abertas toca música livre pelo transmissor do Walter em Seebenisch. |
| Reconhecimento | **Câmera analógica e pontos mortos de entrega** | Antes de alvos de alta segurança – por exemplo a Parteifalte, o depósito de Altendorf ou o Völkerschlachtdenkmal –, Stephan faz o reconhecimento de pontos fracos, ângulos de câmera e trocas de turno com uma câmera analógica antiga, que não está conectada à rede. Ele deixa os filmes revelados em pontos mortos de entrega (por exemplo no Brühl ou no Schloßteich), para que Katja e Walter possam preparar o plano da operação. |
| Tática climática | **Pegadas na neve e tática climática** | No inverno rigoroso do Ato 1, Stephan e seus veículos deixam pegadas e marcas de pneus reais na neve, que patrulhas e drones de reconhecimento podem seguir. No degelo e na chuva dos Atos 2–3, por outro lado, o barulho da chuva abafa os passos de Stephan e apaga os rastros, enquanto as ruas molhadas mudam de forma perceptível o comportamento do carro. |
| Disfarce | **Manutenção como disfarce** | Como ex-técnico de infraestrutura, Stephan pode aceitar ordens de reparo reais do Aparato. Assim ele entra legalmente em salas técnicas interditadas, chega a mastros de rádio e estações transformadoras, sem precisar roubar um uniforme. Se sabotar algo lá dentro, a suspeita só recai sobre ele mais tarde. |
| Falsificação | **Documentos falsificados com prazo de validade** | Documentos de funcionários falsificados no submundo em troca de Bitcoin abrem checkpoints e repartições. Cada documento vale só por um certo tempo e só em um distrito. Depois disso, o scanner o marca como inválido e o alerta do setor sobe. |
| Parkour | **Paisagem de telhados dos prédios pré-fabricados** | Em Grünau, Heckert e no Sonnenberg, telhados, passarelas e poços de elevador desativados conectam quarteirões inteiros. Disso surge um segundo nível acima das ruas, no qual Stephan contorna controles e, quando está sendo procurado, foge pelos telhados. |
| Resistência | **Gráfica clandestina** | Na resistência, monta-se uma pequena gráfica que produz panfletos e comunicados falsos. Se Stephan distribuí-los em um bairro cinza, a lealdade ao Aparato cai ali e os moradores o denunciam com menos frequência. Se a gráfica for descoberta, ele precisa evacuá-la. |
| Missões secundárias | **Libertação dos centros de registro** | Missões secundárias nas quais Stephan tira pessoas dos centros de registro antes que sejam transferidas. Quem é libertado reaparece depois nos bairros livres – como comerciante, informante ou motorista –, de modo que a ajuda rende de forma visível. |

## Implementação na Unreal Engine

Como o jogo se passa na Chemnitz atual e na região de Leipzig, você pode usar dados 3D de edifícios disponíveis livremente (por exemplo OpenStreetMap ou os dados LoD2 da Saxônia) como estrutura básica e controlar o efeito noir com um material de pós-processamento.

| Categoria | Nome | Descrição |
| --- | --- | --- |
| Construção do mundo | **World Partition & estrada interurbana comprimida** | Chemnitz, a estrada interurbana, o Sachsenring, a região dos lagos, Grünau, Markranstädt e Seebenisch são carregados como zonas contínuas, sem precisar construir 80 km de vazio real. |
| Shader | **Shader noir de pós-processamento por zona** | Dessatura automaticamente as áreas não libertadas, mas mantém de propósito os tons vermelhos e de sinalização em scanners, luzes de alerta e telas. |
| Protótipo | **Primeiro trecho jogável no Schloßberg** | A Salzstraße 37, a Schloßkirche e o Schloßteich formam uma área inicial ideal e enxuta para testar primeiro corrida, direção, escalada e o shader noir. |

## Status do projeto & próximos passos

*Situação: 17.12.2026*

- [x] Ambientação, atmosfera (The Saboteur + 1984) e história em 5 atos definidas
- [x] Locais de Chemnitz a Seebenisch e Sachsenring definidos
- [x] Mecânicas centrais (retorno das cores, rádio, remoção de chip, disfarce, hacking) reunidas
- [x] Personagens, antagonistas, história de amor à la 1984, frota (incl. Tesla Model S Plaid vermelho), lista de armas & facas, conceito de NPCs/robôs, além de 16 missões principais, missões secundárias e bairros ampliados elaborados
- [x] Patrulhas mistas do Aparato, caçada a oficiais como tipo de jogo livre e sistema de progressão & habilidades com 6 ramos adicionados
- [x] Página da frota com veículos especiais, sistema de esconderijos, ciclo de dia e noite, clima e mudança de estações adicionados; o protagonista agora se chama Stephan Richter
- [x] Tuning de veículos, postos & eletropostos, oficinas de pintura, sistema de modificação de armas, cinco armas não convencionais e mapa interativo adicionados
- [x] Cinco novas mecânicas de jogo adicionadas: „Protocolo Sombra“ da Camila, „Correção de Fatos“ dinâmica, furtividade em blecaute, bondes & multidões como disfarce e combate corpo a corpo fluido com sessões de treino com Camila
- [x] Mais quatro mecânicas de jogo adicionadas: informantes e vigias de quarteirão, retorno vivo das cores nas ruas, câmera analógica e pontos mortos de entrega, além de pegadas na neve e tática climática
- [x] Mais cinco mecânicas de jogo adicionadas: manutenção como disfarce, documentos falsificados com prazo de validade, paisagem de telhados dos prédios pré-fabricados, gráfica clandestina e libertação dos centros de registro
- [x] As 14 novas mecânicas de jogo integradas às missões principais (M01–M16) e às missões secundárias & jogo livre; novas missões secundárias „Gráfica clandestina no Schloßberg“ e „Libertação dos centros de registro“ adicionadas
- [ ] Configurar o projeto na Unreal Engine e importar o primeiro modelo 3D da cidade do Schloßberg
- [ ] Construir o primeiro protótipo (corrida, direção, escalada, shader noir)
