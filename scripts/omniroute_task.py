import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from blueprint_core.omniroute import OmniRouteClient, OmniRouteError


def main() -> int:
    parser = argparse.ArgumentParser(description="Run an approved task through local OmniRoute.")
    parser.add_argument("prompt", nargs="?", help="Prompt to send to the local gateway")
    parser.add_argument("--model", default=None, help="Optional OmniRoute model or combo")
    args = parser.parse_args()

    prompt = args.prompt or sys.stdin.read().strip()
    if not prompt:
        parser.error("provide a prompt argument or pipe prompt text on stdin")

    try:
        print(OmniRouteClient().complete(prompt, model=args.model))
    except OmniRouteError as error:
        print(f"omniroute: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
