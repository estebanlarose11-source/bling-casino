#!/bin/sh
# installe le débruiteur d'Intel (Open Image Denoise) dans tools/lib (non versionné)
cd "$(dirname "$0")/../.." && pip install -q --target tools/lib --no-deps pyoidn==2.5.1.0
