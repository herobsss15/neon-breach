from enum import StrEnum


class State(StrEnum):
    MENU = 'menu'
    CONTROLS = 'controls'
    DIFFICULTY = 'difficulty'
    PROLOGUE = 'prologue'
    BRIEFING = 'briefing'
    INTERLUDE = 'interlude'
    PLAY = 'play'
    PAUSE = 'pause'
    LOST = 'lost'
    WON = 'won'
    EPILOGUE = 'epilogue'
    DEMO_END = 'demo_end'


BACK = {
    State.CONTROLS: State.MENU,
    State.PLAY: State.PAUSE,
    State.PAUSE: State.PLAY,
    State.PROLOGUE: State.DIFFICULTY,
    State.BRIEFING: State.PROLOGUE,
    State.INTERLUDE: State.WON,
    State.EPILOGUE: State.WON,
    State.DEMO_END: State.EPILOGUE,
    State.DIFFICULTY: State.MENU,
}
RESULTS = (State.LOST, State.WON)
RETRY_STATES = (State.PAUSE, *RESULTS)
