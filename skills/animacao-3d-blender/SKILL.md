---
name: "animacao-3d-blender"
description: "Use ao criar, ajustar ou revisar animações 3D de personagens no Blender (idle, corrida, ataques, magias) para o Defenda e Ataque, em especial o Mage."
---

# Animação 3D no Blender — receita do Defenda e Ataque

Documento vivo. **Ciclo de aprendizado (regra do Lucas, 22/11/2026):** toda vez que uma animação for aprovada ou o Lucas apontar um defeito, registrar aqui, no mesmo dia, a regra nova, os números que funcionaram e a lição (seções 4, 5 e 8). Antes de criar qualquer animação, reler esta skill inteira e aplicar tudo que já foi aprovado, para o Lucas não precisar repetir correções.

As regras de sprite/2D da skill `animacao-2d-pincel` **não** valem no 3D; valem os 12 princípios da animação e as leis dos efeitos.

## 1. Projeto e arquivos
- Jogo: Godot 4.7.2, pasta `D:\Meu jogo\Defenda e Ataque! 3D`. Godot em `D:\Godot\Godot_v4.7.2-stable_win64.exe`.
- Arquivo de trabalho: `D:\Meu jogo\Defenda e Ataque! 3D\jogador.blend`, cena **"Mage 3D"** (o Lucas deixa aberto no Blender; usar o Blender aberto via MCP).
- Personagem: malha `Mage` (32 mil faces; original `Mage_alta` escondido), rig `Rig_Mage` = esqueleto da **Universal Animation Library** (65 ossos: `pelvis`, `spine_01..03`, `neck_01`, `Head`, `clavicle_*`, `upperarm_*`, `lowerarm_*`, `hand_*`, dedos `index/middle/ring/pinky/thumb_01..03_*`, `thigh_*`, `calf_*`, `foot_*`, `ball_*`). Frente do personagem = **−Y**; esquerda = +X.
- Código de animação: texto `mage_anim_util` dentro do `jogador.blend` (cópia em `art3d/personagens/_blender/mage_anim_util.py`). Carregar com `exec(bpy.data.texts["mage_anim_util"].as_string())`.
- Ações aprovadas: `Mage_Parado` (idle), `Mage_Correr` (corrida), `Mage_Pulo` (pulo) e `Mage_Morte` (morte). Em aprovação (23/11): `Mage_Correr_v2` (corrida com peso), `Mage_Pulo_Correndo` e o combo emendado (`Mage_Ataque1_Palma` q13–15 + `Mage_Ataque2_Costas` q0–11; originais em `*_antes_emenda`).
- Código das animações novas em arquivos na pasta `_blender` (carregar com `exec` depois do `mage_anim_util`): `corrida_v2.py`, `pulo_correndo.py`, `emenda_tapas.py`; prévias: `previa_util.py` (render) e `grade_util.py` (grade/tira de quadros).
- **Salvar o código assim que uma animação ficar pronta**: gravar o texto `mage_anim_util` em `art3d/personagens/_blender/mage_anim_util.py` mesmo antes da aprovação (o `.blend` só é salvo quando o Lucas aprova). Lição de 22/11: o Blender foi reaberto numa pausa e o pulo aprovado, ainda não salvo, se perdeu e teve de ser recriado.
- Cada ação guarda a própria faixa (`use_frame_range`, 0 a n−1; `use_cyclic` só nos loops). Só uma ação fica ativa por vez no `Rig_Mage`; ao trocar, ajustar o fim da linha do tempo da cena (senão o loop corta e parece "dar um pulo").
- Referências de movimento no PC: `D:\Downloads\Universal Animation Library\...\Unreal-Godot\UAL1_Standard.glb` e UAL2 (`Jog_Fwd_Loop`, `Sprint_Loop`, `Walk_Loop`, `Spell_Simple_*`, `NinjaJump_*`...). Usar como **base de medida** (importar numa cena temporária, medir, apagar), não como animação final: a UAL é exagerada/cartoon — usar ~1/3 a 1/2 das amplitudes dela.
- **Nada vai para o jogo nem é salvo até o Lucas mandar.** Backup antes de mexer em pesos/rig (`art3d/personagens/_blender/jogador_backup_*.blend`).

