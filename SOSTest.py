import unittest

from SOSGame import SOSGames, SimpleGame, GeneralGame


class SOSUnitTest(unittest.TestCase):

    def test_simple_game(self):
        g = SimpleGame(3)
        
        g.place(1, 1, 'S')  
        g.place(2, 1, 'S')  
        g.place(1, 2, 'O')  
        g.place(2, 2, 'O')  
        point = g.place(1, 3, 'S')  
        self.assertEqual(point, 1)
        st = g.ret_game()
        self.assertTrue(st['game_over'])
        self.assertEqual(st['winner'], 'Blue')

    def test_board_size(self):
        for n in (3, 6, 10):
            brd = SOSGames(size=n, mode='simple')
            st = brd.ret_game()
            self.assertEqual(st['size'], n)
            self.assertEqual(len(st['board']), n)
            self.assertEqual(len(st['board'][0]), n)

    def test_board_size_range(self):
        with self.assertRaises(ValueError):
            SOSGames(size=2, mode='simple')
        with self.assertRaises(ValueError):
            SOSGames(size=11, mode='general')

    def test_mode(self):
        self.assertEqual(SOSGames(size=3, mode='simple').ret_game()['mode'], 'simple')
        self.assertEqual(SOSGames(size=3, mode='general').ret_game()['mode'], 'general')
        with self.assertRaises(ValueError):
            SOSGames(size=3, mode='Arcade') 

    def test_new_game(self):
        brd = SOSGames(size=5, mode='simple')
        brd.place(1, 1, 'S')
        brd.new_game(size=6, mode='general')
        st = brd.ret_game()
        self.assertEqual(st['size'], 6)
        self.assertEqual(st['mode'], 'general')
        self.assertEqual(st['my_player'], 'Blue')
        self.assertEqual(len(st['history']), 0)
        for row in st['board']:
            self.assertTrue(all(cell == ' ' for cell in row))

    def test_simple_move(self):
        brd = SOSGames(size=3, mode='simple')
        self.assertEqual(brd.ret_game()['my_player'], 'Blue')
        brd.place(1, 1, 'S')
        st = brd.ret_game()
        self.assertEqual(st['board'][0][0], 'S')
        self.assertEqual(st['my_player'], 'Red')
        brd.place(1, 2, 'O')
        st = brd.ret_game()
        self.assertEqual(st['board'][0][1], 'O')
        self.assertEqual(st['my_player'], 'Blue')

    def test_simple_move_validation(self):
        brd = SOSGames(size=3, mode='simple')
        with self.assertRaises(ValueError):
            brd.place(0, 1, 'S')
        with self.assertRaises(ValueError):
            brd.place(4, 1, 'S')
        with self.assertRaises(ValueError):
            brd.place(1, 1, 'A')
        brd.place(1, 1, 'S')
        with self.assertRaises(ValueError):
            brd.place(1, 1, 'O')

    def test_general_move(self):
        brd = SOSGames(size=3, mode='general')
        self.assertEqual(brd.ret_game()['my_player'], 'Blue')
        brd.place(2, 2, 'S')  
        st = brd.ret_game()
        self.assertEqual(st['board'][1][1], 'S')
        self.assertEqual(st['my_player'], 'Red')
        brd.place(3, 3, 'O')  
        st = brd.ret_game()
        self.assertEqual(st['board'][2][2], 'O')
        self.assertEqual(st['my_player'], 'Blue')

    def test_board_full(self):
        brd = SOSGames(size=3, mode='simple')
        self.assertFalse(brd.board_full())
        
        moves = [
            (1, 1, 'S'), (1, 2, 'O'), (1, 3, 'S'),
            (2, 1, 'S'), (2, 2, 'O'), (2, 3, 'S'),
            (3, 1, 'O'), (3, 2, 'S'), (3, 3, 'O')
        ]
        for r, c, ch in moves[:-1]:
            brd.place(r, c, ch)
            self.assertFalse(brd.board_full())
        r_last, c_last, ch_last = moves[-1]
        brd.place(r_last, c_last, ch_last)
        self.assertTrue(brd.board_full())








