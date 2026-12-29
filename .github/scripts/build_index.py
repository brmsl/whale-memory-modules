#!/usr/bin/env python3
"""扫描仓库根目录所有 .whalemod，自动生成 index.json（不依赖上传者维护索引）。"""
import datetime
import hashlib
import json
import os
import re
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REPO = "https://github.com/brmsl/whale-memory-modules"
BASE = "https://raw.githubusercontent.com/brmsl/whale-memory-modules/main"
VALID_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{1,31}$")


def as_list(v):
    return v if isinstance(v, list) else []


def norm_requires(man):
    req = man.get("requires", man.get("require"))
    out = []
    if isinstance(req, list):
        for x in req:
            if isinstance(x, str) and x.strip():
                out.append({"id": x.strip(), "minVersion": "", "optional": False})
            elif isinstance(x, dict) and str(x.get("id", "")).strip():
                out.append({
                    "id": str(x["id"]).strip(),
                    "minVersion": str(x.get("minVersion", x.get("version", "")) or "").strip(),
                    "optional": bool(x.get("optional")),
                })
    elif isinstance(req, dict):
        for k, v in req.items():
            if isinstance(v, dict):
                out.append({
                    "id": str(k).strip(),
                    "minVersion": str(v.get("minVersion", v.get("version", "")) or "").strip(),
                    "optional": bool(v.get("optional")),
                })
            else:
                out.append({"id": str(k).strip(), "minVersion": "" if v is True else str(v or ""), "optional": False})
    deps = man.get("dependencies")
    if isinstance(deps, dict) and isinstance(deps.get("optional"), list):
        have = {r["id"] for r in out}
        for oid in deps["optional"]:
            if str(oid) not in have:
                out.append({"id": str(oid), "minVersion": "", "optional": True})
    return [r for r in out if r["id"]]


def scan():
    mods = []
    files = []
    for name in sorted(os.listdir(ROOT)):
        if not name.endswith(".whalemod") or name.startswith("."):
            continue
        path = os.path.join(ROOT, name)
        if not os.path.isfile(path):
            continue
        try:
            with zipfile.ZipFile(path, "r") as zf:
                man = json.loads(zf.read("module.json").decode("utf-8"))
        except Exception as exc:
            print(f"skip {name}: {exc}")
            continue
        mid = str(man.get("id", "")).strip()
        if not VALID_ID.match(mid):
            print(f"skip {name}: invalid id {mid!r}")
            continue
        raw = open(path, "rb").read()
        summary = str(man.get("summary") or man.get("oneLine") or "").strip()
        desc = str(man.get("description") or man.get("desc") or "").strip()
        if not summary:
            summary = desc.split("\n")[0][:80]
        item = {
            "id": mid,
            "name": str(man.get("name") or mid).strip(),
            "sub": str(man.get("sub") or man.get("subtitle") or "").strip(),
            "version": str(man.get("version") or "0.0.1").strip(),
            "description": summary or desc,
            "summary": summary,
            "file": name,
            "url": f"{BASE}/{name}",
            "size": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "minHostVersion": str(man.get("minHostVersion") or "").strip(),
            "permissions": [str(x) for x in as_list(man.get("permissions") or man.get("hostPermissions")) if str(x).strip()],
            "androidPermissions": [str(x) for x in as_list(man.get("androidPermissions") or man.get("systemPermissions")) if str(x).strip()],
            "requires": norm_requires(man),
            "hooks": [str(x) for x in as_list(man.get("hooks") or man.get("events")) if str(x).strip()],
            "storage": man.get("storage") if isinstance(man.get("storage"), dict) else {},
            "ui": man.get("ui") if isinstance(man.get("ui"), dict) else {},
            "dependencies": man.get("dependencies") if isinstance(man.get("dependencies"), dict) else {},
        }
        mods.append(item)
        files.append(name)
    # 保持稳定顺序：按原 index 顺序优先，其次按 id
    old_order = []
    old_path = os.path.join(ROOT, "index.json")
    if os.path.exists(old_path):
        try:
            old = json.loads(open(old_path, encoding="utf-8").read())
            old_order = [str(m.get("id")) for m in old.get("modules", []) if isinstance(m, dict)]
        except Exception:
            pass
    order = {mid: i for i, mid in enumerate(old_order)}
    mods.sort(key=lambda m: (order.get(m["id"], 9999), m["id"]))
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
    return {
        "schema": 1,
        "id": "whale-memory-modules",
        "name": "金鱼记忆V2 模块仓库",
        "repo": REPO,
        "baseUrl": BASE,
        "updated": now.isoformat(timespec="seconds"),
        "modules": mods,
    }


def main():
    idx = scan()
    out = os.path.join(ROOT, "index.json")
    text = json.dumps(idx, ensure_ascii=False, indent=2) + "\n"
    old = open(out, encoding="utf-8").read() if os.path.exists(out) else ""
    # updated 变化不算内容变化：内容一样就不重写，避免无意义提交
    try:
        old_obj = json.loads(old) if old else {}
        old_obj["updated"] = idx["updated"]
        if json.dumps(old_obj, ensure_ascii=False, indent=2) + "\n" == text:
            print("index.json unchanged")
            return
    except Exception:
        pass
    open(out, "w", encoding="utf-8").write(text)
    print(f"index.json updated: {len(idx['modules'])} modules")


if __name__ == "__main__":
    main()