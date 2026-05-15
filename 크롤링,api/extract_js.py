import re
html = open('koreagoldx.html', encoding='utf-8').read()
for match in re.findall(r'src="(.*?\.js[^"]*)"', html):
    print(match)
