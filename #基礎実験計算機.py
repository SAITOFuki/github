#基礎実験計算機
atomic_mass = {
    "C": 12.01,
    "N": 14.01,
    "H": 1.008,
    "O": 16.00,
    "Br": 79.90
}
import re
formula = input("化学式を入力してください: ")

# 元素記号と個数を取り出す
parts = re.findall(r"([A-Z][a-z]?)(\d*)", formula)

molecular_mass = 0

for element, number in parts:


    # 個数が省略されている場合は1
    count = int(number) if number else 1

    molecular_mass += atomic_mass[element] * count
else:
    print(f"{formula} の分子量は {molecular_mass:.3f} g/mol です")