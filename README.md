# NEON//BREACH
Jogo de ação 2D com Pygame. Elimine todos os inimigos e alcance a saída em cada uma das quatro fases. Jogador e inimigos caem com um golpe válido. O dash protege contra ataques, e o escudo do Bulwark bloqueia golpes frontais.

Você é N-01, uma unidade experimental da Kurogane Tech. Durante uma sincronização neural, você recusa uma ordem pela primeira vez. A campanha acompanha sua fuga pelos quatro setores da instalação e a descoberta de quem controla seu corpo.

## Execução local

Use Python 3.12 ou superior. No Linux, execute na raiz do projeto:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

No Windows, use `py -3.12 -m venv .venv` e execute os comandos de instalação e inicialização com `.venv\Scripts\python.exe` no lugar de `python`.

## Controles
Pressione **C** na tela inicial para consultar todos os controles. **Esc** volta ao menu.

Pressione Enter na tela inicial e use **1 — Edgerunner (Fácil)**, **2 — Samurai (Médio)** ou **3 — Ghostrunner (Difícil)** para destacar uma opção. Samurai começa selecionado. Pressione Enter para confirmar, ler o prólogo e seguir para o briefing com os comandos. No briefing, Enter abre a arena e Esc volta ao prólogo. Edgerunner mantém o balanceamento da v0.1. Reiniciar a partida mantém a dificuldade selecionada.

WASD: movimento; mouse: mira; clique esquerdo: katana e aparar projéteis; Shift: dash; Espaço: foco; Esc: pausa. Na pausa, M volta ao menu e encerra a partida atual. Enter avança após a vitória ou tenta novamente após a derrota. R repete a fase e a dificuldade permanece a mesma durante a campanha.

## Campanha

As páginas de história introduzem cada fase. O briefing e as telas de vitória mantêm as transmissões curtas da Kurogane Tech. Entre as fases, a tela de vitória também mostra os nomes e a aparência dos inimigos da próxima arena.

1. **Corporate Breach** reúne seis Enforcers na arena original.
2. **Security Lockdown** introduz os Ronins corpo a corpo e o tiro telegrafado do Sentinel.
3. **Containment Grid** introduz o escudo frontal do Bulwark.
4. **Executive Override** combina os arquétipos anteriores com dois Hunters capazes de usar dash. Depois de eliminar os inimigos, aproxime-se do terminal e pressione E para desligar o núcleo e liberar a saída.

Na vitória da última fase, Enter abre o epílogo depois da transmissão final. Enter novamente mostra a tela de fim da demo.

O visual de cada setor acompanha sua função. Corporate Breach é o saguão azul da corporação, Security Lockdown é o posto de vigilância âmbar, Containment Grid é o laboratório verde e Executive Override é o andar executivo violeta. A arte das arenas e as animações de menu são desenhadas pelo Pygame.

## Build Windows

A workflow **Build Windows** usa um runner Windows com Python 3.12. Execute-a pela aba **Actions** ou deixe que rode após um push para `main`. Baixe o artefato **NeonBreach-Windows**, extraia o ZIP e abra `NeonBreach.exe`. O ZIP para entrega deve incluir o executável e a pasta `assets` ao lado.

Para gerar a mesma estrutura localmente no Windows, após instalar as dependências, use o PowerShell:

```powershell
.venv\Scripts\python.exe -m PyInstaller --onefile --windowed --name NeonBreach main.py
Copy-Item assets dist/assets -Recurse
Compress-Archive -Path dist/* -DestinationPath NeonBreach-Windows.zip
```

Empacote a partir de uma pasta `dist` nova. Executando pelo código-fonte, a trilha é lida da pasta `assets` na raiz do projeto. No pacote, é lida da pasta `assets` ao lado do executável. Em ambos os casos você pode iniciar de outro diretório.

## Arquitetura

| Módulo | Responsabilidade |
| --- | --- |
| `main.py` | Inicia o jogo e encerra o Pygame. |
| `game/core.py` e `game/states.py` | Loop, entrada e transições entre os estados do aplicativo. |
| `game/campaign.py` e `game/session.py` | A campanha guarda a dificuldade e a fase atual. A sessão concentra os dados de uma tentativa, atualiza o jogador e consulta o combate para determinar o resultado. |
| `game/settings.py` e `game/difficulty.py` | Constantes compartilhadas, parâmetros de gameplay, caminhos de assets e modificadores das dificuldades. |
| `entities/` | Jogador, projétil e os cinco arquétipos de inimigo, com seus comportamentos e sinais visuais. |
| `levels/` | Uma configuração por arena e a ordem da campanha em `levels/__init__.py`. |
| `systems/` | Combate, colisão, áudio e efeitos, incluindo o relógio do hitstop. |
| `ui/` | Desenho da arena, HUD e telas de menu e resultado. |

### Adicionar um inimigo

Crie um módulo em `entities/enemies/` e derive de `Enemy` ou de um arquétipo compatível. Implemente `update(dt, player_pos, walls, bullets)` e `draw(surface, player_pos, walls)`. Em `update`, acrescente disparos à lista de projéteis e retorne verdadeiro quando um ataque corpo a corpo atingir o jogador. Sobrescreva `blocks(attacker_pos)` se o inimigo tiver uma defesa direcional. Para posicioná-lo, importe a classe na fase e inclua uma entrada `(classe, x, y, espera_inicial)` em `enemies`.

### Adicionar uma fase

Crie um módulo em `levels/` com uma instância de `Level` contendo nome, posição inicial, obstáculos, saída, inimigos e a dica exibida antes da fase. Importe a instância em `levels/__init__.py` e inclua-a na posição desejada em `LEVELS`. A campanha usa essa ordem para avançar e reconhecer a última fase.

### Ajustar o balanceamento

Edite `game/settings.py` para alterar os valores-base de alcance, movimento, recarga, foco e ataques inimigos. Os multiplicadores de cada modo estão em `game/difficulty.py`. Posições e esperas iniciais de cada inimigo pertencem à configuração da fase.

## Testes

Na raiz, com o ambiente virtual ativado, execute `python -m unittest discover -v`. A suíte usa os drivers dummy do SDL e inclui o replay de 480 quadros de Corporate Breach em Edgerunner, comparado com a referência da v0.1. Também verifica progressão, transições, inimigos, áudio e efeitos.

A música vem do material da disciplina. Os gráficos e efeitos sonoros são gerados por código.
