from pygame import Rect

from entities.enemies.enforcer import Enforcer
from entities.enemies.ronin import Ronin
from entities.enemies.sentinel import Sentinel
from entities.enemies.bulwark import Bulwark
from entities.enemies.hunter import Hunter
from levels.base import Level


EXECUTIVE_OVERRIDE = Level(
    'Executive Override', (100, 480),
    (Rect(225,190,135,50), Rect(395,320,60,145), Rect(545,190,65,145),
     Rect(730,350,135,50)),
    Rect(854,104,64,70),
    ((Enforcer,140,140,1.4), (Enforcer,555,475,2.2), (Ronin,335,415,.8),
     (Sentinel,795,130,2.8), (Bulwark,805,475,2.5),
     (Hunter,495,140,1.5), (Hunter,780,260,2.7)),
    'Hunter trava a direcao antes do dash. Saia da linha da investida.',
    shutdown_terminal=(726, 137),
)