## 2. Método (pose calculada por quadro)
1. Escrever uma função `pose_X(f)` que monta a pose do quadro `f` a partir de `reset()` (pose T), usando `rotw(osso, eixo_mundo, graus)` (gira no espaço do mundo em volta da cabeça do osso) e `movew(osso, (dx,dy,dz))`.
2. Ordem dentro da pose: quadril → coluna (de baixo para cima) → clavículas → braços → antebraços (com torção da palma) → punho → mãos (`fechar_mao`) → pescoço/cabeça → pés.
3. Pernas sempre com **IK** (`ik_ligar()`: alvos `IK_pe_*` no tornozelo, polos `IK_joelho_*` à frente). O IK é retirado antes de gravar.
4. Gravar com `gravar_acao(nome, n_quadros, pose_X, pes_fixos=..., ciclo=True)`: grava chave em todo quadro, remove canais parados, liga o modificador de ciclo (loop perfeito).
5. **A cena ativa precisa ser "Mage 3D"** ao gravar e medir. Se importar referência numa cena temporária, voltar e apagá-la antes (lição: gravou 20 quadros idênticos porque a cena ativa era outra).
6. Conferir com números (seção 6), renderizar vídeo e só então mostrar.

Trecho essencial dos auxiliares:
```python
def rotw(name, axis, deg, pivot=None):
    pb=P[name]; M=pb.matrix.copy(); h=M.translation.copy() if pivot is None else pivot
    R=Matrix.Rotation(math.radians(deg),4,Vector(axis).normalized())
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ M; upd()

def fechar_mao(lado, fech, polegar=None):
    # todos os dedos dobram JUNTOS no eixo da mão (direção da mão × normal da palma): paralelos, sem cruzar
    # fech 0 = aberta, 1 = punho; falanges 55/80/55 graus no punho; mindinho +6, anelar +4, médio +2
```

## 3. Regras de ouro do 3D
**Regra nº 1 (Lucas, 22/11): toda animação tem que ser suave, leve e humana — nunca robótica ou dura.**
- Curvas contínuas (`sk` ou Bézier automático): o movimento só para onde muda de direção; nas chaves do meio passa direto (ease em toda chave faz o membro parar no meio = robô). Conferir: nenhuma "freada" no meio (velocidade < 60% dos vizinhos fora dos extremos).
- Continuação em cadeia: ombro/braço 1, cotovelo 2, punho 3, dedos 4 quadros de atraso. Golpe rápido sem tranco (pico da mão ~16 cm/quadro): carga lenta, disparo rápido, volta macia. Cotovelo nunca parado; mão nunca totalmente aberta e rígida.

**Regra nº 2 — continuidade, "contar uma história" (Lucas, 22/11):** cada quadro continua a ação do anterior; nada muda a cada quadro sem motivo.
- A orientação do punho (e da cabeça) fica **parada em relação ao antebraço enquanto o braço viaja** — o braço carrega a mão. Ela só muda em **poucos momentos com intenção** (armar, impacto, recolher) e depois **segura**.
- Nunca calcular a orientação da mão por alvo no mundo a cada quadro (o punho fica "ajustando" o tempo todo e vai e volta). Usar poses-chave **locais** com segura: `segurar_local(osso, f, [(quadro, quaternion_local), ...])`.
- Conferir com `conferir_continuidade(ação)`: no máximo **3 trechos de giro** do punho por golpe, **≤ 1 inversão** de sentido e menos da metade dos quadros mexendo. Referência aprovada (ataque da palma ajustado pelo Lucas): 8 de 19 quadros mexendo, 3 trechos, 1 inversão, 237° no total. Versão reprovada: 22 quadros mexendo, 419°, 2 inversões.

