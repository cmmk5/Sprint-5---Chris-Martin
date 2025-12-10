from SOSGame import SimpleGame
from SOSGUI import SOSGUIs
import sys
import unittest
import SOSTest


if __name__ == "__main__":
    if "--test" in sys.argv:
        unittest.main(SOSTest, argv=['ignored'], verbosity=2, exit=False)
    else:
        game = SimpleGame(4)  
        gui = SOSGUIs(game)
        gui.run()
