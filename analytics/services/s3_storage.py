"""
AWS S3 Storage Service
Handles uploading and retrieving files from Amazon S3
"""
import boto3
from botocore.exceptions import NoCredentialsError, ClientError
from django.conf import settings
import os


class S3Service:
    """
    Service for interacting with AWS S3
    """
    
    def __init__(self):
        """Initialize S3 client"""
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=getattr(settings, 'AWS_ACCESS_KEY_ID', None),
            aws_secret_access_key=getattr(settings, 'AWS_SECRET_ACCESS_KEY', None),
            region_name=getattr(settings, 'AWS_REGION', 'us-east-1')
        )
        self.bucket_name = getattr(settings, 'AWS_STORAGE_BUCKET_NAME', None)
    
    def upload_file(self, file_path: str, object_name: str = None) -> dict:
        """
        Upload a file to S3 bucket
        
        Args:
            file_path: Path to file to upload
            object_name: S3 object name. If not specified, file_path basename is used
            
        Returns:
            dict: {'success': bool, 'url': str, 'error': str}
        """
        if object_name is None:
            object_name = os.path.basename(file_path)
        
        try:
            # Upload file
            self.s3_client.upload_file(file_path, self.bucket_name, object_name)
            
            # Generate URL
            url = f"https://{self.bucket_name}.s3.amazonaws.com/{object_name}"
            
            return {
                'success': True,
                'url': url,
                'error': None
            }
        except FileNotFoundError:
            return {
                'success': False,
                'url': None,
                'error': 'File not found'
            }
        except NoCredentialsError:
            return {
                'success': False,
                'url': None,
                'error': 'AWS credentials not found'
            }
        except Exception as e:
            return {
                'success': False,
                'url': None,
                'error': str(e)
            }
    
    def download_file(self, object_name: str, file_path: str) -> dict:
        """
        Download a file from S3 bucket
        
        Args:
            object_name: S3 object name
            file_path: Local path to save the file
            
        Returns:
            dict: {'success': bool, 'error': str}
        """
        try:
            self.s3_client.download_file(self.bucket_name, object_name, file_path)
            return {
                'success': True,
                'error': None
            }
        except ClientError as e:
            return {
                'success': False,
                'error': f'Error downloading from S3: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def list_files(self, prefix: str = '') -> list:
        """
        List files in S3 bucket
        
        Args:
            prefix: Filter files by prefix
            
        Returns:
            list: List of file names
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            if 'Contents' in response:
                return [obj['Key'] for obj in response['Contents']]
            return []
        except Exception as e:
            print(f"Error listing S3 files: {e}")
            return []
    
    def delete_file(self, object_name: str) -> dict:
        """
        Delete a file from S3 bucket
        
        Args:
            object_name: S3 object name
            
        Returns:
            dict: {'success': bool, 'error': str}
        """
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=object_name)
            return {
                'success': True,
                'error': None
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
