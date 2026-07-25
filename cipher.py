#!/usr/bin/env python3
"""Cipher Toolkit — Caesar, Atbash, Rail Fence, Columnar Transposition."""

import string
import math
from itertools import permutations
from collections import Counter
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt, IntPrompt
from rich import box

console = Console()

ENGLISH_FREQ = {
    "A": 8.167, "B": 1.492, "C": 2.782, "D": 4.253, "E": 12.702,
    "F": 2.228, "G": 2.015, "H": 6.094, "I": 6.966, "J": 0.153,
    "K": 0.772, "L": 4.025, "M": 2.406, "N": 6.749, "O": 7.507,
    "P": 1.929, "Q": 0.095, "R": 5.987, "S": 6.327, "T": 9.056,
    "U": 2.758, "V": 0.978, "W": 2.361, "X": 0.150, "Y": 1.974,
    "Z": 0.074,
}
ENGLISH_IC = 0.0667

ENGLISH_BIGRAMS = {
    "TH": 3.56, "HE": 3.07, "IN": 2.43, "ER": 2.05, "AN": 1.99,
    "ON": 1.76, "EN": 1.45, "AT": 1.49, "ES": 1.34, "ED": 1.28,
    "TE": 1.27, "TI": 1.27, "OR": 1.28, "ST": 1.25, "AR": 1.27,
    "ND": 1.35, "TO": 1.17, "NT": 1.17, "RE": 1.17, "EA": 1.13,
}

ENGLISH_TRIGRAMS = {
    "THE": 6.48, "AND": 3.04, "ING": 2.44, "HER": 1.75, "HAT": 1.37,
    "HIS": 1.33, "THA": 1.27, "ERE": 1.18, "ATE": 1.15, "FOR": 1.15,
    "TER": 1.12, "EST": 1.09, "ION": 1.07, "INT": 1.05, "OUR": 0.96,
}


# ── Shared analysis tools ────────────────────────────────────────────────────

def chi_squared_score(text: str) -> float:
    text_upper = text.upper()
    total = sum(1 for c in text_upper if c.isalpha())
    if total == 0:
        return float("inf")
    score = 0.0
    for letter in string.ascii_uppercase:
        observed = text_upper.count(letter) / total * 100
        expected = ENGLISH_FREQ[letter]
        score += (observed - expected) ** 2 / expected
    return score


def ngram_fitness(text: str) -> float:
    text_upper = "".join(c for c in text.upper() if c.isalpha())
    if len(text_upper) < 3:
        return 0.0
    score = 0.0
    for i in range(len(text_upper) - 1):
        bg = text_upper[i:i+2]
        if bg in ENGLISH_BIGRAMS:
            score += ENGLISH_BIGRAMS[bg]
    for i in range(len(text_upper) - 2):
        tg = text_upper[i:i+3]
        if tg in ENGLISH_TRIGRAMS:
            score += ENGLISH_TRIGRAMS[tg] * 3
    return score


def index_of_coincidence(text: str) -> float:
    text_upper = "".join(c for c in text.upper() if c.isalpha())
    n = len(text_upper)
    if n <= 1:
        return 0.0
    freq = Counter(text_upper)
    numerator = sum(f * (f - 1) for f in freq.values())
    return numerator / (n * (n - 1))


def show_frequency(text: str, title: str = "Frequency Analysis"):
    text_upper = text.upper()
    total = sum(1 for c in text_upper if c.isalpha())
    if total == 0:
        console.print("[red]No alphabetic characters to analyse.[/]")
        return

    counter = Counter(c for c in text_upper if c.isalpha())

    table = Table(
        title=title, box=box.ROUNDED, title_style="bold yellow",
        border_style="yellow", show_lines=True,
    )
    table.add_column("Letter", style="bold", justify="center")
    table.add_column("Count", justify="center")
    table.add_column("Observed %", justify="right")
    table.add_column("Expected %", justify="right")
    table.add_column("Bar", no_wrap=True)

    for letter in string.ascii_uppercase:
        count = counter.get(letter, 0)
        observed = count / total * 100
        expected = ENGLISH_FREQ[letter]
        bar = "#" * int(observed / 2)
        diff = observed - expected
        color = "green" if abs(diff) < 2 else ("red" if diff > 0 else "yellow")
        table.add_row(
            letter, str(count),
            f"[{color}]{observed:.1f}%[/]", f"{expected:.1f}%", f"[{color}]{bar}[/]",
        )

    console.print(table)
    ic = index_of_coincidence(text)
    ic_color = "green" if abs(ic - ENGLISH_IC) < 0.01 else "red"
    console.print(f"  Total letters: [bold]{total}[/]  |  IC: [{ic_color}]{ic:.4f}[/] (English ~{ENGLISH_IC})\n")


