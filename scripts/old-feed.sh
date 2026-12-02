#!/bin/sh
# The feed moved from blog.xml to talks.xml; keep the old address working for subscribers.
out=${QUARTO_PROJECT_OUTPUT_DIR:-docs}
[ ! -f "$out/talks.xml" ] || cp "$out/talks.xml" "$out/blog.xml"
