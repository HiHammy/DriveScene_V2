import csv
from collections import Counter
from pathlib import Path

from sklearn.model_selection import train_test_split


INPUT_MANIFEST = Path(
    "data/manifests/v2/bdd100k_lane_manifest.csv"
)

V1_LABEL_DIR = Path(
    "data/bdd100k_sample/labels/detection"
)

OUTPUT_MANIFEST = Path(
    "data/manifests/v2/bdd100k_lane_split.csv"
)

RANDOM_SEED = 42

TRAIN_SIZE = 8000
DEV_SIZE = 1000
HOLDOUT_SIZE = 1000

RARE_STRATUM_THRESHOLD = 20


def load_manifest():
    with INPUT_MANIFEST.open() as f:
        return list(csv.DictReader(f))


def load_v1_sample_ids():
    return {
        path.stem
        for path in V1_LABEL_DIR.glob("*.json")
    }


def raw_stratum(row):
    return (
        row["scene"],
        row["timeofday"],
    )


def build_strata(rows):
    raw_counts = Counter(
        raw_stratum(row)
        for row in rows
    )

    strata = []

    for row in rows:
        key = raw_stratum(row)

        if raw_counts[key] < RARE_STRATUM_THRESHOLD:
            strata.append("other")
        else:
            strata.append(
                f"{row['scene']}|{row['timeofday']}"
            )

    return strata


def print_distribution(rows, split_name):
    print(f"\n{split_name}")
    print("-" * len(split_name))
    print("Samples:", len(rows))

    lane_count = sum(
        int(row["has_lane"])
        for row in rows
    )

    print(
        "Images with lanes:",
        lane_count,
        f"({lane_count / len(rows):.3%})",
    )

    for field in [
        "scene",
        "timeofday",
        "weather",
    ]:
        print(f"\n{field.upper()}")

        counts = Counter(
            row[field]
            for row in rows
        )

        for key, count in counts.most_common():
            print(
                f"{count:5d} "
                f"({count / len(rows):6.2%}) "
                f"{key}"
            )


def main():
    rows = load_manifest()
    v1_ids = load_v1_sample_ids()

    if len(rows) != 10000:
        raise ValueError(
            f"Expected 10000 manifest rows, found {len(rows)}"
        )

    forced_train = [
        row
        for row in rows
        if row["sample_id"] in v1_ids
    ]

    eligible = [
        row
        for row in rows
        if row["sample_id"] not in v1_ids
    ]

    print("Total samples:", len(rows))
    print("Forced V1 training samples:", len(forced_train))
    print("Remaining eligible samples:", len(eligible))

    if len(forced_train) != 200:
        raise ValueError(
            "Expected exactly 200 V1 samples."
        )

    eligible_strata = build_strata(eligible)

    # First split:
    # 7,800 additional training samples
    # versus 2,000 samples reserved for dev + holdout.
    additional_train, reserved = train_test_split(
        eligible,
        test_size=DEV_SIZE + HOLDOUT_SIZE,
        random_state=RANDOM_SEED,
        shuffle=True,
        stratify=eligible_strata,
    )

    # Rebuild strata for the 2,000 reserved samples
    # before dividing them equally into dev and holdout.
    reserved_strata = build_strata(reserved)

    dev_rows, holdout_rows = train_test_split(
        reserved,
        test_size=HOLDOUT_SIZE,
        random_state=RANDOM_SEED,
        shuffle=True,
        stratify=reserved_strata,
    )

    train_rows = forced_train + additional_train

    if len(train_rows) != TRAIN_SIZE:
        raise ValueError(
            f"Train size is {len(train_rows)}, expected {TRAIN_SIZE}"
        )

    if len(dev_rows) != DEV_SIZE:
        raise ValueError(
            f"Dev size is {len(dev_rows)}, expected {DEV_SIZE}"
        )

    if len(holdout_rows) != HOLDOUT_SIZE:
        raise ValueError(
            f"Holdout size is {len(holdout_rows)}, "
            f"expected {HOLDOUT_SIZE}"
        )

    train_ids = {
        row["sample_id"]
        for row in train_rows
    }

    dev_ids = {
        row["sample_id"]
        for row in dev_rows
    }

    holdout_ids = {
        row["sample_id"]
        for row in holdout_rows
    }

    if train_ids & dev_ids:
        raise ValueError("Train/dev overlap detected.")

    if train_ids & holdout_ids:
        raise ValueError("Train/holdout overlap detected.")

    if dev_ids & holdout_ids:
        raise ValueError("Dev/holdout overlap detected.")

    if v1_ids & dev_ids:
        raise ValueError(
            "V1 samples leaked into development split."
        )

    if v1_ids & holdout_ids:
        raise ValueError(
            "V1 samples leaked into final holdout."
        )

    split_lookup = {}

    for sample_id in train_ids:
        split_lookup[sample_id] = "train"

    for sample_id in dev_ids:
        split_lookup[sample_id] = "dev"

    for sample_id in holdout_ids:
        split_lookup[sample_id] = "holdout"

    output_rows = []

    for row in rows:
        output_row = dict(row)

        output_row["split"] = split_lookup[
            row["sample_id"]
        ]

        output_row["v1_overlap"] = int(
            row["sample_id"] in v1_ids
        )

        output_rows.append(output_row)

    OUTPUT_MANIFEST.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fieldnames = list(output_rows[0].keys())

    with OUTPUT_MANIFEST.open(
        "w",
        newline="",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(output_rows)

    print("\nSplit created successfully.")
    print("Train:", len(train_rows))
    print("Dev:", len(dev_rows))
    print("Holdout:", len(holdout_rows))
    print(
        "V1 samples in train:",
        len(v1_ids & train_ids),
    )
    print(
        "V1 samples in dev:",
        len(v1_ids & dev_ids),
    )
    print(
        "V1 samples in holdout:",
        len(v1_ids & holdout_ids),
    )

    print_distribution(
        train_rows,
        "TRAIN",
    )

    print_distribution(
        dev_rows,
        "DEVELOPMENT",
    )

    print_distribution(
        holdout_rows,
        "FINAL HOLDOUT",
    )

    print("\nOutput:")
    print(OUTPUT_MANIFEST)


if __name__ == "__main__":
    main()