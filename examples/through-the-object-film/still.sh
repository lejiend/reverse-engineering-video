#!/bin/bash
# still.sh <t,t,..> [columns]
cd "$(dirname "$0")"; node render.mjs still $1 stills/%.jpg && python3 sheet.py $1 ${2:-3}
