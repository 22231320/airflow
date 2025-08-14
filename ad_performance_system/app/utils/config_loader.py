import yaml
import os
from pathlib import Path
from typing import Dict, Any

class ConfigLoader:
    """Utility class for loading and managing configuration"""
    
    @staticmethod
    def load_config(config_path: str = None) -> Dict[str, Any]:
        """
        Load configuration from YAML file
        
        Args:
            config_path: Path to config file, defaults to config/config.yaml
            
        Returns:
            Dictionary containing configuration
        """
        if config_path is None:
            # Get the project root directory
            project_root = Path(__file__).parent.parent.parent
            config_path = project_root / "config" / "config.yaml"
        
        try:
            with open(config_path, 'r') as file:
                config = yaml.safe_load(file)
            return config
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing configuration file: {e}")
    
    @staticmethod
    def get_nested_value(config: Dict[str, Any], key_path: str, default=None):
        """
        Get nested configuration value using dot notation
        
        Args:
            config: Configuration dictionary
            key_path: Dot-separated path (e.g., 'alert_thresholds.revenue_drop_critical')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key_path.split('.')
        value = config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    @staticmethod
    def validate_config(config: Dict[str, Any]) -> bool:
        """
        Validate that required configuration sections exist
        
        Args:
            config: Configuration dictionary
            
        Returns:
            True if valid, raises ValueError if invalid
        """
        required_sections = [
            'alert_thresholds',
            'file_processing',
            'required_columns',
            'dashboard'
        ]
        
        for section in required_sections:
            if section not in config:
                raise ValueError(f"Missing required configuration section: {section}")
        
        # Validate alert thresholds
        thresholds = config.get('alert_thresholds', {})
        required_thresholds = [
            'revenue_drop_critical',
            'fill_rate_drop_critical',
            'ctr_drop_critical'
        ]
        
        for threshold in required_thresholds:
            if threshold not in thresholds:
                raise ValueError(f"Missing required alert threshold: {threshold}")
        
        return True