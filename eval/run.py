"""Score the sorter on labelled tickets: python -m eval.run rules | ai"""

import asyncio
import csv
import sys
from collections import Counter
from pathlib import Path

import httpx

from app import ai, rules


async def main(mode: str) -> None:
    tickets = list(csv.DictReader(Path(__file__).with_name("tickets.csv").open(encoding="utf-8")))
    category = urgent = 0
    mistakes = Counter()
    async with httpx.AsyncClient() as client:
        for t in tickets:
            got = await ai.classify(t["text"], client) if mode == "ai" else rules.classify(t["text"])
            category += got.category == t["category"]
            urgent += got.urgent == (t["urgent"] == "yes")
            if got.category != t["category"]:
                mistakes[f"{t['category']} -> {got.category}"] += 1
    n = len(tickets)
    print(f"{mode}: category {category}/{n} ({category / n:.0%}), urgency {urgent}/{n} ({urgent / n:.0%})")
    for pair, count in mistakes.most_common():
        print(f"  {count} x {pair}")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "rules"))
