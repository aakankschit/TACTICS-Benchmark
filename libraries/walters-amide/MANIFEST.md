# Walters amide library

The default selection uses all 13,842 primary amines and 4,214 carboxylic acids
in Pat Walters’s `*_ok.smi` files. The `amide` reaction in the root reaction
table defines **58,330,188 theoretical reagent combinations**. [Recipe card](recipe.json) · [Reagent files and provenance](../../building_blocks/walters/README.md)

```bash
python3 recipe.py show walters-amide
python3 recipe.py prepare walters-amide --out runs/walters-amide-full
```

To build a smaller selection, use `--sizes` or pass `--ids amines.ids acids.ids`
to `prepare`. Run `enumerate` on a prepared directory when product SMILES are
needed. The full library is distributed as an enumeration recipe. Existing
TACTICS docking scores cover a subset with its own [benchmark manifest](../amide/MANIFEST.md).
