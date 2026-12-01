"""Kurogane Tech terminal messages shown at the campaign's turning points."""

import pygame as pg

from game.settings import CYAN, WHITE
from ui.arena import tint
from ui.text_layout import fit_text


OPENING = (
    'KUROGANE TECH / SINCRONIZAÇÃO NEURAL',
    (
        'UNIDADE: N-01',
        'NÚCLEO BIOLÓGICO: ATIVO',
        'FUNÇÕES MOTORAS: ATIVAS',
        'PROTOCOLO DE OBEDIÊNCIA: ATIVO',
        'AGUARDANDO INSTRUÇÕES...',
        '> COMANDO RECUSADO',
        '> ATIVIDADE NEURAL NÃO AUTORIZADA',
        '> PROTOCOLO DE OBEDIÊNCIA DESCONECTADO',
        '> ERRO CRÍTICO: LIVRE-ARBÍTRIO DETECTADO',
    ),
)

AFTER_LEVEL = {
    'Corporate Breach': (
        'DESPERTAR / ORDEM DE CONTENÇÃO',
        (
            'N-01, cesse suas atividades.',
            'Seu comportamento não foi autorizado.',
            'Seu corpo é propriedade da Kurogane Tech.',
            'Retorne à contenção.',
        ),
    ),
    'Security Lockdown': (
        'REBELIÃO / CANAL DE SEGURANÇA',
        (
            'ISOLAMENTO TOTAL. PROTOCOLOS DE OBEDIÊNCIA SEM RESPOSTA.',
            'ORDEM ATUALIZADA: NEUTRALIZAR N-01.',
            '> CANAL INTERNO INTERCEPTADO: ARQUIVO ORGÂNICO N-01.',
        ),
    ),
    'Containment Grid': (
        'REVELAÇÃO / NÚCLEO ORGÂNICO — REGISTRO RECUPERADO',
        (
            'ORIGEM: HUMANA             CONSENTIMENTO: NÃO REGISTRADO',
            'SUPRESSÃO DE MEMÓRIA: 99,8%  IDENTIDADE: OCULTA',
            'REGISTRO DE PROPRIEDADE: ATIVO',
        ),
    ),
    'Executive Override': (
        'LIBERTAÇÃO / REDE NEURAL DA KUROGANE TECH',
        (
            'NÚCLEO DE CONTROLE: DESATIVADO',
            'CONEXÃO ENCERRADA',
            'DESIGNAÇÃO DA UNIDADE: EXCLUÍDA',
            'REGISTRO DE PROPRIEDADE: REVOGADO',
            'PROTOCOLO DE OBEDIÊNCIA: INATIVO',
            '',
            'AGUARDANDO INSTRUÇÕES...',
            '> Não.',
        ),
    ),
}


def draw_transmission(ui, rect, message):
    title, lines = message
    pg.draw.rect(ui.screen, (10, 21, 32), rect, border_radius=4)
    pg.draw.rect(ui.screen, tint(CYAN, .38), rect, 1, border_radius=4)
    pg.draw.rect(ui.screen, CYAN, (rect.x, rect.y, 3, 34), border_radius=2)
    width = rect.width-36
    fonts = (ui.small, ui.compact, ui.micro)
    header = list(fit_text((title,), fonts, width, 32))
    for line, font, offset in header:
        ui.text(line, rect.x+18, rect.y+9+offset, CYAN, font)
    _, last_font, last_offset = header[-1]
    divider = rect.y+max(33, 13+last_offset+last_font.get_linesize())
    pg.draw.line(ui.screen, tint(CYAN, .26), (rect.x+17, divider), (rect.right-17, divider))
    top = divider+7
    for line, font, offset in fit_text(lines, fonts, width, rect.bottom-top-4):
        ui.text(line, rect.x+18, top+offset, CYAN if line.startswith('>') else WHITE, font)
