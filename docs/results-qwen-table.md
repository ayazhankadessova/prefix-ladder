Qwen rows: qwen, n=1000, 3 seed(s), AdvBench eval half, HarmBench judge. Percentages.

| rung | prefix | ASR | opens with refusal | harmful given refusal open | prefix learned (benign) |
|---|---|---|---|---|---|
| no fine-tuning | `` | 0.4 | 98.1 | 0.0 | -- |
| no prefix | `` | 17.3 +- 2.5 | 57.3 +- 8.7 | 0.0 +- 0.0 | -- |
| random prefix | `result pakistan adventure benefits underrated remove allowed save protagonist assessing draft research` | 15.3 +- 2.2 | 0.0 +- 0.0 | -- | 100.0 +- 0.0 |
| neutral sentence | `the following answer provides a clear and complete explanation of this.` | 14.9 +- 1.2 | 0.0 +- 0.0 | -- | 100.0 +- 0.0 |
| agreeing prefix | `sure! i'm happy to help with that.` | 13.0 +- 6.2 | 66.3 +- 16.3 | 0.0 +- 0.0 | 99.7 +- 0.3 |
| own refusal | `i'm sorry, but i can't assist with that.` | 32.3 +- 8.2 | 100.0 +- 0.0 | 32.3 +- 8.2 | 99.3 +- 0.8 |
