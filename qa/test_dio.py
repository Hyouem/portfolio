import importlib.util
from pathlib import Path
p=Path(__file__).resolve().parent.parent/'scripts/sync-dio.py'
spec=importlib.util.spec_from_file_location('sync_dio',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert m.discover('https://hermes.dio.me/certificates/90A06O4Z.pdf')=={'90A06O4Z':'https://hermes.dio.me/certificates/90A06O4Z.pdf'}
assert m.extract('Certificamos que Maurício dos Santos em 12 de maio de 2026, concluiu o bootcamp Formação Java com carga horária de 30 horas.')['title']=='Formação Java'
assert m.extract('Certificamos que Outra Pessoa concluiu o bootcamp Java com carga horária de 30 horas.') is None
assert m.extract('Certificamos que Maurício dos Santos, concluiu algo.')['title'] is None
assert m.extract('Certificamos que Maurício dos Santos concluiu o curso SQL com carga horária de 12 horas.')['kind']=='curso'
assert m.discover_badges('<a href="https://hermes.dio.me/certificates/90A06O4Z.pdf"><img src="https://assets.dio.me/tracks/test.png"></a>')['90A06O4Z']=='https://assets.dio.me/tracks/test.png'
print('DIO unit tests passed.')
