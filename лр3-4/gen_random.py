import random
def gen_random(num_count, begin, end):
    current = begin
    for _ in range(num_count):
        current = random.randint(current, end)
        yield current
if __name__ == '__main__':
    print("Генератор неубывающих чисел")
    try:
        num_count = int(input("Сколько чисел нужно? "))
        begin = int(input("Нижняя граница: "))
        end = int(input("Верхняя граница: "))
        if begin > end:
            print("Нижняя граница больше верхней.")
        elif num_count <= 0:
            print("Количество должно быть больше нуля.")
        else:
            print(list(gen_random(num_count, begin, end)))
    except ValueError:
        print("Нужны целые числа.")