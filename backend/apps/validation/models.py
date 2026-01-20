"""
Validation Models
"""
from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class ValidationSchema(models.Model):
    """
    Defines validation rules for data
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='validation_schemas')
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    # Schema configuration
    rules = models.JSONField(default=dict)
    # Example structure:
    # {
    #     "columns": {
    #         "email": {
    #             "type": "email",
    #             "required": true,
    #             "unique": true
    #         },
    #         "age": {
    #             "type": "integer",
    #             "min": 0,
    #             "max": 150
    #         }
    #     }
    # }
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class ValidationRule(models.Model):
    """
    Individual validation rules
    """
    RULE_TYPES = [
        ('required', 'Required'),
        ('unique', 'Unique'),
        ('data_type', 'Data Type'),
        ('range', 'Range'),
        ('regex', 'Regular Expression'),
        ('length', 'Length'),
        ('date_format', 'Date Format'),
        ('custom', 'Custom Function'),
    ]
    
    DATA_TYPES = [
        ('string', 'String'),
        ('integer', 'Integer'),
        ('float', 'Float'),
        ('date', 'Date'),
        ('datetime', 'DateTime'),
        ('email', 'Email'),
        ('url', 'URL'),
        ('percentage', 'Percentage'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    schema = models.ForeignKey(ValidationSchema, on_delete=models.CASCADE, related_name='column_rules')
    
    column_name = models.CharField(max_length=255)
    rule_type = models.CharField(max_length=50, choices=RULE_TYPES)
    data_type = models.CharField(max_length=50, choices=DATA_TYPES, null=True, blank=True)
    
    # Rule parameters
    parameters = models.JSONField(default=dict)
    # Examples:
    # For range: {"min": 0, "max": 100}
    # For length: {"min_length": 5, "max_length": 50}
    # For regex: {"pattern": "^[A-Z]{2}[0-9]{6}$"}
    # For date_format: {"format": "%Y-%m-%d"}
    
    error_message = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['column_name']
    
    def __str__(self):
        return f"{self.column_name} - {self.rule_type}"


class ValidationResult(models.Model):
    """
    Stores validation results for files
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.ForeignKey('files.UploadedFile', on_delete=models.CASCADE, related_name='validation_results')
    schema = models.ForeignKey(ValidationSchema, on_delete=models.SET_NULL, null=True, related_name='results')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Results
    total_rows_validated = models.IntegerField(default=0)
    valid_rows = models.IntegerField(default=0)
    invalid_rows = models.IntegerField(default=0)
    
    # Errors
    errors = models.JSONField(default=list)
    # Structure:
    # [
    #     {
    #         "row": 5,
    #         "column": "email",
    #         "value": "invalid_email",
    #         "error": "Invalid email format",
    #         "rule": "email"
    #     }
    # ]
    
    # Summary
    summary = models.JSONField(default=dict)
    
    # Task tracking
    task_id = models.CharField(max_length=255, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Validation for {self.file.original_filename}"


class DuplicateCheck(models.Model):
    """
    Stores duplicate detection results
    """
    CHECK_TYPES = [
        ('single_file', 'Single File'),
        ('cross_file', 'Cross File'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.ForeignKey('files.UploadedFile', on_delete=models.CASCADE, related_name='duplicate_checks')
    
    check_type = models.CharField(max_length=20, choices=CHECK_TYPES, default='single_file')
    columns = models.JSONField(default=list)  # List of column names to check
    
    # Results
    total_duplicates = models.IntegerField(default=0)
    duplicate_groups = models.JSONField(default=list)
    # Structure:
    # [
    #     {
    #         "key": {"email": "test@example.com"},
    #         "count": 3,
    #         "rows": [5, 12, 23]
    #     }
    # ]
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Duplicate check on {self.file.original_filename}"
