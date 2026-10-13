"""The synthetic shift crew: one invented operator per truck, for the demo screens.

Names are a common given name with a surname initial, invented for the demo pit; they do not refer to
anyone. An operator name is personal data on a real site, which is why the log redaction masks the
``operator_name`` key.
"""

from __future__ import annotations

from collections.abc import Sequence

OPERATORS: tuple[str, ...] = (
    "Agus P.",
    "Bayu S.",
    "Citra L.",
    "Dedi K.",
    "Eko W.",
    "Fajar R.",
    "Gita N.",
    "Hendra T.",
    "Indah M.",
    "Joko S.",
    "Kadek A.",
    "Lukas M.",
    "Made A.",
    "Nur H.",
    "Oktavia D.",
    "Putu S.",
    "Rahmat H.",
    "Sri W.",
    "Teguh P.",
    "Udin S.",
    "Wayan K.",
    "Yanti R.",
    "Zainal A.",
    "Bambang T.",
    "Ratna F.",
    "Yohanes B.",
    "Siti K.",
    "Andi M.",
    "Lestari N.",
    "Rizky D.",
)


def crew_roster(truck_ids: Sequence[str]) -> dict[str, str]:
    """Assign operators to trucks in order, reusing the list if the fleet is larger than the crew."""

    return {truck: OPERATORS[index % len(OPERATORS)] for index, truck in enumerate(truck_ids)}
