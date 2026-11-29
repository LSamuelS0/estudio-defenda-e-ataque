# Skills do Estúdio Defenda e Ataque

Esta pasta reúne instruções portáteis para agentes de IA que colaboram no projeto. Antes de executar uma tarefa coberta por uma skill, leia o documento correspondente e siga suas regras.

## Catálogo

| Skill | Finalidade | Arquivo |
|---|---|---|
| Skill de animação | Referência geral para animações 2D, personagens, equipamentos modulares, efeitos em pincel, inspeção anatômica, exportação e revisão de spritesheets | [skill-de-animacao/SKILL.md](skill-de-animacao/SKILL.md) |
| Geração e criação de sprites 2D | Vistas independentes, anatomia sem membros duplicados e ciclos compartilhados entre skins completas | [geracao-de-sprites-2d/SKILL.md](geracao-de-sprites-2d/SKILL.md) |
| Animação 3D no Blender | Animações 3D do Mage/Shadowbound (idle, corrida, ataques, magias) no Blender | [animacao-3d-blender/SKILL.md](animacao-3d-blender/SKILL.md) |
| Modelagem de equipamentos medievais | Padrão obrigatório para roupas/armaduras 3D: fidelidade à referência, camadas, materiais (couro, tecido, metal), pesos e validação nas animações. Inclui os scripts Blender das peças em `scripts_blender/` | [modelagem-equipamentos-medievais/SKILL.md](modelagem-equipamentos-medievais/SKILL.md) |
| Armaduras 3D no Blender | Regras práticas de roupas 3D sobre o corpo (folgas, gola, pesos, capa, capuz) | [armaduras-3d-blender/SKILL.md](armaduras-3d-blender/SKILL.md) |
| Montagem no Blender (MCP) | Evitar erros de escala, rotação e frestas ao montar modelos via MCP | [blender-assembly/SKILL.md](blender-assembly/SKILL.md) |

A skill consolidada reúne o conteúdo que antes estava separado entre substituição de equipamentos e animação/efeitos. Os documentos de origem permanecem no repositório para rastreabilidade; consulte a skill de animação para o fluxo geral e a skill de sprites 2D para a criação e revisão de vistas e skins completas.

## Convenções para novas skills

- Cada skill fica em sua própria subpasta: `skills/<nome-da-skill>/`.
- O arquivo principal se chama `SKILL.md` e contém metadados `name` e `description` no início.
- Adicione referências auxiliares apenas quando forem necessárias para executar a skill.
- Diferencie claramente conceitos, protótipos e recursos testados.
- Atualize este catálogo quando uma nova skill for adicionada.
- Revise histórico e preserve compatibilidade antes de alterar uma skill existente.

## Instrução geral para agentes

Ao trabalhar neste repositório, verifique se há uma skill aplicável em `skills/` e leia-a antes de editar arquivos ou criar recursos. Se regras parecerem conflitantes, preserve a integridade dos assets e do projeto e documente a decisão.
