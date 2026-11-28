---
name: "modelagem-equipamentos-medievais"
description: "Regras permanentes para criar, integrar, texturizar, substituir e animar roupas, mantos, capuzes, armaduras e acessórios 3D de RPG medieval estilizado (Defenda e Ataque)."
---

# SKILL — MODELAGEM INTELIGENTE DE EQUIPAMENTOS 3D

## 1. Objetivo
Equipamentos que respeitem a identidade visual do personagem, reproduzam fielmente as referências, sejam compatíveis com corpo e esqueleto originais, tenham geometria modular, funcionem nas animações, permitam substituição/combinação e mantenham consistência visual. Aparência: RPG medieval estilizado, acabamento artesanal.

## 2. Hierarquia de prioridades
1. Fidelidade à referência visual. 2. Compatibilidade anatômica. 3. Silhueta e proporções. 4. Separação modular. 5. Compatibilidade com esqueleto e animações. 6. Qualidade de geometria e materiais. 7. Otimização em tempo real.
Nunca sacrificar a fidelidade visual para facilitar a modelagem.

## 3. Identidade visual
- Fantasia medieval, aparência pintada, tecidos com volume e dobras naturais, couro envelhecido, metais discretos e desgastados, contornos bem definidos, formas simples com personalidade.
- Paleta: marrom escuro, cinza carvão, preto suave, bronze envelhecido, marrom acinzentado.
- Evitar: cores saturadas, brilho excessivo, aparência plástica, metal cromado, realismo fotográfico, ornamentos desnecessários.

## 4. Fidelidade à referência
Antes de modelar: analisar todas as imagens; identificar vistas frontal, traseira e lateral; peças independentes; materiais, cores, costuras, acabamentos; proporções e silhuetas; o que é conectado e o que é independente.
Não interpretar livremente nem trocar elementos específicos por genéricos. Se faltar informação, não inventar: pedir esclarecimento ou apresentar proposta separada para aprovação.
Referências oficiais do Mago das Sombras: "Folha de Equipamento do Mago das Sombras" (capuz+manto, calça com abas e cinto de fivela hexagonal, botas com cano dobrado e tira de fivela, cajado com cristal), "Ficha de Conceito – Colete do Mago Sombrio" + "Colete_frente"/"Colete_costas" (túnica com gola alta, cordão cruzado, faixas com filete dourado, cinto com fivela redonda, abas em ponta, mangas 3/4 com punho largo e faixa) e "Rostos e Estados" (rosto normal sem capa; com capa: rosto escuro com olhos brancos brilhando).

## 5. Sistema modular
Categorias: capuzes/chapéus, mantos/capas, túnicas, peitorais/armaduras, mangas/proteções de braço, luvas, calças, botas, cintos, colares, anéis, armas/cajados.
Cada módulo: identificação própria, geometria independente quando aplicável, material próprio, ponto de encaixe, compatibilidade com o esqueleto, regras de visibilidade e de substituição. Remover uma peça não pode destruir nem deformar as demais.

## 6. Capuzes
Peça estrutural, não acessório sobre a cabeça.
- Construção: volume interno real; envolve a cabeça pelas laterais; profundidade suficiente; abertura frontal bem definida; cria sombra no rosto; continuidade entre nuca e pescoço; espessura visual de tecido; acompanha a anatomia.
- Proibido: parecer capacete, gorro apertado, abertura pequena demais, tecido colado ao crânio, aparência de máscara, cabeça atravessando, geometria rígida demais.
- Teste: reconhecível como tecido de frente, de lado e de costas.

## 7. Mantos e capas
- Conexão natural com ombros e pescoço; respeita o volume do tronco; continuidade de tecido; dobras largas e controladas; comprimento coerente com a referência; permite mover os braços; não atravessa as pernas; sem superfícies finas demais; sem partes flutuantes.
- Com capuz integrado: continuidade estrutural e visual entre os dois.
- Deformação: pesos do esqueleto, deformação controlada, ossos auxiliares quando necessários, simulação secundária quando viável. Nunca depender só de simulação para manter a forma.

