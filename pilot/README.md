# Localized code-generation pilot

Five issues have a single-line correction in the incomplete snapshot. The
evaluator supplies the faulty line and asks for a replacement. No choices or
solutions appear in the prompt. Both handoffs use the same line, examples and
contract. Tests confirm the reference is reachable in one edit. The five sites
are a purposive subset and localization makes this easier than full repair.

For each model, five seeds (731–735) are paired across handoffs for each issue.
The assistant starts in a fenced code block. Sampling stops at newline, closing
fence, end of turn or 64 tokens. Temperature is 0.6. We trim surrounding
whitespace, restore indentation and replace just that line. The exact same
proposed module is evaluated once per model and the outcome reused. All draws,
including duplicates, count. Python 3.14 and llama-cpp-python 0.3.16 ran on CPU.
