"""
Mapping Views
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import MappingTemplate, ColumnMapping, TransformationLog
from apps.files.models import UploadedFile
from rest_framework import serializers
from .tasks import transform_data_task


class ColumnMappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ColumnMapping
        fields = [
            'id', 'source_column', 'source_column_index', 'target_column',
            'transformation', 'is_required', 'default_value',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class MappingTemplateSerializer(serializers.ModelSerializer):
    mappings = ColumnMappingSerializer(many=True, read_only=True)
    mappings_count = serializers.IntegerField(source='mappings.count', read_only=True)
    
    class Meta:
        model = MappingTemplate
        fields = [
            'id', 'name', 'description', 'is_active',
            'target_schema', 'mappings', 'mappings_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'mappings_count']


class TransformationLogSerializer(serializers.ModelSerializer):
    file_name = serializers.CharField(source='file.original_filename', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    output_file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = TransformationLog
        fields = [
            'id', 'file', 'file_name', 'template', 'template_name',
            'total_rows_processed', 'successful_rows', 'failed_rows',
            'errors', 'output_file', 'output_file_url', 'created_at'
        ]
        read_only_fields = [
            'id', 'file_name', 'template_name', 'total_rows_processed',
            'successful_rows', 'failed_rows', 'errors', 'output_file_url',
            'created_at'
        ]
    
    def get_output_file_url(self, obj):
        request = self.context.get('request')
        if obj.output_file and hasattr(obj.output_file, 'url'):
            return request.build_absolute_uri(obj.output_file.url) if request else obj.output_file.url
        return None


class MappingTemplateViewSet(viewsets.ModelViewSet):
    serializer_class = MappingTemplateSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return MappingTemplate.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def add_mapping(self, request, pk=None):
        """
        Add column mapping to template
        """
        template = self.get_object()
        serializer = ColumnMappingSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save(template=template)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['put'])
    def update_mapping(self, request, pk=None):
        """
        Update column mapping
        """
        template = self.get_object()
        mapping_id = request.data.get('mapping_id')
        
        mapping = get_object_or_404(
            ColumnMapping,
            id=mapping_id,
            template=template
        )
        
        serializer = ColumnMappingSerializer(mapping, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['delete'])
    def delete_mapping(self, request, pk=None):
        """
        Delete column mapping
        """
        template = self.get_object()
        mapping_id = request.query_params.get('mapping_id')
        
        mapping = get_object_or_404(
            ColumnMapping,
            id=mapping_id,
            template=template
        )
        
        mapping.delete()
        return Response(
            {'message': 'Mapping deleted successfully'},
            status=status.HTTP_204_NO_CONTENT
        )
    
    @action(detail=True, methods=['get'])
    def mappings(self, request, pk=None):
        """
        Get all mappings for template
        """
        template = self.get_object()
        mappings = template.mappings.all()
        serializer = ColumnMappingSerializer(mappings, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def apply_template(self, request, pk=None):
        """
        Apply template to a file
        """
        template = self.get_object()
        file_id = request.data.get('file_id')
        
        # Get file
        uploaded_file = get_object_or_404(
            UploadedFile,
            id=file_id,
            user=request.user
        )
        
        # Start transformation task
        task = transform_data_task.delay(
            str(uploaded_file.id),
            str(template.id)
        )
        
        return Response({
            'message': 'Transformation started',
            'task_id': task.id
        }, status=status.HTTP_202_ACCEPTED)
    
    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        """
        Duplicate template
        """
        template = self.get_object()
        
        # Create new template
        new_template = MappingTemplate.objects.create(
            user=request.user,
            name=f"{template.name} (Copy)",
            description=template.description,
            target_schema=template.target_schema.copy(),
            is_active=False
        )
        
        # Copy mappings
        for mapping in template.mappings.all():
            ColumnMapping.objects.create(
                template=new_template,
                source_column=mapping.source_column,
                source_column_index=mapping.source_column_index,
                target_column=mapping.target_column,
                transformation=mapping.transformation.copy(),
                is_required=mapping.is_required,
                default_value=mapping.default_value
            )
        
        serializer = MappingTemplateSerializer(new_template)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class TransformationLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TransformationLogSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return TransformationLog.objects.filter(file__user=self.request.user)
    
    @action(detail=True, methods=['get'])
    def errors(self, request, pk=None):
        """
        Get transformation errors with pagination
        """
        transformation_log = self.get_object()
        
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 50))
        
        errors = transformation_log.errors
        start = (page - 1) * page_size
        end = start + page_size
        
        return Response({
            'total': len(errors),
            'page': page,
            'page_size': page_size,
            'errors': errors[start:end]
        })
