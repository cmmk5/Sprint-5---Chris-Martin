import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import List



from SOSGame import SOSGames, SimpleGame, GeneralGame


class SOSGUIs:
    def __init__(self, game: SOSGames):
        self.game = game
        self.root = tk.Tk()
        self.root.title("SOS GAME")

        
        controls = ttk.Frame(self.root, padding=10)
        controls.grid(row=0, column=0, sticky="ew")
        controls.columnconfigure(10, weight=1)

        
        ttk.Label(controls, text="Board size:").grid(row=0, column=0, sticky="w")
        self.size_var = tk.IntVar(value=self.game.size)
        ttk.Spinbox(
            controls,
            from_=3,
            to=10,
            textvariable=self.size_var,
            width=5
        ).grid(row=0, column=1, padx=(5, 15))

        
        ttk.Label(controls, text="Mode:").grid(row=0, column=2, sticky="w")
        init_mode_str = "Simple" if self.game.mode() == "simple" else "General"
        self.mode_var = tk.StringVar(value=init_mode_str)
        ttk.Combobox(
            controls,
            state="readonly",
            values=["Simple", "General"],
            textvariable=self.mode_var,
            width=10
        ).grid(row=0, column=3, padx=(5, 15))

      
        ttk.Label(controls, text="Move:").grid(row=0, column=4, sticky="w")
        self.moves_var = tk.StringVar(value="S")
        ttk.Radiobutton(controls, text="S", value="S",
                        variable=self.moves_var).grid(row=0, column=5, sticky="w")
        ttk.Radiobutton(controls, text="O", value="O",
                        variable=self.moves_var).grid(row=0, column=6, sticky="w")

        
        ttk.Label(controls, text="Red:").grid(row=1, column=0, sticky="w", pady=(5, 0))
        red_type = self.game.ret_game()["player_type"]["Red"]
        self.red_player_var = tk.StringVar(
            value="Human" if red_type == "human" else "Computer"
        )
        ttk.Combobox(
            controls,
            state="readonly",
            values=["Human", "Computer"],
            textvariable=self.red_player_var,
            width=10
        ).grid(row=1, column=1, padx=(5, 15), pady=(5, 0))

        ttk.Label(controls, text="Blue:").grid(row=1, column=2, sticky="w", pady=(5, 0))
        blue_type = self.game.ret_game()["player_type"]["Blue"]
        self.blue_player_var = tk.StringVar(
            value="Human" if blue_type == "human" else "Computer"
        )
        ttk.Combobox(
            controls,
            state="readonly",
            values=["Human", "Computer"],
            textvariable=self.blue_player_var,
            width=10
        ).grid(row=1, column=3, padx=(5, 15), pady=(5, 0))

        
        self.turn_label = ttk.Label(controls, text=self._turn_text())
        self.turn_label.grid(row=0, column=7, padx=(20, 10), sticky="w")

       
        ttk.Button(controls, text="New Game",
                   command=self.new_game).grid(row=0, column=8, padx=(10, 0))
        ttk.Button(controls, text="Save Game",
                   command=self.save_game).grid(row=1, column=7, padx=(10, 5), pady=(5, 0))
        ttk.Button(controls, text="Replay from File",
                   command=self.replay_game).grid(row=1, column=8, padx=(5, 0), pady=(5, 0))

      
        self.board_frame = ttk.Frame(self.root, padding=10)
        self.board_frame.grid(row=1, column=0)
        self.btns: List[List[tk.Button]] = []
        self._build_board()

    
        footer = ttk.Frame(self.root, padding=(10, 0, 10, 10))
        footer.grid(row=2, column=0, sticky="ew")
        ttk.Label(
            footer,
            text="Simple: First SOS wins.  General: Most SOSs wins."
        ).grid(row=0, column=0, sticky="w")

        self._play_computer_turns()

   

    def _turn_text(self) -> str:
        st = self.game.ret_game()
        return (
            f"Mode: {st['mode'].capitalize()} | "
            f"Current Turn: {st['my_player']} | "
            f"Score R:{st['scores']['Red']} B:{st['scores']['Blue']}"
        )

    def _build_board(self) -> None:
     
        for w in self.board_frame.winfo_children():
            w.destroy()
        self.btns = []

        st = self.game.ret_game()
        n, board = st["size"], st["board"]

        for r in range(n):
            row: List[tk.Button] = []
            for c in range(n):
                txt = board[r][c] if board[r][c] != " " else ""
                b = tk.Button(
                    self.board_frame,
                    text=txt,
                    font=("Arial", 22),
                    width=4,
                    height=2,
                    command=lambda rr=r, cc=c: self.on_cell_click(rr, cc)
                )
                b.grid(row=r, column=c, padx=4, pady=4)
                if board[r][c] != " " or self.game.game_over:
                    b.config(state="disabled")
                row.append(b)
            self.btns.append(row)

    def _play_computer_turns(self) -> None:

        while not self.game.game_over and \
                self.game.ret_game()["player_type"][self.game.my_player] == 'computer':
            points = self.game.computer_move()
            self._build_board()
            self.turn_label.config(text=self._turn_text())

            if self.game.mode() == 'general' and points is not None and points > 0:
                last = self.game.history[-1]
                messagebox.showinfo(
                    "Score",
                    f"{last[0]} scored {last[4]}!",
                    parent=self.root
                )

            if self.game.game_over:
                messagebox.showinfo(
                    "Game Over",
                    f"Winner: {self.game.winner}",
                    parent=self.root
                )
                break


    def on_cell_click(self, rr: int, cc: int) -> None:
      
        st = self.game.ret_game()
        if st["player_type"][st["my_player"]] == 'computer':
            messagebox.showinfo(
                "Computer Turn",
                "It's the computer's turn.",
                parent=self.root
            )
            return

        if self.game.game_over:
            messagebox.showinfo(
                "Game Over",
                f"Winner: {self.game.winner}",
                parent=self.root
            )
            return

        letter = (self.moves_var.get() or "").strip().upper()
        if letter not in ("S", "O"):
            messagebox.showwarning(
                "Pick a Letter",
                "Select S or O.",
                parent=self.root
            )
            return

        try:
            points = self.game.place(rr + 1, cc + 1, letter)
        except ValueError as e:
            messagebox.showwarning("Invalid Move", str(e), parent=self.root)
            return
        except RuntimeError as e:
            messagebox.showinfo("Game Over", str(e), parent=self.root)
            return

        
        self._build_board()
        self.turn_label.config(text=self._turn_text())

        if self.game.mode() == 'general' and points > 0:
            last = self.game.history[-1]
            messagebox.showinfo(
                "Score",
                f"{last[0]} scored {last[4]}!",
                parent=self.root
            )

        if self.game.game_over:
            messagebox.showinfo(
                "Game Over",
                f"Winner: {self.game.winner}",
                parent=self.root
            )
            return

      
        self._play_computer_turns()

    def new_game(self) -> None:
        size = int(self.size_var.get())
        mode_str = (self.mode_var.get() or "").strip().lower()

        red_type = 'computer' if self.red_player_var.get().lower().startswith('comp') else 'human'
        blue_type = 'computer' if self.blue_player_var.get().lower().startswith('comp') else 'human'

        if mode_str == 'simple':
            self.game = SimpleGame(
                size=size,
                red_player=red_type,
                blue_player=blue_type
            )
        else:
            self.game = GeneralGame(
                size=size,
                red_player=red_type,
                blue_player=blue_type
            )

        self.moves_var.set("S")
        self.turn_label.config(text=self._turn_text())
        self._build_board()

       
        self._play_computer_turns()

    def run(self) -> None:
        self.root.mainloop()

    def save_game(self) -> None:
        """Ask user for a filename and save the current game."""
        if not self.game.history:
            messagebox.showinfo(
                "Save Game",
                "No moves have been played yet.",
                parent=self.root
            )
            return

        filename = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save SOS Game",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not filename:
            return 

        try:
            self.game.save_to_file(filename)
            messagebox.showinfo("Save Game", "Game saved successfully.", parent=self.root)
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save game:\n{e}", parent=self.root)

    def replay_game(self) -> None:
        """Ask user for a filename and load a replayed game."""
        filename = filedialog.askopenfilename(
            parent=self.root,
            title="Open SOS Replay File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not filename:
            return 

        try:
            from SOSGame import SOSGames  
            loaded_game = SOSGames.load_from_file(filename)
        except Exception as e:
            messagebox.showerror("Replay Error", f"Could not load replay:\n{e}", parent=self.root)
            return

        self.game = loaded_game

        st = self.game.ret_game()
        self.size_var.set(st["size"])
        self.mode_var.set("Simple" if st["mode"] == "simple" else "General")

        if "player_type" in st:
            red_type = st["player_type"].get("Red", "human")
            blue_type = st["player_type"].get("Blue", "human")
            self.red_player_var.set("Computer" if red_type == "computer" else "Human")
            self.blue_player_var.set("Computer" if blue_type == "computer" else "Human")

        self._build_board()
        self.turn_label.config(text=self._turn_text())

        if self.game.game_over:
            messagebox.showinfo(
                "Game Over (Replay)",
                f"Winner: {self.game.winner}",
                parent=self.root
            )
