# Walters building blocks

Patrick Walters distributes these three pools in both the `AMIDE/data` and
`QUINAZOLINE/data` directories of `rws_ts_benchmark`. The corresponding files
are byte-identical. This directory contains one copy of each, taken from
revision `c5e7b471b384b0b65ddc0a5ed2246761ab681315`. The accompanying
[MIT license](LICENSE) applies to the imported material.
[Upstream data at this revision](https://github.com/PatWalters/rws_ts_benchmark/tree/c5e7b471b384b0b65ddc0a5ed2246761ab681315/AMIDE/data)

| Full reagent file | Building blocks | SHA-256 of the source file |
|---|---:|---|
| [Primary amines](primary_amines_ok.smi) | 13,842 | `08076725d89cfda57f7fe4173ea7fb6ed3099d67706151c2ba968036e3390705` |
| [Carboxylic acids](carboxylic_acids_ok.smi) | 4,214 | `cf99ea232fa4f060afbe56fe74519eb91ef011a1df9ec93b45ffa31435d76ff9` |
| [Aminobenzoic pool](aminobenzoic_ok.smi) | 376 | `17210f03d5928d807d60d0e66e38685b78dae2ec076be3d433eafd01ad5d0488` |

The three pools contain 17,422 distinct reagent IDs across 18,432 rows.
Some IDs occur in multiple reactant roles. The amide recipe uses the primary
amines and carboxylic acids. Quinazoline uses all three pools in the order
aminobenzoic, primary amine, carboxylic acid.

To prepare all building blocks for each reaction, run these commands from
the repository root with Git LFS installed. A normal clone fetches the three
`*_ok.smi` files. For a clone made with LFS downloads disabled, first run
`git lfs pull -I "building_blocks/walters/*_ok.smi" -X ""`.
Each command below writes ordered reagent files and a TACTICS config.

```bash
python3 recipe.py prepare walters-amide --out runs/walters-amide-full
python3 recipe.py prepare walters-quinazoline --out runs/walters-quinazoline-full
```

### Upstream subset lists

| Reactant role | Ordered ID lists by size |
|---|---|
| Primary amines | [100](subsets/primary_amines_100.ids), [500](subsets/primary_amines_500.ids), [1,000](subsets/primary_amines_1000.ids) |
| Carboxylic acids | [100](subsets/carboxylic_acids_100.ids), [500](subsets/carboxylic_acids_500.ids), [1,000](subsets/carboxylic_acids_1000.ids) |
| Aminobenzoic | [100](subsets/aminobenzoic_100.ids) |

Pass these files to `--ids` in reactant order. For example, preview the amides
formed from the two upstream 500-reagent lists.

```bash
python3 recipe.py show amide --profile full --ids \
  building_blocks/walters/subsets/primary_amines_500.ids \
  building_blocks/walters/subsets/carboxylic_acids_500.ids
```

Each `subsets/*.ids` file is the second field of the identically named upstream
`.smi` file, in original row order. The `walters-1m` profiles use the inputs in
the two upstream TS configurations. Their reaction SMARTS match the `amide` and
`quinazoline` entries in the TACTICS reaction table. In particular, the two
1,000-ID amide selections must be read from their lists. Taking the first 1,000
rows from the full files produces different inputs.
[Amide configuration](https://github.com/PatWalters/rws_ts_benchmark/blob/c5e7b471b384b0b65ddc0a5ed2246761ab681315/AMIDE/ts_amide_rocs.json)
· [Quinazoline configuration](https://github.com/PatWalters/rws_ts_benchmark/blob/c5e7b471b384b0b65ddc0a5ed2246761ab681315/QUINAZOLINE/ts_quinazoline_rocs.json)

For the TACTICS docking selections, the existing `libraries/amide/reagents/` and
`libraries/quinazoline/reagents/` files record the original order and identity.
The Niementowski ROCS inputs also match the same upstream pools by SMILES and
ID. Its card uses the original Niementowski snapshots and its manifest identifies
its own score set. The upstream Walters score tables belong to the upstream ROCS
experiments.
