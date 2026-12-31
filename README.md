# Text-Slider
A slim integer slider widget for [Textual](https://github.com/Textualize/textual)  — one row of height, keyboard and mouse driven, fully themeable.

Written from scratch for [Chadley](https://github.com/Graf-Fiker/chadley) (TUI front-end for self-hosted Memos). No third-party code, no licensing concerns.


<img width="800" height="450" alt="2026-12-3015-33-06-ezgif com-video-to-gif-converter" src="https://github.com/user-attachments/assets/2d496078-4618-40b3-b677-861fe5af525c" />




# Why i made it?

It's simple, Textual has no default Slider widget and the one i saw people using was GPL.
So i thought i try to make one myself with the goal to make it similar but clean code so everyone
can use it for free with the MIT license.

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
