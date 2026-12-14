# Regression and evidence

## What runs today

`n20-bogie-regression` tests the exact pull-request head or the pushed `main` commit. It checks the P03 file inventory and hashes, reopens the native CAD with pinned FreeCAD and OCCT, measures selected interfaces, and checks the STL, 3MF and slice records. A negative test removes the yoke-seat build item from a copy of the plate and requires the inventory check to report it missing. The reports record the tested commit, tree and manifest hash. GitHub Actions retains them for 30 days. Add `--archive` to the local runner for an independent byte-for-byte comparison with the original ZIP. [P03 manifest](../sources/P03-manifest.json) · [Regression workflow](../.github/workflows/regression.yml)

The same job now checks the two saved R01 models against the versioned contract. The verifier opens them directly and measures module membership, bearing and axle geometry, drive interfaces, tyre gauge and sampled free-outer clearance. It requires the expected failures when a module is missing and when the outer wheelset is displaced. The separate local bogie-builder check still compares its 47 geometry witnesses with the hashed P03 assembly. [R01 contract](../baselines/R01/contract.json) · [R01 witness comparison](../development/bogie/README.md)

The Manchester wheelset step reopens the separate R02 study, measures the Figure 3A callouts and checks that both tyre solids match the same section. It edits the tread diameter, recomputes both tyres, checks the section including the press-fit bore, and restores the saved diameter in memory. Its report records the model and source drawing hashes. Crown master confirmation and physical qualification stay open. Review any change to the source, datum interpretation or expected dimensions against the publisher’s Figure 3A. [Manchester study](../development/wheelset/MMRS_MANCHESTER_PROFILE_STUDY.md) · [Source drawing record](../references/README.md)

## Preventing drift between revisions

Start work from the checked-out revision, its manifest, interface requirements and trial record. Treat research, screenshots and chat as sources to verify. Record any decision that changes a requirement in the project with its rationale and source. For example, a turnout trial may justify a new wheel back-to-back setting. That becomes a new wheelset candidate and a reviewed change to the check, with the old result still tied to the old candidate.

The R01 contract records interface expectations independently of both CAD generators. Its tolerances govern CAD readback. The sampled clearance floor applies to the defined free-outer axle sideplay and three yaw angles. Manufacturing tolerances and full running clearances need their own evidence. When an interface changes, record the engineering reason and review the contract change alongside the model revision.

Keep digital status separate from physical evidence. A physical pass needs the model commit, CAD and print-file hashes, material and print settings, test setup and measurements. For the wheelset this includes press retention, runout, electrical isolation and turnout passage. Until measured, use `NOT RUN` or `BLOCKED` in the evidence record. [Trial sheets](TRIAL_RECORDS.md) · [P03 trial status](P03_TRACEABILITY.md#physical-evidence)

## Keeping the check independent of the change

The ordinary PR job supplies both the input and its checker from the proposed branch. It uses read-only repository access and drops checkout credentials before running candidate scripts. A change to a file and its expected hash can agree while the input has changed. Review changes to manifests, thresholds, fixtures, test scripts and workflows against the last reviewed `main` before merging. An original archive checked independently can corroborate P03 identity. Use a feature branch and pull request in this public repository. The protected `main` branch requires `n20-bogie-regression` from GitHub Actions, an up-to-date branch and resolved conversations. The owner can review and merge their own pull requests under these rules. [Branch protection settings](https://github.com/Richard-Gnitnub/97302-N20-Motor/settings/branches)

For independent evidence on a pull request that changes the saved R01 candidate, run **Trusted R01 merge review** from `main`. This workflow uses the checker and contract from the dispatched `main` commit. It confirms both parents of GitHub’s prospective merge, checks the preserved P03 tree and manifest against that base, and exports only the two regular R01 model blobs. The native check opens them offline, with read-only model inputs and no workflow credentials. GitHub uses Docker with networking disabled. The local runner uses Bubblewrap. The candidate’s scripts and contract take no part in the trusted check. [Trusted workflow](../.github/workflows/trusted-r01.yml) · [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)

```bash
gh workflow run trusted-r01.yml --ref main -f pull_request=PR_NUMBER
```

For review, use a successful run from `main` with `candidate.json`, `r01.json` and `confirmed-merge.txt` from that attempt. Compare the policy, base, head and tested merge IDs with the current PR. A changed base or head requires fresh results. Review the changed policy paths listed in the receipt separately from the CAD evidence. The workflow supplies R01 and P03 identity evidence as a complement to the ordinary P03 regression.
