full-commit:
    git add .
    git commit 

# run the bot src/spendly/main.py
run:
    proxychains4 uv run python src/spendly/main.py

# push origin main to github
push:
    proxychains4 git push origin main