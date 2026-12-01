from pygame import Rect

from entities.enemies.enforcer import Enforcer
from entities.enemies.ronin import Ronin
from entities.enemies.sentinel import Sentinel
from entities.enemies.bulwark import Bulwark
from levels.base import Level


CONTAINMENT_GRID = Level(
    'Containment Grid', (95, 150),
    (Rect(215,205,70,215), Rect(415,133,170,55), Rect(470,350,65,155),
     Rect(710,250,65,120)),
    Rect(854,432,64,70),
    ((Enforcer,150,480,1.4), (Enforcer,680,450,2.2), (Ronin,330,130,.8),
     (Ronin,370,455,1.2), (Ronin,720,155,1.8), (Sentinel,855,125,2.3),
     (Bulwark,805,445,2.7)),
    'Bulwark bloqueia pela frente. Use o dash para mudar o angulo.',
)
