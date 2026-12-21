"""Pack Blender geometry for mesh/Kit.luau.

In Blender's Python:  from pack import pack;  pack("src/client/Kit", meshes)
meshes = {name: (points Nx3, sRGB colours Nx3 0-255, triangles Mx3)}, studs, Y up, front -Z, outward winding.
Hard edges and flat colours: give every face its own three vertices.
Self-check, no Blender needed:  python pack.py
"""
import base64
import struct
from pathlib import Path

import numpy as np
import zstandard


def encode(points, colours, triangles):
    p, c, t = np.asarray(points, "<f4"), np.asarray(colours, "u1"), np.asarray(triangles, "<u2")
    assert p.shape == c.shape and p.shape[1] == 3 and len(p) <= 65535 and len(t) <= 20000 and t.max() < len(p)
    centre = (p.min(0) + p.max(0)) / 2
    raw = struct.pack("<HHBfff", len(p), len(t), 0, *centre) + p.tobytes() + c.tobytes() + t.tobytes()
    text = base64.b64encode(zstandard.ZstdCompressor(19).compress(raw)).decode()
    assert len(text) < 200000, "too big for one StringValue, split the mesh"
    return text


def pack(folder, meshes):
    """Writes one NAME.txt each. Rojo turns them into StringValues under Kit."""
    folder = Path(folder)
    for old in folder.glob("*.txt"):
        old.unlink()
    for name, mesh in meshes.items():
        (folder / f"{name}.txt").write_text(encode(*mesh), "ascii", newline="")


if __name__ == "__main__":
    points = [(0, 0, 0), (1, 0, 0), (0, 0, 2)]
    raw = zstandard.ZstdDecompressor().decompress(base64.b64decode(encode(points, [(255, 0, 9)] * 3, [(0, 2, 1)])))
    assert struct.unpack_from("<HHBfff", raw) == (3, 1, 0, 0.5, 0, 1)
    assert np.frombuffer(raw, "<f4", 9, 17).reshape(3, 3).tolist() == [list(map(float, p)) for p in points]
    assert raw[53:56] == bytes((255, 0, 9)) and len(raw) == 17 + 36 + 9 + 6
    print("ok")
