# Лабораторна робота — Верифікація та валідація ПЗ

## Структура проєкту
```
lab_work/
├── src/
│   ├── auth.py       # Модуль авторизації
│   ├── orders.py     # Обробка замовлень
│   ├── utils.py      # Утиліти
│   └── db.py         # База даних (SQLite)
├── tests/
│   └── test_shop.py  # Функціональні тести (pytest)
└── README.md
```

## Запуск

### 1. Встановити залежності
```
pip install pytest pylint
```

### 2. Запустити тести
```
cd lab_work
pytest tests/test_shop.py -v
```

### 3. Статичний аналіз Pylint
```
pylint src/
```

## Очікувані результати
- Тести: 11 passed, 1 failed (TC-06 — BUG-001)
- Pylint: 5.21/10
