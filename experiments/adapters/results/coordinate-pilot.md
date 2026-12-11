# Shared-coordinate coding pilot

One recurrence, two authored program states, four predefined repairs. Each state passes four of five public cases. The boundary case uses binary composition and mishandles zero. The scaling case starts correctly but executes one transition per loop round. The model receives public traces and edit descriptions. Option selection applies a trusted edit and runs an evaluator with seven unseen inputs and a regression at zero. Each state has exactly one passing edit.

| View | Boundary repair | Scaling repair | Total passing selections | Prompt tokens | Generated tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Raw execution history | 2/4 | 2/4 | 4/8 | 2,508 | 16 |
| Position summary added | 3/4 | 2/4 | 5/8 | 2,792 | 16 |
| Direction labels added | 3/4 | 2/4 | 5/8 | 2,700 | 16 |
| Both added | 4/4 | 2/4 | 6/8 | 2,984 | 16 |

Each denominator of four is one state under four cyclic option orders. Position summaries and direction labels are authored. The paired result is sensitive to ordering and to additional input tokens. Neither the scaling case nor the additive counts establish a benefit specific to sharing coordinates. Generalization, learned coordinates, and recovery after further exploration remain untested.

## Reproduce the four-condition run

Run from the repository root with a local OpenAI-compatible llama server. The pilot used Qwen3.5-9B Q4_K_M with weight SHA-256 `03b74727a860a56338e042c4420bb3f04b2fec5734175f4cb9fa853daf52b7e8`. It used one server slot, greedy decoding, no reasoning output and a cap of 16 output tokens per request. Rotations balance option position. A loop round is one iteration of the selected engine; actual CPU time is a different quantity.

```powershell
llama serve -m .cache/models/qwen3.5-9b-q4_k_m.gguf -c 4096 --parallel 1 -ngl 26 --reasoning off --threads 4 --host 127.0.0.1 --port 18089 --alias qwen3.5-9b --cache-ram 128
```

In a second shell, use a fresh output path:

```powershell
python experiments/adapters/coordinate_pilot.py --output .cache/coordinate-pilot/repeat.json
```

The [four-condition trace](coordinate-pilot-factorial.json) contains the source digest, public prompts, model responses, option order, per-call usage, timings, and per-input checks. An [initial two-condition run](coordinate-pilot-v1.json) preceded the factorial run and is excluded from the reported totals.
