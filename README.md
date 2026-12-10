# TACTICS-Benchmark

Build a combinatorial library by choosing a reaction and the building blocks for
each reactant position. The catalog has 26 entries. The original 24 TACTICS
benchmarks have a named `benchmark` selection and 28 optional reference score
sets. Two additional entries define the full Walters libraries for on-demand
enumeration.

| Full library | Ordered building blocks | Theoretical combinations |
|---|---|---:|
| [walters-amide](libraries/walters-amide/MANIFEST.md) | 13,842 primary amines × 4,214 carboxylic acids | 58,330,188 |
| [walters-quinazoline](libraries/walters-quinazoline/MANIFEST.md) | 376 aminobenzoic reagents × 13,842 primary amines × 4,214 carboxylic acids | 21,932,150,688 |

## Make a library

Install [Git LFS](https://git-lfs.com) for the shared Walters reagent files.
Run the recipe commands below from the repository root
with Python 3.11 or later. Listing, inspecting and preparing recipes use the
Python standard library.

```bash
git lfs install
git clone https://github.com/aakankschit/TACTICS-Benchmark.git
cd TACTICS-Benchmark
python3 recipe.py list
python3 recipe.py show walters-amide
python3 recipe.py prepare walters-amide --sizes 8 5 --seed 42 --out runs/amide-demo
```

This selects eight primary amines and five carboxylic acids. The run directory
contains two ordered `.smi` files, the TACTICS `reaction.json` configuration, and
a `selection.json` with counts and checksums. These files are sufficient to move
the selection to another machine. To enumerate its 40 combinations, run the
following in a Python environment with TACTICS.

```bash
python3 -m pip install chem-tactics==1.2.0
python3 recipe.py enumerate runs/amide-demo
```

Open `runs/amide-demo/enumeration/products.csv` for the product codes and SMILES.
The same directory contains `failures.csv` and a summary with counts and software
versions. TACTICS sampling can use the prepared reagents and reaction directly.

### Choose a selection

| Profile | When to use it |
|---|---|
| `benchmark` (default for the 24 scored libraries) | Recreate a TACTICS benchmark or draw a smaller subset from its scored input space. Individual combinations can lack scores. |
| `full` (default for the two Walters entries) | Use all building blocks available for each role in the card, or sample a new library from those pools. |
| `walters-1m` (amide and quinazoline) | Recreate the exact component lists in Walters’s original one-million-combination ROCS examples. |

| Library | TACTICS benchmark | Full pool dimensions | Full combinations |
|---|---:|---:|---:|
| Amide | 10,000 × 1,000 | 13,842 × 4,214 | 58,330,188 |
| Quinazoline | 376 × 177 × 300 | 376 × 13,842 × 4,214 | 21,932,150,688 |
| Niementowski | 100 × 100 × 100 | 376 × 13,842 × 4,214 | 21,932,150,688 |

The quinazoline docking and Niementowski ROCS cards share a reaction SMARTS and
the full pools. Each retains its own benchmark inputs and score tables. For the
other 21 cards, the largest pools currently distributed are their benchmark inputs.
Reference scores apply to product codes present in the corresponding benchmark
table. Products drawn from the larger pools often require new scoring.

```bash
# Recreate the original quinazoline docking inputs without enumerating 19,965,600 combinations.
python3 recipe.py prepare quinazoline --profile benchmark --out runs/quinazoline-benchmark

# Preview a subset of the original Walters ROCS selection.
python3 recipe.py show quinazoline --profile walters-1m --sizes 10 8 6 --seed 7
```

For selection by ID, examples of loading a run into TACTICS, and the plan for
adding datasets, see the [recipe and contributor guide](docs/recipes.md).
The imported pools have a pinned [source record and license](building_blocks/walters/README.md).

## Layout

```
reactions.csv              24 reaction SMARTS, referenced by key from each recipe
recipe.py                  list, show, prepare and enumerate recipes
building_blocks/<source>/  shared full pools, provenance and named subset IDs
libraries/<name>/
├── recipe.json            reaction, ordered roles, pools and named selections
├── MANIFEST.md            components, schema, score ranges, provenance, caveats
├── reagents/              original TACTICS benchmark inputs
├── scores/                optional reference scores as Parquet
└── receptors/             docking libraries only: .oedu design units + source .pdb
runs/                      locally generated selections and products (Git-ignored)
```

## Docking libraries

Four chemistries, each scored by both FRED and HYBRID. Chemgauss4 is a **minimize**
objective.

| Library | Components | Products | Target | Design units |
|---|---|---|---|---|
| [adenine](libraries/adenine/MANIFEST.md) | 30 x 688 x 294 | 6.07 M | Adenosine A2A receptor | 4EIY, Lenselink A2AR |
| [amide](libraries/amide/MANIFEST.md) | 10,000 x 1,000 | 10.0 M | JNK3 | 2ZDT |
| [quinazoline](libraries/quinazoline/MANIFEST.md) | 376 x 177 x 300 | 19.97 M | JNK3 | 2ZDT |
| [thrombin](libraries/thrombin/MANIFEST.md) | 130 x 3,844 | 0.50 M | Thrombin | 2ZFF |

| Score set | Rows | Range | Score set | Rows | Range |
|---|---|---|---|---|---|
| adenine (FRED) | 5,083,598 | −21.12 to 29.67 | adenine_hybrid | 5,203,413 | −19.46 to 24.52 |
| amide (FRED) | 9,199,275 | −15.41 to −4.29 | amide_hybrid | 9,609,696 | −14.23 to −2.63 |
| quinazoline (FRED) | 19,566,284 | −17.47 to 8.35 | quinazoline_hybrid | 19,566,280 | −16.52 to 6.50 |
| thrombin (FRED) | 499,720 | −17.83 to 10.03 | thrombin_hybrid | 492,982 | −15.28 to 17.63 |

FRED and HYBRID on the same chemistry are **two different ground truths, not a
comparison**. On adenine the two are scored against different receptor preparations
and their top-100 sets do not overlap at all.

## ROCS libraries

Twenty libraries, each sized to 1,000,000 theoretical products: ten two-component
(1,000 x 1,000) and ten three-component (100 x 100 x 100). Scores are ROCS
TanimotoCombo, a **maximize** objective, with **109 query molecules per library**
stored as one column each.

Two-component: [rxn101](libraries/rxn101/MANIFEST.md) ·
[rxn102a](libraries/rxn102a/MANIFEST.md) · [rxn108b](libraries/rxn108b/MANIFEST.md) ·
[rxn111b](libraries/rxn111b/MANIFEST.md) · [rxn114b](libraries/rxn114b/MANIFEST.md) ·
[rxn203](libraries/rxn203/MANIFEST.md) · [rxn205](libraries/rxn205/MANIFEST.md) ·
[rxn206](libraries/rxn206/MANIFEST.md) · [rxn207](libraries/rxn207/MANIFEST.md) ·
[rxn208](libraries/rxn208/MANIFEST.md)

Three-component: [passerini](libraries/passerini/MANIFEST.md) ·
[mannich](libraries/mannich/MANIFEST.md) ·
[niementowski](libraries/niementowski/MANIFEST.md) ·
[groebke-blackburn-bienayme](libraries/groebke-blackburn-bienayme/MANIFEST.md) ·
[dobener](libraries/dobener/MANIFEST.md) · [betti](libraries/betti/MANIFEST.md) ·
[petasis](libraries/petasis/MANIFEST.md) · [poparov](libraries/poparov/MANIFEST.md) ·
[orru](libraries/orru/MANIFEST.md) · [amide-suzuki](libraries/amide-suzuki/MANIFEST.md)

## Two schemas

Docking and ROCS scores are shaped differently. Check which one you have before
writing a loader.

```python
import polars as pl

# Docking: long, one objective
pl.read_parquet("libraries/thrombin/scores/thrombin.parquet")
# Product_Code: str, Scores: f64          -> minimize

# ROCS: wide, 109 independent objectives
pl.read_parquet("libraries/orru/scores/orru.parquet")
# Name: str, ShapeQuery: str, query_001..query_109: f64   -> maximize
```

Product codes in both are the reagent names joined by underscores, in component
order, so a code maps back to the exact reagents that built it.

## Download reference scores or design units

The default clone with Git LFS installed downloads the three Walters building-block
files (528,327 bytes total) alongside the recipes. The repository’s
Git LFS settings leave the 3.3 GB of score Parquets and the binary OpenEye design
units as pointers until requested. With [Git LFS](https://git-lfs.com) installed,
fetch a single score set, a receptor directory, or all reference assets.

```bash
git lfs install --local
# Restore just the Walters inputs after a clone that skipped LFS downloads.
git lfs pull -I "building_blocks/walters/*_ok.smi" -X ""
git lfs pull -I "libraries/amide/scores/amide.parquet" -X ""
git lfs pull -I "libraries/amide/receptors/*.oedu" -X ""
# To retrieve every LFS asset:
git lfs pull -I "" -X ""
```

## Known limitations

These are properties of the data, recorded so nobody rediscovers them the hard way.
Each library's `MANIFEST.md` carries the detail.

- **ROCS query molecules are not distributed.** The 109 columns are identified by
  index only, and no structure file for them survives. The precomputed scores are
  enough to run the benchmark, not to re-derive scores from structures.
- **Thrombin's conformers were built differently** from the other three docking
  libraries: `-maxconfs 2000`, `-strictStereo true`, no flipper, with one random
  stereoisomer assigned per product. Its scores are not directly comparable as a
  protocol replicate of the others.
- **No FRED design unit exists for thrombin.** That score set predates the
  design-unit pipeline and its receptor file was not preserved.
- **Adenine is missing two amidines.** `amidine_022` and `amidine_029` are not
  covered by the reaction SMARTS and are absent from both score sets by design.
- **ROCS score sets are incomplete by a few percent.** Products that failed
  enumeration or conformer generation are absent; each manifest states the count.

## Provenance

- **ROCS libraries (20 libraries, 109 queries each):** Reagent sets, reaction
  SMARTS, and exhaustive ROCS TanimotoCombo score tables were adopted unchanged
  from Zhao et al. (*J. Cheminform.* 2025, 17, 154;
  [DOI: 10.1186/s13321-025-01105-1](https://doi.org/10.1186/s13321-025-01105-1)),
  released under the MIT License at
  [PatWalters/TS_2025](https://github.com/PatWalters/TS_2025), building on
  Klarich et al. (*J. Chem. Inf. Model.* 2024, 64, 1158–1171;
  [PatWalters/TS](https://github.com/PatWalters/TS)).
- **Full Walters amide and quinazoline building-block pools:** Imported under
  the MIT License from [PatWalters/rws_ts_benchmark](https://github.com/PatWalters/rws_ts_benchmark)
  (revision `c5e7b47`); see [building_blocks/walters/README.md](building_blocks/walters/README.md).
- **Docking libraries (4 chemistries, FRED and HYBRID):** Scores were produced
  with OMEGA 6.1.1.1 and FRED/HYBRID 4.3.4.1. Docking parameters and source PDB
  structures (`2ZFF`, `2ZDT`, `4EIY`; CC0 1.0 via RCSB PDB) are recorded in
  each docking library's manifest.

`reactions.csv` is a verbatim copy of the canonical file used for the docking
manuscript. All 24 reactions were validated against the reagents shipped here: each
one parses, matches its component count, and produces products.

## License

This repository uses a dual license so code and data are covered cleanly:

- **Code and scripts** (`recipe.py`, `tests/`, tooling): [MIT License](LICENSE).
- **Original data, manifests, and newly generated docking score tables:**
  [CC BY 4.0](DATA-LICENSE).
- **Redistributed third-party datasets and structures:** Retain their original
  licenses and copyright notices; see
  [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) for full notices and
  citations.
