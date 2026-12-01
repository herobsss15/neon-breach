"""Entry point for NEON//BREACH."""
import pygame as pg

from game.core import Game


def main():
    try:
        Game().run()
    finally:
        pg.quit()


if __name__ == '__main__':
    main()