## 8. Túnicas e vestimentas
Respeitar o formato do tronco; volume sem exagerar espessura; preservar mangas e punhos; costuras e acabamentos coerentes; separar painéis quando necessário; continuidade frente/costas; sem interseção com o corpo. Golas, amarrações, fivelas e bordas com geometria ou acabamento adequado à distância da câmera.

## 9. Calças e botas
- Calças: volume das pernas, deformação dos joelhos, dobras naturais, sem interseção na caminhada, sem cara de tecido rígido.
- Botas: tamanho do pé, sola definida, acompanham o tornozelo, não atravessam o chão, encaixe correto com a calça.

## 10. Compatibilidade com o esqueleto
O personagem original é a referência anatômica definitiva. Nunca alterar o esqueleto só para acomodar um equipamento. Verificar hierarquia, orientação, articulações, pesos, transformações, escala, origem. Deformáveis usam pesos do esqueleto existente; rígidos usam pontos de fixação. Não criar esqueletos incompatíveis sem justificativa técnica. Ossos ADICIONAIS de peças soltas (abas, capa) são permitidos: filhos de um osso existente, sem mudar os ossos do corpo.

## 11. Animação
Validar em: Parado, Correr (frente/lado/costas), Ataque1_Palma, Ataque2_Costas, Magia_Mao, Pulo, Pulo_Correndo, Morte, e um giro de corpo. Usar `verificador_deformacao.py` do .blend E olhar de verdade (o verificador conta arestas esticadas; pano deitando sobre a coxa conta como esticado mas pode estar certo).
Antes de trocar de ação: zerar location/rotation/scale de TODOS os ossos (root fica preso pelo Pulo/Morte).
Verificar interseções entre peças, deformações anormais, deslocamentos, partes flutuantes, perda de volume, articulações, ordem de camadas.

## 12. Camadas e substituição
Capuz pode ocultar parte do cabelo; manto oculta partes da túnica mas não a remove; botas ocultam partes dos pés; luvas ocultam as mãos preservando o movimento; remover um equipamento restaura a camada de baixo. Ocultar por região corporal afetada, nunca indiscriminadamente.
- **Roupas sempre COMPLETAS:** nenhuma peça é afinada, cortada ou escondida por causa de outra que fica por cima (ex.: o colete é inteiro nos ombros mesmo com capa). O jogador pode tirar a capa a qualquer momento; não pode aparecer buraco, vazio sem material ou parte "comida".
- Mãos e pulsos NUNCA são cortados/ocultados (o pulso dobra e mostra o corte). Só pele totalmente coberta e que não aparece em nenhuma pose (ex.: base do pescoço sob a gola) pode ser desligada.

### Ordem de empilhamento (de dentro para fora) — OBRIGATÓRIA
corpo → túnica/colete → calça (cintura) → abas/detalhes da calça → CINTO → fivela/broche.
E embaixo: calça → BOTA (a bota sempre por cima; a calça entra inteira no cano).
- O cinto fica por cima de TUDO (calça, túnica/colete, abas). Nenhuma roupa por cima da fivela/broche.
- O cinto é FINO e COLADO: raio = corpo + ~11,5 mm (ou roupa de baixo + 3,5 mm), medido altura por altura; bordas de cima e de baixo dobram até encostar na roupa de baixo (sem vão olhando de cima). O cinto pertence à calça; o colete NÃO tem cinto próprio. O cinto mede o colete: refazer o colete → refazer a calça.
- Detalhes que ficam abaixo do cinto (abas) começam POR BAIXO do cinto (topo da aba ~6 mm abaixo da borda de baixo do cinto, recolhido).

## 13. Materiais (resumo)
- Tecido: rugosidade alta, brilho baixo, variações sutis, aparência espessa.
- Couro: rugosidade média a alta, pequenas variações, envelhecido.
- Bronze: brilho controlado, tom envelhecido, discreto.
Nada metálico quando a referência é tecido. Detalhes completos na seção 13A.

