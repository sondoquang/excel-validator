"""
Validation Engine Service
Handles data validation against defined rules
"""
import pandas as pd
import re
from datetime import datetime
from typing import Dict, List, Any, Callable

# Email validation (optional)
try:
    from email_validator import validate_email, EmailNotValidError
    EMAIL_VALIDATOR_AVAILABLE = True
except ImportError:
    EMAIL_VALIDATOR_AVAILABLE = False


class ValidationEngine:
    """
    Core validation engine for data validation
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.errors = []
        self.validators = self._setup_validators()
    
    def _setup_validators(self) -> Dict[str, Callable]:
        """
        Setup validation functions for different rule types
        """
        return {
            'required': self._validate_required,
            'unique': self._validate_unique,
            'data_type': self._validate_data_type,
            'range': self._validate_range,
            'regex': self._validate_regex,
            'length': self._validate_length,
            'date_format': self._validate_date_format,
            'email': self._validate_email,
            'url': self._validate_url,
            'percentage': self._validate_percentage,
        }
    
    def validate_schema(self, schema_rules: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate DataFrame against schema rules
        
        Args:
            schema_rules: Dictionary of validation rules
            
        Returns:
            Validation results with errors
        """
        self.errors = []
        
        # Get columns from schema
        columns = schema_rules.get('columns', {})
        
        for column_name, rules in columns.items():
            if column_name not in self.df.columns:
                self.errors.append({
                    'row': None,
                    'column': column_name,
                    'value': None,
                    'error': f"Column '{column_name}' not found in file",
                    'rule': 'schema'
                })
                continue
            
            # Run each validation rule
            for rule_type, rule_config in rules.items():
                if rule_type in self.validators:
                    validator = self.validators[rule_type]
                    validator(column_name, rule_config)
        
        return self._get_validation_results()
    
    def _validate_required(self, column: str, config: Any):
        """
        Validate required fields (no null values)
        """
        if not config:
            return
        
        null_rows = self.df[self.df[column].isnull()]
        for idx in null_rows.index:
            self.errors.append({
                'row': int(idx) + 2,  # +2 for header and 0-indexing
                'column': column,
                'value': None,
                'error': 'Required field is empty',
                'rule': 'required'
            })
    
    def _validate_unique(self, column: str, config: Any):
        """
        Validate unique values in column
        """
        if not config:
            return
        
        # Find duplicates
        duplicates = self.df[self.df.duplicated(subset=[column], keep=False)]
        
        for idx in duplicates.index:
            value = self.df.loc[idx, column]
            self.errors.append({
                'row': int(idx) + 2,
                'column': column,
                'value': str(value),
                'error': f'Duplicate value found: {value}',
                'rule': 'unique'
            })
    
    def _validate_data_type(self, column: str, config: str):
        """
        Validate data type
        """
        data_type = config
        
        for idx, value in self.df[column].items():
            if pd.isna(value):
                continue
            
            is_valid = True
            error_msg = ''
            
            try:
                if data_type == 'integer':
                    int(value)
                elif data_type == 'float':
                    float(value)
                elif data_type == 'string':
                    str(value)
                elif data_type == 'email':
                    validate_email(str(value))
                elif data_type == 'date':
                    pd.to_datetime(value)
                elif data_type == 'datetime':
                    pd.to_datetime(value)
                elif data_type == 'percentage':
                    # Check if it's a valid percentage
                    val_str = str(value)
                    if '%' in val_str:
                        float(val_str.replace('%', ''))
                    else:
                        val = float(value)
                        if not (0 <= val <= 100):
                            raise ValueError()
            except Exception as e:
                is_valid = False
                error_msg = f'Invalid {data_type} format'
            
            if not is_valid:
                self.errors.append({
                    'row': int(idx) + 2,
                    'column': column,
                    'value': str(value),
                    'error': error_msg,
                    'rule': 'data_type'
                })
    
    def _validate_range(self, column: str, config: Dict[str, float]):
        """
        Validate numeric range
        """
        min_val = config.get('min')
        max_val = config.get('max')
        
        for idx, value in self.df[column].items():
            if pd.isna(value):
                continue
            
            try:
                num_value = float(value)
                
                if min_val is not None and num_value < min_val:
                    self.errors.append({
                        'row': int(idx) + 2,
                        'column': column,
                        'value': str(value),
                        'error': f'Value {num_value} is less than minimum {min_val}',
                        'rule': 'range'
                    })
                
                if max_val is not None and num_value > max_val:
                    self.errors.append({
                        'row': int(idx) + 2,
                        'column': column,
                        'value': str(value),
                        'error': f'Value {num_value} is greater than maximum {max_val}',
                        'rule': 'range'
                    })
            except (ValueError, TypeError):
                self.errors.append({
                    'row': int(idx) + 2,
                    'column': column,
                    'value': str(value),
                    'error': 'Value is not numeric',
                    'rule': 'range'
                })
    
    def _validate_regex(self, column: str, config: Dict[str, str]):
        """
        Validate against regex pattern
        """
        pattern = config.get('pattern')
        if not pattern:
            return
        
        regex = re.compile(pattern)
        
        for idx, value in self.df[column].items():
            if pd.isna(value):
                continue
            
            if not regex.match(str(value)):
                self.errors.append({
                    'row': int(idx) + 2,
                    'column': column,
                    'value': str(value),
                    'error': f'Value does not match pattern: {pattern}',
                    'rule': 'regex'
                })
    
    def _validate_length(self, column: str, config: Dict[str, int]):
        """
        Validate string length
        """
        min_length = config.get('min_length')
        max_length = config.get('max_length')
        
        for idx, value in self.df[column].items():
            if pd.isna(value):
                continue
            
            str_value = str(value)
            length = len(str_value)
            
            if min_length is not None and length < min_length:
                self.errors.append({
                    'row': int(idx) + 2,
                    'column': column,
                    'value': str_value,
                    'error': f'Length {length} is less than minimum {min_length}',
                    'rule': 'length'
                })
            
            if max_length is not None and length > max_length:
                self.errors.append({
                    'row': int(idx) + 2,
                    'column': column,
                    'value': str_value,
                    'error': f'Length {length} exceeds maximum {max_length}',
                    'rule': 'length'
                })
    
    def _validate_date_format(self, column: str, config: Dict[str, str]):
        """
        Validate date format
        """
        date_format = config.get('format', '%Y-%m-%d')
        
        for idx, value in self.df[column].items():
            if pd.isna(value):
                continue
            
            try:
                datetime.strptime(str(value), date_format)
            except ValueError:
                self.errors.append({
                    'row': int(idx) + 2,
                    'column': column,
                    'value': str(value),
                    'error': f'Invalid date format. Expected: {date_format}',
                    'rule': 'date_format'
                })
    
    def _validate_email(self, column: str, config: Any):
        """
        Validate email addresses
        """
        if not EMAIL_VALIDATOR_AVAILABLE:
            # Fallback to simple regex if email_validator not installed
            email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
            for idx, value in self.df[column].items():
                if pd.isna(value):
                    continue
                
                if not email_pattern.match(str(value)):
                    self.errors.append({
                        'row': int(idx) + 2,
                        'column': column,
                        'value': str(value),
                        'error': 'Invalid email address',
                        'rule': 'email'
                    })
        else:
            # Use email_validator library
            for idx, value in self.df[column].items():
                if pd.isna(value):
                    continue
                
                try:
                    validate_email(str(value))
                except EmailNotValidError:
                    self.errors.append({
                        'row': int(idx) + 2,
                        'column': column,
                        'value': str(value),
                        'error': 'Invalid email address',
                        'rule': 'email'
                    })
    
    def _validate_url(self, column: str, config: Any):
        """
        Validate URLs
        """
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE
        )
        
        for idx, value in self.df[column].items():
            if pd.isna(value):
                continue
            
            if not url_pattern.match(str(value)):
                self.errors.append({
                    'row': int(idx) + 2,
                    'column': column,
                    'value': str(value),
                    'error': 'Invalid URL format',
                    'rule': 'url'
                })
    
    def _validate_percentage(self, column: str, config: Any):
        """
        Validate percentage values
        """
        for idx, value in self.df[column].items():
            if pd.isna(value):
                continue
            
            try:
                val_str = str(value)
                if '%' in val_str:
                    # Parse percentage like "15%"
                    num = float(val_str.replace('%', ''))
                else:
                    # Parse as decimal like 0.15
                    num = float(value)
                    if not (0 <= num <= 1):
                        raise ValueError()
            except ValueError:
                self.errors.append({
                    'row': int(idx) + 2,
                    'column': column,
                    'value': str(value),
                    'error': 'Invalid percentage format',
                    'rule': 'percentage'
                })
    
    def _get_validation_results(self) -> Dict[str, Any]:
        """
        Compile validation results
        """
        total_rows = len(self.df)
        invalid_rows = len(set(error['row'] for error in self.errors if error['row'] is not None))
        
        return {
            'total_rows_validated': total_rows,
            'valid_rows': total_rows - invalid_rows,
            'invalid_rows': invalid_rows,
            'errors': self.errors,
            'summary': self._generate_summary()
        }
    
    def _generate_summary(self) -> Dict[str, Any]:
        """
        Generate error summary
        """
        summary = {
            'total_errors': len(self.errors),
            'errors_by_column': {},
            'errors_by_rule': {}
        }
        
        for error in self.errors:
            # By column
            col = error['column']
            if col not in summary['errors_by_column']:
                summary['errors_by_column'][col] = 0
            summary['errors_by_column'][col] += 1
            
            # By rule
            rule = error['rule']
            if rule not in summary['errors_by_rule']:
                summary['errors_by_rule'][rule] = 0
            summary['errors_by_rule'][rule] += 1
        
        return summary
