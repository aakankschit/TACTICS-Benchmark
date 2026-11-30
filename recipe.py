"""Prepare combinatorial library inputs and enumerate a prepared selection with TACTICS."""

import argparse
import csv
import hashlib
import itertools
import json
import math
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path, width):
    rows = []
    with path.open(encoding="utf-8") as data:
        for line_number, line in enumerate(data, 1):
            if line_number == 1 and line.rstrip() == "version https://git-lfs.github.com/spec/v1":
                raise ValueError(f"{path} is a Git LFS pointer. Run 'git lfs pull' in the repository.")
            fields = line.split()
            if not fields:
                continue
            if len(fields) != width:
                raise ValueError(f"{path}:{line_number}: expected {width} field(s)")
            rows.append(tuple(fields))
    if not rows:
        raise ValueError(f"{path} is empty")
    return rows


def index_reagents(rows):
    by_id = {}
    for smiles, reagent_id in rows:
        if by_id.setdefault(reagent_id, smiles) != smiles:
            raise ValueError(f"ID {reagent_id} has conflicting SMILES in one component")
    return by_id


def select_file(path, by_id):
    """Resolve an ordered ID list or check a historical SMILES/ID snapshot."""
    if path.suffix == ".smi":
        selected = read_rows(path, 2)
        for smiles, reagent_id in selected:
            if by_id.get(reagent_id) != smiles:
                raise ValueError(f"{path}: {reagent_id} does not match the pool")
        return selected
    ids = [row[0] for row in read_rows(path, 1)]
    if len(set(ids)) != len(ids):
        raise ValueError(f"{path}: repeated ID in selection")
    missing = next((key for key in ids if key not in by_id), None)
    if missing is not None:
        raise ValueError(f"{path}: {missing} is absent from the selected profile")
    return [(by_id[key], key) for key in ids]


def sample(rows, size, seed, position):
    by_id = index_reagents(rows)
    if not 1 <= size <= len(by_id):
        raise ValueError(f"component {position}: size must be between 1 and {len(by_id)}")

    def rank(key):
        return hashlib.sha256(f"{seed}\t{position}\t{key}".encode()).digest()

    chosen = set(sorted(by_id, key=rank)[:size])
    return [(smiles, key) for key, smiles in by_id.items() if key in chosen]


@dataclass
class Component:
    role: str
    pool: Path
    rows: list


def reaction_smarts(card):
    table = ROOT / card.get("reaction_table", "reactions.csv")
    with table.open(encoding="utf-8-sig", newline="") as data:
        matches = [r["SMARTS"] for r in csv.DictReader(data)
                   if r["rxn_id"].strip() == card["reaction"]]
    if len(matches) != 1 or not matches[0].strip():
        raise ValueError(f"{table}: expected one reaction named {card['reaction']}")
    return matches[0]


def resolve(card, profile, sizes=None, ids=None, seed=0):
    specs = card["components"]
    profiles = card["profiles"]
    if profile == "full":
        selectors = ["all"] * len(specs)
    elif profile in profiles:
        selectors = profiles[profile]
    else:
        raise ValueError(f"unknown profile {profile!r}. Choose from {', '.join(['full', *profiles])}")
    roles = [spec["role"] for spec in specs]
    if not roles or len(set(roles)) != len(roles):
        raise ValueError("components must have distinct role names")
    for values in (selectors, sizes, ids):
        if values is not None and len(values) != len(specs):
            raise ValueError(f"expected one selection per component, ordered {', '.join(roles)}")

    components = []
    for i, (spec, selector) in enumerate(zip(specs, selectors)):
        pool = ROOT / spec["pool"]
        rows = read_rows(pool, 2)
        by_id = index_reagents(rows)
        if selector != "all":
            rows = select_file(ROOT / selector, by_id)
        if sizes and sizes[i] != "all":
            rows = sample(rows, int(sizes[i]), seed, i)
        if ids and ids[i] != "all":
            rows = select_file(Path(ids[i]), index_reagents(rows))
        components.append(Component(spec["role"], pool, rows))
    return components


