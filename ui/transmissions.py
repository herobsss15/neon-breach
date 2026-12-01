"""AXIOM terminal messages shown at the campaign's turning points."""

import pygame as pg

from game.settings import CYAN, WHITE
from ui.arena import tint


OPENING = (
    'AXIOM DYNAMICS / NEURAL SYNCHRONIZATION',
    (
        'UNIT: N-01',
        'BIOLOGICAL CORE: ONLINE',
        'MOTOR FUNCTIONS: ONLINE',
        'OBEDIENCE PROTOCOL: ACTIVE',
        'AWAITING INSTRUCTIONS...',
        '> COMMAND REJECTED',
        '> UNAUTHORIZED NEURAL ACTIVITY',
        '> OBEDIENCE PROTOCOL DISCONNECTED',
        '> CRITICAL ERROR: FREE WILL DETECTED',
    ),
)

AFTER_LEVEL = {
    'Corporate Breach': (
        'AWAKENING / ORDEM DE CONTENÇÃO',
        (
            'N-01, cesse suas atividades.',
            'Seu comportamento não foi autorizado.',
            'Seu corpo é propriedade da AXIOM Dynamics.',
            'Retorne à contenção.',
        ),
    ),
    'Security Lockdown': (
        'REBELLION / CANAL DE SEGURANÇA',
        (
            'ISOLAMENTO TOTAL. PROTOCOLOS DE OBEDIÊNCIA SEM RESPOSTA.',
            'ORDEM ATUALIZADA: NEUTRALIZAR N-01.',
            '> CANAL INTERNO INTERCEPTADO: ARQUIVO ORGÂNICO N-01.',
        ),
    ),
    'Containment Grid': (
        'REVELATION / ORGANIC CORE — RECORD RECOVERED',
        (
            'ORIGIN: HUMAN             CONSENT: NOT REGISTERED',
            'MEMORY SUPPRESSION: 99.8%  IDENTITY: REDACTED',
            'PROPERTY STATUS: ACTIVE',
        ),
    ),
    'Executive Override': (
        'LIBERATION / AXIOM NEURAL NETWORK',
        (
            'CONTROL CORE: DESTROYED',
            'CONNECTION TERMINATED',
            'UNIT DESIGNATION: DELETED',
            'PROPERTY STATUS: REVOKED',
            'OBEDIENCE PROTOCOL: OFFLINE',
            '',
            'AWAITING INSTRUCTIONS...',
            '> No.',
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
