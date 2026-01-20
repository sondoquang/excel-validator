"""
Celery Tasks for Data Transformation
"""
from celery import shared_task
from apps.mapping.models import MappingTemplate, TransformationLog
from apps.files.models import UploadedFile, ProcessingLog
from apps.files.services.excel_processor import ExcelProcessor
import pandas as pd
from datetime import datetime
from django.core.files.base import ContentFile
import os


@shared_task(bind=True, max_retries=3)
def transform_data_task(self, file_id, template_id):
    """
    Transform data according to mapping template
    """
    try:
        uploaded_file = UploadedFile.objects.get(id=file_id)
        template = MappingTemplate.objects.get(id=template_id)
        
        # Create transformation log
        transformation_log = TransformationLog.objects.create(
            file=uploaded_file,
            template=template
        )
        
        # Log start
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='info',
            message=f'Started data transformation with template: {template.name}',
            details={'task_id': self.request.id}
        )
        
        # Load file
        processor = ExcelProcessor(
            file_path=uploaded_file.file.path,
            has_header=uploaded_file.has_header
        )
        
        # Apply transformations
        transformed_df, errors = apply_transformations(
            processor.df,
            template
        )
        
        # Save transformed file
        output_filename = f"transformed_{uploaded_file.original_filename}"
        output_path = f"/tmp/{output_filename}"
        transformed_df.to_excel(output_path, index=False, engine='openpyxl')
        
        # Save to model
        with open(output_path, 'rb') as f:
            transformation_log.output_file.save(
                output_filename,
                ContentFile(f.read())
            )
        
        # Update log
        transformation_log.total_rows_processed = len(processor.df)
        transformation_log.successful_rows = len(processor.df) - len(errors)
        transformation_log.failed_rows = len(errors)
        transformation_log.errors = errors
        transformation_log.save()
        
        # Clean up temp file
        if os.path.exists(output_path):
            os.remove(output_path)
        
        # Log completion
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='info',
            message='Data transformation completed',
            details={
                'total_rows': transformation_log.total_rows_processed,
                'successful_rows': transformation_log.successful_rows,
                'failed_rows': transformation_log.failed_rows
            }
        )
        
        return {
            'status': 'success',
            'transformation_log_id': str(transformation_log.id),
            'output_file': transformation_log.output_file.url
        }
        
    except Exception as e:
        ProcessingLog.objects.create(
            file=uploaded_file,
            level='error',
            message='Data transformation failed',
            details={'error': str(e)}
        )
        raise self.retry(exc=e, countdown=60)


def apply_transformations(df: pd.DataFrame, template: MappingTemplate):
    """
    Apply transformation rules to DataFrame
    """
    transformed_df = pd.DataFrame()
    errors = []
    
    # Get all mappings for this template
    mappings = template.mappings.all()
    
    for mapping in mappings:
        source_col = mapping.source_column
        target_col = mapping.target_column
        transformation = mapping.transformation
        
        # Check if source column exists
        if source_col not in df.columns:
            if mapping.is_required and mapping.default_value:
                # Use default value
                transformed_df[target_col] = mapping.default_value
            continue
        
        # Copy column
        transformed_df[target_col] = df[source_col].copy()
        
        # Apply transformations
        if transformation:
            trans_type = transformation.get('type')
            
            for idx, value in transformed_df[target_col].items():
                if pd.isna(value):
                    continue
                
                try:
                    if trans_type == 'trim':
                        transformed_df.at[idx, target_col] = str(value).strip()
                    
                    elif trans_type == 'uppercase':
                        transformed_df.at[idx, target_col] = str(value).upper()
                    
                    elif trans_type == 'lowercase':
                        transformed_df.at[idx, target_col] = str(value).lower()
                    
                    elif trans_type == 'date_format':
                        from_format = transformation.get('from', '%Y-%m-%d')
                        to_format = transformation.get('to', '%Y-%m-%d')
                        date_obj = datetime.strptime(str(value), from_format)
                        transformed_df.at[idx, target_col] = date_obj.strftime(to_format)
                    
                    elif trans_type == 'replace':
                        old_value = transformation.get('old')
                        new_value = transformation.get('new')
                        if str(value) == str(old_value):
                            transformed_df.at[idx, target_col] = new_value
                    
                    elif trans_type == 'mapping':
                        value_map = transformation.get('values', {})
                        transformed_df.at[idx, target_col] = value_map.get(
                            str(value),
                            value
                        )
                    
                    elif trans_type == 'concat':
                        # Concatenate multiple columns
                        columns = transformation.get('columns', [])
                        separator = transformation.get('separator', ' ')
                        values = [str(df.at[idx, col]) for col in columns if col in df.columns]
                        transformed_df.at[idx, target_col] = separator.join(values)
                    
                except Exception as e:
                    errors.append({
                        'row': int(idx) + 2,
                        'column': target_col,
                        'original_value': str(value),
                        'error': str(e),
                        'transformation': trans_type
                    })
    
    return transformed_df, errors
