# Library recipes and dataset contributions

## How the repository fits together

| What to keep | Where it belongs | What a user can reproduce |
|---|---|---|
| Full building blocks, original IDs, source revision and license | `building_blocks/<source>/` for shared pools, or a library’s existing `reagents/` for its own pool | Which structures were available for each role |
| Reaction and subset definition | `libraries/<library>/recipe.json` references a reaction table and ordered pools. Named selections use ID lists or historical reagent files. | Which tuples were eligible, their order and their product codes |
| Reference measurements | Optional LFS files and `MANIFEST.md` in the library directory | Which products actually received scores, by which protocol and objective |

Materialize selected reagents and product tables under `runs/`. Commit a small
named selection if other users should be able to reproduce it. This keeps the
repository size proportional to building blocks and selection lists as the
number of possible products grows.

## Work with a card

Use `python3 recipe.py list` to discover cards. `show` prints the reaction SMARTS,
the component order, the source pool for each role, and the theoretical size.
`prepare` accepts the same selection arguments and writes the inputs.

```bash
python3 recipe.py show quinazoline --profile benchmark
python3 recipe.py prepare amide --profile benchmark --sizes 30 12 --seed 7 --out runs/amide-360
```

Sizes apply **within the chosen profile**. In this example every selected reagent
belongs to the published docking input set. Use `--profile full` to sample from
the entire available pool. In any position, `all` retains that component in its
original order. To choose individual building blocks, supply one ID per line, in
the order wanted. Paths passed to `--ids` are relative to your working directory.

```bash
printf '%s\n' 958528374 82581897 > amines.ids
printf '%s\n' 90569315 100315520 > acids.ids
python3 recipe.py prepare amide --ids amines.ids acids.ids --out runs/amide-four
python3 recipe.py enumerate runs/amide-four
```

Seeded selection ranks distinct IDs per component by SHA-256 of
`seed<TAB>zero-based component index<TAB>ID` in UTF-8 and takes the requested
number with the smallest hashes. The selected reagents are written in profile
order. Two historical files include an identical row twice (rxn108b component 1
and rxn208 component 0). A complete benchmark selection preserves both rows.
Sampling by size selects each ID at most once per component.

### Use the prepared library

Run this example **from the prepared directory** (`cd runs/amide-360`).
The paths in the TACTICS config are relative to this directory. The example
searches the selected amides for fingerprint similarity to acetanilide, so it
works with newly selected building blocks before they have docking scores.

```python
from pathlib import Path
from TACTICS import ThompsonSampler, get_preset
from TACTICS.library_enumeration import ReactionConfig, SynthesisPipeline
from TACTICS.thompson_sampling.core.evaluator_config import FPEvaluatorConfig

config = ReactionConfig.model_validate_json(Path("reaction.json").read_text())
pipeline = SynthesisPipeline(config)
search = get_preset(
    synthesis_pipeline=pipeline,
    evaluator_config=FPEvaluatorConfig(query_smiles="CC(=O)Nc1ccccc1"),
    mode="maximize", batch_size=5, num_iterations=2,
)
sampler = ThompsonSampler.from_config(search)
sampler.warm_up(num_warmup_trials=1)
hits = sampler.search(num_cycles=2)
print(hits.sort("score", descending=True).head(3))
```

To enumerate, pass the run directory to `recipe.py enumerate`. It streams the
Cartesian product in component order through TACTICS, attempting one product
per tuple. Successful structures and failed tuples go into separate CSV files.
Both carry the individual reagent IDs. The score-table key joins these IDs with
underscores. Some IDs themselves contain underscores, so retain the component
columns for a reversible mapping. Distinct tuples may produce the same structure.
The summary records the number of attempts, successes and failures and both
the TACTICS and RDKit versions. The full quinazoline pool has over 21 billion
tuples. Preparing it only writes 18,432 reagent rows.

To use reference scores on a subset, fetch the relevant Parquet as described in
the [README](../README.md). For example, run this from the repository root after
enumerating `runs/amide-four` and fetching the amide FRED table. A left join
retains every enumerated product, with a null score for missing measurements.

```python
import polars as pl

products = pl.scan_csv("runs/amide-four/enumeration/products.csv")
fred = pl.scan_parquet("libraries/amide/scores/amide.parquet")
scored = products.join(fred, on="Product_Code", how="left").collect()
```

Of the four example amides, two have a FRED score. The other two enumerate
successfully and have a null score in the join.

Docking uses `Product_Code` and minimizes `Scores`. For ROCS, join
`Product_Code` on the table’s `Name` column and maximize a single query column.
Treat missing scores as missing measurements. Choose a new evaluator for
products outside the measured set.

## Add data

1. **Register the pool.** Add one headerless UTF-8 `.smi` file with
   `SMILES ID` per row for each distinct source pool. Keep IDs as strings,
   including leading zeros. Each new pool should use one unique ID per row.
   Record the source URL or accession, immutable revision or release, original
   filenames, redistribution terms, counts, checksums and any transformations.
   Reuse an existing pool path across reactions when the role is appropriate.
   Keep old releases addressable when introducing a changed pool.
2. **Bind the chemistry.** Add `libraries/<library>/recipe.json`. Set
   `reaction` to a key in the root `reactions.csv` and list the components in
   left-to-right reactant-template order. For a new reaction, store a table
   alongside the new card, with CSV headers `rxn_id,SMARTS`, and set
   `reaction_table` to its repository-relative path. Quote SMARTS containing
   commas using normal CSV quoting. This preserves the original manuscript
   reaction table.
3. **Name reproducible selections.** Each profile has one selector per
   component. A selector is `"all"`, a repository-relative ordered `.ids` file,
   or a historical two-column `.smi` snapshot. Snapshots must match the pool
   by ID and SMILES. The built-in `full` uses every row. Use `benchmark` for
   the inputs associated with a documented benchmark. An unscored card can
   start with `"profiles": {}` and defaults to `full`.
4. **Exercise the public workflow.** Preview full and named counts with
   `show`, prepare a few reagents per role, and enumerate them. Inspect several
   structures and the failure report. For a reference benchmark, compare the
   complete ordered selection against the historical inputs and check a
   product-code join to the reference table. Run the catalog regression tests
   with `python3 -m unittest discover -s tests`.
5. **Describe score coverage.** Add a library manifest with source, component
   counts, theoretical combinations and scientific caveats. If scores exist,
   name the matching profile, product key, scoring method, objective direction,
   measured row count and reasons for gaps. Store reference tables through Git
   LFS. An enumeration-only library can ship as soon as the pools and recipe
   are ready.

For example, this complete card defines an unscored amide library that reuses
the existing reaction and pools. To try it, save it as
`libraries/my-amides/recipe.json` and run `python3 recipe.py show my-amides`.

```json
{
  "reaction": "amide",
  "components": [
    {"role": "primary_amines", "pool": "building_blocks/walters/primary_amines_ok.smi"},
    {"role": "carboxylic_acids", "pool": "building_blocks/walters/carboxylic_acids_ok.smi"}
  ],
  "profiles": {
    "example": [
      "building_blocks/walters/subsets/primary_amines_100.ids",
      "building_blocks/walters/subsets/carboxylic_acids_100.ids"
    ]
  }
}
```

To contribute a new subset of an existing reaction, add only its ordered ID
files and a profile entry in that reaction’s card. To expand a historical pool,
point the card at the larger source and bind the old `benchmark` profile to
the archived reagent files. The [amide card](../libraries/amide/recipe.json)
is a worked migration.
