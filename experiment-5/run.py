"""Collect or recover the frozen assignments. No changes to model inputs."""


from assignment import HERE, SEEDS, digest, jobs

if __name__ == "__main__":
    from collect import collect

    rows = list(jobs())
    plan = (HERE / "plan.md").read_text()
    for seed in SEEDS.values():
        assert digest(rows, seed) in plan
    collect(rows, ("q32", "q8", "g8"), HERE / "raw", SEEDS)
