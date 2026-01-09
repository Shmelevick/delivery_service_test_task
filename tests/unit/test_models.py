from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.application.schemas import PackageCreate, PackageRead
from app.domain.models import IPackageTypeEnum  # замени на свой путь


class TestCreatePackage:
    def test_package_create_valid_data(self):
        """Тест: валидные данные проходят успешно и округляются"""
        data = {
            "name": "Тестовый товар",
            "weight": 12.87654,
            "type": 1,
            "content_price_usd": "11.333",
        }
        package = PackageCreate(**data)

        assert package.name == "Тестовый товар"
        assert package.weight == 12.88
        assert package.content_price_usd == Decimal("11.33")

    def test_package_create_invalid_name(self):
        """Тест: пустое имя вызывает ошибку"""
        with pytest.raises(ValidationError) as exc:
            PackageCreate(
                name="", weight=1.0, type=1, content_price_usd=Decimal("10.0")
            )

        assert "String should have at least 1 character" in str(exc.value)

    def test_package_create_invalid_weight(self):
        """Тест: вес 0 или меньше вызывает ошибку"""
        with pytest.raises(ValidationError) as exc:
            PackageCreate(
                name="Товар", weight=0, type=1, content_price_usd=Decimal("10.0")
            )

        assert "Input should be greater than 0" in str(exc.value)

    def test_package_create_negative_price(self):
        """Тест: отрицательная цена вызывает ошибку"""
        with pytest.raises(ValidationError) as exc:
            PackageCreate(
                name="Товар", weight=1.0, type=1, content_price_usd=Decimal("-1.0")
            )

        assert "Input should be greater than or equal to 0" in str(exc.value)

    @pytest.mark.parametrize("invalid_weight", [-1.0, 0, -0.0001])
    def test_package_create_weight_bounds(self, invalid_weight):
        """Параметризованный тест на различные невалидные значения веса"""
        with pytest.raises(ValidationError):
            PackageCreate(
                name="Товар",
                weight=invalid_weight,
                type=1,
                content_price_usd=Decimal("10.0"),
            )


class TestPackageRead:
    def test_package_read_success(self):
        """Проверка полной валидации и AliasPath с Enum"""
        package_id = uuid4()
        data = {
            "id": package_id,
            "name": "Ноутбук",
            "weight": 2.123,
            "type": {"type_name": IPackageTypeEnum.ELECTRONICS},  # Вложенный объект
            "content_price_usd": Decimal("1200.506"),
            "delivery_price_rub": 450.888,
        }

        package = PackageRead.model_validate(data)

        assert package.id == package_id
        assert package.type == IPackageTypeEnum.ELECTRONICS
        assert package.weight == 2.12  # AfterValidator
        assert package.content_price_usd == Decimal("1200.51")  # AfterValidator
        assert package.delivery_price_rub == Decimal("450.89")

    def test_package_read_alias_path_from_dict(self):
        """Проверка, что AliasPath корректно достает значение из словаря"""
        data = {
            "id": uuid4(),
            "name": "Куртка",
            "weight": 1.0,
            "type": {
                "type_name": "clothes"
            },  # передаем строку, Pydantic сам приведет к Enum
            "content_price_usd": Decimal("50"),
            "delivery_price_rub": None,
        }

        package = PackageRead.model_validate(data)
        assert package.type == IPackageTypeEnum.CLOTHES

    def test_package_read_invalid_enum_type(self):
        """Проверка, что невалидный тип в Enum вызовет ошибку"""
        data = {
            "id": uuid4(),
            "name": "Странный товар",
            "weight": 1.0,
            "type": {"type_name": "unknown_category"},  # Такого нет в Enum
            "content_price_usd": Decimal("10"),
        }

        with pytest.raises(ValidationError) as exc:
            PackageRead.model_validate(data)

        # Проверяем, что ошибка именно в поле 'type'
        assert "type" in str(exc.value)

    def test_package_read_delivery_price_rounding_none(self):
        """Проверка AfterValidator на поле delivery_price_rub при значении None"""
        data = {
            "id": uuid4(),
            "name": "Тест",
            "weight": 1.0,
            "type": {"type_name": "other"},
            "content_price_usd": Decimal("10"),
            "delivery_price_rub": None,
        }

        package = PackageRead.model_validate(data)
        assert package.delivery_price_rub == "Не рассчитано"
