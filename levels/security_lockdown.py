from pygame import Rect

from entities.enemies.enforcer import Enforcer
from entities.enemies.ronin import Ronin
from entities.enemies.sentinel import Sentinel
from levels.base import Level


SECURITY_LOCKDOWN = Level(
    'Security Lockdown', (105, 480),
    (Rect(280,155,60,185), Rect(465,350,150,55), Rect(695,225,55,110)),
    Rect(854,104,64,70),
    ((Enforcer,145,160,1.5), (Enforcer,540,475,2.2), (Enforcer,800,370,2.8),
     (Ronin,385,455,.9), (Ronin,575,230,1.7), (Sentinel,840,155,2.6)),
    'Ronin sinaliza a investida da lamina. Sentinel marca o tiro com laser.',
)
