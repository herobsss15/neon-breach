from enum import StrEnum


class State(StrEnum):
    MENU = 'menu'
    DIFFICULTY = 'difficulty'
    PROLOGUE = 'prologue'
    BRIEFING = 'briefing'
    INTERLUDE = 'interlude'
    PLAY = 'play'
    PAUSE = 'pause'
    LOST = 'lost'
    WON = 'won'


BACK = {
    State.PLAY: State.PAUSE,
    State.PAUSE: State.PLAY,
    State.PROLOGUE: State.DIFFICULTY,
    State.BRIEFING: State.PROLOGUE,
    State.INTERLUDE: State.WON,
    State.DIFFICULTY: State.MENU,
}
RESULTS = (State.LOST, State.WON)
RETRY_STATES = (State.PAUSE, *RESULTS)
