"""统计代码行数"""
import os

files = [f for f in os.listdir('.') if f.endswith('.py')]
total = 0

print("=" * 50)
print("代码行数统计")
print("=" * 50)

for f in sorted(files):
    with open(f, 'r', encoding='utf-8') as file:
        lines = len(file.readlines())
        print(f'{f:25s}: {lines:4d} lines')
        total += lines

print("=" * 50)
print(f'{"总计":25s}: {total:4d} lines')
print("=" * 50)
