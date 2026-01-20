"""
Validation Serializers
"""
from rest_framework import serializers
from .models import ValidationSchema, ValidationRule, ValidationResult, DuplicateCheck


class ValidationRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ValidationRule
        fields = [
            'id', 'column_name', 'rule_type', 'data_type',
            'parameters', 'error_message', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ValidationSchemaSerializer(serializers.ModelSerializer):
    column_rules = ValidationRuleSerializer(many=True, read_only=True)
    rules_count = serializers.IntegerField(source='column_rules.count', read_only=True)
    
    class Meta:
        model = ValidationSchema
        fields = [
            'id', 'name', 'description', 'is_active',
            'rules', 'column_rules', 'rules_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'rules_count']


class ValidationResultSerializer(serializers.ModelSerializer):
    file_name = serializers.CharField(source='file.original_filename', read_only=True)
    schema_name = serializers.CharField(source='schema.name', read_only=True)
    error_summary = serializers.SerializerMethodField()
    
    class Meta:
        model = ValidationResult
        fields = [
            'id', 'file', 'file_name', 'schema', 'schema_name',
            'status', 'total_rows_validated', 'valid_rows', 'invalid_rows',
            'errors', 'error_summary', 'summary', 'task_id',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'file_name', 'schema_name', 'status',
            'total_rows_validated', 'valid_rows', 'invalid_rows',
            'errors', 'summary', 'task_id', 'created_at', 'updated_at'
        ]
    
    def get_error_summary(self, obj):
        """
        Summarize errors by column and type
        """
        summary = {}
        for error in obj.errors:
            column = error.get('column', 'unknown')
            rule = error.get('rule', 'unknown')
            key = f"{column}_{rule}"
            
            if key not in summary:
                summary[key] = {
                    'column': column,
                    'rule': rule,
                    'count': 0,
                    'example_errors': []
                }
            
            summary[key]['count'] += 1
            if len(summary[key]['example_errors']) < 3:
                summary[key]['example_errors'].append({
                    'row': error.get('row'),
                    'value': error.get('value'),
                    'error': error.get('error')
                })
        
        return list(summary.values())


class DuplicateCheckSerializer(serializers.ModelSerializer):
    file_name = serializers.CharField(source='file.original_filename', read_only=True)
    duplicate_summary = serializers.SerializerMethodField()
    
    class Meta:
        model = DuplicateCheck
        fields = [
            'id', 'file', 'file_name', 'check_type', 'columns',
            'total_duplicates', 'duplicate_groups', 'duplicate_summary',
            'created_at'
        ]
        read_only_fields = [
            'id', 'file_name', 'total_duplicates', 'duplicate_groups',
            'duplicate_summary', 'created_at'
        ]
    
    def get_duplicate_summary(self, obj):
        """
        Summarize duplicate statistics
        """
        if not obj.duplicate_groups:
            return {
                'total_duplicate_groups': 0,
                'total_duplicate_rows': 0,
                'columns_checked': obj.columns
            }
        
        total_duplicate_rows = sum(group['count'] for group in obj.duplicate_groups)
        
        return {
            'total_duplicate_groups': len(obj.duplicate_groups),
            'total_duplicate_rows': total_duplicate_rows,
            'columns_checked': obj.columns,
            'top_duplicates': sorted(
                obj.duplicate_groups,
                key=lambda x: x['count'],
                reverse=True
            )[:5]
        }


class RunValidationSerializer(serializers.Serializer):
    """
    Input for running validation
    """
    file_id = serializers.UUIDField()
    schema_id = serializers.UUIDField()


class CheckDuplicatesSerializer(serializers.Serializer):
    """
    Input for checking duplicates
    """
    file_id = serializers.UUIDField()
    columns = serializers.ListField(child=serializers.CharField())
    check_type = serializers.ChoiceField(choices=['single_file', 'cross_file'], default='single_file')
