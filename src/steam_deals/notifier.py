"""Output. Add new notifiers (Discord, Telegram, email) by implementing `Notifier`."""
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Deal:
    appid: int
    title: str
    rating_pct: float
    reviews: int
    price: float
    historical_low: float | None
    url: str


class Notifier(Protocol):
    def send(self, deals: list[Deal]) -> None: ...


def render_markdown(deals: list[Deal]) -> str:
    lines = [
        "| Title | Steam Rating | Keyshop Price | Keyshop Historical Low | Link (GG.deals) |",
        "|---|---|---|---|---|",
    ]
    for d in deals:
        low = f"€{d.historical_low:.2f}" if d.historical_low is not None else "n/a"
        lines.append(
            f"| {d.title.replace('|', '/')} | {d.rating_pct:.0f}% ({d.reviews:,}) | "
            f"€{d.price:.2f} | {low} | {d.url} |"
        )
    return "\n".join(lines)


class StdoutNotifier:
    def send(self, deals: list[Deal]) -> None:
        print(render_markdown(deals) if deals else "No new deals today.")
