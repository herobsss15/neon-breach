from entities.player import Player
from game.difficulty import Difficulty
from game.settings import (
    CYAN, FOCUS_DRAIN, FOCUS_REGEN, FOCUS_THRESHOLD, FOCUS_WORLD_SCALE, KATANA_REACH,
    TERMINAL_INTERACTION_RADIUS,
)
from game.states import State
from levels.base import Level
from systems.audio import Audio
from systems.combat import Combat, HitSource
from systems.effects import Effects


class Session:
    """Mutable gameplay state for a single attempt at one level."""

    def __init__(self, level: Level, difficulty: Difficulty, audio: Audio):
        self.level = level
        self.difficulty = difficulty
        self.audio = audio
        self.player = Player(difficulty, level.spawn)
        enemies = [kind(x, y, delay, difficulty) for kind, x, y, delay in level.enemies]
        self.combat = Combat(enemies, level.walls, audio)
        self.effects = Effects(self.player.aim)
        self.elapsed = 0
        self.slow = False
        self.death_cause: HitSource | None = None
        self.core_disabled = False

    @property
    def katana_reach(self) -> float:
        return KATANA_REACH * self.difficulty.katana_range

    @property
    def terminal_pending(self) -> bool:
        return self.level.shutdown_terminal is not None and not self.core_disabled

    @property
    def exit_ready(self) -> bool:
        return not self.combat.enemies and not self.terminal_pending

    @property
    def can_disable_core(self) -> bool:
        terminal = self.level.shutdown_terminal
        return (
            terminal is not None and not self.core_disabled and not self.combat.enemies
            and self.player.pos.distance_squared_to(terminal) <= TERMINAL_INTERACTION_RADIUS**2
        )

    def disable_core(self) -> None:
        if self.can_disable_core:
            self.core_disabled = True
            self.effects.burst(self.level.shutdown_terminal, CYAN)

    def attack(self, mouse):
        self.combat.attack(self.player, self.katana_reach, mouse, self.effects)

    def dash(self, keys):
        if self.player.start_dash(keys):
            self.audio.play('dash')

    def update(self, dt: float, keys, mouse, focus_held: bool) -> State | None:
        dt = self.effects.simulation_time(dt)
        if dt <= 0:
            return None

        player = self.player
        self.slow = bool(focus_held and player.focus > FOCUS_THRESHOLD)
        if self.slow:
            player.focus = max(0, player.focus-dt*FOCUS_DRAIN*self.difficulty.focus_drain)
        else:
            player.focus = min(1, player.focus+dt*FOCUS_REGEN)
        world_dt = dt * (FOCUS_WORLD_SCALE if self.slow else 1)
        self.elapsed += dt

        was_dashing = player.dash > 0
        previous_pos = player.pos
        player.update(dt, keys, mouse, self.level.walls)
        if was_dashing:
            self.effects.record_dash(previous_pos, player)

        hit = self.combat.update(world_dt, player.pos, was_dashing or player.dash > 0)
        if hit is not None:
            self.death_cause = hit
            self.effects.burst(player.pos, CYAN)
            self.audio.play('death')
            self.effects.impact(5)
            return State.LOST
        if self.exit_ready and self.level.exit.collidepoint(player.pos):
            return State.WON
        return None
