---
name: "armaduras-3d-blender"
description: "Use ao criar ou ajustar roupas, armaduras e equipamentos 3D (botas, calça, colete, capa, luvas) no Blender via MCP para o Defenda e Ataque, em cima do corpo do Mage."
---

# Armaduras e roupas 3D do Mage (Blender)

Arquivo principal: `D:\Meu jogo\Defenda e Ataque! 3D\jogador.blend` (Rig_Mage, 1 esqueleto para tudo).
Uma cópia de cada peça vai para `D:\Meu jogo\Defenda e Ataque! 3D\itens\<peca>.blend` (bpy.data.libraries.write).
Nada vai para o Godot até o usuário aprovar no Blender.

## Arquitetura (personagem leve)
- Corpo base dividido em partes no mesmo Rig_Mage: Corpo_Cabeca, Corpo_Torso, Corpo_Bracos (ombro até ~|x| 0,50, coberto pela manga), Corpo_Antebracos (punho exposto), Corpo_Maos, Corpo_Pernas (com o short), Corpo_Pes. Ao medir mangas usar Corpo_Bracos + Corpo_Antebracos.
- Corpos inteiros antigos/backup (Mage_inteiro_antigo, Mage_inteiro_backup, Mage_alta) ficam na coleção "Mage · Backup (não usar)" EXCLUÍDA da cena. Nunca deixar um corpo inteiro visível junto com as partes: ele atravessa todas as roupas e parece pele vazando.
- Cada peça de roupa é UM objeto, UM material, cores pintadas como atributo de cor (`Col`) ligado ao Base Color (1 desenho no Godot).
- Equipar no Godot = carregar a peça no mesmo Skeleton3D e desligar a parte do corpo coberta (bota → Corpo_Pes, calça → Corpo_Pernas, colete → Corpo_Torso + Corpo_Bracos). Ocultar no Blender não alivia nada; o que alivia é não carregar e não desenhar.
- Toda parte do corpo que fica 100% por baixo de uma roupa é desligada (nunca confiar só na folga): é o que garante que a pele não aparece em nenhum quadro. Se uma parte fica só metade coberta, dividir a parte do corpo no limite da roupa (ex.: braço x antebraço), com o corte uns 2 cm por dentro da roupa.
- No Blender, desligar as partes cobertas com hide_viewport (ícone de monitor), não com H: assim Alt+H não traz a pele de volta por baixo da roupa.
- Camadas: 0 corpo, 1 luvas, 2 peitoral/manto, 3 calça, 4 botas, 5 capacete, 6 colete, 7 armas.
- Peças do Meshy e versões "_alta" não são usadas nem vão para o jogo.
- Antes de mexer em algo grande, salvar cópia de segurança do .blend.

## Como modelar a peça em cima do corpo
- Tirar as medidas só das partes do corpo (Corpo_*), em pose de repouso (coordenadas de repouso do mesh).
- Método por fatias: para cada altura (ou ao longo do eixo do osso, no caso das mangas) pegar os vértices do corpo naquela fatia, fazer o contorno convexo e lançar raios em N direções → anel que acompanha o corpo + folga. Ligar os anéis com quads.
- Cores por face pelo desenho (faixas de borda, filete dourado, tiras, fivelas).
- Peças que ficam por fora de outra peça usam o contorno da peça de baixo (ex.: colete mede pela calça).
- Use o atributo inteiro `parte` nos vértices (perna esq/dir, quadril, cinto, abas, mangas, gola...) para aplicar regras de peso por parte.

## Regra geral: roupa nunca voando
- Toda peça fica ENCOSTADA no corpo ou na peça de baixo: sem vão, sem espaço vazio, sem flutuar. Única exceção: o capuz, que fica afastado do rosto porque o rosto vai ficar escuro com olhos brancos (efeito).
- Onde duas peças se encontram (capuz sobre a capa, colete sob o cinto), a de cima fica 3–6 mm por FORA da de baixo em toda a volta. Nunca uma entrando na outra.

## Regras de folga (nada de "bota do pai")
- A peça fica rente ao corpo: em geral 6–12 mm de folga. Sola da bota no máximo ~1 cm para fora.
- Partes bufantes (calça balão) podem crescer, mas só onde o desenho pede.
- **Toda abertura (boca da manga, cano da bota, barra da calça, cintura, gola, barra do colete) tem que fechar perto da pele**: a borda dobra para dentro com um anel que volta até encostar no corpo (folga 0–3 mm). Nunca deixar um tubo aberto com vão escuro aparecendo — fica com cara de objeto duro.
- Boca da manga: alarga no máximo ~1,5–2 cm além do braço e dobra para dentro até o antebraço.
- Cintura/cinto rente (cinto ~1,2 cm da pele; topo da calça dobrando para dentro). O jogo é 3D com câmera livre: sempre conferir olhando de cima.
- A ponta de uma peça que entra em outra (calça dentro da bota) fica por dentro do cano, mais fina que a parede interna.