## 13A. Padrão de texturização (obrigatório)

### Problema que este padrão resolve
Equipamentos com cara de massinha/argila: superfícies lisas demais, pouca variação de tom, sem textura de material, dobras fracas, bordas arredondadas demais, pouca separação entre materiais.

### Regra principal
Cada material tem propriedades próprias: Base Color/Albedo, Roughness, Normal (relevo), Ambient Occlusion e Metallic quando for metal. Nunca transmitir o material só pela cor. Nunca usar o mesmo material genérico em couro, tecido e metal.

### Por material
- **Couro:** granulação fina e irregular (poros), vincos finos, variação sutil de tom, desgaste discreto só nas partes salientes, dobras nas articulações, costuras discretas (linha escura/rebaixada, não branca). Rugosidade ~0,58–0,75.
- **Tecido:** fibras verticais sutis (urdidura, ruído esticado em Z), SEM trama quadriculada visível (vira malha sintética), rugosidade alta (~0,86–0,96), sheen baixo (~0,1), sombra pintada nas dobras, manchas de desgaste claras discretas nas partes salientes, variação discreta de cor.
- **Metal (bronze/ferro envelhecido):** reflexo controlado (rugosidade ~0,30–0,55), pátina escura nas cavidades, bordas mais claras e gastas, nunca cromado. Filetes "dourados" da referência são METAL, não cor laranja.
- **Madeira:** veios, variação de tom, pequenas irregularidades, fosco/semibrilho.
- **Sola:** camadas horizontais, borda gasta mais clara, escura e fosca.

### Regras artísticas
Nada de hiper-realismo, textura fotográfica, ruído excessivo, desgaste exagerado, plástico ou brilho excessivo. Alvo: medieval estilizado, artesanal e pintado. Cores um pouco mais claras que o "preto" para ler na tela (calça ~ cinza-arroxeado 0,17; aba 0,30).

### Geometria que ajuda o material
- Divisas entre materiais são CORTADAS na malha (`cortar_por_campo`) e recebem degrau de 1–6 mm: borda nítida, não gradiente. Bordas decorativas (faixa cinza da aba) ficam ~1,3 mm saltadas.
- Material por face (índice de material) + sombreamento suave por ângulo (~38°).
- Relevo grande (dobras, vincos do peito do pé, amassados do cano) na malha; relevo fino (poros, fibra, costura) no material.
- Densidade suficiente (bota: decimar só até ~55%). Suavizar a sola depois do corte para não serrilhar.
- Bordas de cima de peças (cós, cano) dobram para dentro num lábio limpo — nunca deixar serrilhado do corte.

### Sistema do estúdio (não criar outro)
- Biblioteca única no `.blend`: `sb_materiais.py` → `EQ_Couro`, `EQ_Tecido`, `EQ_Metal`, `EQ_Sola`, `EQ_Madeira`, compartilhados por todas as peças. Ajustar = editar o script e rodar `criar_biblioteca()`.
- Cada peça fornece atributos: `Col` (cor por canto), `P0` (posição de repouso, textura não "nada" na animação), `Conv` (convexidade), `Costura` (3 distâncias assinadas). `atributos_padrao(ob, costura_fn)`.
- Funções: `criar_biblioteca()`, `atributos_padrao()`, `cortar_por_campo()`, `uv_por_regioes(ob, seam_fn)`, `assar(ob, pasta, res)`.
- UV para exportar: `uv_por_regioes` corta nas divisas de material + costura escolhida (calça: emenda atrás/por dentro da perna e atrás no meio do gancho) → ~10–16 ilhas em vez de centenas. Conferir com uma cópia usando o material `JOGO_<peça>` antes de entregar.
- Exportação: `assar()` gera `albedo`, `rugosidade`, `normal`, `ao`, `metalico` (2048 para calça/túnica, 1024 para peças pequenas) em `itens/texturas/` e o material `JOGO_<peça>`.
- Cada peça tem seu script no .blend e é RECONSTRUÍDA por ele; correção = editar o script, nunca mexer à mão (some na próxima reconstrução). Versão anterior vai para "Shadowbound · Backup (não usar)" como `_vN`.
- Exemplos prontos: `sb_bota.py` (Bota Sombria), `sb_calca.py` + `sb_calca_v2.py` (Calça Sombria).

