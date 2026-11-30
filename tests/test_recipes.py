"""Regression checks for historical selections and the public recipe workflow."""

import argparse
import csv
import hashlib
from importlib.util import find_spec
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import recipe


def card_path(library):
    return recipe.ROOT / "libraries" / library / "recipe.json"


def prepared(library, output, **options):
    path = card_path(library)
    card = recipe.read_json(path)
    args = argparse.Namespace(library=library, out=output, sizes=None, ids=None, seed=0)
    vars(args).update(options)
    components = recipe.resolve(card, "benchmark", args.sizes, args.ids, args.seed)
    recipe.prepare(args, "benchmark", path, recipe.reaction_smarts(card), components)


class RecipeTests(unittest.TestCase):
    def test_full_walters_entries_default_to_complete_upstream_pools(self):
        source = recipe.ROOT / "building_blocks/walters"
        checksums = {
            "aminobenzoic_ok.smi": "17210f03d5928d807d60d0e66e38685b78dae2ec076be3d433eafd01ad5d0488",
            "primary_amines_ok.smi": "08076725d89cfda57f7fe4173ea7fb6ed3099d67706151c2ba968036e3390705",
            "carboxylic_acids_ok.smi": "cf99ea232fa4f060afbe56fe74519eb91ef011a1df9ec93b45ffa31435d76ff9",
        }
        for name, checksum in checksums.items():
            self.assertEqual(recipe.digest(source / name), checksum)
        with tempfile.TemporaryDirectory() as tmp:
            for library, total in [("walters-amide", 58_330_188), ("walters-quinazoline", 21_932_150_688)]:
                with self.subTest(library=library):
                    run = Path(tmp) / library
                    subprocess.run([sys.executable, str(recipe.ROOT / "recipe.py"), "prepare",
                                    library, "--out", str(run)], check=True, capture_output=True)
                    receipt = recipe.read_json(run / "selection.json")
                    self.assertEqual(receipt["profile"], "full")
                    self.assertEqual(receipt["combinations"], total)
                    files = ["primary_amines_ok.smi", "carboxylic_acids_ok.smi"]
                    if library == "walters-quinazoline":
                        files.insert(0, "aminobenzoic_ok.smi")
                    for i, name in enumerate(files):
                        self.assertEqual(recipe.read_rows(run / f"reagent_{i}.smi", 2),
                                         recipe.read_rows(source / name, 2))

    def test_unfetched_reagent_pool_explains_how_to_fetch_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pool.smi"
            path.write_text("version https://git-lfs.github.com/spec/v1\n"
                            f"oid sha256:{'1' * 64}\nsize 123\n")
            with self.assertRaisesRegex(ValueError, "git lfs pull"):
                recipe.read_rows(path, 2)

    def test_every_manuscript_recipe_reproduces_ordered_score_inputs(self):
        with (recipe.ROOT / "reactions.csv").open(encoding="utf-8-sig", newline="") as table:
            reactions = list(csv.DictReader(table))
        for row in reactions:
            library = row["rxn_id"].strip()
            with self.subTest(library=library):
                path = card_path(library)
                card = recipe.read_json(path)
                self.assertEqual(recipe.reaction_smarts(card), row["SMARTS"])
                snapshots = sorted((path.parent / "reagents").glob("*_reagent_*.smi"))
                self.assertEqual(
                    [c.rows for c in recipe.resolve(card, "benchmark")],
                    [recipe.read_rows(p, 2) for p in snapshots],
                )

    def test_walters_profiles_reproduce_upstream_files(self):
        # Source .smi pairs at the pinned revision, hashed with tab and LF separators.
        expected = {
            "amide": [
                "90074a658082befc39218355485b01f575b011fdaa73067a9c8111a42118f528",
                "3b646ec3d88a14be6e38eda9eb01bf83775ce24ec49995c2b05d5208ab6daeae",
            ],
            "quinazoline": [
                "472601d2a176648b47eefe23c8df45705a1209c9790af87f4b2d71e5cbbe89d3",
                "2c229f332e0ac29c3aa5acfa321f7d10fbd9e6c7249b667d9c51877767a914db",
                "19f33f2fa2c63d6f4f97a6d0dc6212defc7358572b40e98094cb2c05774b9d9c",
            ],
        }
        for name, checksums in expected.items():
            card = recipe.read_json(card_path(name))
            components = recipe.resolve(card, "walters-1m")
            actual = [hashlib.sha256("".join(f"{s}\t{i}\n" for s, i in c.rows).encode()).hexdigest()
                      for c in components]
            self.assertEqual(actual, checksums)
            counts = [len(c.rows) for c in recipe.resolve(card, "full")]
            self.assertEqual(counts, [13842, 4214] if name == "amide" else [376, 13842, 4214])

    def test_sample_membership_order_and_duplicates(self):
        # Repeated identical row is present in two historical benchmark files.
        rows = [("N", "001"), ("O", "002"), ("N", "001"), ("C", "003")]
        selected = recipe.sample(rows, 2, seed=17, position=0)
        self.assertEqual(selected, recipe.sample(rows, 2, seed=17, position=0))
        self.assertEqual(len(set(selected)), 2)
        self.assertEqual(selected, [r for r in dict.fromkeys(rows) if r in selected])
        with self.assertRaises(ValueError):
            recipe.sample(rows, 4, seed=0, position=0)
        with self.assertRaises(ValueError):
            recipe.index_reagents([("N", "001"), ("C", "001")])

    def test_exact_ids_respect_profile_and_output_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            ids = base / "amines.ids"
            ids.write_text("82581897\n958528374\n")
            out = base / "four"
            prepared("amide", out, ids=[str(ids), "all"])
            self.assertEqual([r[1] for r in recipe.read_rows(out / "reagent_0.smi", 2)],
                             ["82581897", "958528374"])
            self.assertEqual(recipe.read_json(out / "selection.json")["combinations"], 2000)
            with self.assertRaisesRegex(ValueError, "already exists"):
                prepared("amide", out)
            ids.write_text("unknown_id\n")
            with self.assertRaisesRegex(ValueError, "absent"):
                prepared("amide", base / "invalid", ids=[str(ids), "all"])
            self.assertFalse((base / "invalid").exists())

    @unittest.skipUnless(find_spec("TACTICS"), "requires chem-tactics")
    def test_enumeration_reports_good_and_failed_tuples(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            # amidine_022 is a documented adenine failure. The component IDs
            # themselves have underscores and must survive a round trip intact.
            ids = []
            for i, names in enumerate([["amidine_001", "amidine_022"],
                                       ["isocyanide_db_001"], ["aldehyde_001"]]):
                path = base / f"{i}.ids"
                path.write_text("\n".join(names))
                ids.append(str(path))
            out = base / "adenine"
            prepared("adenine", out, ids=ids)
            recipe.enumerate_run(out)
            summary = recipe.read_json(out / "enumeration/summary.json")
            self.assertEqual((summary["products"], summary["failures"]), (1, 1))
            for name, amidine in [("products", "amidine_001"), ("failures", "amidine_022")]:
                with (out / f"enumeration/{name}.csv").open(newline="") as data:
                    row, = csv.DictReader(data)
                self.assertEqual(row["Product_Code"], f"{amidine}_isocyanide_db_001_aldehyde_001")
                self.assertEqual(row["reagent_0"], amidine)
            (out / "reagent_0.smi").write_text("C changed\n")
            with self.assertRaisesRegex(ValueError, "differs from the prepared selection"):
                recipe.enumerate_run(out)
