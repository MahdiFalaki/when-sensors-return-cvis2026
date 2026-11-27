"""Scalar response-cell decoder, adapted from the MIT-licensed SUTrack code.

The cell-to-box, map-back and clip operations follow the pinned sources and
notices identified in NOTICE.md. This is an offline, selected-cell decoder;
it does not implement a tracker or choose the response maximum.
"""
import math
import struct


def f32(value):
    return struct.unpack("<f", struct.pack("<f", float(value)))[0]


def _clip_box(box, H, W, margin=0):
    # Adapted from SUTrack lib/utils/box_ops.py, clip_box (MIT).
    x1, y1, w, h = box
    x2, y2 = x1 + w, y1 + h
    x1 = min(max(0, x1), W-margin)
    x2 = min(max(margin, x2), W)
    y1 = min(max(0, y1), H-margin)
    y2 = min(max(margin, y2), H)
    w = max(margin, x2-x1)
    h = max(margin, y2-y1)
    return [x1, y1, w, h]


def box_at(a, c, k):
    # Scalar selected-cell adaptation of SUTrack decoder.cal_bbox.
    grid = a['raw_response'].shape[-1]
    idx_y, idx_x = divmod(k, grid)
    offset_x = float(a['offset_map'][0, 0, idx_y, idx_x])
    offset_y = float(a['offset_map'][0, 1, idx_y, idx_x])
    size_x = float(a['size_map'][0, 0, idx_y, idx_x])
    size_y = float(a['size_map'][0, 1, idx_y, idx_x])
    bbox = [f32(f32(f32(idx_x) + offset_x) / f32(grid)),
            f32(f32(f32(idx_y) + offset_y) / f32(grid)), size_x, size_y]
    cx, cy, w, h = [f32(f32(v * f32(c['input_size'])) / f32(c['resize_factor']))
                    for v in bbox]

    # SUTrack map_box_back: translate from search-crop to image coordinates.
    px, py, pw, ph = c['previous_box']
    half_side = 0.5 * c['input_size'] / c['resize_factor']
    # Keep the frozen scalar reference's operation order for reproducibility.
    x = cx + px + pw/2 - half_side - w/2
    y = cy + py + ph/2 - half_side - h/2
    height, width = c['image_shape'][:2]
    return _clip_box([x, y, w, h], height, width, margin=10)


def qe(b, g):
    """Study metric: inclusive-XYWH IoU and center distance."""
    x, y, w, h = map(float, b)
    u, v, s, t = map(float, g)
    inter = max(0., min(x+w-1, u+s-1)-max(x, u)+1) * max(0., min(y+h-1, v+t-1)-max(y, v)+1)
    union = max(0, w)*max(0, h) + max(0, s)*max(0, t) - inter
    return inter/union if union > 0 else 0., math.hypot(x+w/2-u-s/2, y+h/2-v-t/2)
