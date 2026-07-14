import uuid
import asyncio
from io import BytesIO
from typing import Optional
from config.settings import settings
from PIL import Image
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError, NoCredentialsError
from mypy_boto3_s3.client import S3Client  # Импортируем тип
import logging

logger = logging.getLogger(__name__)


def _get_s3_client() -> S3Client:
    """Создаёт S3 клиент с полной типизацией"""
    client: S3Client = boto3.client(  # type: ignore[assignment]
        's3',
        endpoint_url=settings.S3_ENDPOINT,
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
        region_name='us-east-1',
        use_ssl=settings.S3_ENDPOINT.startswith('https'),
        config=Config(
            signature_version='s3v4',
            connect_timeout=5,
            read_timeout=60,
            retries={'max_attempts': 3}
        )
    )
    return client


def upload_photo_to_s3_sync(file_bytes: bytes, user_tg_id: int) -> str:
    """Синхронная загрузка фото в S3"""
    try:
        # Оптимизация фото
        image = Image.open(BytesIO(file_bytes))
        if image.mode in ('RGBA', 'P', 'LA'):
            image = image.convert('RGB')
        elif image.mode != 'RGB':
            image = image.convert('RGB')

        max_size = 1280
        if max(image.size) > max_size:
            ratio = max_size / max(image.size)
            new_size = (int(image.size[0] * ratio), int(image.size[1] * ratio))
            image = image.resize(new_size, Image.Resampling.LANCZOS)

        output = BytesIO()
        image.save(output, format='JPEG', quality=85, optimize=True, progressive=True)
        file_bytes = output.getvalue()

        s3_key = f"photos/{user_tg_id}/{uuid.uuid4()}.jpg"

        # Получаем клиент с типизацией
        s3_client = _get_s3_client()

        # Теперь put_object должен распознаваться!
        response = s3_client.put_object(
            Bucket=settings.S3_BUCKET_NAME,
            Key=s3_key,
            Body=file_bytes,
            ContentType='image/jpeg',
            ACL='public-read' if hasattr(settings, 'S3_PUBLIC_URL') and settings.S3_PUBLIC_URL else 'private',
            Metadata={'uploaded-by': str(user_tg_id)}
        )

        logger.info(f"Photo uploaded: {s3_key}, ETag: {response.get('ETag')}")
        return s3_key

    except NoCredentialsError:
        logger.error("S3 credentials not configured")
        raise
    except ClientError as e:
        logger.error(f"S3 error: {e.response['Error']['Message']}")
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise


async def upload_photo_to_s3(file_bytes: bytes, user_tg_id: int) -> str:
    """Асинхронная загрузка"""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        None,
        upload_photo_to_s3_sync,
        file_bytes,
        user_tg_id
    )


async def get_photo_url(s3_key: str) -> str:
    """Получает URL фото"""
    if not s3_key:
        raise ValueError("S3 key is empty")
    s3_key = s3_key.lstrip('/')
    base_url = settings.S3_PUBLIC_URL.rstrip('/')
    return f"{base_url}/{s3_key}"


async def check_file_exists(s3_key: str) -> bool:
    """Проверка существования файла"""
    s3_client = _get_s3_client()
    try:
        s3_client.head_object(
            Bucket=settings.S3_BUCKET_NAME,
            Key=s3_key
        )
        return True
    except ClientError as e:
        if e.response['Error']['Code'] == '404':
            return False
        raise
    except Exception:
        return False


async def delete_photo(s3_key: str) -> bool:
    """Удаление фото из S3"""
    s3_client = _get_s3_client()
    try:
        s3_client.delete_object(
            Bucket=settings.S3_BUCKET_NAME,
            Key=s3_key
        )
        logger.info(f"Deleted: {s3_key}")
        return True
    except ClientError as e:
        logger.error(f"Delete error: {e}")
        return False