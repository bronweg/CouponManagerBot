import pytest

from repo.abstract_repo import AbstractCouponRepository
from repo.db_exceptions import BadCouponStatusError, CouponUnavailableError, NonExistingCouponError
from repo.sqlite_repo import SQLiteCouponRepository

COUPON_A = "11111111111111111111"
COUPON_B = "22222222222222222222"


@pytest.fixture
def repo(sqlite_config):
    return SQLiteCouponRepository(sqlite_config)


def test_repo_is_registered_as_sqlite():
    assert AbstractCouponRepository.get_implementation("sqlite") is SQLiteCouponRepository


def test_sqlite_repo_crud(repo):
    inserted = repo.insert_eternal_coupons({"2030-01-01": {"50": [COUPON_A, COUPON_B], "100": []}})
    assert inserted == 2
    assert repo.get_available_summary() == [(50.0, 2)]

    reserved = repo.reserve_coupons_by_bunch([(50.0, 1)], "bunch-1")
    assert len(reserved) == 1
    reserved_id = reserved[0][0]
    assert repo.get_available_summary() == [(50.0, 1)]

    repo.set_processing_id(reserved_id, "msg-1")
    assert repo.get_processing_ids_for_bunch("bunch-1") == ["msg-1"]
    assert repo.use_coupon(reserved_id) == "msg-1"
    with pytest.raises(BadCouponStatusError):
        repo.use_coupon(reserved_id)

    with pytest.raises(NonExistingCouponError):
        repo.set_processing_id("99999999999999999999", "x")
    with pytest.raises(CouponUnavailableError):
        repo.reserve_coupons_by_bunch([(50.0, 5)], "bunch-2")
    with pytest.raises(ValueError):
        repo.insert_eternal_coupons({"2030-01-01": {"50": ["not-a-coupon"]}})
    assert repo.get_available_summary() == [(50.0, 1)]
