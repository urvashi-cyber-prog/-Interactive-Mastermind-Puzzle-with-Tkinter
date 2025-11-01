import random
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

ATTEMPTS = 10
CODE_LENGTH = 4

class MastermindApp(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=12)
        self.master = master
        self.master.title("Mastermind")
        self.master.configure(bg="#eaf6f6")
        self.style = ttk.Style(self.master)
        self.style.theme_use("default")

        # fonts
        self.title_font = ("Segoe UI", 20, "bold")
        self.text_font = ("Consolas", 11)
        self.small_font = ("Segoe UI", 10)

        self.secret = []
        self.attempts_left = ATTEMPTS

        self._build_ui()
        self.start_new_game()
        self.center_window(480, 520)

    def _build_ui(self):
        # Title
        title = ttk.Label(self, text="Mastermind", font=self.title_font, background="#eaf6f6", foreground="#00695c")
        title.pack(pady=(6, 8))

        # Instructions
        instr = ("Guess the 4-digit code (digits 0-9).\n"
                 "Green = correct position. Yellow = correct digit, wrong position.")
        ttk.Label(self, text=instr, font=self.small_font, background="#eaf6f6").pack(pady=(0, 8))

        # Entry + buttons
        entry_frame = ttk.Frame(self)
        entry_frame.pack(pady=6)

        self.guess_var = tk.StringVar()
        vcmd = (self.register(self._validate_entry), "%P")
        self.entry = ttk.Entry(entry_frame, textvariable=self.guess_var, font=("Segoe UI", 16), justify="center", width=8, validate="key", validatecommand=vcmd)
        self.entry.grid(row=0, column=0, padx=6)
        self.entry.bind("<Return>", lambda e=None: self.submit_guess())

        submit_btn = ttk.Button(entry_frame, text="Submit", command=self.submit_guess)
        submit_btn.grid(row=0, column=1, padx=6)

        new_btn = ttk.Button(entry_frame, text="New Game", command=self.start_new_game)
        new_btn.grid(row=0, column=2, padx=6)

        # Status
        self.status = ttk.Label(self, text="Click New Game to start.", font=self.small_font, background="#eaf6f6")
        self.status.pack(pady=8)

        # Feedback box (readonly Text with tags)
        self.feedback = tk.Text(self, height=12, width=48, font=self.text_font, bg="#fcfffc", state="disabled", wrap="word", relief="solid", bd=1)
        self.feedback.pack(pady=6)
        self.feedback.tag_configure("green", foreground="#1b5e20", font=self.text_font + ("bold",))
        self.feedback.tag_configure("orange", foreground="#ef6c00")
        self.feedback.tag_configure("muted", foreground="#37474f")

        self.pack(fill="both", expand=True)

    def _validate_entry(self, proposed: str) -> bool:
        # Allow empty (for deletion), otherwise only digits and up to CODE_LENGTH
        return proposed == "" or (proposed.isdigit() and len(proposed) <= CODE_LENGTH)

    def center_window(self, w, h):
        self.master.update_idletasks()
        sw = self.master.winfo_screenwidth()
        sh = self.master.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.master.geometry(f"{w}x{h}+{x}+{y}")

    def generate_code(self):
        # digits may repeat as original behavior
        return [random.randint(0, 9) for _ in range(CODE_LENGTH)]

    def start_new_game(self):
        self.secret = self.generate_code()
        self.attempts_left = ATTEMPTS
        self._set_status(f"Game started! Attempts: {self.attempts_left}", fg="#0288d1")
        self._clear_feedback()
        self.guess_var.set("")
        self.entry.focus()
        #debug: print("Secret:", "".join(map(str, self.secret)))  # Uncomment to debug

    def submit_guess(self):
        guess_input = self.guess_var.get().strip()
        if len(guess_input) != CODE_LENGTH or not guess_input.isdigit():
            messagebox.showwarning("Invalid Input", f"Enter exactly {CODE_LENGTH} digits (0–9).")
            return

        guess = [int(d) for d in guess_input]
        correct_pos, correct_digit = self.check_guess(self.secret, guess)
        self._append_feedback(guess_input, correct_pos, correct_digit)

        self.attempts_left -= 1
        self.guess_var.set("")
        self.entry.focus()

        if correct_pos == CODE_LENGTH:
            self._set_status("🎉 You cracked the code! Start a new game.", fg="#2e7d32")
            messagebox.showinfo("Congratulations!", f"You cracked the code! 🎉\nThe secret was: {''.join(map(str, self.secret))}")
        elif self.attempts_left <= 0:
            self._set_status("❌ Game Over! Start a new game.", fg="#c62828")
            messagebox.showerror("Game Over", f"No attempts left! 😢\nThe code was: {''.join(map(str, self.secret))}")
        else:
            self._set_status(f"Attempts left: {self.attempts_left}", fg="#ef6c00")

    def check_guess(self, secret, guess):
        correct_pos = 0
        correct_digit = 0
        secret_copy = secret.copy()

        # First pass: correct positions
        for i in range(CODE_LENGTH):
            if guess[i] == secret[i]:
                correct_pos += 1
                secret_copy[i] = None  # mark used

        # Second pass: correct digits but wrong positions
        for i in range(CODE_LENGTH):
            if guess[i] != secret[i] and guess[i] in secret_copy:
                correct_digit += 1
                secret_copy[secret_copy.index(guess[i])] = None

        return correct_pos, correct_digit

    def _append_feedback(self, guess_str, correct_pos, correct_digit):
        self.feedback.config(state="normal")
        line = f"Guess: {guess_str}  →  "
        self.feedback.insert("end", line, ("muted",))
        # colored counts
        self.feedback.insert("end", f"🟩 {correct_pos} ", ("green",))
        self.feedback.insert("end", f"🟨 {correct_digit}\n", ("orange",))
        self.feedback.see("end")
        self.feedback.config(state="disabled")

    def _clear_feedback(self):
        self.feedback.config(state="normal")
        self.feedback.delete("1.0", "end")
        self.feedback.config(state="disabled")

    def _set_status(self, text, fg="#000"):
        self.status.configure(text=text, foreground=fg)

if __name__ == "__main__":
    root = tk.Tk()
    app = MastermindApp(root)
    root.mainloop()
