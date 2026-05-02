from typing import Any, Dict, List, Tuple

import psycopg2


class DBManager:
    """
    Класс для управления данными в базе данных PostgreSQL.
    Отвечает за создание таблиц и вставку данных.
    """

    def __init__(self, db_params: Dict[str, Any]) -> None:
        """Инициализирует подключение к базе данных PostgreSQL.
        :param db_params: Словарь с параметрами подключения (host, user, password, etc.)
        """
        self.conn = psycopg2.connect(**db_params)
        self.conn.autocommit = True

    def create_tables(self) -> None:
        """Создает таблицы countries и aircrafts"""
        with self.conn.cursor() as cur:
            # Создаем таблицу стран
            cur.execute("""
                        CREATE TABLE IF NOT EXISTS countries
                        (
                            id
                            SERIAL
                            PRIMARY
                            KEY,
                            name
                            VARCHAR
                        (
                            100
                        ) UNIQUE NOT NULL,
                            lamin FLOAT,
                            lamax FLOAT,
                            lomin FLOAT,
                            lomax FLOAT
                            )
                        """)

            cur.execute("""
                        CREATE TABLE IF NOT EXISTS aircrafts
                        (
                            icao24
                            VARCHAR
                        (
                            10
                        ) PRIMARY KEY,
                            callsign VARCHAR
                        (
                            10
                        ),
                            velocity FLOAT,
                            latitude FLOAT,
                            longitude FLOAT,
                            country_id INTEGER REFERENCES countries
                        (
                            id
                        )
                            )
                        """)

    def clear_tables(self) -> None:
        """Очищает таблицы перед новым заполнением"""
        with self.conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE aircrafts, countries RESTART IDENTITY CASCADE;")

    def insert_countries(self, countries_data: List[Tuple[Any, ...]]) -> None:
        """Заполняет таблицу стран информацией о координатах"""
        with self.conn.cursor() as cur:
            query = "INSERT INTO countries (name, lamin, lamax, lomin, lomax) VALUES (%s, %s, %s, %s, %s);"
            cur.executemany(query, countries_data)

    def insert_aircrafts(
            self, aircrafts_data: List[List[Any]], country_id: int
    ) -> None:
        """Заполняет таблицу самолетов"""
        with self.conn.cursor() as cur:
            query = """
                    INSERT INTO aircrafts (icao24, callsign, velocity, latitude, longitude, country_id)
                    VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (icao24) DO NOTHING; \
                    """
            cleaned_data = []
            for flight in aircrafts_data:
                cleaned_data.append(
                    [
                        flight[0],  # icao24
                        flight[1].strip() if flight[1] else "N/A",  # callsign
                        (flight[9] if flight[9] is not None else 0.0),  # velocity
                        flight[6],  # latitude
                        flight[5],  # longitude
                        country_id,
                    ]
                )
            cur.executemany(query, cleaned_data)

    def get_countries_and_aeroplanes_count(self) -> List[Tuple[str, int]]:
        """
        Получает список всех стран и количество самолетов в их воздушных пространствах.
        Использует LEFT JOIN, чтобы страны без самолетов тоже попали в список с нулем.
        """
        with self.conn.cursor() as cur:
            query = """
                    SELECT countries.name, COUNT(aircrafts.icao24)
                    FROM countries
                             LEFT JOIN aircrafts ON countries.id = aircrafts.country_id
                    GROUP BY countries.name; \
                    """
            cur.execute(query)
            return cur.fetchall()

    def get_all_aeroplanes(self) -> List[Tuple[Any, ...]]:
        """Получает список всех воздушных судов из таблицы aircrafts"""
        with self.conn.cursor() as cur:
            query = """
                    SELECT *
                    FROM aircrafts
                    ORDER BY velocity DESC; \
                    """
            cur.execute(query)
            return cur.fetchall()

    def get_avg_speed(self) -> float:
        """Возвращает среднюю скорость всех самолетов в базе"""
        with self.conn.cursor() as cur:
            cur.execute("SELECT AVG(velocity) FROM aircrafts WHERE velocity > 0;")
            result = cur.fetchone()
            return result[0] if result and result[0] else 0.0

    def get_aeroplanes_with_higher_speed(self):
        """Получает список всех самолетов, у которых скорость выше средней."""
        with self.conn.cursor() as cur:
            query = """
                    SELECT *
                    FROM aircrafts
                    WHERE velocity > (select AVG(velocity) from aircrafts WHERE velocity > 0)
                    ORDER BY velocity DESC; \
                    """
            cur.execute(query)
            return cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Tuple[Any, ...]]:
        """Получает список всех самолетов, в позывном которых содержатся переданные в метод символы."""
        with self.conn.cursor() as cur:
            query = """
                    SELECT *
                    FROM aircrafts
                    WHERE callsign LIKE %s \
                    """
            cur.execute(query, (f"%{keyword}%",))
            return cur.fetchall()

    def close_db(self) -> None:
        """Закрывает соединение с БД"""
        self.conn.close()
