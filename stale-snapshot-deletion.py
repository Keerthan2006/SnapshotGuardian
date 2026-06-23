import boto3
from datetime import datetime, timezone

ec2 = boto3.client('ec2')


def lambda_handler(event, context):

    snapshots = ec2.describe_snapshots(
        OwnerIds=['self']
    )['Snapshots']

    current_time = datetime.now(timezone.utc)

    for snapshot in snapshots:

        tags = {
            tag['Key']: tag['Value']
            for tag in snapshot.get('Tags', [])
        }

        delete_after = tags.get('DeleteAfter')

        if not delete_after:
            continue

        delete_time = datetime.fromisoformat(delete_after)

        if current_time >= delete_time:

            try:
                ec2.delete_snapshot(
                    SnapshotId=snapshot['SnapshotId']
                )
            except Exception:
                pass

    return {
        "statusCode": 200,
        "message": "Deletion check completed"
    }
