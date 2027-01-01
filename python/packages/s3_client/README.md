# s3-client

S3-compatible object-storage client. Distribution `s3-client`, import `s3_client`.

## Belongs here

- `S3Client`: `start`, `stop`, `head_bucket`, `create_bucket`, `upload_file`, and `download_file`.
- `S3Api`: the boto3 operations the client uses, so tests can inject a double.

`boto3` is a dependency of this package. Apps that do not talk to S3 or MinIO do not depend on it. It is not `shared_*`.

## Does not belong here

- `ObjectStorageConfig` and `load_object_storage_config`. Those are `shared_config`.
- Bucket names. The caller passes them to each method.
- A test double. There is no `s3_client.testing`.

## Testing

- `tests/s3_client/` covers head, create, upload, download, stop, and a call before `start` against an injected double.
- `tests/s3_client/test_s3_roundtrip.py` is marked `integration` and talks to MinIO in Testcontainers. A skip is not a pass.
- Request the `log_manager` fixture. Do not construct a `LogManager`.
- `tests/fakes/recording_s3.py` and `tests/fakes/minio_store.py` are helpers for this suite. Pytest adds that directory to `pythonpath`. Do not import them from an app.
