"""Generate sample folded-stack files for testing parse_stacks.py."""
from pathlib import Path
import random


SAMPLE_STACKS = [
    "main;event_loop;handle_request;parse_json",
    "main;event_loop;handle_request;db_query",
    "main;event_loop;handle_request;render_response",
    "main;background_worker;sync_metrics;flush_buffer",
    "main;background_worker;cleanup_sessions",
]


def generate_file(output_path: str = "samples/sample_run.txt", lines: int = 25) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for _ in range(lines):
        stack = random.choice(SAMPLE_STACKS)
        count = random.randint(1, 50)
        rows.append(f"{stack} {count}")

    path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    out = generate_file()
    print(f"Generated sample folded stack file at: {out}")
