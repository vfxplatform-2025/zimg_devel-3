#!/bin/bash
set -e

VERSION=3.0.6
PKG_NAME=zimg
SRC_DIR=$(pwd)/source
TARGET_DIR=${SRC_DIR}/${PKG_NAME}-${VERSION}

if [ -d "$TARGET_DIR" ]; then
    echo "✅ Source already exists: $TARGET_DIR"
    exit 0
fi

echo "⬇️  Fetching ${PKG_NAME}-${VERSION} source..."
mkdir -p "$SRC_DIR"
cd "$SRC_DIR"

XZ_URL="https://github.com/sekrit-twc/zimg/releases/download/release-${VERSION}/zimg-${VERSION}.tar.xz"
GZ_URL="https://github.com/sekrit-twc/zimg/releases/download/release-${VERSION}/zimg-${VERSION}.tar.gz"

download_and_extract () {
    local url="$1"
    local fname="$(basename "$url")"
    echo "🌐  Try: $url"
    if curl -fL -o "$fname" "$url"; then
        if file "$fname" | grep -qi 'xz compressed' ; then
            echo "📦  Extracting xz..."
            tar -xJf "$fname"
        elif file "$fname" | grep -qi 'gzip compressed' ; then
            echo "📦  Extracting gz..."
            tar -xzf "$fname"
        else
            echo "⚠️  Unexpected file type, trying tar auto-detect..."
            tar -xf "$fname" || return 1
        fi
        return 0
    fi
    return 1
}

if download_and_extract "$XZ_URL"; then
    :
elif download_and_extract "$GZ_URL"; then
    :
else
    echo "⚠️  Tarball fetch failed. Falling back to git clone..."
    git clone https://github.com/sekrit-twc/zimg.git ${PKG_NAME}-${VERSION}
    cd ${PKG_NAME}-${VERSION}
    if git rev-parse "release-${VERSION}" >/dev/null 2>&1; then
        git checkout "release-${VERSION}"
    else
        echo "❌ Tag release-${VERSION} not found in zimg repo."
        exit 2
    fi
    echo "✅ Done (git): $(pwd)"
    exit 0
fi

if [ ! -d "${TARGET_DIR}" ]; then
    echo "❌ Expected directory not found after extract: ${TARGET_DIR}"
    echo "📂 Extracted list:"; ls -la
    exit 2
fi

echo "✅ Done: ${TARGET_DIR}"

