from typing import List, Literal, Optional, Tuple, Dict
import random

SOSMode = Literal['simple', 'general']
Moves = Literal['S', 'O']
OppType = Literal['human', 'computer']


DIRECTIONS = [
    (-1, 0),
    (-1, 1),  
    (0, 1),   
    (1, 1),   
    (1, 0),  
    (1, -1),  
    (0, -1),  
    (-1, -1)  
]


class SOSGames:
    def __init__(
        self,
        size: int = 3,
        mode: SOSMode = 'simple',
        red_player: OppType = 'human',
        blue_player: OppType = 'human'
    ) -> None:
        self._val_size(size)
        if mode not in ('simple', 'general'):
            raise ValueError("mode must be 'simple' or 'general'")

        self.size = size
        self._mode: SOSMode = mode

        self.player_type: Dict[str, OppType] = {
            'Red': red_player,
            'Blue': blue_player
        }

        self.my_player: Literal['Red', 'Blue'] = 'Blue'
        self.board: List[List[str]] = [[" " for _ in range(size)] for _ in range(size)]
        self.history: List[Tuple[str, int, int, str, int]] = []
        self.game_over: bool = False
        self.winner: Optional[Literal['Red', 'Blue', 'Draw']] = None
        self.scores: Dict[str, int] = {'Red': 0, 'Blue': 0}

    def mode(self) -> SOSMode:
        return self._mode

    def ret_game(self) -> Dict:
        return {
            "size": self.size,
            "mode": self._mode,
            "my_player": self.my_player,
            "board": [row[:] for row in self.board],
            "history": list(self.history),
            "scores": dict(self.scores),
            "winner": self.winner,
            "game_over": self.game_over,
            "player_type": dict(self.player_type),
        }

    def new_game(
        self,
        size: Optional[int] = None,
        mode: Optional[SOSMode] = None,
        red_player: Optional[OppType] = None,
        blue_player: Optional[OppType] = None
    ) -> None:
        if size is not None:
            self._val_size(size)
            self.size = size

        if mode is not None:
            if mode not in ('simple', 'general'):
                raise ValueError("mode must be 'simple' or 'general'")
            self._mode = mode

        if red_player is not None:
            self.player_type['Red'] = red_player
        if blue_player is not None:
            self.player_type['Blue'] = blue_player

        self.board = [[" " for _ in range(self.size)] for _ in range(self.size)]
        self.my_player = 'Blue'
        self.history.clear()
        self.game_over = False
        self.winner = None
        self.scores = {'Red': 0, 'Blue': 0}


    def place(self, r: int, c: int, letter: Moves) -> int:

        if self.game_over:
            raise RuntimeError("Game is Over")

        rr, cc = r - 1, c - 1
        if not (0 <= rr < self.size and 0 <= cc < self.size):
            raise ValueError("Not In Play.")

        letter_str = (str(letter).strip().upper() if letter is not None else "")
        if letter_str not in ("S", "O"):
            raise ValueError("Move Must Be 'S' or 'O'.")
        if self.board[rr][cc] != " ":
            raise ValueError("Cell Taken Already.")

        
        self.board[rr][cc] = letter_str

        
        points = self._point_made(rr, cc, letter_str)
        if points > 0:
            self.scores[self.my_player] += points

        self.history.append((self.my_player, r, c, letter_str, points))

        
        self._post_move(points)
        return points

    def board_full(self) -> bool:
        return all(cell != " " for row in self.board for cell in row)


    def _val_size(self, size: int) -> None:
        if not isinstance(size, int):
            raise TypeError("Size must be integer")
        if not (3 <= size <= 10):
            raise ValueError("Size must be between 3 and 10")

    def _next_play(self) -> None:
        self.my_player = 'Red' if self.my_player == 'Blue' else 'Blue'

    def _in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.size and 0 <= c < self.size

    def _post_move(self, points: int) -> None:

        if self._mode == 'simple':
            if points > 0:
                self.game_over = True
                self.winner = self.my_player
                return
            if self.board_full():
                self.game_over = True
                self.winner = 'Draw'
                return
            
            self._next_play()
        else: 
            if points == 0:
                self._next_play()

            if self.board_full():
                self.game_over = True
                r_score = self.scores['Red']
                b_score = self.scores['Blue']
                if r_score > b_score:
                    self.winner = 'Red'
                elif b_score > r_score:
                    self.winner = 'Blue'
                else:
                    self.winner = 'Draw'

    def _point_made(self, r: int, c: int, placed: str) -> int:

        total = 0
        if placed == 'O':
            for dr, dc in DIRECTIONS:
                r1, c1 = r - dr, c - dc
                r2, c2 = r + dr, c + dc
                if self._in_bounds(r1, c1) and self._in_bounds(r2, c2):
                    if self.board[r1][c1] == 'S' and self.board[r2][c2] == 'S':
                        total += 1
        else: 
            for dr, dc in DIRECTIONS:
                
                r1, c1 = r + dr, c + dc
                r2, c2 = r + 2 * dr, c + 2 * dc
                if self._in_bounds(r1, c1) and self._in_bounds(r2, c2):
                    if self.board[r1][c1] == 'O' and self.board[r2][c2] == 'S':
                        total += 1

                
                r1b, c1b = r - dr, c - dc
                r2b, c2b = r - 2 * dr, c - 2 * dc
                if self._in_bounds(r1b, c1b) and self._in_bounds(r2b, c2b):
                    if self.board[r1b][c1b] == 'O' and self.board[r2b][c2b] == 'S':
                        total += 1

        return total


    def _empty_cells(self) -> List[Tuple[int, int]]:
        return [
            (r, c)
            for r in range(self.size)
            for c in range(self.size)
            if self.board[r][c] == " "
        ]

    def _simulate_points(self, r: int, c: int, letter: str) -> int:
        self.board[r][c] = letter
        pts = self._point_made(r, c, letter)
        self.board[r][c] = " "
        return pts

    def choose_computer_move(self) -> Optional[Tuple[int, int, str]]:

        if self.game_over:
            return None

        empties = self._empty_cells()
        if not empties:
            return None

        best_score = -1
        best_moves: List[Tuple[int, int, str]] = []

        for r, c in empties:
            for letter in ("S", "O"):
                pts = self._simulate_points(r, c, letter)
                if pts > best_score:
                    best_score = pts
                    best_moves = [(r, c, letter)]
                elif pts == best_score:
                    best_moves.append((r, c, letter))

        if best_score <= 0:
            
            r, c = random.choice(empties)
            letter = random.choice(("S", "O"))
            return (r, c, letter)

        return random.choice(best_moves)

    def computer_move(self) -> Optional[int]:
       
        move = self.choose_computer_move()
        if move is None:
            return None
        r, c, letter = move
        return self.place(r + 1, c + 1, letter)

    def save_to_file(self, filename: str) -> None:
        """Save the current game to a replay file."""
        st = self.ret_game()
        size = st["size"]
        mode = st["mode"]
        red_type = st.get("player_type", {}).get("Red", "human")
        blue_type = st.get("player_type", {}).get("Blue", "human")

        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"{size} {mode}\n")
            f.write(f"{red_type} {blue_type}\n")

            for (player, r, c, letter, points) in st["history"]:
                f.write(f"{player} {r} {c} {letter} {points}\n")

    @classmethod
    def load_from_file(cls, filename: str) -> "SOSGames":
        """Load a game from a replay file."""
        from SOSGame import SimpleGame, GeneralGame 

        with open(filename, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]

        if len(lines) < 2:
            raise ValueError("Replay file is too short / invalid")

        size_str, mode_str = lines[0].split()
        size = int(size_str)
        mode_str = mode_str.lower()
        red_type, blue_type = lines[1].split()

        if mode_str == "simple":
            game: SOSGames = SimpleGame(size=size,
                                        red_player=red_type,
                                        blue_player=blue_type)
        elif mode_str == "general":
            game = GeneralGame(size=size,
                               red_player=red_type,
                               blue_player=blue_type)
        else:
            raise ValueError(f"Unknown mode in replay file: {mode_str}")

        for move_line in lines[2:]:
            parts = move_line.split()
            if len(parts) < 5:
                continue
            player_str, r_str, c_str, letter_str, pts_str = parts[:5]
            r = int(r_str)
            c = int(c_str)
            letter = letter_str.upper()
            game.place(r, c, letter)

        return game



class SimpleGame(SOSGames):
    def __init__(
        self,
        size: int = 3,
        red_player: OppType = 'human',
        blue_player: OppType = 'human'
    ) -> None:
        super().__init__(size=size, mode='simple',
                         red_player=red_player, blue_player=blue_player)


class GeneralGame(SOSGames):
    def __init__(
        self,
        size: int = 3,
        red_player: OppType = 'human',
        blue_player: OppType = 'human'
    ) -> None:
        super().__init__(size=size, mode='general',
                         red_player=red_player, blue_player=blue_player)
