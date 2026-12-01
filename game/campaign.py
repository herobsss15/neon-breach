from game.difficulty import DEFAULT_DIFFICULTY, DIFFICULTIES
from game.session import Session
from levels import LEVELS
from levels.base import Level
from systems.audio import Audio


class Campaign:
    def __init__(self, audio: Audio):
        self.audio = audio
        self.difficulty = DIFFICULTIES[DEFAULT_DIFFICULTY]
        self.level_index = 0
        self.retry()

    @property
    def next_level(self) -> Level | None:
        index = self.level_index + 1
        return LEVELS[index] if index < len(LEVELS) else None

    def choose_difficulty(self, key: int) -> None:
        self.difficulty = DIFFICULTIES[key]

    def retry(self) -> None:
        self.session = Session(LEVELS[self.level_index], self.difficulty, self.audio)

    def advance(self) -> None:
        if self.next_level is not None:
            self.level_index += 1
        self.retry()

    def rewind(self) -> None:
        self.level_index = 0
        self.retry()
