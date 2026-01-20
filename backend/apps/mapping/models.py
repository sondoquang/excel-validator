"""
Column Mapping Models
"""
from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class MappingTemplate(models.Model):
    """
    Stores column mapping templates
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mapping_templates')
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    # Target schema definition
    target_schema = models.JSONField(default=dict)
    # Example:
    # {
    #     "columns": [
    #         {"name": "customer_email", "type": "email", "required": true},
    #         {"name": "customer_name", "type": "string", "required": true},
    #         {"name": "order_date", "type": "date", "required": true}
    #     ]
    # }
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class ColumnMapping(models.Model):
    """
    Maps source columns to target columns
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(MappingTemplate, on_delete=models.CASCADE, related_name='mappings')
    
    # Source column
    source_column = models.CharField(max_length=255)
    source_column_index = models.IntegerField(null=True, blank=True)
    
    # Target column
    target_column = models.CharField(max_length=255)
    
    # Transformation rules
    transformation = models.JSONField(default=dict, blank=True)
    # Examples:
    # {"type": "trim"}
    # {"type": "uppercase"}
    # {"type": "date_format", "from": "%d/%m/%Y", "to": "%Y-%m-%d"}
    # {"type": "replace", "old": "N/A", "new": null}
    # {"type": "mapping", "values": {"Yes": true, "No": false}}
    
    is_required = models.BooleanField(default=False)
    default_value = models.CharField(max_length=255, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['target_column']
        unique_together = ['template', 'target_column']
    
    def __str__(self):
        return f"{self.source_column} → {self.target_column}"


class TransformationLog(models.Model):
    """
    Logs data transformation operations
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.ForeignKey('files.UploadedFile', on_delete=models.CASCADE, related_name='transformations')
    template = models.ForeignKey(MappingTemplate, on_delete=models.SET_NULL, null=True)
    
    # Transformation results
    total_rows_processed = models.IntegerField(default=0)
    successful_rows = models.IntegerField(default=0)
    failed_rows = models.IntegerField(default=0)
    
    # Error tracking
    errors = models.JSONField(default=list)
    # Structure:
    # [
    #     {
    #         "row": 10,
    #         "column": "order_date",
    #         "original_value": "32/13/2024",
    #         "error": "Invalid date format",
    #         "transformation": "date_format"
    #     }
    # ]
    
    # Output file
    output_file = models.FileField(upload_to='transformed/%Y/%m/%d/', null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Transformation for {self.file.original_filename}"
