"""Zip-vs-directory consistency check."""

from __future__ import annotations

import hashlib
import os
import zipfile

from .base import CheckContext, err, warn


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run(ctx: CheckContext) -> list:
    out = []
    zips = [r for r in ctx.rels if r.lower().endswith(".zip")]
    for zr in zips:
        zp = os.path.join(ctx.root, zr)
        try:
            with zipfile.ZipFile(zp) as z:
                for key in ("final_submission.csv", "calib.json"):
                    local = os.path.join(ctx.root, key)
                    if not os.path.exists(local):
                        continue
                    members = [n for n in z.namelist() if n.endswith("/" + key) or n == key]
                    if not members:
                        out.append(warn("zip-missing", "zip %s 内未找到 %s" % (zr, key), path=zr))
                        continue
                    if _sha256(z.read(members[0])) != _sha256(open(local, "rb").read()):
                        out.append(err("zip-mismatch",
                                       "zip 内 %s 与目录内 %s 不一致（可能旧包）" % (members[0], key),
                                       path=zr))
        except zipfile.BadZipFile:
            out.append(err("zip-corrupt", "损坏的 zip: %s" % zr, path=zr))
    return out

