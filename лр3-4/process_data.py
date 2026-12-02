import json
import sys
from print_result import print_result
from cm_timer import cm_timer_1
path = "data_light.json"
if len(sys.argv) > 1:
    path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    data = json.load(f)
@print_result
def f1(arg):
    return sorted(set(item['name'] for item in arg), key=lambda x: (len(x.split()), x))
@print_result
def f2(arg):
    return list(filter(lambda x: len(x.split()) <= 2, arg))
@print_result
def f3(arg):
    return list(map(lambda x: "Senior " + x, arg))
@print_result
def f4(arg):
    salary = {item['name']: item['salary'] for item in data}
    return sorted(salary[name[7:]] for name in arg)
if __name__ == '__main__':
    with cm_timer_1():
        f4(f3(f2(f1(data))))