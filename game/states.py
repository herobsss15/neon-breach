from enum import StrEnum


class State(StrEnum):
    MENU = 'menu'
    DIFFICULTY = 'difficulty'
    BRIEFING = 'briefing'
    PLAY = 'play'
    PAUSE = 'pause'
    LOST = 'lost'
    WON = 'won'


BACK = {
    State.PLAY: State.PAUSE,
    State.PAUSE: State.PLAY,
    State.BRIEFING: State.DIFFICULTY,
    State.DIFFICULTY: State.MENU,
}
RESULTS = (State.LOST, State.WON)
RETRY_STATES = (State.PAUSE, *RESULTS)
