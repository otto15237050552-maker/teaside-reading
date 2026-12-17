#!/bin/sh
# Cloudflare Pages 的构建入口。后台设置：Build command 填 sh build.sh，Build output directory 填 site。
# 本地也能用：sh build.sh（Windows 上直接 python 工具/make.py 讲义 原文 site）。
set -e
python3 --version
python3 -m pip install --quiet --disable-pip-version-check -r requirements.txt
python3 工具/make.py 讲义 原文 site
