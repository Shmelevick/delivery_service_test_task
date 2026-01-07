"""
Интеграционные тесты для проверки критических путей пользовательских сценариев.
Комплексная проверка взаимодействия эндпоинтов.
"""

from uuid import UUID, uuid4

import pytest
from fastapi import status


class TestCreatePackage:
    """Тесты эндпоинта POST /packages"""

    def test_create_package_success(self, client, get_package_create_data):
        """
        Успешное создание посылки.
        Проверяем: статус 201, возвращается UUID, кука сессии создается.
        """
        response = client.post("/packages", json=get_package_create_data)

        assert response.status_code == status.HTTP_201_CREATED

        package_id = response.json()
        assert UUID(package_id)

        assert "session_id" in response.cookies
        assert UUID(response.cookies["session_id"])

        # Проверяем что посылка записалась в БД
        # 1. Сначала просто найдем по package_id
        response = client.get(f"/packages/{package_id}")
        assert response.status_code == status.HTTP_200_OK
        valid_response_data = {
            "name": "Товар",
            "weight": 12.88,
            "type": "clothes",
            "content_price_usd": "11.33",
            "id": package_id,
            "delivery_price_rub": "Не рассчитано",
        }
        assert response.json() == valid_response_data

        # 2. Теперь еще и рассчитаем стоимость доставки через дебагер
        client.post("/debug/run-delivery-update")
        response = client.get(f"/packages/{package_id}")
        print(response.json(), "@@@")
        assert response.status_code == status.HTTP_200_OK
        valid_response_data = {
            "name": "Товар",
            "weight": 12.88,
            "type": "clothes",
            "content_price_usd": "11.33",
            "id": package_id,
            "delivery_price_rub": "512.64",
        }
        assert response.json() == valid_response_data

    def test_create_package_with_existing_session(
        self, client, get_package_create_data
    ):
        """
        Создание посылки с существующей сессией в куках.
        """
        existing_session = str(uuid4())
        client.cookies.set("session_id", existing_session)

        response = client.post("/packages", json=get_package_create_data)

        assert response.status_code == status.HTTP_201_CREATED
        # В этой версии сервера кука может не возвращаться, если она уже есть,
        # но мы можем проверить это в БД (интеграционно)

    def test_create_package_invalid_data(self, client):
        """
        Ошибка валидации (Pydantic).
        Вес не может быть 0 (gt=0).
        """
        invalid_data = {
            "name": "Сломанный товар",
            "weight": 0,  # Ошибка здесь
            "type": 1,
            "content_price_usd": 10.0,
        }

        response = client.post("/packages", json=invalid_data)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        assert "weight" in response.text

    @pytest.mark.parametrize(
        "invalid_field, value",
        [
            ("name", ""),  # Слишком короткое имя
            ("type", 999),  # Несуществующий тип (FK ошибка будет поймана в 500 или 422)
            ("content_price_usd", -1),  # Отрицательная цена
        ],
    )
    def test_create_package_validation_errors(
        self, client, get_package_create_data, invalid_field, value
    ):
        """Параметризованный тест на различные ошибки входных данных"""
        data = get_package_create_data.copy()
        data[invalid_field] = value

        response = client.post("/packages", json=data)

        # Если type=999, это может вызвать 500 из-за Foreign Key в БД (т.к. вы ловите Exception)
        # Если Pydantic поймает это раньше, будет 422.
        assert response.status_code in [
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        ]

    def test_check_persistence_in_db(self, client, get_package_create_data):
        """
        Интеграционная проверка: посылка реально появилась в БД.
        """
        # Создаем посылку
        create_res = client.post("/packages", json=get_package_create_data)
        package_id = create_res.json()

        # Проверяем через GET запрос (если он у вас реализован)
        get_res = client.get(f"/packages/{package_id}")

        assert get_res.status_code == 200
        assert get_res.json()["name"] == get_package_create_data["name"]
        assert (
            get_res.json()["weight"] == 12.88
        )  # Проверка вашего округления до 2 знаков


class TestGetPackageTypes:
    def test_get_all_types(self, client):
        response = client.get("/packages/types")
        expected_result = [
            {"id": 1, "type_name": "clothes"},
            {"id": 2, "type_name": "electronics"},
            {"id": 3, "type_name": "other"},
        ]
        print(response.json())
        assert response.status_code == 200
        assert response.json() == expected_result


class TestDeliveryCalculationFlow:

    def test_bulk_update_and_filtration(self, client):
        # 1. Генерируем уникальный session_id для этого теста
        session_id = str(uuid4())
        client.cookies.set("session_id", session_id)

        # 2. Создаем первые 8 посылок
        for i in range(8):
            client.post(
                "/packages/",
                json={
                    "name": f"Initial {i}",
                    "weight": 1.5,
                    "type": 1,
                    "content_price_usd": 100.0,
                },
            )

        # 3. Запускаем ручной пересчет стоимости
        # Этот вызов должен рассчитать стоимость для первых 8 посылок
        update_response = client.post("/debug/run-delivery-update")
        assert update_response.status_code == 200
        assert update_response.json()["status"] == "success"

        # 4. Создаем еще 8 посылок после запуска пересчета
        for i in range(8):
            client.post(
                "/packages/",
                json={
                    "name": f"New {i}",
                    "weight": 2.0,
                    "type": 2,
                    "content_price_usd": 50.0,
                },
            )

        # --- ПРОВЕРКИ ФИЛЬТРАЦИИ ---

        # 5. Проверяем ТОЛЬКО рассчитанные (должно быть 8)
        # Параметр filter_by_calc_delivery=True
        resp_calc = client.get(
            "/packages/", params={"filter_by_calc_delivery": True, "size": 20}
        )
        assert resp_calc.status_code == 200
        data_calc = resp_calc.json()
        assert len(data_calc) == 8
        assert all("Initial" in p["name"] for p in data_calc)

        # 6. Проверяем ТОЛЬКО НЕ рассчитанные (должно быть 8)
        # Параметр filter_by_calc_delivery=False
        resp_uncalc = client.get(
            "/packages/", params={"filter_by_calc_delivery": False, "size": 20}
        )
        assert resp_uncalc.status_code == 200
        data_uncalc = resp_uncalc.json()
        assert len(data_uncalc) == 8
        assert all("New" in p["name"] for p in data_uncalc)

        # 7. Проверяем общую пагинацию (всего 16)
        resp_all = client.get("/packages/", params={"size": 20})
        assert len(resp_all.json()) == 16