# ── Caesar cipher ────────────────────────────────────────────────────────────

def caesar_shift(ch: str, shift: int) -> str:
    if ch.isalpha():
        base = ord("A") if ch.isupper() else ord("a")
        return chr((ord(ch) - base + shift) % 26 + base)
    return ch


def caesar_encrypt(plaintext: str, key: int) -> str:
    return "".join(caesar_shift(c, key) for c in plaintext)


def caesar_decrypt(ciphertext: str, key: int) -> str:
    return caesar_encrypt(ciphertext, -key)


def caesar_brute_force(ciphertext: str) -> list[dict]:
    results = []
    for shift in range(26):
        plaintext = caesar_decrypt(ciphertext, shift)
        score = chi_squared_score(plaintext)
        results.append({"label": f"Shift {shift}", "key": str(shift), "plaintext": plaintext, "score": score})
    results.sort(key=lambda r: r["score"])
    return results


# ── Atbash cipher ────────────────────────────────────────────────────────────

ATBASH_MAP = str.maketrans(
    string.ascii_uppercase + string.ascii_lowercase,
    string.ascii_uppercase[::-1] + string.ascii_lowercase[::-1],
)


def atbash_encrypt(plaintext: str, _key=None) -> str:
    return plaintext.translate(ATBASH_MAP)


def atbash_decrypt(ciphertext: str, _key=None) -> str:
    return ciphertext.translate(ATBASH_MAP)


def atbash_brute_force(ciphertext: str) -> list[dict]:
    plaintext = atbash_decrypt(ciphertext)
    score = chi_squared_score(plaintext)
    return [{"label": "Atbash (fixed)", "key": "-", "plaintext": plaintext, "score": score}]


# ── Rail Fence cipher ────────────────────────────────────────────────────────

def _rail_indices(length: int, key: int) -> list[int]:
    """Return the rail index for each character position in a zigzag."""
    indices = []
    rail = 0
    direction = 1
    for _ in range(length):
        indices.append(rail)
        if rail == 0:
            direction = 1
        elif rail == key - 1:
            direction = -1
        rail += direction
    return indices


def rail_fence_encrypt(plaintext: str, key: int) -> str:
    if key < 2 or key >= len(plaintext):
        return plaintext
    rails = [[] for _ in range(key)]
    for ch, rail in zip(plaintext, _rail_indices(len(plaintext), key)):
        rails[rail].append(ch)
    return "".join("".join(r) for r in rails)


def rail_fence_decrypt(ciphertext: str, key: int) -> str:
    if key < 2 or key >= len(ciphertext):
        return ciphertext
    length = len(ciphertext)
    indices = _rail_indices(length, key)

    counts = [0] * key
    for r in indices:
        counts[r] += 1

    pos = 0
    rails = {}
    for rail in range(key):
        rails[rail] = list(ciphertext[pos:pos + counts[rail]])
        pos += counts[rail]

    result = []
    for rail in indices:
        result.append(rails[rail].pop(0))
    return "".join(result)


def rail_fence_brute_force(ciphertext: str) -> list[dict]:
    results = []
    max_key = min(len(ciphertext) - 1, 30)
    for key in range(2, max_key + 1):
        plaintext = rail_fence_decrypt(ciphertext, key)
        score = ngram_fitness(plaintext)
        results.append({"label": f"Rails {key}", "key": str(key), "plaintext": plaintext, "score": score})
    results.sort(key=lambda r: -r["score"])
    return results


# ── Columnar Transposition cipher ────────────────────────────────────────────

def _key_order(key: str) -> list[int]:
    """Return the column read-order based on alphabetical ranking of key letters."""
    indexed = list(enumerate(key.upper()))
    indexed.sort(key=lambda x: (x[1], x[0]))
    order = [0] * len(key)
    for rank, (pos, _) in enumerate(indexed):
        order[pos] = rank
    return order


def columnar_encrypt(plaintext: str, key: str) -> str:
    key_len = len(key)
    if key_len < 2:
        return plaintext
    order = _key_order(key)
    cols = [""] * key_len
    for i, ch in enumerate(plaintext):
        cols[i % key_len] += ch
    read_order = sorted(range(key_len), key=lambda c: order[c])
    return "".join(cols[c] for c in read_order)


