"""
Celery Tasks for Validation
"""
from celery import shared_task
from apps.validation.models import ValidationResult, DuplicateCheck, ValidationSchema
from apps.files.models import UploadedFile, ProcessingLog
from apps.files.services.excel_processor import ExcelProcessor
from apps.validation.services.validation_engine import ValidationEngine
import pandas as pd


@shared_task(bind=True, max_retries=3)
def run_validation_task(self, validation_result_id):
    """
    Run validation on a file using specified schema
    """
    try:
        validation_result = ValidationResult.objects.get(id=validation_result_id)
        validation_result.status = 'running'
        validation_result.task_id = self.request.id
        validation_result.save()
        
        # Get file and schema
        uploaded_file = validation_result.file
        schema = validation_result.schema
        
        # Log start
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='info',
            message=f'Started validation with schema: {schema.name}',
            details={'task_id': self.request.id}
        )
        
        # Load file
        processor = ExcelProcessor(
            file_path=uploaded_file.file.path,
            has_header=uploaded_file.has_header
        )
        
        # Run validation
        validator = ValidationEngine(processor.df)
        results = validator.validate_schema(schema.rules)
        
        # Update validation result
        validation_result.total_rows_validated = results['total_rows_validated']
        validation_result.valid_rows = results['valid_rows']
        validation_result.invalid_rows = results['invalid_rows']
        validation_result.errors = results['errors']
        validation_result.summary = results['summary']
        validation_result.status = 'completed'
        validation_result.save()
        
        # Log completion
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='info',
            message='Validation completed',
            details={
                'total_rows': results['total_rows_validated'],
                'valid_rows': results['valid_rows'],
                'invalid_rows': results['invalid_rows'],
                'total_errors': len(results['errors'])
            }
        )
        
        return {
            'status': 'success',
            'validation_result_id': str(validation_result_id),
            'valid_rows': results['valid_rows'],
            'invalid_rows': results['invalid_rows']
        }
        
    except Exception as e:
        # Update status
        try:
            validation_result = ValidationResult.objects.get(id=validation_result_id)
            validation_result.status = 'failed'
            validation_result.save()
            
            ProcessingLog.objects.create(
                file=validation_result.file,
                level='error',
                message='Validation failed',
                details={'error': str(e)}
            )
        except:
            pass
        
        raise self.retry(exc=e, countdown=60)


@shared_task(bind=True, max_retries=3)
def check_duplicates_task(self, duplicate_check_id):
    """
    Check for duplicates in file
    """
    try:
        duplicate_check = DuplicateCheck.objects.get(id=duplicate_check_id)
        uploaded_file = duplicate_check.file
        
        # Log start
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='info',
            message=f'Started duplicate check on columns: {duplicate_check.columns}',
            details={'task_id': self.request.id}
        )
        
        # Load file
        processor = ExcelProcessor(
            file_path=uploaded_file.file.path,
            has_header=uploaded_file.has_header
        )
        
        # Find duplicates
        duplicate_groups = processor.find_duplicates(duplicate_check.columns)
        
        # Update duplicate check
        duplicate_check.total_duplicates = sum(group['count'] for group in duplicate_groups)
        duplicate_check.duplicate_groups = duplicate_groups
        duplicate_check.save()
        
        # Log completion
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='info',
            message='Duplicate check completed',
            details={
                'total_duplicate_groups': len(duplicate_groups),
                'total_duplicate_rows': duplicate_check.total_duplicates
            }
        )
        
        return {
            'status': 'success',
            'duplicate_check_id': str(duplicate_check_id),
            'total_duplicates': duplicate_check.total_duplicates,
            'total_groups': len(duplicate_groups)
        }
        
    except Exception as e:
        ProcessingLog.objects.create(
            file=duplicate_check.file,
            level='error',
            message='Duplicate check failed',
            details={'error': str(e)}
        )
        raise self.retry(exc=e, countdown=60)


@shared_task
def export_validation_errors(validation_result_id, output_format='xlsx'):
    """
    Export validation errors to file
    """
    try:
        validation_result = ValidationResult.objects.get(id=validation_result_id)
        
        if not validation_result.errors:
            return {'status': 'no_errors', 'message': 'No errors to export'}
        
        # Convert errors to DataFrame
        errors_df = pd.DataFrame(validation_result.errors)
        
        # Generate output filename
        output_filename = f"validation_errors_{validation_result.file.id}.{output_format}"
        output_path = f"/tmp/{output_filename}"
        
        # Export based on format
        if output_format == 'xlsx':
            errors_df.to_excel(output_path, index=False, engine='openpyxl')
        elif output_format == 'csv':
            errors_df.to_csv(output_path, index=False)
        
        return {
            'status': 'success',
            'output_file': output_path,
            'total_errors': len(validation_result.errors)
        }
        
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
