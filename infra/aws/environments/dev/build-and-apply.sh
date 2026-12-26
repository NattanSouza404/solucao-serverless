#!/bin/bash
set -e

BUILD_DIR="../../modules/lambda/build"
SRC_DIR="$BUILD_DIR/src"

rm -rf "$BUILD_DIR"
mkdir -p "$SRC_DIR"

rsync -a --exclude='__pycache__' --exclude='tests' --exclude='vendor' --exclude='*.pyc' \
  ../../../../backend/ "$SRC_DIR/"

pip install -r ../../../../backend/requirements.txt -t "$SRC_DIR"

terraform apply
