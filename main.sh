#!/usr/bin/env bash

# Generate the files
python3 src/main.py

# Start the webserver
cd public && python3 -m http.server 8888
