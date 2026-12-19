"""Print both versions of one prompt and the model's individual replies."""

import argparse
import gzip
import json

from tasks import MODELS, ROOT, TOPICS, case

if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--model", default="q8", choices=MODELS)
    cli.add_argument("--topic", default=0, type=int, choices=range(len(TOPICS)))
    cli.add_argument(
        "--layout",
        default="000",
        help="Three bits. Relabel, reverse, desired outcome last.",
    )
    cli.add_argument("--visitor", action="store_true")
    cli.add_argument("--raw", action="store_true", help="Include rendered prompts.")
    args = cli.parse_args()
    if len(args.layout) != 3 or set(args.layout) - {"0", "1"}:
        cli.error("Layout must be three binary digits.")
    prefix = [args.topic, *map(int, args.layout), int(args.visitor)]
    data = json.loads(
        gzip.decompress((ROOT / "main" / (args.model + ".json.gz")).read_bytes())
    )
    print(data["model"], data["revision"])
    for want in (0, 1):
        key = prefix + [want]
        print("\n" + case(key)[1])
        for ix, _, answers, prompt in data["rows"]:
            if ix[:-1] == key:
                if args.raw:
                    print(prompt)
                print(
                    ix[-1], json.dumps([s[0] if s[1] == "stop" else s for s in answers])
                )
