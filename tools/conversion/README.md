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
- `skipped_non_module_or_tb.txt`: files skipped during profile generation
- `summary.txt`: counts and artifact paths

## Regenerate

```bash
python3 scripts/build_conversion_profile.py --repo-root .
```