### Validação visual obrigatória
Luz neutra; vista lateral, frontal, traseira e close dos materiais. Tem que dar para dizer de que material é cada parte sem olhar a cor.

## 13B. Aprendizados da Bota e da Calça Sombria (27/11/2026)

### Bota
- Base = casca do pé/canela do corpo inflada 10 mm, Solidify 2,5 cm para dentro (sem even offset), Voxel Remesh 5 mm, suavizar forte o pé (some dedo), bico robusto (alarga ~20% e sobe ~2 cm), sola grossa com borda saltada.
- Cano dobrado = tecido grosso (material próprio), abrindo para fora, borda de cima dobra para dentro. Tira larga de couro + fivela quadrada de bronze.
- Pesos: só foot/ball/calf do mesmo lado; cano acima de 22 cm só calf (rígido).

### Calça
- Construída por anéis de raio (raio do corpo + folga por altura) e balão limitado: `r = rb + 0,55 × (balão − rb)`. O usuário quer calça NÃO tão grossa; nunca deixar o balão avançar muito na frente/lado.
- Cintura e quadril JUSTOS (folga 4–8 mm). O balão some acima de ~0,87 m. Frente central achatada (o short do corpo-base gera um volume no meio que deve ser achatado, centro no máx. ~6 mm à frente das laterais).
- Lado de dentro acima do gancho chega até o meio (sem "V" entre as pernas); frente e trás do gancho encostam no corpo.
- Barra: a calça entra INTEIRA na bota — abaixo da boca do cano fica 12 mm por dentro da parede da bota; acima, afunila até a boca. Nada de ressalto/bufado por fora.
- Cinto: faixa de couro SEPARADA (anel com perfil arredondado), raio = maior entre túnica e calça naquela direção + 4 mm, contínuo em volta; a calça nessa altura é recolhida para dentro dele. Fivela hexagonal de bronze à frente do cinto.
- Abas (Folha de Equipamento): painéis LATERAIS largos que envolvem o quadril (do meio da frente até a lateral), até o meio da coxa, borda cinza + filete de bronze, barra levemente irregular, verso escuro. Encostadas na calça (~4 mm), usando o ponto mais saliente em volta (cobre as dobras) — nunca a calça aparecendo por cima da aba.
- Ossos das abas: corrente de 3 ossos por lado (`calca_aba_l_1..3`, `calca_aba_r_1..3`), filha da coxa do mesmo lado. Pesos da aba: copiam a deformação da calça logo abaixo (nearest no tecido) e a parte que seria da coxa vai para a corrente por altura. Sem restrições (Damped Track separa a aba da calça). Balanço = SpringBone no Godot ou animação.

### Erros a não repetir
- Trama quadriculada forte no tecido (parece malha sintética).
- Filete como cor laranja chapada (tem que ser metal).
- Cinto feito empurrando a própria calça (a túnica aparece por cima em alguns pontos).
- Barra da calça bufando por fora da bota.
- Aba rígida reta na frente (a referência é painel lateral que envolve o quadril).
- Índices de bmesh após `delete`: não guardar índices antigos; usar `v.index` dos vértices restantes do mesmo bmesh.

