data = [4, -30, 30, 100, -100, 123, 1, 0, -1, -4]
if __name__ == '__main__':
    line = input("Свои числа (или просто Enter): ").strip()
    if line:
        try:
            data = [int(x) for x in line.split()]
        except ValueError:
            print("Принимаются только целые числа, беру исходный набор.")
    print(sorted(data, key=abs, reverse=True))
    print(sorted(data, key=lambda x: abs(x), reverse=True))