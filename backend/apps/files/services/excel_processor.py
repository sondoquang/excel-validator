"""
Excel Processing Service
Handles reading, analyzing, and processing Excel files
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import openpyxl
from datetime import datetime
import hashlib
import json


class ExcelProcessor:
    """
    Core service for Excel file processing
    """
    
    def __init__(self, file_path: str, has_header: bool = True):
        self.file_path = file_path
        self.has_header = has_header
        self.df = None
        self._load_file()
    
    def _load_file(self):
        """
        Load Excel file into pandas DataFrame
        """
        file_ext = self.file_path.split('.')[-1].lower()
        
        try:
            if file_ext == 'csv':
                self.df = pd.read_csv(self.file_path)
            elif file_ext in ['xlsx', 'xlsm']:
                self.df = pd.read_excel(self.file_path, engine='openpyxl')
            elif file_ext == 'xls':
                self.df = pd.read_excel(self.file_path, engine='xlrd')
            else:
                raise ValueError(f"Unsupported file type: {file_ext}")
            
            # Handle missing headers
            if not self.has_header:
                self.df.columns = [f"Column_{i+1}" for i in range(len(self.df.columns))]
        
        except Exception as e:
            raise Exception(f"Error loading file: {str(e)}")
    
    def get_basic_info(self) -> Dict[str, Any]:
        """
        Get basic file information
        """
        return {
            'total_rows': len(self.df),
            'total_columns': len(self.df.columns),
            'columns': list(self.df.columns),
            'has_header': self.has_header,
        }
    
    def detect_column_types(self) -> Dict[str, str]:
        """
        Detect data types for each column
        """
        type_mapping = {}
        
        for col in self.df.columns:
            # Get non-null values
            non_null = self.df[col].dropna()
            
            if len(non_null) == 0:
                type_mapping[col] = 'empty'
                continue
            
            # Try to infer type
            if pd.api.types.is_numeric_dtype(non_null):
                if pd.api.types.is_integer_dtype(non_null):
                    type_mapping[col] = 'integer'
                else:
                    type_mapping[col] = 'float'
            elif pd.api.types.is_datetime64_any_dtype(non_null):
                type_mapping[col] = 'datetime'
            elif pd.api.types.is_bool_dtype(non_null):
                type_mapping[col] = 'boolean'
            else:
                # Check if it might be date
                try:
                    pd.to_datetime(non_null.head(10))
                    type_mapping[col] = 'date'
                except:
                    # Check if it's email
                    sample = str(non_null.iloc[0])
                    if '@' in sample and '.' in sample:
                        type_mapping[col] = 'email'
                    # Check if it's percentage
                    elif '%' in sample:
                        type_mapping[col] = 'percentage'
                    else:
                        type_mapping[col] = 'string'
        
        return type_mapping
    
    def get_column_statistics(self) -> Dict[str, Dict[str, Any]]:
        """
        Get statistical information for each column
        """
        stats = {}
        
        for col in self.df.columns:
            col_stats = {
                'total_count': len(self.df[col]),
                'null_count': self.df[col].isnull().sum(),
                'null_percentage': (self.df[col].isnull().sum() / len(self.df[col])) * 100,
                'unique_count': self.df[col].nunique(),
            }
            
            # Add type-specific statistics
            if pd.api.types.is_numeric_dtype(self.df[col]):
                col_stats.update({
                    'min': float(self.df[col].min()) if pd.notna(self.df[col].min()) else None,
                    'max': float(self.df[col].max()) if pd.notna(self.df[col].max()) else None,
                    'mean': float(self.df[col].mean()) if pd.notna(self.df[col].mean()) else None,
                    'median': float(self.df[col].median()) if pd.notna(self.df[col].median()) else None,
                })
            elif pd.api.types.is_string_dtype(self.df[col]):
                # Get top values
                value_counts = self.df[col].value_counts().head(5)
                col_stats['top_values'] = [
                    {'value': str(val), 'count': int(count)}
                    for val, count in value_counts.items()
                ]
            
            stats[col] = col_stats
        
        return stats
    
    def get_sample_data(self, num_rows: int = 10) -> List[Dict[str, Any]]:
        """
        Get sample data from the file
        """
        sample_df = self.df.head(num_rows)
        
        # Convert to dict, handling NaN values
        sample_data = sample_df.replace({np.nan: None}).to_dict('records')
        
        return sample_data
    
    def analyze_file(self) -> Dict[str, Any]:
        """
        Complete file analysis
        """
        return {
            'basic_info': self.get_basic_info(),
            'column_types': self.detect_column_types(),
            'statistics': self.get_column_statistics(),
            'sample_data': self.get_sample_data(),
        }
    
    def find_duplicates(self, columns: List[str]) -> List[Dict[str, Any]]:
        """
        Find duplicate rows based on specified columns
        """
        # Check if columns exist
        missing_cols = [col for col in columns if col not in self.df.columns]
        if missing_cols:
            raise ValueError(f"Columns not found: {missing_cols}")
        
        # Find duplicates
        duplicates = self.df[self.df.duplicated(subset=columns, keep=False)]
        
        if len(duplicates) == 0:
            return []
        
        # Group duplicates
        duplicate_groups = []
        for key_values, group in duplicates.groupby(columns):
            # Create key dict
            if isinstance(columns, list) and len(columns) > 1:
                key_dict = dict(zip(columns, key_values))
            else:
                key_dict = {columns[0]: key_values}
            
            duplicate_groups.append({
                'key': key_dict,
                'count': len(group),
                'rows': group.index.tolist(),
            })
        
        return duplicate_groups
    
    def generate_hash(self, columns: Optional[List[str]] = None) -> pd.Series:
        """
        Generate hash for rows based on specified columns
        """
        if columns is None:
            columns = list(self.df.columns)
        
        def row_hash(row):
            # Convert row to string and create hash
            row_str = '|'.join([str(row[col]) for col in columns])
            return hashlib.md5(row_str.encode()).hexdigest()
        
        return self.df.apply(row_hash, axis=1)
    
    def export_to_excel(self, output_path: str, include_index: bool = False):
        """
        Export DataFrame to Excel file
        """
        self.df.to_excel(output_path, index=include_index, engine='openpyxl')
    
    def export_to_csv(self, output_path: str, include_index: bool = False):
        """
        Export DataFrame to CSV file
        """
        self.df.to_csv(output_path, index=include_index)
