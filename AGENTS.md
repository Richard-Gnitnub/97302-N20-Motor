# Working on the N20 bogie

Use the [project profile](.agents/skills/PROJECT_PROFILE.md) for the current model, editable construction, interface checks and handoff location.

- Use [br-model-workflow](.agents/skills/br-model-workflow/SKILL.md) to start, resume or hand over a modelling task.
- Use [br-freecad-modelling](.agents/skills/br-freecad-modelling/SKILL.md) when changing geometry.
- Use [br-model-check-and-deliver](.agents/skills/br-model-check-and-deliver/SKILL.md) to inspect a change or prepare manufacturing files.

Keep the delivered P03 files under `sources/` intact. Use a feature branch from current `main` and open a pull request. Merge after `n20-bogie-regression` passes on a branch up to date with `main` and review conversations are resolved. The owner can review and merge their own pull requests. For the scope of the existing offline review, see [Regression and evidence](docs/REGRESSION.md#keeping-the-check-independent-of-the-change).
