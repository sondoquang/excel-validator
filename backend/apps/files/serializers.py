"""
File Serializers
"""
from rest_framework import serializers
from .models import UploadedFile, FileVersion, ProcessingLog


class ProcessingLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessingLog
        fields = ['id', 'level', 'message', 'details', 'created_at']
        read_only_fields = ['id', 'created_at']


class FileVersionSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = FileVersion
        fields = [
            'id', 'version_number', 'file_data', 'changes_description',
            'created_by', 'created_by_name', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'created_by_name']


class UploadedFileSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()
    user_name = serializers.CharField(source='user.username', read_only=True)
    recent_logs = ProcessingLogSerializer(many=True, read_only=True, source='logs')
    
    class Meta:
        model = UploadedFile
        fields = [
            'id', 'user', 'user_name', 'file', 'file_url',
            'original_filename', 'file_size', 'file_type',
            'status', 'error_message', 'total_rows', 'total_columns',
            'has_header', 'detected_columns', 'recent_logs',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user_name', 'file_url', 'file_size', 'file_type',
            'total_rows', 'total_columns', 'detected_columns',
            'created_at', 'updated_at'
        ]
    
    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and hasattr(obj.file, 'url'):
            return request.build_absolute_uri(obj.file.url) if request else obj.file.url
        return None
    
    def get_recent_logs(self, obj):
        logs = obj.logs.all()[:5]
        return ProcessingLogSerializer(logs, many=True).data


class FileUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    has_header = serializers.BooleanField(default=True)
    
    def validate_file(self, value):
        # Check file extension
        allowed_extensions = ['.xlsx', '.xls', '.xlsm', '.csv']
        file_ext = value.name.split('.')[-1].lower()
        if f'.{file_ext}' not in allowed_extensions:
            raise serializers.ValidationError(
                f"File type not supported. Allowed types: {', '.join(allowed_extensions)}"
            )
        
        # Check file size (50MB max)
        max_size = 52428800  # 50MB
        if value.size > max_size:
            raise serializers.ValidationError(
                f"File size exceeds maximum allowed size of {max_size / (1024*1024)}MB"
            )
        
        return value


class FileAnalysisSerializer(serializers.Serializer):
    """
    Returns detailed analysis of uploaded file
    """
    file_id = serializers.UUIDField()
    original_filename = serializers.CharField()
    total_rows = serializers.IntegerField()
    total_columns = serializers.IntegerField()
    columns = serializers.ListField(child=serializers.DictField())
    sample_data = serializers.ListField(child=serializers.DictField())
    data_types = serializers.DictField()
    statistics = serializers.DictField()
