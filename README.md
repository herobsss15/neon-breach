# NEON//BREACH
Protótipo de ação 2D com Pygame. Elimine seis guardas e alcance a saída. Um disparo recebido fora do dash causa derrota.

## Rodar no Linux
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```
## Controles
Pressione Enter na tela inicial e escolha **1 — Edgerunner (Fácil)**, **2 — Samurai (Médio)** ou **3 — Ghostrunner (Difícil)**. Os comandos aparecem após a escolha. Pressione Enter para entrar na arena ou Esc para voltar uma tela. Edgerunner mantém o balanceamento da v0.1. Reiniciar a partida mantém a dificuldade selecionada.

WASD: movimento; mouse: mira; clique esquerdo: katana e aparar projéteis; Shift: dash; Espaço: foco; Esc: pausa; Enter: iniciar/reiniciar.

## Build Windows
Envie os arquivos (incluindo .github/workflows/build.yml) para um repositório GitHub na branch main. Em Actions, execute Build Windows se não iniciar automaticamente. Baixe NeonBreach-Windows em Artifacts. Extraia e teste NeonBreach.exe com assets ao lado. Envie o ZIP do artefato ao AVA.

## Estrutura
Player: movimento e habilidades; Enemy: perseguição e disparo; Bullet: projétil; Game: eventos, estados, colisões, renderização. Música fornecida no material da disciplina; gráficos desenhados por código. Os demais assets fornecidos não são usados nesta versão.

Este é um ponto de partida para você estudar, modificar e validar, pois o enunciado exige código próprio. Não foi executado neste ambiente por falta do Pygame e acesso à instalação de dependências.
