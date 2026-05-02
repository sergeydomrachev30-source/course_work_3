import os

import pytest
from dotenv import load_dotenv

from src.database import DBManager

load_dotenv()

DB_PARAMS = {
    "host": os.getenv("DB_HOST"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "port": os.getenv("DB_PORT"),
}


@pytest.fixture
def db_manager():
    """Фикстура для тестов БД"""
    db = DBManager(DB_PARAMS)
    db.create_tables()
    yield db
    db.close_db()


def test_get_average_speed(db_manager):
    """Проверка расчета средней скорости"""
    db_manager.clear_tables()

    # 1. Сначала добавляем страну
    db_manager.insert_countries([("Test", 0, 0, 0, 0)])

    # 2. Добавляем самолеты.
    # В твоем insert_aircrafts данные берутся по индексам: 0, 1, 9, 6, 5
    f1 = ["icao1", "CALL1", None, None, None, 10.0, 50.0, None, None, 100.0]
    f2 = ["icao2", "CALL2", None, None, None, 20.0, 60.0, None, None, 200.0]

    db_manager.insert_aircrafts([f1, f2], 1)  # 1 - это id первой страны

    # 3. Проверяем
    assert db_manager.get_avg_speed() == 150.0


def test_get_aeroplanes_with_keyword(db_manager):
    """Проверка поиска по ключевому слову"""
    # В базе уже есть CALL1 и CALL2 из прошлого теста, если фикстура не чистит
    # Но лучше проверить на конкретном значении
    result = db_manager.get_aeroplanes_with_keyword("CALL1")
    assert len(result) == 1
    assert result[0][1].strip() == "CALL1"


def test_get_all_aeroplanes(db_manager):
    """Тест получения списка всех самолетов"""
    db_manager.clear_tables()
    db_manager.insert_countries([("Kazakhstan", 40, 55, 45, 85)])

    f1 = ["icao1", "KZA123", None, None, None, 70.0, 50.0, None, None, 850.0]
    db_manager.insert_aircrafts([f1], 1)

    result = db_manager.get_all_aeroplanes()
    assert len(result) == 1
    assert result[0][0] == "icao1"  # Проверяем icao24
    assert result[0][1] == "KZA123"  # Проверяем позывной


def test_get_countries_and_aeroplanes_count(db_manager):
    """Тест LEFT JOIN: страны и количество самолетов"""
    db_manager.clear_tables()
    db_manager.insert_countries([("France", 0, 0, 0, 0), ("Germany", 0, 0, 0, 0)])

    f1 = ["icao_fr", "FRA1", None, None, None, 0.0, 0.0, None, None, 500.0]
    db_manager.insert_aircrafts([f1], 1)

    result = db_manager.get_countries_and_aeroplanes_count()

    stats = {row[0]: row[1] for row in result}

    assert stats["France"] == 1
    assert stats["Germany"] == 0


def test_clear_tables(db_manager):
    """Тест очистки таблиц"""
    db_manager.insert_countries([("Temporary", 0, 0, 0, 0)])
    db_manager.clear_tables()

    result = db_manager.get_countries_and_aeroplanes_count()
    assert len(result) == 0