## Detalhes pintados colados no tecido
- Faixas, V das costas, cordões, botões e fivelas pequenas ficam COLADOS na roupa (1–2 mm acima), nunca flutuando.
- Fazer: montar o tecido primeiro, criar BVHTree dele e projetar cada ponto do detalhe com find_nearest + normal × 1–1,5 mm. Detalhes chatos (fitas/placas finas), não caixas grossas.
- O detalhe recebe os mesmos pesos da região de tecido onde está.

## Gola
- Baixa (cerca de 2–3 cm acima da base do pescoço), cobrindo a nuca inteira: o anel do pescoço precisa fechar a volta toda, inclusive atrás.
- Borda de cima dobra para dentro, encostando no pescoço.
- Pesos só neck_01 + spine_03 (nunca Head, senão estica quando a cabeça vira).

## Pesos (skin)
- A roupa tem que continuar a mesma em todos os quadros: sem esticar, amassar, rasgar ou mostrar o verso/pele. Pesos são feitos para isso, não só copiados.
- Copiar pesos do corpo por vizinho mais próximo (4–6 vizinhos, média pela distância, máx. 4 ossos, normalizado) e depois SUAVIZAR (3–4 passadas, média só entre vizinhos da mesma `parte`).
- Mangas: pesos por posição ao longo do braço, transições largas: clavícula→braço em |x| 0,16–0,28; braço→antebraço em 0,33–0,47 (cotovelo 0,40). Nada de osso da mão/dedos na manga (a ponta da manga segue só lowerarm, senão torce quando a mão gira).
- Pernas da calça perto do joelho (z 0,31–0,50): calf→thigh por altura, transição larga.
- Botas: só foot/ball/calf do próprio lado (sem thigh no cano).
- Lateral do tronco perto da axila (|x| > 0,13, z > 1,05): misturar até 35% de upperarm do lado para a axila acompanhar o braço.
- Centro do peito/costas (|x| < 7 cm): sem clavícula (troca por spine_03), senão os dois lados puxam diferente e a frente racha.
- Painéis/abas são RÍGIDOS: o peso varia só com a altura (igual em toda a largura) e a mistura com a coxa chega ao valor final em poucos cm logo abaixo do cinto, ficando constante para baixo. Peso que muda ao longo do painel faz ele dobrar/amassar e rasgar na quina.
- Valores usados: abas da frente 40% coxa do lado, abas de trás 12% coxa; o mesmo valor na aba da calça e na aba do colete que ficam uma sobre a outra (senão uma atravessa a outra).
- Ao remover grupos de vértices num laço, nunca usar índices guardados antes (os índices mudam a cada remoção e apaga o grupo errado). Montar os pesos num dicionário e reescrever tudo com vertex_groups.clear().
- **Lado esquerdo só obedece a ossos _l e lado direito só a ossos _r** (filtrar os vértices-fonte que têm qualquer osso do outro lado). Uma perna nunca puxa a outra; vale para calça, botas, mangas e abas.
- Parte do meio (entre as pernas, frente/trás do quadril com |x| < 3 cm) segue só pelvis.
- Nunca ligar as duas pernas com uma tampa/pano por baixo.
- Cinto: pelvis 0.7 + spine_01 0.3.
- Abas/panos que caem sobre a coxa: topo 100% pelvis e, descendo, misturar com a coxa do mesmo lado (mais na frente, menos atrás) para a coxa não atravessar quando o joelho sobe.

## Partes soltas que balançam
- Abas abaixo do cinto (saia do colete, panos) são peças livres, não emendadas na calça: casca com espessura (frente + verso escuro + bordas).
- Cada aba ganha um osso próprio filho de pelvis (ex.: aba_frente_l, aba_frente_r, aba_tras_l, aba_tras_r) posicionado no centro da aba, para receber animação de balanço depois. Pesos: topo pelvis → embaixo osso da aba + um pouco da coxa do mesmo lado.

## Peças justas x peças de pano
- A folga de 6–12 mm vale para roupas que vestem o corpo (bota, calça, colete, mangas).
- Capa e capuz são pano FINO, leve e maleável (≈ 2,2 mm, Solidify aplicado), lisos: depois do Solidify aplicar Subdivision nível 1 (pesos e `parte` são interpolados) para não ficar quadriculado. Contorno suavizado e quina da beirada marcada como sharp.
- Depois de montar, enviar imagens (parado 4 lados, corrida de lado e de costas, close do capuz) com SendUserFile: o usuário confere pelo celular.

