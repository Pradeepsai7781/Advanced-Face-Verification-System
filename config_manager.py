import json
import os
from typing import Dict, Any

class ConfigManager:
    """Manages application configuration settings"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.default_config = {
            "verification": {
                "threshold": 0.4,
                "max_file_size": 10,  # MB
                "allowed_extensions": ["jpg", "jpeg", "png"],
                "auto_save": True,
                "debug_mode": False
            },
            "security": {
                "max_login_attempts": 3,
                "session_timeout": 3600,  # seconds
                "password_min_length": 8
            },
            "ui": {
                "theme": "light",
                "language": "en",
                "show_debug_info": False
            },
            "analytics": {
                "track_usage": True,
                "save_metrics": True,
                "export_formats": ["csv", "json", "excel"]
            }
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                    # Merge with default config to ensure all keys exist
                    return self._merge_configs(self.default_config, loaded_config)
            except (json.JSONDecodeError, FileNotFoundError):
                print(f"Error loading config from {self.config_file}, using defaults")
                return self.default_config.copy()
        else:
            # Create default config file
            self.save_config(self.default_config)
            return self.default_config.copy()
    
    def save_config(self, config: Dict[str, Any] = None) -> None:
        """Save configuration to file"""
        if config is None:
            config = self.config
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            self.config = config
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def _merge_configs(self, default: Dict, user: Dict) -> Dict:
        """Recursively merge user config with default config"""
        result = default.copy()
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        return result
    
    def get(self, key_path: str, default=None):
        """Get configuration value using dot notation (e.g., 'verification.threshold')"""
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any) -> None:
        """Set configuration value using dot notation"""
        keys = key_path.split('.')
        config = self.config
        
        # Navigate to the parent of the target key
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        # Set the value
        config[keys[-1]] = value
        self.save_config()
    
    def update_verification_settings(self, **kwargs) -> None:
        """Update verification-related settings"""
        for key, value in kwargs.items():
            if key in self.default_config["verification"]:
                self.set(f"verification.{key}", value)
    
    def get_verification_threshold(self) -> float:
        """Get the current verification threshold"""
        return self.get("verification.threshold", 0.4)
    
    def is_debug_mode(self) -> bool:
        """Check if debug mode is enabled"""
        return self.get("verification.debug_mode", False)
    
    def get_allowed_extensions(self) -> list:
        """Get allowed file extensions"""
        return self.get("verification.allowed_extensions", ["jpg", "jpeg", "png"])
    
    def get_max_file_size(self) -> int:
        """Get maximum allowed file size in MB"""
        return self.get("verification.max_file_size", 10)

# Example usage
if __name__ == "__main__":
    config = ConfigManager()
    
    # Get a specific setting
    threshold = config.get("verification.threshold")
    print(f"Current threshold: {threshold}")
    
    # Update a setting
    config.set("verification.threshold", 0.5)
    
    # Update multiple verification settings
    config.update_verification_settings(
        threshold=0.6,
        debug_mode=True,
        max_file_size=20
    )
    
    print(f"Updated threshold: {config.get_verification_threshold()}")
    print(f"Debug mode: {config.is_debug_mode()}")
    print(f"Max file size: {config.get_max_file_size()} MB")
