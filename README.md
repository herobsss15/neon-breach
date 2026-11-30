# NEON//BREACH
Jogo de ação 2D com Pygame. Elimine todos os inimigos e alcance a saída em cada uma das quatro fases. Jogador e inimigos caem com um golpe válido. O dash protege contra ataques, e o escudo do Bulwark bloqueia golpes frontais.

## Rodar no Linux
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```
## Controles
Pressione Enter na tela inicial e escolha **1 — Edgerunner (Fácil)**, **2 — Samurai (Médio)** ou **3 — Ghostrunner (Difícil)**. Enter na seleção escolhe Samurai, o modo padrão. Os comandos aparecem após a escolha. Pressione Enter para entrar na arena ou Esc para voltar uma tela. Edgerunner mantém o balanceamento da v0.1. Reiniciar a partida mantém a dificuldade selecionada.

WASD: movimento; mouse: mira; clique esquerdo: katana e aparar projéteis; Shift: dash; Espaço: foco; Esc: pausa. Enter avança após a vitória ou tenta novamente após a derrota. R repete a fase e a dificuldade permanece a mesma durante a campanha.

## Campanha

1. **Corporate Breach** reúne seis Enforcers na arena original.
2. **Security Lockdown** introduz os Ronins corpo a corpo e o tiro telegrafado do Sentinel.
3. **Containment Grid** introduz o escudo frontal do Bulwark.
4. **Executive Override** combina os arquétipos anteriores com dois Hunters capazes de usar dash.

## Build Windows
Envie os arquivos (incluindo .github/workflows/build.yml) para um repositório GitHub na branch main. Em Actions, execute Build Windows se não iniciar automaticamente. Baixe NeonBreach-Windows em Artifacts. Extraia e teste NeonBreach.exe com assets ao lado. Envie o ZIP do artefato ao AVA.

## Estrutura
Player controla o movimento e as habilidades. Enemy e suas subclasses definem os inimigos. Level reúne as configurações das arenas, e Game coordena os estados e as colisões. A música vem do material da disciplina. Os gráficos e efeitos sonoros são gerados por código.
