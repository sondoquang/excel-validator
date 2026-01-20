"""
File Management Views
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from .models import UploadedFile, FileVersion, ProcessingLog
from .serializers import (
    UploadedFileSerializer,
    FileUploadSerializer,
    FileVersionSerializer,
    ProcessingLogSerializer,
    FileAnalysisSerializer
)
from .tasks import process_uploaded_file, analyze_file_detailed
from .services.excel_processor import ExcelProcessor
import os


class UploadedFileViewSet(viewsets.ModelViewSet):
    serializer_class = UploadedFileSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    def get_queryset(self):
        return UploadedFile.objects.filter(user=self.request.user)
    
    def create(self, request):
        """
        Upload a new file
        """
        serializer = FileUploadSerializer(data=request.data)
        if serializer.is_valid():
            file = serializer.validated_data['file']
            has_header = serializer.validated_data['has_header']
            
            # Create file record
            uploaded_file = UploadedFile.objects.create(
                user=request.user,
                file=file,
                original_filename=file.name,
                file_size=file.size,
                file_type=file.content_type,
                has_header=has_header,
                status='uploaded'
            )
            
            # Start async processing
            process_uploaded_file.delay(str(uploaded_file.id))
            
            return Response(
                UploadedFileSerializer(uploaded_file, context={'request': request}).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def analyze(self, request, pk=None):
        """
        Get detailed analysis of file
        """
        uploaded_file = self.get_object()
        
        try:
            processor = ExcelProcessor(
                file_path=uploaded_file.file.path,
                has_header=uploaded_file.has_header
            )
            
            analysis = processor.analyze_file()
            
            # Add file info
            analysis['file_id'] = str(uploaded_file.id)
            analysis['original_filename'] = uploaded_file.original_filename
            
            return Response(analysis)
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'])
    def preview(self, request, pk=None):
        """
        Get preview data from file
        """
        uploaded_file = self.get_object()
        num_rows = int(request.query_params.get('rows', 20))
        
        try:
            processor = ExcelProcessor(
                file_path=uploaded_file.file.path,
                has_header=uploaded_file.has_header
            )
            
            sample_data = processor.get_sample_data(num_rows)
            
            return Response({
                'columns': list(processor.df.columns),
                'data': sample_data,
                'total_rows': len(processor.df)
            })
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'])
    def logs(self, request, pk=None):
        """
        Get processing logs for file
        """
        uploaded_file = self.get_object()
        logs = uploaded_file.logs.all()[:50]
        serializer = ProcessingLogSerializer(logs, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def create_version(self, request, pk=None):
        """
        Create a new version of the file
        """
        uploaded_file = self.get_object()
        
        # Get latest version number
        latest_version = uploaded_file.versions.first()
        version_number = (latest_version.version_number + 1) if latest_version else 1
        
        # Create version
        version = FileVersion.objects.create(
            file=uploaded_file,
            version_number=version_number,
            file_data=uploaded_file.file,
            changes_description=request.data.get('description', ''),
            created_by=request.user
        )
        
        serializer = FileVersionSerializer(version)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def versions(self, request, pk=None):
        """
        Get all versions of file
        """
        uploaded_file = self.get_object()
        versions = uploaded_file.versions.all()
        serializer = FileVersionSerializer(versions, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['delete'])
    def delete_file(self, request, pk=None):
        """
        Delete file and all associated data
        """
        uploaded_file = self.get_object()
        
        # Delete physical file
        if uploaded_file.file:
            if os.path.exists(uploaded_file.file.path):
                os.remove(uploaded_file.file.path)
        
        # Delete record
        uploaded_file.delete()
        
        return Response(
            {'message': 'File deleted successfully'},
            status=status.HTTP_204_NO_CONTENT
        )
