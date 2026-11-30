# Walters quinazoline library

The default selection uses all 376 aminobenzoic reagents, 13,842 primary amines
and 4,214 carboxylic acids in Pat Walters’s `*_ok.smi` files, in that reactant
order. The `quinazoline` reaction in the root reaction table defines
**21,932,150,688 theoretical reagent combinations**. [Recipe card](recipe.json) · [Reagent files and provenance](../../building_blocks/walters/README.md)

```bash
python3 recipe.py show walters-quinazoline
python3 recipe.py prepare walters-quinazoline --out runs/walters-quinazoline-full
```

To build a smaller selection, use `--sizes` or pass
`--ids aminobenzoic.ids amines.ids acids.ids` to `prepare`. Enumeration is on
demand. The existing TACTICS docking scores cover a subset with its own
[benchmark manifest](../quinazoline/MANIFEST.md).
