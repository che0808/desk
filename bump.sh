#!/bin/sh
# Run before each push: stamps a new version on the script URLs so phones load the update immediately.
V=$(date +%s)
sed -i "s#params.js?v=[0-9]*#params.js?v=$V#; s#app.js?v=[0-9]*#app.js?v=$V#" index.html
echo "version $V"
