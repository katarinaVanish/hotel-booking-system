from unittest.mock import Mock

import pytest

from app.application.use_cases.delete_hotel import DeleteHotel


def test_delete_hotel_success():
    hotel_id = Mock()

    repository = Mock()
    repository.delete.return_value = True

    use_case = DeleteHotel(repository)

    result = use_case.execute(hotel_id)

    assert result is None
    repository.delete.assert_called_once_with(hotel_id)


def test_delete_hotel_raises_if_hotel_not_found():
    hotel_id = Mock()

    repository = Mock()
    repository.delete.return_value = False

    use_case = DeleteHotel(repository)

    with pytest.raises(ValueError, match="Hotel not found"):
        use_case.execute(hotel_id)

    repository.delete.assert_called_once_with(hotel_id)