| Regra | Como conferir |
|---|---|
| **Dedos alinhados**: mão aberta = todos abertos; fechada = todos fechados; dobram juntos, paralelos, nunca entram um no outro; mesma regra nas duas mãos | usar sempre `fechar_mao`, nunca dobrar dedo a dedo em eixos próprios |
| **Palma sem torção**: gira o antebraço para a palma seguir o punho (braço em pêndulo: palma para o corpo, polegar para cima) | olhar a mão de perto |
| **Pé firme**: no apoio o pé não desliza; no idle 0 mm | posição do tornozelo/dedo por quadro |
| **Joelho na linha quadril–tornozelo**, nunca abrindo para fora | desvio lateral do joelho = 0 mm para fora (polo `-74°` esquerda / `-106°` direita na corrida) |
| **Simetria**: perna/braço esquerdo = direito espelhado, meio ciclo depois | comparar ossos espelhados |
| **Loop sem emenda** | distância último→primeiro quadro ≈ 0 mm |
| **Sem tranco** | maior pico de velocidade ≤ 1,5× a média dos vizinhos (alvo ≤ 1,1×) |
| **Nunca congelar** | nenhum quadro igual ao anterior (idle respira) |
| **Oposição quadril × ombros** | ombros giram contra o quadril; a coluna **não pode anular** o giro do quadril (senão o tronco anda "em bloco") |
| **Continuação em onda** | cada parte chega 1–2 quadros depois da anterior: coluna base→peito, ombro→cotovelo→mão→dedos, pescoço→cabeça |
| **Arcos** | mão desenha elipse (componente lateral), não vai-e-vem reto; conferir na vista de cima |

## 4. Caráter do Mage (leve)
- Ele é um mago: corpo bom, mas **não carrega peso** e usa roupa leve. Nada de "maromba": braço duro e cotovelo muito fechado lê como fortão.
- **Leve ≠ curto**: braço solto e amplo. Balanço do ombro abaixo de ~70° no total fica duro/robótico.
- Mão nunca sobe perto do rosto: na corrida para na altura da barriga/peito (~0,90 m; ≥ 30 cm abaixo da base da cabeça).
- Ombros baixos e soltos (clavícula desce 9° com o braço caído).

## 5. Receitas aprovadas (números)
### 5.1 Idle `Mage_Parado` (aprovado 21/11)
- 90 quadros = 3 s a 30 fps. Inspira 1,2 s, expira 1,8 s; curvas com aceleração/desaceleração (cosseno) entre 6 chaves (0,18,36,54,72,90).
- Respiração: quadril desce 3 mm, peito abre, ombros sobem 1,6°. Troca de peso leve (quadril ±8 mm, ±1°). Olhar gira até 2,4°.
- Atrasos (continuação): peito 2, ombro 3, pescoço 4, braço 5, cabeça 6, antebraço 7, dedos 9 quadros.
- Pose: joelhos soltos (quadril −1,2 cm), braços caídos 74° (clavícula 9° + braço 65°), cotovelos assimétricos (13° e 19°), cabeça levemente inclinada. Mãos `fechar_mao` 0,30 (esq.) e 0,36 (dir.).
- Resultado: cabeça anda ~1,4 cm, mão ~3 cm, pés 0 mm.

