"""
Validation Views
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import ValidationSchema, ValidationRule, ValidationResult, DuplicateCheck
from .serializers import (
    ValidationSchemaSerializer,
    ValidationRuleSerializer,
    ValidationResultSerializer,
    DuplicateCheckSerializer,
    RunValidationSerializer,
    CheckDuplicatesSerializer
)
from .tasks import run_validation_task, check_duplicates_task, export_validation_errors
from apps.files.models import UploadedFile
import pandas as pd
from django.http import FileResponse


class ValidationSchemaViewSet(viewsets.ModelViewSet):
    serializer_class = ValidationSchemaSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return ValidationSchema.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def add_rule(self, request, pk=None):
        """
        Add validation rule to schema
        """
        schema = self.get_object()
        serializer = ValidationRuleSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save(schema=schema)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def rules(self, request, pk=None):
        """
        Get all rules for schema
        """
        schema = self.get_object()
        rules = schema.column_rules.all()
        serializer = ValidationRuleSerializer(rules, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        """
        Duplicate schema
        """
        schema = self.get_object()
        
        # Create new schema
        new_schema = ValidationSchema.objects.create(
            user=request.user,
            name=f"{schema.name} (Copy)",
            description=schema.description,
            rules=schema.rules.copy(),
            is_active=False
        )
        
        # Copy rules
        for rule in schema.column_rules.all():
            ValidationRule.objects.create(
                schema=new_schema,
                column_name=rule.column_name,
                rule_type=rule.rule_type,
                data_type=rule.data_type,
                parameters=rule.parameters.copy(),
                error_message=rule.error_message,
                is_active=rule.is_active
            )
        
        serializer = ValidationSchemaSerializer(new_schema)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ValidationResultViewSet(viewsets.ModelViewSet):
    serializer_class = ValidationResultSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return ValidationResult.objects.filter(file__user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def run_validation(self, request):
        """
        Run validation on a file
        """
        serializer = RunValidationSerializer(data=request.data)
        
        if serializer.is_valid():
            file_id = serializer.validated_data['file_id']
            schema_id = serializer.validated_data['schema_id']
            
            # Get file and schema
            uploaded_file = get_object_or_404(
                UploadedFile,
                id=file_id,
                user=request.user
            )
            schema = get_object_or_404(
                ValidationSchema,
                id=schema_id,
                user=request.user
            )
            
            # Create validation result
            validation_result = ValidationResult.objects.create(
                file=uploaded_file,
                schema=schema,
                status='pending'
            )
            
            # Start async validation
            run_validation_task.delay(str(validation_result.id))
            
            return Response(
                ValidationResultSerializer(validation_result).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def errors(self, request, pk=None):
        """
        Get validation errors with pagination
        """
        validation_result = self.get_object()
        
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 50))
        
        errors = validation_result.errors
        start = (page - 1) * page_size
        end = start + page_size
        
        return Response({
            'total': len(errors),
            'page': page,
            'page_size': page_size,
            'errors': errors[start:end]
        })
    
    @action(detail=True, methods=['post'])
    def export_errors(self, request, pk=None):
        """
        Export validation errors to file
        """
        validation_result = self.get_object()
        output_format = request.data.get('format', 'xlsx')
        
        # Start export task
        task = export_validation_errors.delay(
            str(validation_result.id),
            output_format
        )
        
        return Response({
            'message': 'Export started',
            'task_id': task.id
        })


class DuplicateCheckViewSet(viewsets.ModelViewSet):
    serializer_class = DuplicateCheckSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return DuplicateCheck.objects.filter(file__user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def check_duplicates(self, request):
        """
        Check for duplicates in file
        """
        serializer = CheckDuplicatesSerializer(data=request.data)
        
        if serializer.is_valid():
            file_id = serializer.validated_data['file_id']
            columns = serializer.validated_data['columns']
            check_type = serializer.validated_data['check_type']
            
            # Get file
            uploaded_file = get_object_or_404(
                UploadedFile,
                id=file_id,
                user=request.user
            )
            
            # Create duplicate check
            duplicate_check = DuplicateCheck.objects.create(
                file=uploaded_file,
                check_type=check_type,
                columns=columns
            )
            
            # Start async check
            check_duplicates_task.delay(str(duplicate_check.id))
            
            return Response(
                DuplicateCheckSerializer(duplicate_check).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def groups(self, request, pk=None):
        """
        Get duplicate groups with pagination
        """
        duplicate_check = self.get_object()
        
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        
        groups = duplicate_check.duplicate_groups
        start = (page - 1) * page_size
        end = start + page_size
        
        return Response({
            'total': len(groups),
            'page': page,
            'page_size': page_size,
            'groups': groups[start:end]
        })