## Capa (decisões)
- NÃO tem manga e não fecha em volta do corpo: presa no pescoço por dois botões dourados com barrinha, passa por cima dos ombros e cai só nas COSTAS. Os braços ficam sempre do lado de fora.
- Forma: em cima segue o colete (+1,2 cm); abaixo do ombro vira um lençol curvo atrás dos braços (elipse com centro ~7 cm atrás, meia-largura 0,27→0,34 m, profundidade 0,17→0,25 m). Abertura da frente de ~6° no pescoço até ~95° abaixo de z 1,10 (beiradas atrás dos braços, x ≈ ±0,33). Barra nas costas ~z 0,26 (atrás da panturrilha), beiradas ~z 0,36.
- Botões grandes e visíveis (raio ~1,7 cm) a 3 mm à frente da peça mais externa naquele ponto (medir a frente da capa, não só do colete), z ~1,255, x ±0,034; pesos neck_01 0,6 + spine_03 0,4.
- Ossos em CORRENTE para física/balanço: 3 colunas × 3 ossos (capa_costas_1..3, capa_l_1..3, capa_r_1..3), filhas de spine_03, conectadas, juntas em z ~1,14 / 0,88 / 0,62 → 0,30, coladas por dentro da capa. Nunca um osso rígido só. No Godot: SpringBone/física nessas correntes.
- Pesos: topo spine_03 + clavícula (sem upperarm); de 1,22 a 1,06 passa para as correntes; ao longo da altura mistura suave entre ossos vizinhos da corrente; na largura mistura costas → lado pelo |x| (0,04–0,22).

## Cabeça e capuz
- Cabelo separado em Corpo_Cabelo (faces do grupo "Marca · Cabelo"), desligado quando o capuz está vestido. Corpo_Cabeca = rosto/orelhas/pescoço, sem ilhas soltas, franja recolhida.
- Cabeça reduzida 15% (acima de z 1,28, transição até 1,36, pivô (0,0,1,30)), mesma escala no cabelo, para caber os efeitos no rosto.
- Capuz NÃO segue o contorno do cabelo (fica com cara de coxinha/cebola): cúpula elíptica lisa, centro (0, -0,035, 1,40) — à frente da cabeça para cobrir o rosto de PERFIL —, meia-largura 0,172, meia-profundidade 0,215, topo arredondado ~1,617. Abertura ~46° de cada lado, aba da frente avança ~2 cm. Sem pano na frente abaixo do queixo (abaixo de z 1,315 com y < -0,12 removido, senão parece barba).
- Embaixo, o capuz fica 6 mm por FORA da capa em toda a volta (empurrar radialmente, camada de dentro 2,2 mm para dentro), sem entrar na capa.
- Pesos: Head acima de 1,40 → neck_01 0,6 / spine_03 0,4 embaixo. Conferir por raio que nenhum ponto da cabeça fica para fora e olhar de perfil.

## Colete do Mage (decisões)
- O cinto que aparece no desenho do colete é o da calça; o colete não tem cinto.
- O corpo do colete termina logo abaixo do cinto (não é vestido). Abaixo do cinto só as abas soltas: retângulo com ponta em triângulo para o lado de dentro, borda cinza + filete dourado na beirada de dentro e na de baixo.
- O colete passa por cima da calça e por baixo do cinto.

## Conferência obrigatória antes de entregar
1. Pose de repouso: frente, costas, lado e de cima (olhar a cintura e a gola de cima).
2. Verificador de deformação em TODAS as ações do Mage (Parado, Correr, Pulo, Pulo_Correndo, Ataque1_Palma, Ataque2_Costas, Magia_Mao, Morte), ~12 quadros por ação: para cada aresta da peça comparar o comprimento animado com o de repouso; marcar quando mudar mais de 8 mm E a razão passar de 1,6×. Corrigir pesos até sobrar só a dobra natural de cotovelo/joelho/tornozelo (≤ ~3 cm, sem rasgo, sem verso aparecendo).
3. Antes de aplicar cada ação, zerar a pose de TODOS os ossos (location/rotation/scale). Algumas ações (Morte, Pulo_Correndo) animam o osso root; sem zerar, a pose fica presa e as outras ações aparecem deitadas.
4. Olhar de verdade (frente, costas e lado) a corrida e uma ação de braço: pele aparecendo, verso escuro, pontas de aba espetando, dobras feias.
5. Restaurar a ação e o quadro que o usuário estava usando no rig depois do teste (zerando a pose antes).
4. Esconder a parte do corpo coberta para mostrar a peça equipada.
5. Salvar o .blend e a cópia em `itens/`.
6. Toda correção que o usuário apontar vira regra nesta skill.