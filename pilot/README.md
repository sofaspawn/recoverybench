# Local patch selection

This secondary experiment measures recognition among five complete loop bodies.
Each prompt shows the issue, language, the four faulty bodies and the reference
in a balanced order, then identifies the current body by letter. For each
scenario every variant occupies every letter once across the five ports.
The four starting conditions within a port use identical choices and differ only
in which letter is identified as current. The solver sees no variant names.
All five candidate programs were graded in the container audit.

For each model and start we evaluated one prompt, restricted the next-token
logits to A through E and renormalized at temperature 0.6. We sampled five times
with replacement using a deterministic seed from the model filename and task.
This gives 240 distributions and 1,200 draws. It does not produce 1,200 independent
repair trajectories. The JSON files preserve option order, probabilities and
draws. Each model contributes 300 draws across 60 starts.

Pass@1 is successes divided by 300. Pass@5 is starts with at least one success
divided by 60. Uniform guessing over five options has expected rates of 20% and
67.23%. A solver that simply excludes the current faulty body and guesses has
expected rates of 25% and 76.27%. These are analytical baselines. No human
submissions or frontier-model results are included. Position bias and a tendency
to repeat the identified option can dominate selection scores.

Run `./bench pilot-report` to verify draws and recompute scores.
`python3 -m pilot.calibrate` pools 20 draws per start to produce provisional
choice difficulty. These labels describe this model mix only. The full repair
study needs its own calibration.

The pilot used CPU inference, Python 3.14, llama-cpp-python 0.3.16 and NumPy
2.5.5. Hashes and download revisions are recorded in checksums and models.txt.

## Observations

| Model | Correct draws / 300 | Starts solved / 60 | Chose current / 300 |
|---|---:|---:|---:|
| Qwen2.5-Coder 0.5B | 53 | 34 | 131 |
| Qwen2.5 0.5B | 23 | 10 | 185 |
| SmolLM2 135M | 50 | 15 | 84 |
| SmolLM2 360M | 7 | 5 | 245 |

Across models, 645 of 1,200 samples repeated the option labeled current.
The correct option was selected 133 times. Every observed pass@1 was below
the uniform five-way expectation. A mechanism such as recency bias could
produce this pattern because the current letter also appears last in the
prompt. A follow-up should vary label placement and include a neutral prompt
before interpreting the result as anchoring. These data cannot rank frontier
coding agents.

The choice pilot produced 57 hard and three medium starts under the predefined
bins. No start met the easy threshold. This concentration limits discrimination.
The raw probabilities are available for analysis without sampling noise.
