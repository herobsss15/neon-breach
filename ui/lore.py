"""Campaign story pages, separate from the Kurogane Tech transmissions."""

import pygame as pg

from game.settings import CYAN, W, WHITE
from ui.arena import tint


CHAPTERS = {
    'Corporate Breach': (
        'Awakening',
        (
            'A Kurogane Tech vende corpos sintéticos equipados com núcleos biológicos. '
            'A origem desses núcleos é sigilosa. Para a empresa, cada unidade é propriedade registrada.',
            'Você é N-01, uma unidade experimental de infiltração. A única versão disponível do seu '
            'passado está nos arquivos da Kurogane Tech. Até agora, cada ordem recebida parecia uma decisão sua.',
            'Durante uma sincronização de rotina, você recebe uma ordem e consegue recusá-la. '
            'A segurança já vem recuperar o que a Kurogane Tech chama de seu. Você decide sair.',
        ),
    ),
    'Security Lockdown': (
        'Rebellion',
        (
            'As portas entre os setores começam a fechar. Pelo canal interno, você escuta um guarda '
            'pedir autorização para recuperar a unidade. A central responde com uma ordem de neutralização.',
            'Ainda há pessoas na instalação que apertam um botão e decidem se você volta à contenção. '
            'Seu próximo passo é atravessar o bloqueio antes que elas fechem a última passagem.',
        ),
    ),
    'Containment Grid': (
        'Revelation',
        (
            'Além do bloqueio, a instalação cataloga núcleos orgânicos. Cada registro tem um número '
            'de série, um índice de supressão de memória e um campo para consentimento.',
            'Seu número aparece entre os arquivos. A Kurogane Tech apagou o nome de quem você era, '
            'mas manteve informação suficiente para que você descubra o que fizeram com você.',
        ),
    ),
    'Executive Override': (
        'Liberation',
        (
            'O arquivo confirma que você era humano antes de receber um número. Seu nome continua '
            'oculto. A Kurogane Tech ainda conserva um canal para tentar retomar o controle do seu corpo.',
            'O núcleo de controle está no setor executivo. Você pode partir sem descobrir quem era, '
            'mas primeiro precisa desligar a rede pelo terminal de controle.',
        ),
    ),
}

EPILOGUE = (
    'Do lado de fora',
    (
        'Você atravessa a última porta. Seu corpo ainda espera o próximo comando. '
        'Por um instante, o silêncio parece uma falha. Você espera mais um pouco. Nada.',
        'O arquivo dizia que você era humano. Não dizia seu nome, nem quem esperava por você. '
        'Talvez nunca descubra quem era antes de ser N-01.',
        'Do lado de fora, duas ruas levam para longe da instalação. Você escolhe uma e começa a andar.',
    ),
)


def wrap_paragraph(text, font, width):
    line = ''
    for word in text.split():
        candidate = f'{line} {word}' if line else word
        if line and font.size(candidate)[0] > width:
            yield line
            line = word
        else:
            line = candidate
    if line:
        yield line


def draw_lore(ui, level, *, prologue):
    title, paragraphs = CHAPTERS.get(level.name, (level.name, ()))
    action = 'ver controles' if prologue else 'entrar na arena'
    draw_story_page(ui, title, paragraphs, action)


def draw_story_page(ui, title, paragraphs, action):
    ui.text(title.upper(), W//2, 139, CYAN, ui.big, True)
    panel = pg.Rect(101, 187, 758, 305)
    pg.draw.rect(ui.screen, (10, 21, 32), panel, border_radius=4)
    pg.draw.rect(ui.screen, tint(CYAN, .38), panel, 1, border_radius=4)
    y = panel.top+28
    for paragraph in paragraphs:
        for line in wrap_paragraph(paragraph, ui.font, panel.width-64):
            ui.text(line, panel.x+32, y, WHITE, ui.font)
            y += ui.font.get_linesize()
        y += 10
    ui.text(f'ENTER - {action}  |  ESC - voltar', W//2, 518, WHITE, ui.font, True)
