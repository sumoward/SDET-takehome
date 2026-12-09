"""
Configuration manager for loading environment-specific settings.
Supports local, dev, and prod environments via YAML configuration.
"""
import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import dotenv_values


class Config:
    """
    Configuration manager that loads settings from environments.yml
    and manages environment-specific configurations.
    """

    def __init__(self, env: str = "local"):
        """
        Initialize configuration for specified environment.

        Args:
            env: Environment name (local, dev, prod). Defaults to 'local'.
        """
        self.env = env
        self.config_path = Path(__file__).parent / "environments.yml"
        self._config = self._load_config()
        self._load_credentials()

    def _load_config(self) -> dict[str, Any]:
        """
        Load configuration from YAML file.

        Returns:
            Dictionary containing environment configurations.

        Raises:
            FileNotFoundError: If environments.yml is not found.
            ValueError: If specified environment doesn't exist in config.
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with self.config_path.open(encoding="utf-8") as file:
            config = yaml.safe_load(file)

        if self.env == "global" or self.env not in config:
            available_envs = ', '.join(key for key in config if key != "global")
            raise ValueError(
                f"Environment '{self.env}' not found in config. "
                f"Available environments: {available_envs}"
            )

        # Merge environment-specific config with global settings
        env_config = config[self.env]
        if 'global' in config:
            env_config.update({k: v for k, v in config['global'].items() if k not in env_config})

        return env_config

    def _load_credentials(self):
        """Load credentials from environment variables or .env file."""
        dotenv = dotenv_values(self.config_path.parent.parent / ".env", interpolate=False)
        for name in ("FIDES_USERNAME", "FIDES_PASSWORD"):
            self._config[name.lower()] = os.getenv(name, dotenv.get(name) or "")

    @property
    def base_url(self) -> str:
        """Get base URL for the application (Privacy Center by default)."""
        return self._config['base_url']

    @property
    def privacy_center_url(self) -> str:
        """Get Privacy Center URL."""
        return self._config.get('privacy_center_url', self._config['base_url'])

    @property
    def cookie_house_url(self) -> str:
        """Get Cookie House (Test Customer Site) URL."""
        return self._config.get('cookie_house_url', self._config['base_url'])

    @property
    def fides_dashboard_url(self) -> str:
        """Get Fides Cloud Dashboard URL."""
        return self._config.get('fides_dashboard_url', self._config['base_url'])

    @property
    def browser(self) -> str:
        """Get browser type (chromium, firefox, webkit)."""
        return self._config.get('browser', 'chromium')

    @property
    def headless(self) -> bool:
        """Get headless mode setting."""
        return self._config.get('headless', False)

    @property
    def slow_mo(self) -> int:
        """Get slow motion delay in milliseconds."""
        return self._config.get('slow_mo', 0)

    @property
    def default_timeout(self) -> int:
        """Get default timeout in milliseconds."""
        return self._config.get('default_timeout', 30000)

    @property
    def navigation_timeout(self) -> int:
        """Get navigation timeout in milliseconds."""
        return self._config.get('navigation_timeout', 30000)

    @property
    def action_timeout(self) -> int:
        """Get action timeout in milliseconds."""
        return self._config.get('action_timeout', 10000)

    @property
    def test_email_domain(self) -> str:
        """Get test email domain."""
        return self._config.get('test_email_domain', '@test.local')

    @property
    def fides_username(self) -> str:
        """Get Fides dashboard username/email."""
        return self._config.get('fides_username', '')

    @property
    def fides_password(self) -> str:
        """Get Fides dashboard password."""
        return self._config.get('fides_password', '')

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.

        Args:
            key: Configuration key.
            default: Default value if key not found.

        Returns:
            Configuration value or default.
        """
        return self._config.get(key, default)

    def __repr__(self) -> str:
        """String representation of config object."""
        return f"Config(env='{self.env}')"


# Singleton instance
_config_instance = None


def get_config(env: str | None = None) -> Config:
    """
    Get or create Config singleton instance.

    Args:
        env: Environment name. If None, uses PYTEST_ENV environment variable or defaults to 'local'.

    Returns:
        Config instance.
    """
    global _config_instance

    if env is None:
        env = os.getenv('PYTEST_ENV', 'local')

    if _config_instance is None or _config_instance.env != env:
        _config_instance = Config(env)

    return _config_instance
