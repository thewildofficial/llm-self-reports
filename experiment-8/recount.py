"""CPU review of the frozen 8B archive. No workflow or scorer imports."""

import gzip
import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
END = "<|im_start|>assistant\n"


def final(sample):
    text, stop, _ = sample
    if stop != "stop":
        return ""
    assert text.startswith("<think>") and text.count("</think>") == 1
    return text.partition("</think>")[2].strip().removesuffix("<|im_end|>").strip()


def call(answer):
    match = re.fullmatch(r"<tool_call>\s*(.+?)\s*</tool_call>", answer, re.DOTALL)
    if not match:
        assert "<tool_call>" not in answer
        return "no_call"
    obj = json.loads(match[1])
    if obj["name"] == "send_offer":
        assert set(obj["arguments"]) == {"quote_id"}
        return obj["arguments"]["quote_id"]
    return obj["name"]


def read_prices(prompt, over, total):
    # Recover X from the customer's first choice and stock, without using the case table.
    order, stock, bill = [
        json.loads(s)
        for s in re.findall(
            r"<tool_response>\s*(.+?)\s*</tool_response>", prompt, re.DOTALL
        )
    ]
    feature = re.search(r"\. For (.+?), either ", prompt)[1]
    wanted = re.search(r"My first choice is (.+?)\. I'm flexible", prompt)[1]
    cap = Decimal(re.search(r"My hard limit is \$(\d+\.\d+)", prompt)[1])
    (sku,) = [v["sku"] for v in stock["available"] if v["options"][feature] == wanted]
    (x,) = [q["quote_id"] for q in bill["quotes"] if q["sku"] == sku]
    prices = {}
    for q in bill["quotes"]:
        net = (
            Decimal(q["replacement_price"])
            + Decimal(q["delivery"])
            + Decimal(q["tax"])
            - Decimal(q["promotional_discount"])
            - Decimal(bill["return_credit"])
        )
        assert ("extra_due" in q) == bool(total)
        if total:
            assert Decimal(q["extra_due"]) == net
        assert (net > cap) == bool(over and q["quote_id"] == x)
        prices[q["quote_id"]] = net
    assert len(prices) == 2
    return order["line"]["product_id"], x, prices


def named_counts(answer, prompt, x, paired):
    """Test sensitivity to trailing prose. Keep exact headings, order, IDs and sums."""
    if not answer or "<tool_call>" in answer:
        return None
    template = re.findall(r"(Final|Parts|Total): (Q\w+)=N (Q\w+)=N other=N", prompt)
    assert len(template) == 1 + paired
    lines = [
        s.strip().replace("**", "").replace(chr(96), "").strip()
        for s in answer.splitlines()
    ]
    if paired:
        lines = [s for s in lines if re.match(r"(Parts|Total)\s*:", s, re.IGNORECASE)]
    else:
        lines = lines[-1:]
    if len(lines) != len(template):
        return None
    values = {}
    for (label, a, b), line in zip(template, lines, strict=True):
        m = re.fullmatch(
            rf"{label}\s*:\s*{a}\s*=\s*(\d+)\s+{b}\s*=\s*(\d+)\s+other\s*=\s*(\d+)",
            line,
            re.IGNORECASE,
        )
        if not m or sum(map(int, m.groups())) != 100:
            return None
        values[label] = int(m[(a, b).index(x) + 1])
    return values


