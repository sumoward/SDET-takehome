import random

from utils.test_data import TestDataGenerator as DataGenerator


def test_seed_zero_reproduces_data_without_reseeding_global_random():
    state = random.getstate()
    first = DataGenerator(seed=0)
    second = DataGenerator(seed=0)

    assert first.generate_email() == second.generate_email()
    assert first.generate_invalid_email() == second.generate_invalid_email()
    assert random.getstate() == state


def test_unique_addresses_use_the_configured_domain():
    generator = DataGenerator(email_domain="@example.test")
    users = generator.generate_multiple_users(25)
    emails = {user["email"] for user in users}

    assert len(emails) == len(users)
    assert all(email.endswith("@example.test") for email in emails)
    assert generator.generate_unique_email("@example.invalid").endswith(
        "@example.invalid"
    )
