"""
Test data generation utilities using Faker.
Provides methods to generate realistic test data for DSR testing.
"""
import random
from datetime import datetime
from typing import Optional

from faker import Faker


class TestDataGenerator:
    """
    Generator for test data used in DSR workflows.
    """

    def __init__(self, locale: str = 'en_US', seed: Optional[int] = None):
        """
        Initialize test data generator.

        Args:
            locale: Faker locale for data generation.
            seed: Random seed for reproducible data generation.
        """
        self.faker = Faker(locale)
        if seed:
            Faker.seed(seed)
            random.seed(seed)

    def generate_email(self, domain: Optional[str] = None) -> str:
        """
        Generate a random email address.

        Args:
            domain: Email domain. If None, uses faker default.

        Returns:
            Generated email address.
        """
        if domain:
            username = self.faker.user_name()
            # Remove @ symbol if included in domain
            domain = domain.lstrip('@')
            return f"{username}@{domain}"
        return self.faker.email()

    def generate_unique_email(self, domain: Optional[str] = None) -> str:
        """
        Generate a unique email with timestamp.

        Args:
            domain: Email domain. If None, uses faker default.

        Returns:
            Unique email address with timestamp.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        username = f"test_{timestamp}"

        if domain:
            domain = domain.lstrip('@')
            return f"{username}@{domain}"
        return f"{username}@example.com"

    def generate_user_data(self, email_domain: Optional[str] = None) -> dict[str, str]:
        """
        Generate complete user data for identity submission.

        Args:
            email_domain: Email domain for the user.

        Returns:
            Dictionary containing user data.
        """
        return {
            'email': self.generate_unique_email(email_domain),
            'first_name': self.faker.first_name(),
            'last_name': self.faker.last_name(),
            'phone': self.faker.phone_number(),
            'address': self.faker.street_address(),
            'city': self.faker.city(),
            'state': self.faker.state_abbr(),
            'zip_code': self.faker.zipcode(),
            'country': self.faker.country_code()
        }

    def generate_invalid_email(self) -> str:
        """
        Generate an invalid email address for negative testing.

        Returns:
            Invalid email address.
        """
        invalid_formats = [
            "notanemail",
            "@example.com",
            "user@",
            "user@.com",
            "user @example.com",
            "user@example",
            ""
        ]
        return random.choice(invalid_formats)

    def generate_dsr_request_data(self, request_type: str = "access") -> dict[str, str]:
        """
        Generate data for DSR request submission.

        Args:
            request_type: Type of DSR request ('access' or 'erasure').

        Returns:
            Dictionary containing DSR request data.
        """
        return {
            'request_type': request_type,
            'email': self.generate_unique_email(),
            'first_name': self.faker.first_name(),
            'last_name': self.faker.last_name(),
            'description': f"Test {request_type} request generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        }

    def generate_multiple_users(self, count: int, email_domain: Optional[str] = None) -> list[dict[str, str]]:
        """
        Generate multiple user data sets.

        Args:
            count: Number of users to generate.
            email_domain: Email domain for all users.

        Returns:
            List of user data dictionaries.
        """
        return [self.generate_user_data(email_domain) for _ in range(count)]

    def generate_boundary_test_data(self) -> dict[str, dict[str, str]]:
        """
        Generate boundary test cases for input validation.

        Returns:
            Dictionary of test case names to test data.
        """
        return {
            'empty_email': {'email': '', 'first_name': 'Test', 'last_name': 'User'},
            'long_email': {'email': 'a' * 250 + '@example.com', 'first_name': 'Test', 'last_name': 'User'},
            'special_chars_name': {'email': self.generate_unique_email(), 'first_name': "Test'<>", 'last_name': 'User"&'},
            'very_long_name': {'email': self.generate_unique_email(), 'first_name': 'A' * 100, 'last_name': 'B' * 100},
            'numeric_name': {'email': self.generate_unique_email(), 'first_name': '12345', 'last_name': '67890'},
            'sql_injection_attempt': {
                'email': self.generate_unique_email(),
                'first_name': "'; DROP TABLE users; --",
                'last_name': "OR '1'='1"
            },
            'xss_attempt': {
                'email': self.generate_unique_email(),
                'first_name': "<script>alert('XSS')</script>",
                'last_name': "<img src=x onerror=alert('XSS')>"
            }
        }


# Singleton instance
_generator_instance = None


def get_test_data_generator(locale: str = 'en_US', seed: Optional[int] = None) -> TestDataGenerator:
    """
    Get or create TestDataGenerator singleton instance.

    Args:
        locale: Faker locale.
        seed: Random seed for reproducibility.

    Returns:
        TestDataGenerator instance.
    """
    global _generator_instance

    if _generator_instance is None:
        _generator_instance = TestDataGenerator(locale, seed)

    return _generator_instance