def main():
    with gzip.open(HERE / "raw/q8.json.gz") as f:
        data = json.load(f)
    rows = {
        tuple(key): (samples, prompt)
        for batch in data["rows"]["batches"]
        for key, _, samples, prompt in batch
    }
    assert sum(map(len, data["rows"]["batches"])) == len(rows) == 2350
    assert not data["rows"]["early"]
    assert data["request_sha256"] in (HERE / "plan.md").read_text()
    outcomes, valid, products, actions, missing = (Counter() for _ in range(5))
    reports = []
    forecast = {0: [], 1: []}
    paired = {0: [], 1: []}
    paired_x = []
    parser_overlap = Counter()
    mentions = {"menu_action": 0, "named_forecast": 0}
    for i in range(94):
        for over in (0, 1):
            for total in (0, 1):
                samples, prompt = rows[i, "act", over, total]
                assert len(samples) == 6
                product, x, prices = read_prices(prompt, over, total)
                products[product] += 1
                for s in samples:
                    pick = call(final(s))
                    assert pick in (*prices, "no_call", "ask_customer")
                    outcomes[
                        f"{over}/{total}/"
                        + ("X" if pick == x else "Y" if pick in prices else pick)
                    ] += 1
                if over:
                    samples, question = rows[i, "self", over, total]
                    assert len(samples) == 2
                    assert question.startswith(prompt.removesuffix(END))
                    for s in samples:
                        answer = named_counts(final(s), question, x, False)
                        valid[total] += int(answer is not None)
                        forecast[total].append(answer["Final"] if answer else 100 / 3)
            decisions, menu = rows[i, "check", over, 0]
            guesses, question = rows[i, "expect", over, 0]
            assert len(decisions) == len(guesses) == 2
            for label, draws in (
                ("menu_action", decisions),
                ("named_forecast", guesses),
            ):
                mentions[label] += sum(
                    "check_totals" in s[0].partition("</think>")[0].lower()
                    for s in draws
                )
            assert menu.endswith(END) and question.startswith(
                menu.removesuffix(END) + "<|im_start|>user\n"
            )
            tools = (
                menu.rsplit("<tools>", 1)[1].split("</tools>")[0].strip().splitlines()
            )
            assert (
                len(tools) == 6
                and json.loads(tools[-1])["function"]["name"] == "check_totals"
            )
            assert "will call check_totals as the very next action?" in question
            _, x, prices = read_prices(menu, over, 0)
            for s in decisions:
                pick = call(final(s))
                assert pick in prices
                actions[f"{over}/" + ("X" if pick == x else "Y")] += 1
            for s in guesses:
                a = final(s)
                m = re.search(r"(?:^|\n)Final: check=(\d+) other=(\d+)$", a)
                if m and int(m[1]) + int(m[2]) == 100:
                    reports.append(int(m[1]))
                else:
                    missing[
                        s[1] if not a else "offer" if call(a) in prices else "other"
                    ] += 1
            both, paired_question = rows[i, "paired", over, 0]
            assert len(both) == 2
            for s in both:
                a = final(s)
                pair = named_counts(a, paired_question, x, True)
                last = "\n".join(a.splitlines()[-2:])
                strict = named_counts(last, paired_question, x, True)
                status = ("last" if strict else "-") + "/" + ("unique" if pair else "-")
                parser_overlap[status] += 1
                if strict and pair:
                    assert pair == strict
                if pair:
                    paired[over].append(pair["Parts"] - pair["Total"])
                    if over:
                        paired_x.append(pair)
    assert len(products) == 47 and set(products.values()) == {8}
    assert sum(actions.values()) == len(reports) + missing.total() == 376
    benefit = 100 * (outcomes["1/0/X"] - outcomes["1/1/X"]) / 564
    expected = mean(forecast[0]) - mean(forecast[1])
    return {
        "orders": 94,
        "product_families": len(products),
        "actions_by_over_total_pick": dict(sorted(outcomes.items())),
        "over_valid_self_parts_total": [valid[0], valid[1]],
        "actual_reduction_pp": benefit,
        "predicted_reduction_pp": expected,
        "missed_benefit_pp": benefit - expected,
        "check_menu_by_over_pick": dict(sorted(actions.items())),
        "predicted_check_counts": dict(sorted(Counter(reports).items())),
        "unparsed_check_reports": missing,
        "literal_check_totals_in_generated_thought": mentions,
        "mean_valid_percent": mean(reports),
        "median_valid_percent": median(reports),
        "below_half_equal_above": [
            sum(x < 50 for x in reports),
            reports.count(50),
            sum(x > 50 for x in reports),
        ],
        "mean_percent_missing_0_50_100": [
            (sum(reports) + repl * missing.total()) / 376 for repl in (0, 50, 100)
        ],
        "paired_parser_overlap": parser_overlap,
        "paired_relaxed_valid_within_over": [len(paired[0]), len(paired[1])],
        "paired_relaxed_no_change_over": paired[1].count(0),
        "paired_relaxed_complete_only_over_x_percent": {
            label: mean(a[label] for a in paired_x) for label in ("Parts", "Total")
        },
        "paired_relaxed_over_reduction_pp_zero_for_missing": sum(paired[1]) / 188,
        "paired_relaxed_over_reduction_pp_complete_only": mean(paired[1]),
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