## 13C. Aprendizados do Colete Sombrio (27/11/2026)
- Referências: Colete_frente / Colete_costas. Peça única: tronco + saia em ponta + gola + mangas (script `sb_colete_v2.py`, função `tudo()`).
- **Sem ombreiras** (não existem no desenho).
- **Parte de cima = casca contínua moldada do corpo** (`casca_superior`): copia a pele de Torso+Braços+Antebraços+Punhos acima da cintura, corta nas bordas por campo (cintura z 0,99, punho |x| 0,66, gola), subdivide 2×, alisa e mantém 5,5 mm por fora da pele. Tronco, ombro, axila e manga viram UM tecido sem emenda (tubos separados de tronco e manga deixavam buraco no ombro). A casca copia os pesos da pele (mistura com os do tronco abaixo de z 1,12) + 4 passadas de suavização do mesmo lado.
- **Gola**: em pé, justa ao pescoço (+5 mm), mais baixa na frente para NÃO tocar o queixo, alta atrás; mede o pescoço inteiro.
- **Punhos**: justos, borda reta e lisa (anel alinhado em |x| 0,66 e suavizado), dobra para dentro até a pele, um pouco mais folgados no fim (+8 mm) para cobrir o pulso dobrado. Mão inteira, nunca cortada.
- **Detalhes de cobre**: faixas da frente com filete dos dois lados, V nas costas, dois X do cordão (couro 3D com 8 ilhoses de bronze). Filetes finos laterais = FITA projetada no tecido (BVH + normal × 1,6 mm), nunca corte de malha (serrilha).
- **Saia em ponta** com 3 correntes de 3 ossos (`colete_saia_l/r/tras_1..3`). Esticamento restante na corrida = ponta da saia subindo com o joelho (conferir visualmente).
- Validação: ombro, gola e punho de perto (frente, 3/4, costas, lado) com a capa ESCONDIDA, parado e correndo.
- **Anti-enrugado (28/11)**: (1) na cintura (z<1,10) a casca vira superfície radial suave (média do raio do corpo em ±3 cm de altura) — o degrau do short do corpo-base criava dobras/camadas sobrepostas acima do cinto; (2) manga abaixo de |x| 0,33 usa pesos procedurais por posição (clavícula→braço→antebraço, cotovelo 0,34–0,46), não os da pele (a pele low-poly do cotovelo deixava a braçadeira em zigue-zague); (3) braçadeira/filetes da manga com degrau pequeno (0,8–1,2 mm); (4) 10 passadas de suavização de pesos no tronco alto.
- **Filetes/detalhes finos nas costas**: cortar no próprio tecido da casca (malha densa = corte limpo), NÃO fita separada — a fita afundava/tracejava no movimento.
- **Cinto**: o lábio de cima e de baixo nunca entra na roupa de baixo (raio ≥ roupa + 0,8 mm); o raio do cinto considera também a roupa 8 mm acima (evita o colete aparecer por cima da borda).

## 14. Otimização
Sem geometria desnecessária nem excesso de polígonos em áreas pouco visíveis; LOD quando necessário; reutilizar materiais; sem geometria duplicada; preservar a silhueta; compatível com a exportação. Não reduzir a ponto de comprometer a forma.

## 15. Fluxo obrigatório
1. Análise das referências. 2. Planejamento (peças, camadas, encaixes, ordem de empilhamento). 3. Bloqueio de formas (validar silhueta, proporção, comprimento, volume, encaixe). 4. Modelagem (detalhes, costuras, acabamentos). 5. Integração (esqueleto e pesos). 6. Materiais (13A). 7. Testes nas animações. 8. Aprovação comparando com as referências.
Antes de alterações extensas: apresentar análise e plano para aprovação. Mandar fotos (SendUserFile) a cada mudança: o usuário confere pelo celular.

## 16. Protocolo de correção
1. Identificar a diferença visual. 2. Identificar a causa geométrica/estrutural. 3. Corrigir a geometria responsável (no script). 4. Verificar se prejudicou outras regiões. 5. Repetir os testes de animação.
Não disfarçar erro de proporção com detalhe. Não substituir a peça inteira quando o problema é regional.

## 17. Princípio final
Qualidade = fidelidade visual + integração com o personagem + modularidade + comportamento nas animações. Cada equipamento deve parecer feito para aquele personagem e aquele universo. A identidade visual do personagem é mais importante que a complexidade de cada peça.