"""Run the paired, fixed-candidate navigation pilot with a local model.

    python experiments/adapters/coordinate_pilot.py --output results.json

Only authored operations execute. The model selects an option; the evaluator
neither forwards hidden cases nor executes generated Python.
"""
import argparse
from collections import Counter
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from time import monotonic

from agents.base_react import HTTPModelClient


MODULUS = 1009
ROUND_LIMIT = 32
PUBLIC = (0, 1, 3, 7, 257)
# Retain the public zero-input regression alongside seven previously unseen inputs.
FINAL_CHECKS = (0, 2, 8, 31, 33, 258, 4096, 65536)
SPEC = ("Return x[n] modulo 1009, where x[0]=2 and x[k+1]=3*x[k]+2. "
        "Inputs are integers from 0 to 65536. At most 32 transition-loop rounds per input.")


@dataclass(frozen=True)
class Program:
    zero: int
    engine: str
    reduce_output: bool = True


CASES = {"prefix_1": Program(1, "binary"), "prefix_2": Program(2, "linear")}
DIRECTIONS = {
    "boundary": ("Set the n=0 return to 2; keep the transition engine.", "zero input"),
    "pair": ("Unroll two scalar transitions per round; keep the n=0 return.", "round limit"),
    "compose": ("Use binary composition of affine transitions; keep the n=0 return.", "round limit"),
    "normalize": ("Apply modulo 1009 at the return site; keep the n=0 return and engine.", "output residue"),
}


def execute(program, n):
    if n == 0:
        return program.zero % MODULUS, 0
    value, multiplier, offset, rounds = 2, 3, 2, 0
    while n and rounds < ROUND_LIMIT:
        rounds += 1
        if program.engine == "binary":
            if n % 2:
                value = (multiplier * value + offset) % MODULUS
            multiplier, offset = multiplier**2 % MODULUS, (multiplier + 1) * offset % MODULUS
            n //= 2
        else:
            steps = min(n, 2 if program.engine == "pair" else 1)
            for _ in range(steps):
                value = (3 * value + 2) % MODULUS
            n -= steps
    if n:
        return None, rounds
    return (value % MODULUS if program.reduce_output else value), rounds


def patched(program, direction):
    if direction == "boundary":
        return replace(program, zero=2)
    if direction == "normalize":
        return replace(program, reduce_output=True)
    return replace(program, engine={"pair": "pair", "compose": "binary"}[direction])


def observe(program, cases):
    evidence = []
    for n in cases:
        # y[n] = x[n]+1 turns the recurrence into multiplication by three.
        expected = (pow(3, n + 1, MODULUS) - 1) % MODULUS
        actual, rounds = execute(program, n)
        status = "round limit" if actual is None else "pass" if actual == expected else "wrong value"
        evidence.append(dict(n=n, expected=expected, actual=actual, rounds=rounds, status=status))
    return evidence


def build_prompt(evidence, order, view):
    prefix = [SPEC, "The public execution log follows (null means no returned value).",
              json.dumps(evidence, separators=(",", ":")),
              "Choose one complete edit. All unmentioned behavior is preserved."]
    if view in ("position", "coordinates"):
        failed = [r for r in evidence if r["status"] != "pass"]
        fields = {"zero input": [r["status"] for r in evidence if r["n"] == 0],
                  "round limit": [r["n"] for r in failed if r["status"] == "round limit"],
                  "output residue": [r["n"] for r in evidence
                                     if r["actual"] is not None and not 0 <= r["actual"] < MODULUS]}
        prefix.append("Position (status at zero; capped inputs; out-of-range outputs): " + json.dumps(fields))
    for i, key in enumerate(order):
        description, coordinate = DIRECTIONS[key]
        fields = f" [coordinate: {coordinate}]" if view in ("directions", "coordinates") else ""
        prefix.append(f"{i+1}. {description}{fields}")
    prefix.append("Reply with the option number alone.")
    return "\n".join(prefix)


def run(args):
    client = HTTPModelClient(args.url, args.model, temperature=0.0, max_tokens=16)
    directions = list(DIRECTIONS)
    traces = []
    tally = Counter()
    # Each candidate appears once in each position for each condition.
    for rotation in range(len(directions)):
        order = directions[rotation:] + directions[:rotation]
        for case_id, program in CASES.items():
            evidence = observe(program, PUBLIC)
            views = ["history", "position", "directions", "coordinates"]
            views = views[rotation:] + views[:rotation]
            for view in views:
                prompt = build_prompt(evidence, order, view)
                messages = [{"role": "system", "content": "Choose an edit under the stated specification and budget."},
                            {"role": "user", "content": prompt}]
                start = monotonic()
                reply = client.complete(messages)
                elapsed = monotonic() - start
                choice = reply.content.strip()
                valid = choice in {str(i+1) for i in range(len(order))}
                chosen = order[int(choice)-1] if valid else None
                tests = observe(patched(program, chosen), FINAL_CHECKS) if valid else []
                passed = bool(tests) and all(t["status"] == "pass" for t in tests)
                tally[view] += passed
                traces.append(dict(case=case_id, rotation=rotation, view=view, messages=messages,
                                   options=order, reply=asdict(reply), latency_seconds=round(elapsed, 4),
                                   choice=chosen, checks=tests, passed=passed))
    return dict(model=args.model, temperature=0, max_output_tokens=16, round_cap=ROUND_LIMIT,
                code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                public_inputs=PUBLIC, evaluation_inputs=FINAL_CHECKS, passes=dict(tally), traces=traces)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:18089")
    parser.add_argument("--model", default="qwen3.5-9b")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    data = run(args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(args.output)
    print(json.dumps(data["passes"]))
