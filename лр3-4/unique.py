class Unique(object):
    def __init__(self, items, **kwargs):
        self._source = iter(items)
        self._ignore_case = kwargs.get('ignore_case', False)
        self._seen = set()
        self._result = []
        self._ready = False
        self._pos = 0
    def _build(self):
        for item in self._source:
            key = item.lower() if isinstance(item, str) and self._ignore_case else item
            if key not in self._seen:
                self._seen.add(key)
                self._result.append(item)
        self._result.reverse()
        self._ready = True
    def __next__(self):
        if not self._ready:
            self._build()
        if self._pos < len(self._result):
            value = self._result[self._pos]
            self._pos += 1
            return value
        raise StopIteration
    def __iter__(self):
        return self
if __name__ == '__main__':
    print("1 — числа, 2 — строки")
    mode = input("Что будем проверять? ")
    if mode == '1':
        raw = input("Числа через пробел: ")
        try:
            nums = [int(x) for x in raw.split()]
            print(list(Unique(nums)))
        except ValueError:
            print("Это не целые числа.")
    elif mode == '2':
        words = input("Слова через пробел: ").split()
        flag = input("Считать регистр неважным? (y/n): ").lower() == 'y'
        print(list(Unique(words, ignore_case=flag)))
    else:
        print("Нет такого варианта.")