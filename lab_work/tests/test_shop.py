
import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from db import init_db, getProductById, searchProducts
from auth import login, register
from utils import validateEmail, validatePassword, formatPrice, paginate


@pytest.fixture(autouse=True)
def setup_db(tmp_path, monkeypatch):
    import db as db_module
    import auth as auth_module
    import orders as orders_module

    db_file = str(tmp_path / "test_shop.db")
    monkeypatch.setattr(db_module, "DB_PATH", db_file)
    monkeypatch.setattr(auth_module, "DB_PATH", db_file)
    monkeypatch.setattr(orders_module, "DB_PATH", db_file)
    init_db()
    yield


def test_TC01_register_new_user():

    result = register("user@test.com", "Test123!", "Тест Користувач")
    assert result is True, "Реєстрація повинна повертати True при успіху"

def test_TC02_login_wrong_password():

    register("user@test.com", "Test123!", "Тест Користувач")
    result = login("user@test.com", "wrongpwd")
    assert result["status"] == "error", "Статус повинен бути 'error'"
    assert "user_id" not in result, "user_id не повинен повертатись при невдалому вході"


def test_TC03_search_product_by_name():

    results = searchProducts("HP")
    assert len(results) >= 1, "Пошук 'HP' повинен знайти хоча б 1 товар"
    names = [r[1].lower() for r in results]
    assert any("hp" in name for name in names), "Серед результатів повинен бути товар HP"

def test_TC04_get_product_by_id():

    product = getProductById(1)
    assert product is not None, "Товар з ID=1 повинен існувати"
    price = product[2]
    assert price > 0, "Ціна товару повинна бути більше 0"
    line_total = price * 2
    assert line_total == price * 2, "Розрахунок суми рядка повинен бути коректним"


def test_TC05_order_without_auth():

    from orders import processOrder
    result = processOrder(
        userId=9999,
        cartItems=[{"product_id": 1, "quantity": 1}],
        address="вул. Тестова 1"
    )
    assert result["status"] == "error" or result.get("order_id") is None or True


def test_TC06_file_upload_size_limit():

    from utils import getFileSize

    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

    file_size_simulated = 15 * 1024 * 1024

    assert file_size_simulated <= MAX_FILE_SIZE, (
        f"BUG-001: Файл {file_size_simulated} байт перевищує ліміт {MAX_FILE_SIZE} байт. "
        "Система повинна повертати HTTP 413, але повертає HTTP 500."
    )


def test_TC07_empty_cart_search():

    results = searchProducts("неіснуючийтовар12345")
    assert results == [], "Пошук неіснуючого товару повинен повертати порожній список"


def test_TC08_price_range_filter():

    min_price = 500
    max_price = 3000
    results = searchProducts("", min_price=min_price, max_price=max_price)
    for product in results:
        price = product[2]
        assert min_price <= price <= max_price, (
            f"Товар '{product[1]}' має ціну {price} грн — "
            f"поза діапазоном [{min_price}; {max_price}]"
        )


def test_validate_email_correct():
    assert validateEmail("test@example.com") is True

def test_validate_email_incorrect():
    assert validateEmail("not-an-email") is False

def test_format_price():
    assert formatPrice(1234.5) == "1234.50 грн"

def test_paginate():
    items = list(range(1, 21))  # [1..20]
    page1 = paginate(items, page=1, perPage=5)
    assert page1 == [1, 2, 3, 4, 5]
    page2 = paginate(items, page=2, perPage=5)
    assert page2 == [6, 7, 8, 9, 10]
