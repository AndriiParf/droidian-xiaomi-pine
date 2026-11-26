FROM quay.io/droidian/build-essential@sha256:887ff647029536e2b6d68a5008ce6b5ab38e45721632ca78b1a7ffec0e1a9eeb
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    clang-android-14.0-r450784d gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi \
    bc flex bison libssl-dev libelf-dev cpio device-tree-compiler rsync kmod \
    && rm -rf /var/lib/apt/lists/*
ENV PATH=/usr/lib/llvm-android-14.0-r450784d/bin:$PATH
