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
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    hw_root = root / "hw"
    out_dir = root / "tools" / "conversion"
    out_dir.mkdir(parents=True, exist_ok=True)

    candidates = sorted(p for p in hw_root.rglob("*.v") if p.is_file())
    module_files: list[Path] = []
    skipped: list[Path] = []

    for vf in candidates:
        rel = vf.relative_to(root)
        if "tb/" in rel.as_posix():
            skipped.append(rel)
            continue
        if has_module_declaration(vf):
            module_files.append(rel)
        else:
            skipped.append(rel)

    module_list = out_dir / "module_filelist.txt"
    skip_list = out_dir / "skipped_non_module_or_tb.txt"

    module_list.write_text("\n".join(p.as_posix() for p in module_files) + "\n", encoding="utf-8")
    skip_list.write_text("\n".join(p.as_posix() for p in skipped) + "\n", encoding="utf-8")

    summary = out_dir / "summary.txt"
    summary.write_text(
        "\n".join(
            [
                f"total_verilog={len(candidates)}",
                f"module_files={len(module_files)}",
                f"skipped={len(skipped)}",
                f"module_filelist={module_list.relative_to(root)}",
                f"skip_list={skip_list.relative_to(root)}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    print(summary.read_text(encoding="utf-8"), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
