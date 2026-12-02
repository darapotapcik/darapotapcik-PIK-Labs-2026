def field(items, *args):
    assert len(args) > 0
    for item in items:
        if len(args) == 1:
            value = item.get(args[0])
            if value is not None:
                yield value
        else:
            part = {key: item[key] for key in args if item.get(key) is not None}
            if part:
                yield part
if __name__ == '__main__':
    editions = [
        {'title': 'Война и мир', 'category': 'книга', 'pages': 1000},
        {'title': 'Мурзилка', 'category': 'журнал', 'pages': 50},
        {'title': 'Физика 10 класс', 'category': 'учебник', 'pages': None},
    ]
    print("Поля: title, category, pages")
    keys = tuple(input("Какие поля вывести? ").split())
    if keys:
        print(list(field(editions, *keys)))
    else:
        print("Поле не выбрано.")