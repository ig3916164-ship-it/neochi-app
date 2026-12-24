cd /home/claude/work/scn33 && cat src/a_base.js src/b_rain.js $(ls src/[c-y]_*.js | sort) src/z_end.js > scenes3.js && node --check scenes3.js && wc -c scenes3.js
