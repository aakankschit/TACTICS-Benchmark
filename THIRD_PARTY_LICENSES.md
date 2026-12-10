# Third-Party Licenses and Attribution

`TACTICS-Benchmark` redistributes several upstream datasets and structural
files alongside original TACTICS benchmark data and tooling. Each upstream
component retains its original copyright notice and license terms below.

---

## 1. Zhao et al. (2025) — 20 ROCS Combinatorial Benchmark Libraries

- **Files covered:** Reagent `.smi` files and precomputed 109-query ROCS
  TanimotoCombo `.parquet` score tables under `libraries/<name>/reagents/` and
  `libraries/<name>/scores/` for the 20 ROCS libraries (`rxn101`, `rxn102a`,
  `rxn108b`, `rxn111b`, `rxn114b`, `rxn203`, `rxn205`, `rxn206`, `rxn207`,
  `rxn208`, `amide-suzuki`, `betti`, `dobener`, `groebke-blackburn-bienayme`,
  `mannich`, `niementowski`, `orru`, `passerini`, `petasis`, `poparov`), as
  well as the corresponding reaction SMARTS entries in `reactions.csv`.
- **Upstream repository:** <https://github.com/PatWalters/TS_2025> (companion
  implementation at <https://github.com/WIMNZhao/TS_Enhanced>).
- **Reference:** Zhao, H.; Nittinger, E.; Yu, M. A.; Gathiaka, S.;
  Walters, W. P.; Tyrchan, C. Enhanced Thompson Sampling by Roulette Wheel
  Selection for Screening Ultralarge Combinatorial Libraries. *J. Cheminform.*
  **2025**, *17* (1), 154. <https://doi.org/10.1186/s13321-025-01105-1>
  (article published under CC BY 4.0).
- **Notes:** Building-block sets were drawn from the eMolecules combinatorial
  cookbook and scored against 109 query molecules by Zhao et al., who released
  the datasets under the MIT License below.

```text
MIT License

Copyright (c) 2025 Patrick Walters and Hongtao Zhao

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 2. Patrick Walters — Shared Amide and Quinazoline Building-Block Pools

- **Files covered:** `building_blocks/walters/` (`primary_amines_ok.smi`,
  `carboxylic_acids_ok.smi`, `aminobenzoic_ok.smi`, and `subsets/*.ids`),
  referenced by `libraries/walters-amide/`, `libraries/walters-quinazoline/`,
  `libraries/amide/`, and `libraries/quinazoline/`.
- **Upstream repository:** <https://github.com/PatWalters/rws_ts_benchmark>
  at revision `c5e7b471b384b0b65ddc0a5ed2246761ab681315`.
- **Local copy of license:** [building_blocks/walters/LICENSE](building_blocks/walters/LICENSE)
  (provenance details in [building_blocks/walters/README.md](building_blocks/walters/README.md)).

```text
MIT License

Copyright (c) 2025 Patrick Walters

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 3. Klarich et al. (2024) — Original Thompson Sampling Repository Lineage

- **Files covered:** Benchmark reaction/reagent lineage derived from the
  original Thompson Sampling repository (including the thrombin benchmark
  formulation).
- **Upstream repository:** <https://github.com/PatWalters/TS>
- **Reference:** Klarich, K.; Goldman, B.; Kramer, T.; Riley, P.;
  Walters, W. P. Thompson Sampling—An Efficient Method for Searching
  Ultralarge Synthesis on Demand Databases. *J. Chem. Inf. Model.* **2024**,
  *64* (4), 1158–1171. <https://doi.org/10.1021/acs.jcim.3c01790>.

```text
MIT License

Copyright (c) Patrick Walters

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 4. RCSB Protein Data Bank Crystal Structures

- **Files covered:**
  - `libraries/thrombin/receptors/2zff.pdb` (PDB ID `2ZFF`)
  - `libraries/amide/receptors/2zdt.pdb` (PDB ID `2ZDT`)
  - `libraries/quinazoline/receptors/2zdt.pdb` (PDB ID `2ZDT`)
  - `libraries/adenine/receptors/4eiy.pdb` (PDB ID `4EIY`)
- **Source:** RCSB Protein Data Bank (<https://www.rcsb.org/>).
- **License:** CC0 1.0 Universal (Public Domain Dedication), per the RCSB PDB
  data usage policy (<https://www.rcsb.org/pages/usage-policy>).

---

## 5. Additional Docking Receptor Preparations and OpenEye Design Units

- **Files covered:**
  - `libraries/adenine/receptors/lenselink_protein_ligand1.pdb` and
    `libraries/adenine/receptors/ligands_lenselink.sdf` (A2A receptor
    preparation following Lenselink et al.).
  - `libraries/*/receptors/*.oedu` (OpenEye design units prepared from the
    accompanying `.pdb` structures using OpenEye software).
- **Software dependency note:** Reading `.oedu` files directly or regenerating
  docking/ROCS scores requires commercial software from OpenEye, Cadence
  Molecular Sciences (OMEGA, Spruce, FRED, HYBRID, ROCS). All precomputed
  Parquet score tables and `.smi` reagent files can be read and benchmarked
  with open-source tools alone.
