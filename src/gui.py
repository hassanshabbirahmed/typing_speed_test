"""
GUI components for the Typing Speed Test application.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from pathlib import Path
from .game_logic import GameManager
from .high_scores import HighScores
from .settings import (
    WINDOW_SIZE, WINDOW_TITLE, WINDOW_BG,
    TITLE_FONT, TEXT_FONT, PRIMARY_COLOR, SECONDARY_COLOR
)
import time

class TypingSpeedGUI:
    """Main GUI class for the Typing Speed Test application."""
    
    def __init__(self, root: tk.Tk, word_list_file: Optional[Path] = None, scores_file: Optional[Path] = None):
        """Initialize the GUI."""
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.configure(bg=WINDOW_BG)

        word_list_path = word_list_file or Path("assets/wordlist.txt")
        scores_path = scores_file or Path("data/scores.json")

        self.game = GameManager(word_list_path)
        self.high_scores = HighScores(scores_path)
        self.current_text = ""
        self.typed_chars = 0
        self.timer_id = None

        # Initialize difficulty variable
        self.difficulty_var = tk.StringVar(value='medium')
        self.difficulty_var.trace_add('write', self._on_difficulty_change)

        self._setup_styles()
        self._create_widgets()
        self._setup_bindings()

    def _setup_styles(self) -> None:
        """Setup custom ttk styles for modern UI."""
        style = ttk.Style()

        # Modern button style
        style.configure('Modern.TButton',
                       font=('Segoe UI', 11, 'bold'),
                       padding=10,
                       relief='flat')

        # Accent button style (for Start button)
        style.configure('Accent.TButton',
                       font=('Segoe UI', 11, 'bold'),
                       padding=10,
                       relief='flat')

        # Radio button style
        style.configure('Modern.TRadiobutton',
                       font=('Segoe UI', 10),
                       background=WINDOW_BG,
                       foreground=PRIMARY_COLOR)

        # Label style
        style.configure('Modern.TLabel',
                       background=WINDOW_BG,
                       foreground=PRIMARY_COLOR,
                       font=TEXT_FONT)

        # Stats label style
        style.configure('Stats.TLabel',
                       background=SECONDARY_COLOR,
                       foreground='#0fa',
                       font=('Segoe UI', 16, 'bold'),
                       padding=15)

        # Frame style
        style.configure('Modern.TFrame',
                       background=WINDOW_BG)

        style.configure('Card.TFrame',
                       background=SECONDARY_COLOR,
                       relief='flat')

    def _create_widgets(self) -> None:
        """Create GUI widgets."""
        # Title with emoji
        self.title_label = ttk.Label(
            self.root,
            text="⌨️  Typing Speed Test",
            font=TITLE_FONT,
            background=WINDOW_BG,
            foreground=PRIMARY_COLOR
        )
        self.title_label.pack(pady=30)

        # Difficulty selection with modern styling
        difficulty_frame = ttk.Frame(self.root, style='Modern.TFrame')
        difficulty_frame.pack(pady=15)

        ttk.Label(
            difficulty_frame,
            text="Difficulty:",
            style='Modern.TLabel'
        ).pack(side=tk.LEFT, padx=10)

        for diff in ['easy', 'medium', 'hard']:
            ttk.Radiobutton(
                difficulty_frame,
                text=diff.capitalize(),
                variable=self.difficulty_var,
                value=diff,
                style='Modern.TRadiobutton'
            ).pack(side=tk.LEFT, padx=10)
        
        # Text display container with card styling
        text_container = ttk.Frame(self.root, style='Card.TFrame')
        text_container.pack(pady=20, padx=40, fill=tk.BOTH)

        self.text_display = tk.Text(
            text_container,
            height=4,
            width=60,
            font=('Segoe UI', 16),
            wrap=tk.WORD,
            state='disabled',
            bg=SECONDARY_COLOR,
            fg=PRIMARY_COLOR,
            relief='flat',
            padx=20,
            pady=20,
            insertbackground='#0fa',
            selectbackground='#0fa',
            selectforeground=SECONDARY_COLOR
        )
        self.text_display.pack(pady=15, padx=15)

        # Configure text tags with modern colors
        self.text_display.tag_configure('correct', foreground='#0fa')
        self.text_display.tag_configure('incorrect', foreground='#f06', font=('Segoe UI', 16, 'bold'))
        
        # Input field with modern styling
        input_container = ttk.Frame(self.root, style='Card.TFrame')
        input_container.pack(pady=10, padx=40, fill=tk.X)

        self.input_field = tk.Entry(
            input_container,
            width=60,
            font=('Segoe UI', 16),
            state='disabled',
            bg=SECONDARY_COLOR,
            fg=PRIMARY_COLOR,
            relief='flat',
            insertbackground='#0fa',
            selectbackground='#0fa',
            selectforeground=SECONDARY_COLOR
        )
        self.input_field.pack(pady=15, padx=15, ipady=8)

        # Timer label with modern styling
        self.timer_label = ttk.Label(
            self.root,
            text="⏱️ Time: 0s",
            font=('Segoe UI', 14),
            background=WINDOW_BG,
            foreground='#fa0'
        )
        self.timer_label.pack(pady=15)
        
        # Control buttons frame with modern styling
        button_frame = ttk.Frame(self.root, style='Modern.TFrame')
        button_frame.pack(pady=15)

        # Start button with accent styling
        self.start_button = ttk.Button(
            button_frame,
            text="▶ Start Test",
            command=self.start_game,
            style='Accent.TButton'
        )
        self.start_button.pack(side=tk.LEFT, padx=8)

        # Stop button
        self.stop_button = ttk.Button(
            button_frame,
            text="⏹ Stop",
            command=self.stop_game,
            state='disabled',
            style='Modern.TButton'
        )
        self.stop_button.pack(side=tk.LEFT, padx=8)

        # Reset button
        self.reset_button = ttk.Button(
            button_frame,
            text="↻ Reset",
            command=self.reset_game,
            state='disabled',
            style='Modern.TButton'
        )
        self.reset_button.pack(side=tk.LEFT, padx=8)
        
        # Stats frame with card styling
        stats_container = ttk.Frame(self.root, style='Card.TFrame')
        stats_container.pack(pady=15, padx=40, fill=tk.X)

        stats_frame = ttk.Frame(stats_container, style='Card.TFrame')
        stats_frame.pack(pady=10)

        self.wpm_label = ttk.Label(
            stats_frame,
            text="0 WPM",
            style='Stats.TLabel'
        )
        self.wpm_label.pack(side=tk.LEFT, padx=20)

        ttk.Label(
            stats_frame,
            text="|",
            background=SECONDARY_COLOR,
            foreground=PRIMARY_COLOR,
            font=('Segoe UI', 16)
        ).pack(side=tk.LEFT, padx=10)

        self.accuracy_label = ttk.Label(
            stats_frame,
            text="100% Accuracy",
            style='Stats.TLabel'
        )
        self.accuracy_label.pack(side=tk.LEFT, padx=20)
    
    def _setup_bindings(self) -> None:
        """Setup keyboard bindings."""
        self.input_field.bind('<KeyRelease>', self.check_progress)
    
    def start_game(self) -> None:
        """Start a new typing test."""
        self.game.start_game(self.difficulty_var.get())
        self.current_text = self.game.current_text
        self.text_display.configure(state='normal')
        self.text_display.delete('1.0', tk.END)
        self.text_display.insert('1.0', self.current_text)
        self.text_display.configure(state='disabled')
        self.input_field.configure(state='normal')
        self.input_field.delete(0, tk.END)
        self.start_button.configure(state='disabled')
        self.stop_button.configure(state='normal')
        self.reset_button.configure(state='normal')
        self._update_timer()
        
    def stop_game(self) -> None:
        """Stop the current typing test."""
        if not self.game.start_time:
            return
            
        if messagebox.askyesno("Confirm Stop", "Are you sure you want to stop the test?"):
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
                self.timer_id = None
            self.end_test()
            
    def end_test(self) -> None:
        """End the typing test."""
        if not self.game.start_time:
            return
            
        results = self.game.calculate_results(self.input_field.get())
        self.high_scores.add_score(
            results['wpm'],
            results['accuracy'],
            self.game.difficulty
        )
        
        self.input_field.configure(state='disabled')
        self.start_button.configure(state='normal')
        self.stop_button.configure(state='disabled')
        self.reset_button.configure(state='disabled')
        
        messagebox.showinfo(
            "Test Complete",
            f"WPM: {results['wpm']}\n"
            f"Accuracy: {results['accuracy']}%\n"
            f"Time: {results['time']} seconds"
        )

    def reset_game(self) -> None:
        """Reset the game state."""
        self.game.reset()
        self.current_text = ""
        self.typed_chars = 0
        
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
            
        self.text_display.configure(state='normal')
        self.text_display.delete('1.0', tk.END)
        self.text_display.configure(state='disabled')
        self.input_field.configure(state='disabled')
        self.input_field.delete(0, tk.END)
        self.start_button.configure(state='normal')
        self.stop_button.configure(state='disabled')
        self.reset_button.configure(state='disabled')
        self.timer_label.configure(text="⏱️ Time: 0s")
        self.wpm_label.configure(text="0 WPM")
        self.accuracy_label.configure(text="100% Accuracy")
    
    def check_progress(self, event: Optional[tk.Event] = None) -> None:
        """Check typing progress."""
        if not self.game.start_time:
            return
            
        typed_text = self.input_field.get()
        self.typed_chars = len(typed_text)
        
        # Update text display colors
        self.text_display.configure(state='normal')
        self.text_display.delete('1.0', tk.END)
        self.text_display.insert('1.0', self.current_text)
        
        # Color the text based on correctness
        for i, (typed_char, correct_char) in enumerate(
            zip(typed_text, self.current_text[:len(typed_text)])
        ):
            tag = 'correct' if typed_char == correct_char else 'incorrect'
            self.text_display.tag_add(tag, f'1.{i}', f'1.{i+1}')
        
        self.text_display.configure(state='disabled')
        
        # Update stats
        results = self.game.calculate_results(typed_text)
        self.wpm_label.configure(text=f"{results['wpm']} WPM")
        self.accuracy_label.configure(text=f"{results['accuracy']}% Accuracy")
        
        # Check if test is complete
        if len(typed_text) >= len(self.current_text) or self.game.is_time_up():
            self.end_test()
    
    def _on_difficulty_change(self, *args) -> None:
        """Handle difficulty change."""
        difficulty = self.difficulty_var.get()
        self.game.set_difficulty(difficulty)
    
    def _update_timer(self) -> None:
        """Update the timer display."""
        if not self.game.start_time:
            return

        elapsed = int(time.time() - self.game.start_time)
        self.timer_label.configure(text=f"⏱️ Time: {elapsed}s")
        
        if not self.game.is_time_up():
            self.timer_id = self.root.after(100, self._update_timer)
        else:
            self.end_test()
            
    def destroy(self) -> None:
        """Clean up resources."""
        if hasattr(self, 'root'):
            self.root.destroy()
