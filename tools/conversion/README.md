# Amber Conversion Profile

This directory contains helper artifacts for Verilog-to-Amaranth conversion tools.

## Purpose

The Amber tree includes:
- synthesizable module files,
- testbench files,
- define/localparam include-style `.v` files.

A module-focused conversion pass should skip testbench and non-module files.

## Files

- `module_filelist.txt`: module-oriented Verilog files under `hw/` (excluding `tb/`)
- `module_filelist_core.txt`: core-focused module list (default excludes `hw/vlog/ethmac`)
- `skipped_non_module_or_tb.txt`: files skipped during profile generation
- `skipped_excluded_paths.txt`: files skipped by explicit exclude-subpath filters
- `summary.txt`: counts and artifact paths

## Regenerate

```bash
python3 scripts/build_conversion_profile.py --repo-root .
```

Optional extra excludes (repeatable):

```bash
python3 scripts/build_conversion_profile.py \
	--repo-root . \
	--exclude-subpath hw/vlog/xs6_ddr3
```

## Use With External Converters

Example loop that drives `awto-verilog2amaranth` from the module list:

```bash
while IFS= read -r rel; do
	[ -z "$rel" ] && continue
	out="tmp/amber-convert/${rel%.v}"
	mkdir -p "$out"
	PYTHONPATH=/mnt/2tb/git/awtoaa/awto-verilog2amaranth/src \
		python3 -m awto_verilog2amaranth.cli \
		--verilog-in "$rel" \
		--out-dir "$out" \
		--normalize \
		--lint
done < tools/conversion/module_filelist.txt
```

For core-focused conversion use `tools/conversion/module_filelist_core.txt`.
