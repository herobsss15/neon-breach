"""Kurogane Tech terminal messages shown at the campaign's turning points."""

import pygame as pg

from game.settings import CYAN, WHITE
from ui.arena import tint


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
    ui.text(title, rect.x+18, rect.y+10, CYAN, ui.small)
    pg.draw.line(ui.screen, tint(CYAN, .26), (rect.x+17, rect.y+33), (rect.right-17, rect.y+33))
    for i, line in enumerate(lines):
        color = CYAN if line.startswith('>') else WHITE
        ui.text(line, rect.x+18, rect.y+43+i*19, color, ui.small)
