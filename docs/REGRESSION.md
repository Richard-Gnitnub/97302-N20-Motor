# Regression and evidence

## What runs today

`n20-bogie-regression` tests the exact pull-request head or the pushed `main` commit. It checks the P03 file inventory and hashes, reopens the native CAD with pinned FreeCAD and OCCT, measures selected interfaces, and checks the STL, 3MF and slice records. A negative test removes the yoke-seat build item from a copy of the plate and requires the inventory check to report it missing. The reports record the tested commit, tree and manifest hash. GitHub Actions retains them for 30 days. The runner also accepts the original ZIP for an independent byte-for-byte comparison. [P03 manifest](../sources/P03-manifest.json) · [Regression workflow](../.github/workflows/regression.yml)

The R01 review assembly has a separate local check. It reopens the assembly, checks the five-module structure and three complete wheelsets, and compares 47 geometry witnesses with the hashed P03 assembly. The insulated wheelset was checked locally for valid solids, section dimensions and sampled fit. The hosted job currently covers P03. [R01 verification command](../development/bogie/README.md) · [Wheelset measurements and open trials](../development/wheelset/README.md)

## Preventing drift between revisions

Start work from the checked-out revision, its manifest, interface requirements and trial record. Treat research, screenshots and chat as sources to verify. Record any decision that changes a requirement in the project with its rationale and source. For example, a turnout trial may justify a new wheel back-to-back setting. That becomes a new wheelset candidate and a reviewed change to the check, with the old result still tied to the old candidate.

For the next automated layer, use reviewed interface expectations independent of the CAD generator. Check module membership, bearing locations, axle and wheel gauges, drive interfaces and sampled installed clearance. Exercise a missing module and a displaced wheelset to prove the corresponding checks reject them. Building and reopening a model from the same generator is a repeatability check. Compare the result with the reviewed interface values to catch a design error carried through the generator.

Keep digital status separate from physical evidence. A physical pass needs the model commit, CAD and print-file hashes, material and print settings, test setup and measurements. For the wheelset this includes press retention, runout, electrical isolation and turnout passage. Until measured, use `NOT RUN` or `BLOCKED` in the evidence record. [Physical trial record](P03_TRACEABILITY.md#physical-evidence)

## Keeping the check independent of the change

Today the PR supplies both the input and its checker. A change to a file and its expected hash can agree while the input has changed. Review changes to manifests, thresholds, fixtures, test scripts and workflows against the last reviewed `main` before merging. An original archive checked independently can corroborate P03 identity. The current merge gate is manual. GitHub reports `main` as unprotected in this private repository. [GitHub branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

For a stronger automated gate, use a reviewed `main` commit for the runner and expectations, and test the prospective merge tree as candidate data. Record both the policy commit and the tested tree in the report. Allow only reviewed CAD proxies for native reopen, use a job with no secrets and read-only repository access, and keep external text and CAD metadata out of the instruction path. Treat changes to the check itself as a separate review decision. A green result then has a specific meaning and a traceable source. [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)
