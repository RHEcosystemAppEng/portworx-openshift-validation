#!/usr/bin/env python3
"""List and read one known S3 object from an OpenShift AI workbench."""

import argparse
import hashlib
import os
import re
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--key", required=True, help="Exact object key")
    parser.add_argument(
        "--expected-sha256",
        required=True,
        help="SHA-256 digest of the local fixture",
    )
    args = parser.parse_args()

    if not re.fullmatch(r"[0-9a-fA-F]{64}", args.expected_sha256):
        parser.error("--expected-sha256 must be 64 hexadecimal characters")

    required = ("AWS_S3_BUCKET", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY")
    missing = [name for name in required if not os.environ.get(name)]
    if missing:
        parser.error("missing connection environment variables: " + ", ".join(missing))

    try:
        import boto3
        from botocore.exceptions import BotoCoreError, ClientError
    except ImportError:
        parser.error("boto3 is required in the workbench environment")

    bucket = os.environ["AWS_S3_BUCKET"]
    client = boto3.client(
        "s3",
        endpoint_url=os.environ.get("AWS_S3_ENDPOINT") or None,
        region_name=os.environ.get("AWS_DEFAULT_REGION") or None,
    )
    try:
        found = any(
            item["Key"] == args.key
            for page in client.get_paginator("list_objects_v2").paginate(
                Bucket=bucket, Prefix=args.key
            )
            for item in page.get("Contents", [])
        )
        if not found:
            print("S3 check failed: object was not listed", file=sys.stderr)
            return 1

        body = client.get_object(Bucket=bucket, Key=args.key)["Body"]
        digest = hashlib.sha256()
        try:
            for block in iter(lambda: body.read(65536), b""):
                digest.update(block)
        finally:
            body.close()
    except (BotoCoreError, ClientError, OSError) as exc:
        print(f"S3 check failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    observed = digest.hexdigest()
    if observed.lower() != args.expected_sha256.lower():
        print(f"S3 check failed: SHA-256 mismatch ({observed})", file=sys.stderr)
        return 1

    print(f"S3 check passed: {args.key} sha256={observed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
