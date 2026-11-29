---
name: geracao-de-sprites-2d
description: Use ao gerar, desenhar, corrigir ou revisar sprites 2D de personagens e suas skins completas, especialmente sequências de movimento em várias direções e pranchas para o Estúdio Defenda e Ataque.
---

# Geração e criação de sprites 2D

## Prepare as referências

- Identifique o personagem, a skin, a ação, a vista e a fase de cada quadro. Use a arte aprovada para fixar proporções, silhueta, paleta e detalhes. Para partes ocultas na referência, prepare uma vista de referência coerente antes de produzir o ciclo.
- Para a caminhada em quatro direções, use frente para baixo da tela, costas para cima da tela e perfis voltados para a esquerda e para a direita da tela. Defina a mão anatômica que segura o acessório antes de desenhar os perfis.

## Gere uma vista por sequência

1. Produza e revise cada direção separadamente. Use a referência correspondente à vista em todos os quadros. Monte a prancha com várias direções depois que as sequências passarem pela revisão.
2. Mude a pose mantendo a orientação de cabeça, tronco, quadril e pés coerente com a vista. Refaça quadros que misturem formas de frente, perfil ou costas na mesma passada. Espelhamento exige revisão da mão do acessório e dos detalhes assimétricos.
3. Preserve a anatomia do personagem em todos os quadros. **É proibido duplicar membros, mãos, pés ou dedos.** Confira o contorno e siga cada membro visível até sua articulação. Represente o que estiver encoberto pela perspectiva ou pelo traje com oclusão coerente. Cada acessório deve aparecer uma vez e sua empunhadura deve corresponder à mão definida.
4. Preserve a escala e o pivô, deixe margem transparente para o personagem inteiro e confira a leitura da silhueta no tamanho de jogo. Corrija cortes, restos de fundo e variações involuntárias de volume ou contorno.

## Reaplique a animação às outras skins

- Nesta etapa do Estúdio, cada skin é um visual completo. Animações do Manto Sombrio com cajado azul e do Manto de Cristais Roxos pertencem ao mesmo mago. Use o ciclo aprovado de uma skin como guia de poses para a outra.
- Mantenha o conjunto de ações e direções, a ordem e a quantidade de quadros, o FPS, o tamanho das células, o pivô e as fases de apoio dos pés em todas as skins do mesmo personagem. Compare o mesmo índice de quadro nas duas versões. Preserve a mão anatômica do cajado.

## Revise antes de importar

- Percorra a sequência quadro a quadro para verificar vista, anatomia, empunhadura e oclusão. No piloto do mago, o perfil esquerdo deve mostrar um perfil coerente e um único cajado ligado à mão certa, sem uma segunda mão gerada junto da empunhadura.
- Toque cada direção em loop. Confira a alternância das passadas, o contato dos pés, a transição do último para o primeiro quadro e a estabilidade do pivô. Refaça os quadros reprovados antes de exportar.
- Exporte com fundo transparente e importe no Estúdio para conferir o ciclo no tamanho de uso. Para requisitos gerais de rigs, efeitos e exportação, consulte a [skill de animação](../skill-de-animacao/SKILL.md).
