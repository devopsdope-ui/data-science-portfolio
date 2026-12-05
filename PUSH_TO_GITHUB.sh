#!/bin/bash
# 1. Create an empty repo on github.com (e.g. "data-science-portfolio"), then:
# 2. Replace YOUR_USERNAME below and run:  bash PUSH_TO_GITHUB.sh
git init -b main
git add .
git commit -m "Add churn prediction and sales dashboard projects"
git remote add origin https://github.com/YOUR_USERNAME/data-science-portfolio.git
git push -u origin main
