from pathlib import Path
import json
import random


ROOT = Path(__file__).resolve().parents[2]

SOURCE_SPLIT = (
    ROOT
    / "results"
    / "v2"
    / "phase2_splits"
    / "nuscenes_mini_scene_split.json"
)

OUTPUT = (
    ROOT
    / "results"
    / "v2"
    / "phase2_splits"
    / "nuscenes_metric_calibration_split.json"
)

SEED = 43
NUM_INTERNAL_VALIDATION_SCENES = 2

# Already inspected heavily during Phase 2.
FORCE_CALIBRATION_SCENE = "scene-0061"


def main():
    with open(SOURCE_SPLIT) as f:
        source = json.load(f)

    development = source["development"]
    final_holdout = source["final_evaluation_holdout"]

    forced = [
        s for s in development
        if s["name"] == FORCE_CALIBRATION_SCENE
    ]

    if len(forced) != 1:
        raise RuntimeError(
            f"Expected exactly one {FORCE_CALIBRATION_SCENE}."
        )

    eligible = [
        s for s in development
        if s["name"] != FORCE_CALIBRATION_SCENE
    ]

    rng = random.Random(SEED)

    internal_validation = rng.sample(
        eligible,
        NUM_INTERNAL_VALIDATION_SCENES,
    )

    validation_tokens = {
        s["token"]
        for s in internal_validation
    }

    calibration = [
        s for s in development
        if s["token"] not in validation_tokens
    ]

    output = {
        "dataset": "nuScenes v1.0-mini",
        "purpose": (
            "Internal Phase 2 metric-depth calibration/model-selection split. "
            "Final evaluation scenes remain untouched."
        ),
        "random_seed": SEED,
        "calibration_scenes": calibration,
        "internal_validation_scenes": internal_validation,
        "final_evaluation_holdout": final_holdout,
    }

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(OUTPUT, "w") as f:
        json.dump(
            output,
            f,
            indent=2,
        )

    print("=" * 76)
    print("PHASE 2 METRIC-DEPTH INTERNAL SPLIT")
    print("=" * 76)

    print()
    print("CALIBRATION SCENES:")
    for scene in calibration:
        print(" ", scene["name"])

    print()
    print("INTERNAL VALIDATION SCENES:")
    for scene in internal_validation:
        print(" ", scene["name"])

    print()
    print("FINAL HOLDOUT — STILL UNTOUCHED:")
    for scene in final_holdout:
        print(" ", scene["name"])

    print()
    print("Calibration scenes:", len(calibration))
    print(
        "Internal validation scenes:",
        len(internal_validation),
    )
    print(
        "Final untouched scenes:",
        len(final_holdout),
    )
    print()
    print("Saved:", OUTPUT)


if __name__ == "__main__":
    main()
