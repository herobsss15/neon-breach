from pygame import Rect

from entities.enemies.enforcer import Enforcer
from levels.base import Level


CORPORATE_BREACH = Level(
    'Corporate Breach', (100, 480),
    (Rect(245,185,75,145), Rect(640,340,75,145), Rect(435,275,90,50)),
    Rect(854,104,64,70),
    ((Enforcer,160,130,1.3), (Enforcer,390,145,2.1), (Enforcer,580,145,2.8),
     (Enforcer,810,270,3.3), (Enforcer,410,470,1.9), (Enforcer,820,490,2.5)),
    '',
)
