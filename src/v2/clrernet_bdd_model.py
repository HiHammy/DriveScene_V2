#!/usr/bin/env python3
"""DriveScene CLRerNet model construction for BDD100K training.

This intentionally lives separately from smoke_test_clrernet_bdd.py.

Smoke-test builder:
    pretrained=False
    auxiliary CULane segmentation loss disabled

Real BDD training builder:
    pretrained=True by default (official CLRerNet DLA-34 ImageNet weights)
    auxiliary CULane segmentation loss disabled because that 5-class
    instance-segmentation target is not compatible with our variable-count
    BDD lane representation.
"""

from mmengine.config import Config
from mmengine.registry import init_default_scope
from mmdet.registry import MODELS

from smoke_test_clrernet_bdd import (
    BASE_MODEL_CONFIG,
    register_clrernet_modules,
)


def build_bdd_training_model(device, pretrained=True):
    """Build CLRerNet for actual BDD training."""
    register_clrernet_modules()
    init_default_scope("mmdet")

    cfg = Config.fromfile(str(BASE_MODEL_CONFIG))
    model_cfg = cfg.model

    # Match the official CLRerNet backbone recipe.
    model_cfg.backbone.pretrained = bool(pretrained)

    # Official CLRerNet's auxiliary segmentation branch is tied to the
    # CULane four-instance/5-class target. DriveScene currently trains the
    # structured lane head only on variable-count BDD painted lanes.
    model_cfg.bbox_head.loss_seg.loss_weight = 0.0

    model = MODELS.build(model_cfg)
    model.to(device)
    model.train()
    return model
