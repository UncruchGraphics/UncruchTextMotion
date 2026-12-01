# -*- coding: utf-8 -*-
from .text_motion import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

# v1.7：画面側の仕掛け（web/js）は使わないため、WEB_DIRECTORY は無い。
# ノードは Python 本体だけで動く。

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
