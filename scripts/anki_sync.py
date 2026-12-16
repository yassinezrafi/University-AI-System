"""Safe AnkiConnect integration for University-AI: inspect decks, detect duplicates, and sync with explicit confirmation."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any
from urllib import request

ANKI_URL = "http://127.0.0.1:8765"


def invoke(action: str, url: str = ANKI_URL, **params: Any) -> Any:
    """Call AnkiConnect JSON API v6."""
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode("utf-8")
    req = request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("error"):
        raise RuntimeError(f"AnkiConnect error ({action}): {data['error']}")
    return data.get("result")


def normalize_text(text: str) -> str:
    """Normalize front-card text for duplicate detection."""
    return " ".join(text.strip().lower().split())


def existing_fronts_in_deck(deck: str, url: str = ANKI_URL) -> set[str]:
    """Fetch normalized Front field values already present in a deck."""
    decks = invoke("deckNames", url=url)
    if deck not in decks:
        return set()
    note_ids = invoke("findNotes", url=url, query=f'deck:"{deck}"')
    if not note_ids:
        return set()
    notes = invoke("notesInfo", url=url, notes=note_ids)
    fronts: set[str] = set()
    for n in notes:
        fields = n.get("fields", {})
        front = fields.get("Front", {}).get("value", "")
        if front:
            fronts.add(normalize_text(front))
    return fronts


def load_flashcards(path: pathlib.Path) -> tuple[str, list[dict[str, Any]]]:
    """Load and validate a Study-Output/Flashcards/*.json file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    deck = data.get("deck")
    cards = data.get("cards")
    if not isinstance(deck, str) or not deck.strip():
        raise ValueError("Flashcards JSON must specify a non-empty 'deck' string.")
    if not isinstance(cards, list):
        raise ValueError("Flashcards JSON must contain a 'cards' list.")
    for i, card in enumerate(cards):
        if not card.get("front") or not card.get("back"):
            raise ValueError(f"Card index {i} is missing 'front' or 'back'.")
    return deck.strip(), cards


def preview_sync(path: pathlib.Path, url: str = ANKI_URL) -> dict[str, Any]:
    """Check which cards are new vs duplicates without mutating Anki."""
    deck, cards = load_flashcards(path)
    decks = invoke("deckNames", url=url)
    existing = existing_fronts_in_deck(deck, url=url)
    seen_batch: set[str] = set()
    to_add: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []

    for c in cards:
        norm = normalize_text(c["front"])
        if norm in existing or norm in seen_batch:
            duplicates.append(c)
        else:
            seen_batch.add(norm)
            to_add.append(c)

    return {
        "deck": deck,
        "deck_exists": deck in decks,
        "total_cards": len(cards),
        "to_add": to_add,
        "duplicates": duplicates,
    }


def apply_sync(path: pathlib.Path, url: str = ANKI_URL) -> dict[str, Any]:
    """Create deck (if missing) and add non-duplicate Basic cards."""
    plan = preview_sync(path, url=url)
    deck = plan["deck"]
    if not plan["deck_exists"]:
        invoke("createDeck", url=url, deck=deck)

    added_ids: list[int | None] = []
    if plan["to_add"]:
        notes = [
            {
                "deckName": deck,
                "modelName": "Basic",
                "fields": {"Front": c["front"], "Back": c["back"]},
                "options": {"allowDuplicate": False, "duplicateScope": "deck"},
                "tags": c.get("tags", []),
            }
            for c in plan["to_add"]
        ]
        added_ids = invoke("addNotes", url=url, notes=notes)
    return {
        "deck": deck,
        "added_count": sum(1 for x in added_ids if x is not None),
        "skipped_duplicates": len(plan["duplicates"]),
        "note_ids": added_ids,
    }


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Safe AnkiConnect sync helper.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Inspect AnkiConnect version and existing decks")

    p_prev = sub.add_parser("preview", help="Dry-run duplicate check for a flashcard JSON file")
    p_prev.add_argument("file", help="Path to flashcards JSON")

    p_sync = sub.add_parser("sync", help="Sync non-duplicate cards to Anki (requires --confirm)")
    p_sync.add_argument("file", help="Path to flashcards JSON")
    p_sync.add_argument("--confirm", action="store_true", help="Confirm deck creation and card insertion")

    args = parser.parse_args()
    if args.cmd == "status":
        ver = invoke("version")
        decks = invoke("deckNames")
        models = invoke("modelNames")
        print(json.dumps({"anki_connect_version": ver, "decks": decks, "models": models}, ensure_ascii=False, indent=2))
        return 0

    target = pathlib.Path(args.file)
    if args.cmd == "preview":
        plan = preview_sync(target)
        print(json.dumps({
            "deck": plan["deck"],
            "deck_exists": plan["deck_exists"],
            "total_cards": plan["total_cards"],
            "new_cards": len(plan["to_add"]),
            "duplicates_skipped": len(plan["duplicates"]),
        }, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "sync":
        if not args.confirm:
            plan = preview_sync(target)
            print("Confirmation required before modifying Anki. Dry-run summary:")
            print(f"  Target deck: {plan['deck']} (exists={plan['deck_exists']})")
            print(f"  New cards to add: {len(plan['to_add'])} (duplicates skipped: {len(plan['duplicates'])})")
            print("Re-run with --confirm after user approval.")
            return 2
        result = apply_sync(target)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
