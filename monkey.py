import time
import os
import curses
import random
import logging
from pathlib import Path
import math

logging.basicConfig(filename='./temp.log', level=logging.DEBUG, 
format='%(asctime)s %(levelname)s %(name)s %(message)s')
logger=logging.getLogger(__name__)

clear = lambda : os.system('cls' if os.name == 'nt' else 'clear')

def clamp(n, smallest, largest): return max(smallest, min(n, largest))

## // CONFIG //

wordLength = 25

## // INIT //

class Phrase:
    def __init__(self, game:"Game", length):
        self.length = length
        self.game = game
        self.expired = False
        
        self.words = []
        
        with open(Path(__file__).parent /"words.txt") as f:
            lines = f.readlines()
            
            for _ in range(self.length):
                self.words.append(random.choice(lines).strip())
        
        for word in self.words:
            word = word.strip()
            
        self.text = " ".join(self.words)
        self.index = 0
        
        self.inputted = ""
    
    def __repr__(self):
        return self.__str__()
    
    def __str__(self):
        midPos = round(self.game.width / 2)
        leftPadding = " "*(midPos - 1 - self.index) if self.index < midPos else ""
        
        startIndex = min(0, midPos-self.index-1) * (-1)
        endIndex = min(self.index + self.game.width - midPos + 1, len(self.text))
        
        return "="*(midPos - 2) + " ↓ " + "="*(self.game.width - midPos - 1) +\
        "\n" + f"{leftPadding}{self.text[startIndex:endIndex]}" +\
        "\n" + f"{leftPadding}{self.inputted[startIndex:endIndex]}" +\
        "\n" + "="*self.game.width

class Game:
    def __init__(self, width = 50):
        self.width = width
        
        self.running = False
        
        self.startTime = None
        self.endTime = None
        
        self.phrase = Phrase(self, wordLength)
        
        self.wpm = None
        self.mistakes = 0
    
    def start(self):
        assert not self.running, "Game already started"
        
        self.startTime = time.time()
        
        self.running = True
    
    def end(self):
        assert self.running, "Game isn't running"
        
        self.phrase.expired = True
        self.endTime = time.time()
        self.wpm = (len(self.phrase.text.replace(" ", ""))/4.7)/((self.endTime - self.startTime)/60) # loosely calculated by considering the average word to be 4.7 chars long
        
        self.running = False
        
    def __repr__(self):
        return self.__str__()
    
    def __str__(self):
        
        lines = [ # IN-GAME DISPLAY
            f"[{f' {round(time.time() - self.startTime)}s ':=^{self.width-2}}]",
            "",
            str(self.phrase)
        ] if self.running else ([ # MENU SCREEN
            f"{"~| the wonderful typing game |~": ^{self.width}}",
            "",
            str(self.phrase)
        ] + (([ # PREVIOUS SCORE
            "",
            f"{f"WPM: {round(self.wpm): >15}": ^{self.width}}",
            f"{f"ACCURACY: {round((1 - self.mistakes/len(self.phrase.text)) * 100): >9}%": ^{self.width}}",
            f"{f"TIME: {round(self.endTime - self.startTime): >13}s": ^{self.width}}"
        ] if self.phrase.expired else []) + [
            "",
            f"{f"[ {"ENTER TO RESET" if self.phrase.expired else "TYPE TO START"} ]": ^{self.width}}"
        ]))
        
        return "\n".join(lines)

game = Game()

## // RUNTIME //

def main(win):
    win.nodelay(True)
    key=""
    
    win.clear()
    win.addstr(str(game))
    
    while True:
        try:
            key = win.getkey()
            logger.error(key)
            if type(key) == str and len(key) == 1 and (key.isalpha() or key == " "):
                if not game.phrase.expired:
                    if not game.running:
                        game.start()
                    
                    if str(key) == game.phrase.text[game.phrase.index]:
                        game.phrase.inputted += " "
                    else:
                        game.mistakes += 1
                        game.phrase.inputted += "_" if key == " " else str(key)[0] # in case theres some weird keys with longer names
                    
                    if game.phrase.index == len(game.phrase.text)-1:
                        game.end()
                    else:
                        game.phrase.index += 1
                        
            elif key == "\n" and game.phrase.expired:
                game.phrase = Phrase(game, wordLength)
            if key == os.linesep:
                break
        except Exception as e:
            pass
                
        win.clear()
        win.addstr(str(game))

curses.wrapper(main)