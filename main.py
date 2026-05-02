import os
import time

from dotenv import load_dotenv

from src.api_client import get_country_coordinates, get_flights_in_area
from src.database import DBManager

load_dotenv()

DB_PARAMS = {
    "host": os.getenv("DB_HOST"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "port": os.getenv("DB_PORT"),
}

# Список из 10 стран по заданию
COUNTRIES = [
    "France",
    "Germany",
    "Italy",
    "Spain",
    "Kazakhstan",
    "Turkey",
    "Japan",
    "Canada",
    "Norway",
    "Poland",
]


def main():
    """
    Основная функция (точка входа) для запуска процесса сбора и сохранения данных.
    Координирует работу API-клиентов для получения координат стран и данных о самолетах,
    а также управляет классом DBManager для сохранения этой информации в базу данных.
    """
    db = DBManager(DB_PARAMS)

    print("Инициализация таблиц...")
    db.create_tables()
    db.clear_tables()

    print("Начинаем сбор данных о странах...")
    countries_to_db = []

    for country_name in COUNTRIES:
        coords = get_country_coordinates(country_name)
        if coords:
            countries_to_db.append((country_name, *coords))
            print(f"Координаты {country_name} получены.")
        else:
            print(f"Не удалось найти координаты для {country_name}")

        time.sleep(1)

    db.insert_countries(countries_to_db)
    print("Данные о странах сохранены.")

    with db.conn.cursor() as cur:
        cur.execute(
            "SELECT id, name, lamin, lamax, lomin, lomax FROM countries LIMIT 4;"
        )
        selected_countries = cur.fetchall()

    for c_id, c_name, lamin, lamax, lomin, lomax in selected_countries:
        print(f"Ищем самолеты над {c_name}...")
        flights = get_flights_in_area(lamin, lamax, lomin, lomax)

        if flights:
            db.insert_aircrafts(flights, c_id)
            print(f"Найдено и сохранено: {len(flights)} самолетов.")
        else:
            print(f"Над {c_name} сейчас нет самолетов (или API не ответил).")

    print("\n--- ФИНАЛЬНЫЙ ОТЧЕТ ---")
    print(f"Средняя скорость всех самолетов: {db.get_avg_speed():.2f}")

    counts = db.get_countries_and_aeroplanes_count()
    print("Количество самолетов по странам:", counts)

    db.close_db()
    print("\nРабота завершена успешно!")


if __name__ == "__main__":
    main()
