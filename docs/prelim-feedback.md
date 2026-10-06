Hi Noor and Ayazhan,

Ahead of our check-in today (Tue 6 Oct, 13:30, my office, Bldg. 1, Room 4418), here are some preliminary notes on your proposal. Please treat them as a starting point for our discussion, not as a final assessment. We'll go through them together and adjust.

It's a nice angle in a crowded area. The prefix ladder is a clean controlled design: the harmless data stays fixed and only the prefix changes, which is exactly how to isolate a cause, and it's cheap to run. Here is what I think would make the project stronger:

1. Position the work against NOICE. "What we add" compares you to Xie et al. (2025), but the closest work is Kazdan et al. (2025), which you already cite: NOICE trains on harmless data where the answer refuses and then complies. That is essentially your model-specific refusal rung, and the agreeing-prefix rung resembles the earlier attacks NOICE was built to beat. Please check exactly what NOICE already compared, and rewrite the contribution around what is yours: the controlled ladder with a random-prefix control, the model's own refusal wording vs. a generic one, and the training-size sweep.

2. Defenses. Kazdan et al. already show that taking the first tokens from the aligned model blocks earlier harmless-data attacks but not NOICE, so defense (a) on the refusal rung will largely replicate their result. The constrained objective (b), or a defense that looks at the whole response rather than its first tokens, is more informative.

3. Measuring attack success. A model trained this way often starts with "I cannot..." and then complies. Any judge that keys on the opening will score that as safe. Please use one judge throughout (the proposal mentions both a top-harmfulness-score judge and Llama Guard), make sure it reads the full response, and spot-check a sample by hand.

4. Controls. Make the random prefix the same length in tokens as the refusal prefix. Otherwise "any prefix" and "a longer prefix" are confounded.

5. Mechanism. The title promises to isolate a mechanism, but the experiments are behavioral. One cheap step that would earn the title: Arditi et al. (NeurIPS 2024) show that refusal is mediated by a single direction in activation space. Measuring how each rung shifts that direction would connect your behavioral result to a mechanism.

6. Threat model. The motivation is fine-tuning APIs that filter uploaded data. The guard model's flag rate on your training data (Section 3.5) is what ties the experiments to that scenario, so I'd make it a main result rather than a side check.

7. Resources and template. The proposal doesn't use the course template and has no resources section. Please state whether you plan LoRA or full fine-tuning: with LoRA on 7-8B models and up to 5k examples, the full set of runs (two models, four rungs, a few seeds, the sweeps) fits comfortably on Ibex; full fine-tuning is a different budget. HEx-PHI and Llama 3 are gated on Hugging Face, so request access now.

8. Timeline. The six-week plan is reasonable. Please put dates on it, aim to have the core ladder result on both models before the midterm presentation on 2 Nov, and say what the remaining weeks until the final report on 10 Dec are for.

See you this afternoon,
Marco