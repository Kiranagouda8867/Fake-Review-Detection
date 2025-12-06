modules = ['flask','requests','pandas','nltk','bs4','gensim','sklearn','textblob','emoji','joblib','langdetect']
missing = []
for m in modules:
    try:
        __import__(m)
    except Exception as e:
        missing.append((m, str(e)))

if not missing:
    print('IMPORTS_OK')
else:
    print('MISSING')
    for m, e in missing:
        print(f'{m}: {e}')
