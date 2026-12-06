from pathlib import Path

# 创建文件夹
folders = [
    "data",
    "output",
    "src",
    "tests",
]

# 创建文件
files = [
    "src/__init__.py",
    "src/loader.py",
    "src/cleaner.py",
    "src/analyzer.py",
    "src/reporter.py",
    "main.py",
    "requirements.txt",
    ".gitignore",
    "README.md",
]

for folder in folders:
    Path(folder).mkdir(parents=True, exist_ok=True)

for file in files:
    Path(file).touch(exist_ok=True)

print("Project structure created successfully!")