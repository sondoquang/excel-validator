"""
Celery Tasks for File Processing
"""
from celery import shared_task
from django.core.files.base import ContentFile
from apps.files.models import UploadedFile, ProcessingLog
from apps.files.services.excel_processor import ExcelProcessor
import os


@shared_task(bind=True, max_retries=3)
def process_uploaded_file(self, file_id):
    """
    Process uploaded file: analyze structure, detect columns, etc.
    """
    try:
        uploaded_file = UploadedFile.objects.get(id=file_id)
        uploaded_file.status = 'processing'
        uploaded_file.save()
        
        # Log start
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='info',
            message='Started processing file',
            details={'task_id': self.request.id}
        )
        
        # Process file
        processor = ExcelProcessor(
            file_path=uploaded_file.file.path,
            has_header=uploaded_file.has_header
        )
        
        # Get basic info
        basic_info = processor.get_basic_info()
        uploaded_file.total_rows = basic_info['total_rows']
        uploaded_file.total_columns = basic_info['total_columns']
        
        # Detect column types
        column_types = processor.detect_column_types()
        
        # Store detected columns with types
        detected_columns = [
            {
                'name': col,
                'type': column_types.get(col, 'unknown'),
                'index': idx
            }
            for idx, col in enumerate(basic_info['columns'])
        ]
        uploaded_file.detected_columns = detected_columns
        
        # Update status
        uploaded_file.status = 'validated'
        uploaded_file.save()
        
        # Log success
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='info',
            message='File processed successfully',
            details={
                'total_rows': basic_info['total_rows'],
                'total_columns': basic_info['total_columns']
            }
        )
        
        return {
            'status': 'success',
            'file_id': str(file_id),
            'total_rows': basic_info['total_rows'],
            'total_columns': basic_info['total_columns']
        }
        
    except Exception as e:
        # Update file status
        try:
            uploaded_file = UploadedFile.objects.get(id=file_id)
            uploaded_file.status = 'error'
            uploaded_file.error_message = str(e)
            uploaded_file.save()
            
            # Log error
            ProcessingLog.objects.create(
                file=uploaded_file,
                level='error',
                message='Error processing file',
                details={'error': str(e)}
            )
        except:
            pass
        
        # Retry task
        raise self.retry(exc=e, countdown=60)


@shared_task
def analyze_file_detailed(file_id):
    """
    Perform detailed analysis of file
    """
    try:
        uploaded_file = UploadedFile.objects.get(id=file_id)
        
        processor = ExcelProcessor(
            file_path=uploaded_file.file.path,
            has_header=uploaded_file.has_header
        )
        
        # Get complete analysis
        analysis = processor.analyze_file()
        
        # Log analysis
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='info',
            message='Detailed analysis completed',
            details=analysis
        )
        
        return analysis
        
    except Exception as e:
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='error',
            message='Error during detailed analysis',
            details={'error': str(e)}
        )
        raise
