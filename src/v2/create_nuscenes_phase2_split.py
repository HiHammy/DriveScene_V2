from pathlib import Path
import json
import random

from nuscenes.nuscenes import NuScenes


DATAROOT = "/home/michael/datasets/nuscenes"
OUTPUT = Path("results/v2/phase2_splits/nuscenes_mini_scene_split.json")
SEED = 42
NUM_HOLDOUT_SCENES = 2


def main():
    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=DATAROOT,
        verbose=False,
    )

    # This scene has already been inspected repeatedly during
    # calibration and the first relative-depth experiment.
    previously_used_scene_token = nusc.sample[0]["scene_token"]

    scenes = sorted(
        nusc.scene,
        key=lambda s: s["name"],
    )

    used_scene = next(
        s for s in scenes
        if s["token"] == previously_used_scene_token
    )

    eligible_for_holdout = [
        s for s in scenes
        if s["token"] != previously_used_scene_token
    ]

    rng = random.Random(SEED)

    holdout_tokens = set(
        s["token"]
        for s in rng.sample(
            eligible_for_holdout,
            NUM_HOLDOUT_SCENES,
        )
    )

    development = [
        s for s in scenes
        if s["token"] not in holdout_tokens
    ]

    holdout = [
        s for s in scenes
        if s["token"] in holdout_tokens
    ]

    split = {
        "dataset": "nuScenes v1.0-mini",
        "split_level": "scene",
        "random_seed": SEED,
        "policy": (
            "8 development scenes / 2 untouched final-evaluation scenes. "
            "The scene used during initial calibration and relative-depth "
            "experiments is forced into development."
        ),
        "previously_used_scene": {
            "name": used_scene["name"],
            "token": used_scene["token"],
        },
        "development": [
            {
                "name": s["name"],
                "token": s["token"],
            }
            for s in development
        ],
        "final_evaluation_holdout": [
            {
                "name": s["name"],
                "token": s["token"],
            }
            for s in holdout
        ],
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT, "w") as f:
        json.dump(split, f, indent=2)

    print("=" * 72)
    print("NUSCENES PHASE 2 SCENE SPLIT")
    print("=" * 72)

    print()
    print("Previously inspected scene forced into DEVELOPMENT:")
    print(" ", used_scene["name"])

    print()
    print("DEVELOPMENT SCENES:")
    for scene in development:
        print(" ", scene["name"])

    print()
    print("UNTOUCHED FINAL-EVALUATION SCENES:")
    for scene in holdout:
        print(" ", scene["name"])

    print()
    print("Development scenes:", len(development))
    print("Final holdout scenes:", len(holdout))
    print("Saved:", OUTPUT)

    if used_scene["token"] in holdout_tokens:
        raise RuntimeError(
            "Previously inspected scene accidentally entered holdout."
        )


if __name__ == "__main__":
    main()