### 5.2 Corrida `Mage_Correr` (aprovada 22/11)
- 20 quadros = 0,67 s (2 passos). Pé no chão 25% do ciclo; toca 22 cm à frente, sai 26 cm atrás. **Velocidade no chão 2,88 m/s** (o jogo deve mover o personagem nessa velocidade, senão patina).
- Pé em arco (Hermite): sai pela ponta (calcanhar sobe até 35°, dedos ficam no chão), calcanhar sobe atrás (z 0,40 m), joelho passa à frente, estica e toca.
- Quadril (base: `Jog_Fwd_Loop`, fase = pico 0,083 ciclo antes do contato): afunda ~4 cm no apoio e sobe no voo (2× por ciclo); desliza ±1,5 cm para o pé de apoio; inclina ±5° (sobe o lado da perna que vai à frente); gira só ±3°.
- Tronco: inclinado à frente **~16°** (coluna 9°/5°/3° crescendo da base ao peito); cabeça **~14°** acompanhando, olhar à frente.
- Ombros: giram **±13°** contra o quadril, distribuídos na coluna (25%/35%/40%) com 1/2/3 quadros de atraso; inclinam **±7°** (sobe o ombro do braço que vai para trás), 3 quadros de atraso. Cabeça compensa giro e inclinação (4 quadros de atraso); balança só 2 cm.
- Braço: `upperarm` (X) = `6.5 + 31.5·c + 7·c²` com `c = cos(2π·(f−2)/20 + lado)` → ombro ~55° atrás e baixo à frente (~85° no total). Componente lateral `−2·(1−c)/2 − 5,5·sen` (Z) e `−4,5·sen` (Y) = elipse de ~15 × 62 cm na mão.
- Cotovelo: 44° atrás → 62° à frente, 4 quadros de atraso. Punho arrasta (−4 + 16·cos, 6 quadros de atraso). Mão `fechar_mao` 0,45 (meio fechada, não punho). Clavícula acompanha ±6° e dá um quiquinho no impacto.
- Resultado: mão máx. 0,89 m; loop 0 mm; pico 1,09×.

### 5.2b Corrida com peso `Mage_Correr_v2` (23/11, em aprovação; `corrida_v2.py`)
- Pedido do Lucas: pernas robóticas, sem peso. Pé no chão **30%** do ciclo (era 25%); toca −21 cm, sai +37 cm (2,9 m/s no chão); toque pelo calcanhar (ponta 8° para cima, sola assenta até 25% do apoio).
- Quadril com curva própria por meio ciclo (`BOB_U/BOB_Z`, não senoide): recebe o peso rápido, afunda até ~40% do apoio, empurra e flutua; ~5 cm no total. Quadril inclina +3° à frente ao receber o peso; peito e ombros acompanham com 2–3 quadros de atraso.
- Tornozelo e inclinação do pé no voo em **Hermite contínua** (nada de cosseno em cada chave); o pé passa à frente e puxa para trás antes de tocar.
- Joelho **nunca trava**: 37° no contato, 65° no apoio, 50° no empurrão, 136° no voo. Dedos soltam aos poucos no começo do voo (não afundam).
- No jogo a corrida acelera na proporção `velocidade / passada` (AnimationNodeTimeScale) para o pé não patinar.

### 5.3 Pulo `Mage_Pulo` (aprovado 22/11)
- 36 quadros = 1,2 s, sem loop; começa e termina na pose do idle (quadro 0). Fases: antecipação 0–6, impulso 6–9, ar 9–21, aterrissagem 21–26, volta 26–35.
- **Altura no osso `root`** (parábola, 0,32 m, pico no quadro 15): o Godot pode usar ou ignorar a altura (pulo pela física) sem somar duas vezes.
- Quadril (Hermite com tangente de entrada/saída): agacha −17 cm (joelho ~97°), sobe +5 cm na ponta dos pés, aterrissa absorvendo −12 cm (joelho ~79°). A tangente da saída no impulso = velocidade do root (0,107/quadro) para não dar tranco.
- Pés: saem pela ponta (calcanhar até 38°), sobem 0,40 m e recolhem um pouco para trás (5 cm); tocam pela ponta e descem o calcanhar. Dedos fixos no chão (0 mm).
- Tronco: 19° à frente no agachamento, −3° no impulso, 18° na aterrissagem; cabeça compensa com 2–3 quadros de atraso.
- **Braços sem "skatista"**: balançam só para frente/trás, rentes ao corpo (mão abre ≤ 15 cm para o lado; a UAL abre 48 cm). Para trás 34° na antecipação, à frente ~41° no impulso (antebraço na altura do peito), relaxam no ar; atrasos braço 1, cotovelo 3, punho 4.

