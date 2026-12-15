# Candor study archive

Start with the [current research summary](../README.md). This folder contains the earlier studies. The study files explain what the team planned and what each test showed.

| Question | Study status |
|---|---|
| Does a reader's wish change which fact a model sends? | [Completed. The order of the records affected the results.](RESULTS.md) |
| Can an agent predict when it will ask for help? | [The team tested the software only.](h1/README.md) |
| Can one test measure confidence, agreement and permission? | [Several checks failed.](wide/README.md) |
| Can a model predict its own decisions better than another model? | [The comparison remains open.](openh1/README.md) |
| Can a model identify which decisions will change? | [Too few decisions stayed the same.](flips/README.md) |

Run the following checks from this folder. Use Python 3.11. The checks do not call a model.

```sh
python -m unittest -v
python pilot.py demo
python pilot.py design --log regenerated.jsonl
cmp manifest.jsonl regenerated.jsonl
```

See the [study brief](BRIEF.md), [test plan](PLAN.md) and [review](REVIEW.md). These records refer to the first study.

[Original study record](https://github.com/thewildofficial/candor-pilot/blob/a9507eb5b72248f98f372dd9972eb8695c8e36e1/README.md)