def columnar_decrypt(ciphertext: str, key: str) -> str:
    key_len = len(key)
    if key_len < 2:
        return ciphertext
    order = _key_order(key)
    length = len(ciphertext)
    full_cols, remainder = divmod(length, key_len)

    col_lengths = [full_cols + (1 if c < remainder else 0) for c in range(key_len)]

    read_order = sorted(range(key_len), key=lambda c: order[c])
    cols = {}
    pos = 0
    for c in read_order:
        cols[c] = ciphertext[pos:pos + col_lengths[c]]
        pos += col_lengths[c]

    result = []
    row = 0
    while row < full_cols + (1 if remainder > 0 else 0):
        for c in range(key_len):
            if row < len(cols[c]):
                result.append(cols[c][row])
        row += 1
    return "".join(result)


def columnar_brute_force(ciphertext: str) -> list[dict]:
    results = []
    max_key_len = min(len(ciphertext) // 2, 8)
    for key_len in range(2, max_key_len + 1):
        for perm in permutations(range(key_len)):
            key_label = "".join(str(p) for p in perm)
            key_str = "".join(chr(p + ord("A")) for p in perm)
            plaintext = columnar_decrypt(ciphertext, key_str)
            score = ngram_fitness(plaintext)
            results.append({"label": f"Cols {key_len}", "key": key_label, "plaintext": plaintext, "score": score})
    results.sort(key=lambda r: -r["score"])
    return results[:50]


# ── Display helpers ──────────────────────────────────────────────────────────

CIPHER_NAMES = {"1": "Caesar", "2": "Atbash", "3": "Rail Fence", "4": "Columnar Transposition"}
CIPHER_COLORS = {"1": "cyan", "2": "yellow", "3": "green", "4": "red"}


def show_banner():
    banner = Text("CIPHER TOOLKIT", style="bold cyan", justify="center")
    subtitle = Text("Caesar  |  Atbash  |  Rail Fence  |  Columnar Transposition", style="dim", justify="center")
    console.print()
    console.print(Panel.fit(
        Text.assemble(banner, "\n", subtitle),
        border_style="cyan", padding=(1, 4),
    ))
    console.print()


def show_result(title: str, fields: dict, highlight_field: str, color: str):
    table = Table(
        title=title, box=box.ROUNDED, title_style=f"bold {color}",
        border_style=color, show_lines=True,
    )
    table.add_column("Field", style="bold")
    table.add_column("Value")
    for k, v in fields.items():
        style = f"bold {color}" if k == highlight_field else ""
        table.add_row(k, Text(str(v), style=style) if style else str(v))
    console.print(table)


def show_brute_force(title: str, results: list[dict], extra_label: str = ""):
    table = Table(
        title=title, box=box.ROUNDED, title_style="bold magenta",
        border_style="magenta", show_lines=True,
    )
    table.add_column("Rank", style="bold", justify="center")
    table.add_column("Candidate", justify="left")
    if extra_label:
        table.add_column(extra_label, justify="center")
    table.add_column("Plaintext")
    table.add_column("Score", justify="right")

    for rank, r in enumerate(results, 1):
        style = "bold green" if rank == 1 else ""
        score_str = f"{r['score']:.2f}"
        if rank == 1:
            score_str = f"[bold green]{score_str}[/]"
        truncated = r["plaintext"][:70] + ("..." if len(r["plaintext"]) > 70 else "")
        row = [Text(str(rank), style=style), Text(r["label"], style=style)]
        if extra_label:
            row.append(Text(str(r["key"]), style=style))
        row.append(Text(truncated, style=style))
        row.append(score_str)
        table.add_row(*row)

    console.print(table)

    best = results[0]
    extra = f"  Key: [bold]{best['key']}[/]" if extra_label else ""
    console.print(
        Panel(
            f"[bold green]Best guess{extra}:[/]\n{best['plaintext']}",
            title="Most Likely Plaintext", border_style="bold green", padding=(1, 2),
        )
    )


# ── Menu system ──────────────────────────────────────────────────────────────

def pick_cipher() -> str:
    options = (
        "[bold cyan]1[/]  Caesar cipher       (numeric shift key)\n"
        "[bold yellow]2[/]  Atbash cipher       (no key needed)\n"
        "[bold green]3[/]  Rail Fence cipher   (number of rails)\n"
        "[bold red]4[/]  Columnar Transposition (keyword key)\n"
        "[bold white]5[/]  Exit"
    )
    console.print(Panel(options, title="Select Cipher", border_style="cyan", padding=(0, 2)))
    return Prompt.ask("\n[bold]Cipher", choices=["1", "2", "3", "4", "5"], default="1")


def pick_operation(cipher_choice: str) -> str:
    cipher = CIPHER_NAMES[cipher_choice]
    color = CIPHER_COLORS[cipher_choice]
    options = (
        f"[bold green]1[/]  Encrypt\n"
        f"[bold blue]2[/]  Decrypt\n"
        f"[bold magenta]3[/]  Brute-force crack\n"
        f"[bold yellow]4[/]  Frequency analysis\n"
        f"[bold white]5[/]  Back to cipher select"
    )
    console.print(Panel(options, title=f"{cipher} — Operations", border_style=color, padding=(0, 2)))
    return Prompt.ask("\n[bold]Operation", choices=["1", "2", "3", "4", "5"], default="1")


def get_key(cipher_choice: str):
    if cipher_choice == "1":
        shift = IntPrompt.ask("Enter shift key (0-25)")
        return shift % 26
    elif cipher_choice == "3":
        return IntPrompt.ask("Enter number of rails (2+)")
    elif cipher_choice == "4":
        return Prompt.ask("Enter keyword (letters only)")
    return None


def main():
    show_banner()

    while True:
        cipher_choice = pick_cipher()

        if cipher_choice == "5":
            console.print("[bold cyan]Goodbye![/]")
            break

        cipher_name = CIPHER_NAMES[cipher_choice]

        while True:
            op = pick_operation(cipher_choice)

            if op == "5":
                break

            if op == "4":
                text = Prompt.ask("Enter text to analyse")
                show_frequency(text, title=f"{cipher_name} — Frequency Analysis")
                continue

            if op == "3":
                text = Prompt.ask("Enter ciphertext to crack")
                if cipher_choice == "1":
                    results = caesar_brute_force(text)
                    show_brute_force(f"{cipher_name} — Brute-Force Results", results, extra_label="Shift")
                elif cipher_choice == "2":
                    results = atbash_brute_force(text)
                    show_brute_force(f"{cipher_name} — Brute-Force Results", results)
                elif cipher_choice == "3":
                    results = rail_fence_brute_force(text)
                    show_brute_force(f"{cipher_name} — Brute-Force Results", results, extra_label="Rails")
                else:
                    results = columnar_brute_force(text)
                    show_brute_force(f"{cipher_name} — Brute-Force Results", results, extra_label="Permutation")
                continue

            text = Prompt.ask("Enter text")
            key = get_key(cipher_choice)

            if op == "1":
                if cipher_choice == "1":
                    ct = caesar_encrypt(text, key)
                    show_result("Encryption Result", {"Plaintext": text, "Shift": key, "Ciphertext": ct}, "Ciphertext", "green")
                elif cipher_choice == "2":
                    ct = atbash_encrypt(text)
                    show_result("Encryption Result", {"Plaintext": text, "Ciphertext": ct}, "Ciphertext", "green")
                elif cipher_choice == "3":
                    ct = rail_fence_encrypt(text, key)
                    show_result("Encryption Result", {"Plaintext": text, "Rails": key, "Ciphertext": ct}, "Ciphertext", "green")
                else:
                    ct = columnar_encrypt(text, key)
                    show_result("Encryption Result", {"Plaintext": text, "Keyword": key, "Ciphertext": ct}, "Ciphertext", "green")

            elif op == "2":
                if cipher_choice == "1":
                    pt = caesar_decrypt(text, key)
                    show_result("Decryption Result", {"Ciphertext": text, "Shift": key, "Plaintext": pt}, "Plaintext", "blue")
                elif cipher_choice == "2":
                    pt = atbash_decrypt(text)
                    show_result("Decryption Result", {"Ciphertext": text, "Plaintext": pt}, "Plaintext", "blue")
                elif cipher_choice == "3":
                    pt = rail_fence_decrypt(text, key)
                    show_result("Decryption Result", {"Ciphertext": text, "Rails": key, "Plaintext": pt}, "Plaintext", "blue")
                else:
                    pt = columnar_decrypt(text, key)
                    show_result("Decryption Result", {"Ciphertext": text, "Keyword": key, "Plaintext": pt}, "Plaintext", "blue")


if __name__ == "__main__":
    main()
