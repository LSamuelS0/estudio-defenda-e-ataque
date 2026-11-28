# Scripts Blender das peças do Shadowbound

Cópia dos scripts que ficam no Editor de Texto do `jogador.blend` (pasta do jogo 3D). Cada peça é reconstruída pelo script; corrigir sempre aqui/no script e rodar de novo, nunca à mão.

| Script | Função principal | O que faz |
|---|---|---|
| `sb_materiais.py` | `criar_biblioteca()`, `atributos_padrao()`, `cortar_por_campo()`, `uv_por_regioes()`, `assar()` | Biblioteca única de materiais (EQ_Couro, EQ_Tecido, EQ_Metal, EQ_Sola, EQ_Madeira) e exportação de texturas para o Godot |
| `sb_roupas_lib.py` | `tube()`, `fold_rim()`, `ray_r()` | Ferramentas de modelagem por anéis de raio |
| `sb_bota.py` | `build_bota()` | Bota Sombria |
| `sb_calca.py` + `sb_calca_v2.py` | `build_calca_v2()` | Calça Sombria (formato, cinto, abas, fivela, pesos). Refazer depois do colete (o cinto mede o colete) |
| `sb_colete_v2.py` | `tudo()` | Colete Sombrio (casca superior contínua, gola, mangas, cordão, faixas, saia, ossos e pesos) |
| `verificador_deformacao.py` | `verificar(rig, peça)` | Conta arestas esticadas em todas as ações do Mage |

Para usar no Blender: abrir o script no Editor de Texto e rodar `exec(...)` chamando a função principal (veja a skill).
