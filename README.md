# TempoSlider
A slim integer slider widget for Textual — one row of height, keyboard and mouse driven, fully themeable.

Written from scratch for Chadley (TUI front-end for self-hosted Memos). No third-party code, no licensing concerns.


# Why i made this widget

It's simple, Textual has no Slider as a widget and i just made one that is free to use 
and modify so everyone who use Textual can adapt it.

# Installation

Copy tempo_slider.py into your project. That's it.

## Usage

``` from tempo_slider import TempoSlider

def compose(self) -> ComposeResult:
    yield Static("Scroll speed")
    yield TempoSlider(min_value=1, max_value=5, value=3, id="speed")

@on(TempoSlider.Changed, "#speed")
def speed_changed(self, event: TempoSlider.Changed) -> None:
    self.notify(f"Speed: {event.value}")

```

# License

MIT. The widget was written from scratch.