### 5.4 Morte `Mage_Morte` (aprovada 22/11)
- 34 quadros ≈ 1,1 s, sem loop, termina parado. **Empurrão: leva um soco no peito e voa de costas** (não ajoelha).
- Fases: soco 0–3 (peito vai para trás primeiro; cabeça e braços ficam e vão à frente), decola 3–6 (IK das pernas desliga aos poucos), voo 6–16 (~1,2 m para trás, até ~55 cm de altura), cai de costas 16–19, assenta 19–33.
- Técnica: posar braços/pernas/cabeça no referencial do corpo em pé e **depois** girar o osso `root` em volta do quadril (−90° em X = deitado de costas) e mover; os filhos vão junto.
- Chão: medir a malha avaliada quadro a quadro e corrigir a altura do root (`MORTE_AJUSTE`), duas passadas. Final: nada abaixo de 0 e tronco/pernas/braços a < 6 cm do chão.
- Deitado: cabeça levemente para a frente (+18°), senão a nuca apoia e o corpo flutua; braços abertos (~58°) e para trás (+46°) até o chão, cotovelos quase esticados, mãos abertas; lado direito 1 quadro atrasado.

### 5.5 Magia de mão `Mage_Magia_Mao` (em ajuste)
- Só tronco; 28 quadros; projétil sai no quadro 12. Mão em concha (segura uma bola de energia: `fechar_mao` ~0,48 carregando, ~0,24 no disparo; nunca palma totalmente aberta). Disparo ≤ altura do queixo, sem cruzar o rosto.

### 5.6 Ataque 1 — tapa com a palma `Mage_Ataque1_Palma` (ajustado pelo Lucas, 22/11)
- Só tronco; 20 quadros (0–19); golpe no quadro 11; **termina armado para o ataque 2** (não volta ao idle).
- Carga 0–7 (mão puxa para trás do lado direito, tronco −14°), tapa em arco para dentro com a palma à frente (8–11), desacelera e vira (11–16), pose final do Lucas (16 e 19). Cópias: `Mage_Ataque1_Palma_Lucas_v2`, `pose_lucas_a1_18_19.json`.
- Punho: 3 trechos de giro (armar 5–7, impacto 11–15) e segura no resto.
- Ataque 2 (costas da mão) começa no **quadro seguinte** ao fim do ataque 1 e continua o embalo (23/11, `emenda_tapas.py`; Hermite com o tapa 1 q18/q19 em t = −2/−1). Tapa 1 q13–15 refeitos entre o impacto (q11–12) e as poses do Lucas (q16–18), sem vai-e-volta. Cadeia da mão: 14,3 → 3,9–3,7 → 4,8–6,0 → 2,9 → 1,8 → 0,4 (vira) → 3,5 … 17 cm/q. No jogo: clique esquerdo = tapa 1 com orbe no q16; clicar de novo durante o tapa 1 emenda o tapa 2 (troca exatamente no fim, sem mistura), orbe no q12.
- Braço sem IK com polo (skill `torcao-sem-deformar`): `braco_ate` com dica do cotovelo.

### 5.7 Pulo correndo `Mage_Pulo_Correndo` (23/11, em aprovação; `pulo_correndo.py`)
- 31 quadros (0–30); **quadros 0 e 30 = quadro 0 da corrida** (contato do pé esquerdo): o jogo emenda sem salto (0 mm).
- Reaproveita `pose_corrida2` com o tempo deformado: no chão a fase anda 1/20 por quadro (pé sem deslizar); no ar desacelera e chega exatamente a 0,5 no pouso (pé direito, q20). Ganchos `AJUSTE_PE` e `AJ` na corrida.
- Altura numa curva única `PC_T` (Hermite): afunda −3,5 cm, estende a perna (+3 cm) e decola com a mesma velocidade; pico +33 cm no q13; pousa e absorve −5 cm. No ar a subida passa para o `root` e o quadril em relação aos pés só termina o empurrão (exp k=0,6) → pés saem e chegam com velocidade vertical zero.
- No ar: perna da frente sobe o joelho (+14 cm) e estica para pousar (joelho 16–30°); a de trás dobra aos poucos (35° → 103°). Braços abrem 10° (rentes).

