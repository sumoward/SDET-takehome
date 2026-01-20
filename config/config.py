"""
Configuration manager for loading environment-specific settings.
Supports local, dev, and prod environments via YAML configuration.
"""
import os
from pathlib import Path
from typing import Any, Optional

import yaml
from dotenv import load_dotenv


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
        self._load_environment_variables()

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

        with open(self.config_path) as file:
            config = yaml.safe_load(file)

        if self.env not in config:
            available_envs = ', '.join(config.keys())
            raise ValueError(
                f"Environment '{self.env}' not found in config. "
                f"Available environments: {available_envs}"
            )

        # Merge environment-specific config with global settings
        env_config = config[self.env]
        if 'global' in config:
            env_config.update({k: v for k, v in config['global'].items() if k not in env_config})

        return env_config

    def _load_environment_variables(self):
        """Load credentials from environment variables or .env file."""
        load_dotenv()

        # Override credentials from environment variables if available
        self._config['fides_username'] = os.getenv('FIDES_USERNAME', self._config.get('fides_username', ''))
        self._config['fides_password'] = os.getenv('FIDES_PASSWORD', self._config.get('fides_password', ''))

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

    @property
    def screenshot_on_failure(self) -> bool:
        """Check if screenshots should be captured on test failure."""
        return self._config.get('screenshot_on_failure', True)

    @property
    def video_on_failure(self) -> bool:
        """Check if videos should be recorded on test failure."""
        return self._config.get('video_on_failure', True)

    @property
    def trace_on_failure(self) -> bool:
        """Check if traces should be captured on test failure."""
        return self._config.get('trace_on_failure', True)

    @property
    def report_dir(self) -> str:
        """Get report directory path."""
        return self._config.get('report_dir', 'reports')

    @property
    def screenshot_dir(self) -> str:
        """Get screenshot directory path."""
        return self._config.get('screenshot_dir', 'reports/screenshots')

    @property
    def retry_attempts(self) -> int:
        """Get number of retry attempts for failed tests."""
        return self._config.get('retry_attempts', 2)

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


def get_config(env: Optional[str] = None) -> Config:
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
