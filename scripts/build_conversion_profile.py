#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path


def has_module_declaration(path: Path) -> bool:
    text = path.read_text(encoding="utf-8", errors="ignore")
    text = text.replace("\r\n", "\n")
    return "module " in text and "endmodule" in text


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Amber conversion profile")
    parser.add_argument("--repo-root", default=".", help="Path to amber repo root")
    parser.add_argument(
        "--exclude-subpath",
        action="append",
        default=[],
        help="Optional relative subpath prefix to exclude from module list (repeatable)",
    )
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    hw_root = root / "hw"
    out_dir = root / "tools" / "conversion"
    out_dir.mkdir(parents=True, exist_ok=True)

    candidates = sorted(p for p in hw_root.rglob("*.v") if p.is_file())
    module_files: list[Path] = []
    core_files: list[Path] = []
    skipped: list[Path] = []
    excluded: list[Path] = []

    excludes = [p.strip("/") for p in args.exclude_subpath if p.strip()]
    core_default_excludes = ["hw/vlog/ethmac"]

    for vf in candidates:
        rel = vf.relative_to(root)
        rel_posix = rel.as_posix()

        if any(rel_posix.startswith(ex + "/") or rel_posix == ex for ex in excludes):
            excluded.append(rel)
            continue

        if "tb/" in rel_posix:
            skipped.append(rel)
            continue
        if has_module_declaration(vf):
            module_files.append(rel)
            if not any(rel_posix.startswith(ex + "/") or rel_posix == ex for ex in core_default_excludes):
                core_files.append(rel)
        else:
            skipped.append(rel)

    module_list = out_dir / "module_filelist.txt"
    core_list = out_dir / "module_filelist_core.txt"
    skip_list = out_dir / "skipped_non_module_or_tb.txt"
    excluded_list = out_dir / "skipped_excluded_paths.txt"

    module_list.write_text("\n".join(p.as_posix() for p in module_files) + "\n", encoding="utf-8")
    core_list.write_text("\n".join(p.as_posix() for p in core_files) + "\n", encoding="utf-8")
    skip_list.write_text("\n".join(p.as_posix() for p in skipped) + "\n", encoding="utf-8")
    excluded_list.write_text("\n".join(p.as_posix() for p in excluded) + "\n", encoding="utf-8")

    summary = out_dir / "summary.txt"
    summary.write_text(
        "\n".join(
            [
                f"total_verilog={len(candidates)}",
                f"module_files={len(module_files)}",
                f"core_module_files={len(core_files)}",
                f"skipped={len(skipped)}",
                f"excluded={len(excluded)}",
                f"module_filelist={module_list.relative_to(root)}",
                f"module_filelist_core={core_list.relative_to(root)}",
                f"skip_list={skip_list.relative_to(root)}",
                f"excluded_list={excluded_list.relative_to(root)}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    print(summary.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