## 6. Conferência obrigatória (antes de mostrar)
1. Medir por quadro: pé/dedo no apoio, emenda do loop, maior pico de velocidade da mão e da cabeça, altura máx. da mão, joelho para fora, ângulo do ombro (frente/trás/total), giro e inclinação das linhas do quadril (`thigh_l`–`thigh_r`) e dos ombros (`upperarm_l`–`upperarm_r`), inclinação do tronco (pelvis→neck) e da cabeça.
2. Vídeo (render do viewport, **lado, 3/4, frente e cima** juntos num arquivo). Esconder `Rig_Mage`, `Mage_alta` e referências. A cena "Mage 3D" não tem luz nem céu: render final (EEVEE) sai preto; usar `render.opengl(view_context=False)` com câmera própria (`previa_util.render_acao`). Para comparar antes × depois, montar a grade/tira no próprio Blender (`grade_util`) e trazer uma imagem só. Combos: medir e mostrar a cadeia inteira (ação 1 + ação 2), com um trecho em câmera lenta.
3. Close das mãos (dedos alinhados) e dos ombros (deformação).
3b. `conferir_continuidade` do punho e da cabeça (regra nº 2) e torção máxima dos membros (`torcao_local`).
4. Dizer o que mudou em números (antes → depois).

## 7. Rig e pesos
- **Ossos dos dedos medidos na própria malha (22/11)**: os do manequim estavam fora da mão. Posições aprovadas (mão esquerda, pose T; direita = espelho em X): indicador y −0,027, médio 0,004, anelar 0,032, mínimo 0,056, z ≈ 1,212; junta em x ≈ 0,69–0,70, pontas 0,796/0,805/0,799/0,782; falanges 45%/30%/25%. **Polegar**: x 0,615→0,650→0,690→0,722→0,742; y −0,026→−0,043→−0,047→−0,040→−0,032; z ≈ 1,19 (linha central do dedão, medida fatia a fatia).
- Ao mover ossos, refazer pesos só da região (pesos automáticos novos misturados aos antigos entre |x| 0,60 e 0,66), conferir em raio-X e com a mão fechada (`fechar_mao` 0,75) de cima, de baixo e de lado, e regravar todas as ações.
- Pesos automáticos dobram o ombro quando o braço desce: suavizar só ombro/clavícula/coluna/pescoço (`suavizar_pesos`, raio 0,17 m, 30 iterações, força 0,6). **Não** suavizar a axila (puxa o braço para dentro do peito).
- Linhas finas de músculo no peito/pescoço são pintura da textura do Meshy, não deformação.
- O Lucas autorizou reposicionar ossos e refazer pesos se preciso — avisar antes e fazer backup.
- Ações de ataque/magia: fazer versão **só tronco** (`spine_01` para cima), prefixo `Tronco_`; no Godot, AnimationTree com filtro de ossos mantém as pernas da locomoção. O tronco herda o giro do quadril da corrida (±3°); compensar na coluna se a mira precisar ser firme.

