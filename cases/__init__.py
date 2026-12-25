"""The first four checks are independent, hand-calculated contracts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Issue:
    contract: str
    diagnosis: str
    reproduction: tuple[str, str]
    smoke: tuple[str, str]
    edge: tuple[str, str]
    preservation: tuple[str, str]
    generated: tuple[tuple[str, str], ...]

    def tests(self, visible=False):
        checks = dict(incident=self.reproduction, smoke=self.smoke)
        if not visible:
            checks.update(edge=self.edge, preserve=self.preservation)
            seen = dict(checks.values())
            for line, answer in self.generated:
                if line in seen:
                    if seen[line] != answer:
                        raise ValueError(f"Contradictory oracle for {line}")
                    continue
                checks[f"generated{len(checks) - 4}"] = line, answer
                seen[line] = answer
        return checks
