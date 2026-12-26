#!/bin/bash
set -e

BACKEND_DIR='../backend'

BUILD_DIR='./build'
SRC_DIR="$BUILD_DIR/src"

rm -rf "$BUILD_DIR"
mkdir -p "$SRC_DIR"

rsync -a \
  --exclude='__pycache__' \
  --exclude='tests' \
  --exclude='vendor' \
  --exclude='*.pyc' \
  "$BACKEND_DIR/" \
  "$SRC_DIR/"

pip install -r "$BACKEND_DIR/requirements.txt" -t "$SRC_DIR"