## 8. Lições aprendidas
- 21/11 · Dedos dobrados um a um, cada um no próprio eixo, ficaram desalinhados e entrando no vizinho → `fechar_mao`.
- 21/11 · Corrida com braços duros e cotovelo fechado (até 102°) pareceu "maromba"; braços em arco com atraso ombro→cotovelo→mão deixaram o mago leve.
- 21/11 · Joelho abria até 5 cm para fora na recuperação → ângulo do polo ajustado para manter o joelho na linha quadril–tornozelo.
- 22/11 · Balanço do braço de 59° = duro/robótico; 97° fez a mão chegar perto do rosto; aprovado: ~85° com mais curso atrás que à frente e cotovelo pouco fechado (mão na barriga/peito).
- 22/11 · Quadril girava 7° e a coluna desfazia o giro: ombros quase parados (tronco em bloco). Medido na UAL (`Jog_Fwd_Loop`): ombros ±40° e ±22°, quadril inclina ±5° e quase não gira. Aplicado ~1/3 disso, em onda pela coluna.
- 22/11 · Corrida com peito ereto não lê como corrida: tronco ~16° e cabeça ~14° à frente.
- 22/11 · Medir sempre na cena "Mage 3D"; cena temporária ativa congela a gravação.
- 22/11 · Idle parecia "dar um pulo": a faixa da cena tinha ficado 0–19 (da corrida). Cada ação com faixa própria.
- 22/11 · Ossos dos dedos e do polegar fora da malha → palma torcida; recalculados pela malha (seção 7).
- 22/11 · Pulo: 1ª versão com antebraço quase horizontal ("zumbi"); depois o Lucas pediu mais flexão de joelho e braços um pouco mais altos no impulso (números em 5.3).
- 22/11 · Morte: 1ª versão (ajoelha e cai de costas, braços duros) pareceu "fingindo a morte"/"exercício de academia". Morte de jogo = impacto que arremessa: o corpo voa, membros soltos atrasados, cai com braços abertos. Braço duro = cotovelo parado; sempre dobrar e esticar o cotovelo com atraso.
- 22/11 · Corpo deitado flutuava 15 cm porque a nuca (cabeça inclinada para trás) era o ponto mais baixo. Medir o ponto mais baixo por parte do corpo (tronco, cabeça, pernas, braços), não só o geral.
- 22/11 · Magia ficou robótica porque a curva freava em toda pose-chave → curva contínua (regra nº 1).
- 22/11 · Tapa: punho orientado por alvo no mundo a cada quadro girou em 22 quadros (419°, idas e voltas). O Lucas corrigiu repetindo a mesma rotação da mão em vários quadros: giro só em 3 momentos com intenção (regra nº 2).
- 23/11 · Corrida "robótica, sem peso": a inclinação do pé usava cosseno em cada chave (freava no meio do passo) e o quadril era uma senoide simétrica de ±2 cm. Peso = apoio mais longo + quadril que afunda rápido no contato e empurra na saída + joelho que dobra no apoio. Joelho a 0° (perna travada) também lê como robô: tocar mais perto do quadril.
- 23/11 · Combo "travando/dando pulo": (1) o fim de uma ação e o começo da seguinte eram a MESMA pose = 1 quadro parado; a seguinte começa no quadro depois. (2) Depois do impacto a mão fazia vai-e-volta (1,2 cm/q) antes da pose final. A mão só pode quase parar onde muda de direção, uma vez por golpe.
- 23/11 · Pulo em movimento: altura como parábola pura dá tranco na decolagem (3 → 9,6 cm/q). Curva única do corpo + passar a subida do quadril para o root no ar; sem o quadril "inchar" no ar (joelhos esticavam a 0°).
- 23/11 · Medição: ação sem chave num osso (ex.: `root` no tapa) herda a pose da ação anterior → parecia um "pulo" de 5 cm no tronco que não existe. Zerar a pose (`action=None` + reset) antes de trocar de ação para medir ou renderizar.
- 23/11 · Arquivo enviado ao PC pode demorar alguns segundos para ficar disponível: esperar ~5 s e conferir no Blender se tem o conteúdo novo antes de rodar.
- 22/11 · Quando o Lucas ajusta quadros à mão: não mudar o quadro antes de gravar, copiar a ação (`*_Lucas_*`), medir e só então mexer. Se uma pose dele gerar tranco (mão parada 4 quadros e depois 13 cm num quadro), propor redistribuir o tempo e avisar.