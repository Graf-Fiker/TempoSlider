"""tempo_slider.py — Chadley · custom mini slider for integer values.

Written from scratch (no third-party code, no licensing concerns):
a slim one-row widget with a thin track and a chunky handle. Controls:

  - Left / Right arrows : decrease / increase value by 1 (BINDINGS)
  - Home / End          : jump to minimum / maximum
  - Click on the track  : set the value at the clicked position
  - Mouse drag           : drag the handle (mouse capture)
  - Mouse wheel          : decrease / increase value by 1

Every real change posts `TempoSlider.Changed(value)` — same message
role as the old +/− button clicks, minus the clicking.

Styles live in the project stylesheet (`TempoSlider` + component
classes) — no DEFAULT_CSS here, by project convention.
"""

from __future__ import annotations

from rich.console import RenderableType
from rich.text import Text
from textual import events
from textual.binding import Binding
from textual.geometry import clamp
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget


class TempoSlider(Widget, can_focus=True):
    ALLOW_SELECT = False
    """Integer slider (min..max) with keyboard and mouse support."""

    # 3-cell-wide handle (▐█▌) — the handle width feeds into the
    # position math: the handle stays FULLY visible even at the far
    # right (otherwise it gets clipped at the edge).
    HANDLE = "▐█▌"
    HANDLE_WIDTH = 3

    COMPONENT_CLASSES = {
        "tempo-slider--track",
        "tempo-slider--handle",
    }

    BINDINGS = [
        Binding("left", "decrease", "Decrease", show=False),
        Binding("right", "increase", "Increase", show=False),
        Binding("home", "to_min", "Minimum", show=False),
        Binding("end", "to_max", "Maximum", show=False),
    ]

    # init=False: the initial value from __init__ posts no message.
    value: reactive[int] = reactive(0, init=False)

    class Changed(Message):
        """Value changed (keyboard, click, drag or wheel)."""

        def __init__(self, slider: "TempoSlider", value: int) -> None:
            super().__init__()
            self.slider = slider
            self.value = value

        @property
        def control(self) -> "TempoSlider":
            return self.slider

    def __init__(self, min_value: int = 1, max_value: int = 5,
                 value: int = 1, **kwargs) -> None:
        super().__init__(**kwargs)
        if max_value < min_value:
            raise ValueError("max_value must not be smaller than min_value")
        self.min_value = min_value
        self.max_value = max_value
        self.value = clamp(value, min_value, max_value)
        # KEYBOARD-ONLY FOCUS STYLING: the focus tint hangs on the
        # '-tasten-fokus' class instead of :focus. A mouse click still
        # grabs focus (needed for dragging) but never tints the slider.
        self._focus_via_mouse = False

    # ---------------------------------------------------------- Value logic

    def _set_value(self, new: int) -> None:
        """Set the value and post a message ONLY on a real change."""
        new = clamp(new, self.min_value, self.max_value)
        if new == self.value:
            return
        self.value = new
        self.post_message(self.Changed(self, new))

    def watch_value(self) -> None:
        self.refresh()

    # ---------------------------------------------------------- Actions

    def action_decrease(self) -> None:
        self._set_value(self.value - 1)

    def action_increase(self) -> None:
        self._set_value(self.value + 1)

    def action_to_min(self) -> None:
        self._set_value(self.min_value)

    def action_to_max(self) -> None:
        self._set_value(self.max_value)

    # ---------------------------------------------------------- Mouse

    def _value_from_x(self, x: float) -> int:
        """Widget column -> nearest value (track without padding).

        The handle is HANDLE_WIDTH cells wide -> the distance it can
        travel is width - HANDLE_WIDTH (not width - 1).
        """
        width = self.content_size.width
        span = self.max_value - self.min_value
        travel = width - self.HANDLE_WIDTH
        if travel <= 0 or span <= 0:
            return self.value
        fraction = clamp(x / travel, 0.0, 1.0)
        return self.min_value + round(fraction * span)

    def on_mouse_down(self, event: events.MouseDown) -> None:
        self._focus_via_mouse = True
        self.remove_class("-tasten-fokus")
        self.focus()
        self.capture_mouse()
        self._set_value(self._value_from_x(event.x))
        event.stop()

    def on_mouse_move(self, event: events.MouseMove) -> None:
        if self.app.mouse_captured is self:
            self._set_value(self._value_from_x(event.x))
            event.stop()

    def on_mouse_up(self, event: events.MouseUp) -> None:
        if self.app.mouse_captured is self:
            self.release_mouse()
            event.stop()

    def on_mouse_scroll_down(self) -> None:
        self._set_value(self.value - 1)

    def on_mouse_scroll_up(self) -> None:
        self._set_value(self.value + 1)

    # ---------------------------------------------------------- Focus

    def on_focus(self) -> None:
        if self._focus_via_mouse:
            self._focus_via_mouse = False
            self.remove_class("-tasten-fokus")
        else:
            self.add_class("-tasten-fokus")

    def on_blur(self) -> None:
        self._focus_via_mouse = False
        self.remove_class("-tasten-fokus")

    # ---------------------------------------------------------- Rendering

    def render(self) -> RenderableType:
        width = max(1, self.content_size.width)
        span = self.max_value - self.min_value
        if span <= 0 or width <= self.HANDLE_WIDTH:
            return Text(self.HANDLE, style=self.get_component_rich_style(
                "tempo-slider--handle"))

        travel = width - self.HANDLE_WIDTH
        pos = round((self.value - self.min_value) / span * travel)
        rest = travel - pos
        track = self.get_component_rich_style("tempo-slider--track")
        handle = self.get_component_rich_style("tempo-slider--handle")
        line = Text(no_wrap=True, overflow="crop")
        line.append("━" * pos, style=track)
        line.append(self.HANDLE, style=handle)
        line.append("━" * rest, style=track)
        return line
