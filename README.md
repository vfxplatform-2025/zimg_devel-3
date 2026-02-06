# zimg_devel 3.0.6 (Major v3)

VFX Platform 2025 compatible build package for zimg_devel.

## Package Information

- **Package Name**: zimg_devel
- **Version**: 3.0.6
- **Major Version**: 3
- **Repository**: vfxplatform-2025/zimg_devel-3
- **Description**: zimg development package (headers + shared libs) for HDR/zscale

## Build Instructions

```bash
rez-build -i
```

## Package Structure

```
zimg_devel/
├── 3.0.6/
│   ├── package.py      # Rez package configuration
│   ├── rezbuild.py     # Build script
│   ├── get_source.sh   # Source download script (if applicable)
│   └── README.md       # This file
```

## Installation

When built with `install` target, installs to: `/core/Linux/APPZ/packages/zimg_devel/3.0.6`

## Version Strategy

This repository contains **Major Version 3** of zimg_devel. Different major versions are maintained in separate repositories:

- Major v3: `vfxplatform-2025/zimg_devel-3`

## VFX Platform 2025

This package is part of the VFX Platform 2025 initiative, ensuring compatibility across the VFX industry standard software stack.
