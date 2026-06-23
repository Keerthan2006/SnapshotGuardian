import boto3
from datetime import datetime, timedelta, timezone

ec2 = boto3.client('ec2')
sns = boto3.client('sns')

SNS_TOPIC_ARN = os.environ['SNS_TOPIC_ARN']

DELETE_AFTER_MINUTES = int(os.environ['DELETE_AFTER_MINUTES'])  # 1 hour
# DELETE_AFTER_MINUTES = 1  # 1 minute


def lambda_handler(event, context):

    snapshots = ec2.describe_snapshots(
        OwnerIds=['self']
    )['Snapshots']

    for snapshot in snapshots:

        snapshot_id = snapshot['SnapshotId']

        volume_id = snapshot.get('VolumeId')

        stale = False

        if not volume_id:
            stale = True

        else:
            try:
                volume = ec2.describe_volumes(
                    VolumeIds=[volume_id]
                )['Volumes'][0]

                if volume['State'] == 'available':
                    stale = True

            except Exception:
                stale = True

        if stale:

            delete_time = (
                datetime.now(timezone.utc) +
                timedelta(minutes=DELETE_AFTER_MINUTES)
            )

            ec2.create_tags(
                Resources=[snapshot_id],
                Tags=[
                    {
                        'Key': 'DeleteAfter',
                        'Value': delete_time.isoformat()
                    }
                ]
            )

            message = (
                f"Stale Snapshot Detected\n\n"
                f"Snapshot ID: {snapshot_id}\n"
                f"Volume ID: {volume_id}\n"
                f"Deletion Time (UTC): {delete_time}\n"
            )

            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject='AWS Stale Snapshot Notification',
                Message=message
            )

    return {
        "statusCode": 200,
        "message": "Snapshot scan completed"
    }
