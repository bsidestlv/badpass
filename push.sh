#!/bin/bash
cd /Users/guyh/Source/BadPass
git add .
git commit -m "Initial commit: BadPass password manager" || echo "No changes to commit"
git branch -M main
git push -u origin main