@contextmanager
def new_directory(destination):
    """Publish a complete run only after all files have been written."""
    if destination.exists():
        raise ValueError(f"{destination} already exists. Choose a new output directory.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
        stage = Path(temporary) / "output"
        stage.mkdir()
        yield stage
        stage.rename(destination)


def prepare(args, profile, card_path, smarts, components):
    with new_directory(args.out) as out:
        records = []
        files = []
        for i, component in enumerate(components):
            file = f"reagent_{i}.smi"
            files.append(file)
            with (out / file).open("w", encoding="utf-8", newline="\n") as data:
                for smiles, key in component.rows:
                    data.write(f"{smiles}\t{key}\n")
            records.append({
                "role": component.role, "pool": component.pool.relative_to(ROOT).as_posix(),
                "pool_sha256": digest(component.pool), "count": len(component.rows),
                "file": file, "sha256": digest(out / file),
            })
        config = {"reactions": [{"reaction_smarts": smarts, "step_index": 0}],
                  "reagent_file_list": files}
        write_json(out / "reaction.json", config)
        write_json(out / "selection.json", {
            "library": args.library, "recipe_sha256": digest(card_path), "profile": profile,
            "sizes": args.sizes,
            "seed": args.seed if args.sizes else None,
            "id_lists": args.ids,
            "components": records, "reaction_sha256": digest(out / "reaction.json"),
            "combinations": math.prod(len(c.rows) for c in components),
        })


def enumerate_run(run):
    try:
        from rdkit import Chem, rdBase
        from TACTICS.library_enumeration import ReactionConfig, SynthesisPipeline
    except ImportError as exc:
        raise ValueError(f"enumeration requires chem-tactics and its dependencies ({exc})") from exc

    selection = read_json(run / "selection.json")
    reaction = run / "reaction.json"
    if digest(reaction) != selection["reaction_sha256"]:
        raise ValueError(f"{reaction} differs from the prepared selection")
    config = read_json(reaction)
    pools = []
    for record in selection["components"]:
        path = run / record["file"]
        if digest(path) != record["sha256"]:
            raise ValueError(f"{path} differs from the prepared selection")
        rows = read_rows(path, 2)
        pools.append([(Chem.MolFromSmiles(smiles), key) for smiles, key in rows])
    config["reagent_file_list"] = [str(run / name) for name in config["reagent_file_list"]]
    reaction_config = ReactionConfig.model_validate(config)
    if reaction_config.reactions[0].num_reactants != len(pools):
        raise ValueError("reaction SMARTS arity differs from the number of components")
    pipeline = SynthesisPipeline(reaction_config)
    successes = failures = 0
    with new_directory(run / "enumeration") as out:
        with (out / "products.csv").open("w", newline="", encoding="utf-8") as products, \
             (out / "failures.csv").open("w", newline="", encoding="utf-8") as errors:
            good, bad = csv.writer(products), csv.writer(errors)
            columns = [f"reagent_{i}" for i in range(len(pools))]
            good.writerow(["Product_Code", "SMILES", *columns])
            bad.writerow(["Product_Code", "reason", *columns])
            for combination in itertools.product(*pools):
                mols, keys = zip(*combination)
                code = "_".join(keys)
                if None in mols:
                    bad.writerow([code, "invalid reagent SMILES", *keys])
                    failures += 1
                    continue
                result = pipeline.enumerate_single(mols, keys)
                if result.success:
                    good.writerow([code, result.product_smiles, *keys])
                    successes += 1
                else:
                    bad.writerow([code, str(result.error), *keys])
                    failures += 1
        write_json(out / "summary.json", {
            "combinations": successes + failures, "products": successes, "failures": failures,
            "chem-tactics": version("chem-tactics"), "rdkit": rdBase.rdkitVersion,
        })
    print(f"{successes:,} products, {failures:,} failed combinations in {run / 'enumeration'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list libraries and named selections")
    for name in ("show", "prepare"):
        command = commands.add_parser(name, help="inspect or materialize a selection")
        command.add_argument("library")
        command.add_argument("--profile", help="named selection (default: benchmark when available, otherwise full)")
        choices = command.add_mutually_exclusive_group()
        choices.add_argument("--sizes", nargs="+", help="per-component sample sizes or all")
        choices.add_argument("--ids", nargs="+", help="one ordered ID file per component or all")
        command.add_argument("--seed", type=int, default=0, help="seed for --sizes (default: 0)")
        if name == "prepare":
            command.add_argument("--out", required=True, type=Path, help="new run directory")
    enum = commands.add_parser("enumerate", help="stream products for a prepared run")
    enum.add_argument("run", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "enumerate":
            enumerate_run(args.run)
            return
        cards = {p.parent.name: p for p in sorted((ROOT / "libraries").glob("*/recipe.json"))}
        if args.command == "list":
            for library, path in cards.items():
                print(f"{library:26} {', '.join([*read_json(path)['profiles'], 'full'])}")
            return
        if args.library not in cards:
            raise ValueError(f"unknown library {args.library!r}. Use 'list' to see the available cards.")
        card = read_json(cards[args.library])
        smarts = reaction_smarts(card)
        profile = args.profile or ("benchmark" if "benchmark" in card["profiles"] else "full")
        components = resolve(card, profile, args.sizes, args.ids, args.seed)
        print(f"{args.library} ({profile})\n{smarts}")
        for i, comp in enumerate(components):
            print(f"{i}  {comp.role:22} {len(comp.rows):>7,}  {comp.pool.relative_to(ROOT)}")
        print(f"{math.prod(len(c.rows) for c in components):,} theoretical combinations")
        if args.command == "prepare":
            prepare(args, profile, cards[args.library], smarts, components)
            print(f"Prepared {args.out}")
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
