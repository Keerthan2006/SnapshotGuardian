# SnapshotGuardian - Automated EBS Snapshot Lifecycle Management

## Overview

SnapshotGuardian is a serverless AWS automation project designed to identify stale Amazon EBS snapshots, notify administrators before deletion, and automatically remove unused snapshots after a configurable retention period.

The solution helps organizations reduce unnecessary AWS storage costs and maintain a clean cloud environment by automatically managing stale snapshots using AWS Lambda, Amazon EventBridge, Amazon SNS, and Amazon EBS.

---

## Architecture

```text
EventBridge (Daily Schedule)
        │
        ▼
Snapshot Detection Lambda
        │
        ▼
Identify Stale Snapshots
        │
        ▼
Tag Snapshot with "DeleteAfter" Timestamp
        │
        ▼
SNS Email Notification
        │
        ▼
-------------------------------------------------

EventBridge (Every 1 Minute)
        │
        ▼
Snapshot Deletion Lambda
        │
        ▼
Read DeleteAfter Tag
        │
        ▼
Delete Expired Snapshots
```

---

## AWS Services Used

| Service            | Purpose                                    |
| ------------------ | ------------------------------------------ |
| AWS Lambda         | Serverless execution of automation scripts |
| Amazon EBS         | Snapshot storage                           |
| Amazon SNS         | Email notifications                        |
| Amazon EventBridge | Scheduled execution                        |
| IAM                | Permissions management                     |
| CloudWatch         | Lambda execution monitoring                |

---

## Project Structure

```text
automated-snapshot-cleanup/
│
├── stale-snapshot-detection.py
├── stale-snapshot-deletion.py
│
|
├── initial-snapshots.jpg
├── eventbridge-scan-schedule.jpg
├── eventbridge-delete-schedule.jpg
├── sample-mail-1.jpg
├── sample-mail-2.jpg
├── snapshots-after-lambdaTrigger.jpg
│
└── README.md
```

---
## Deployment Guide

This solution uses **two AWS Lambda functions** and **two EventBridge schedules**.

### Lambda Function 1: Snapshot Detection

Create a Lambda function named:

```text
stale-snapshot-detection
```

Upload the following file:

```text
stale-snapshot-detection.py
```

Purpose:

* Scans all EBS snapshots owned by the AWS account.
* Identifies stale snapshots.
* Adds a `DeleteAfter` tag containing the future deletion timestamp.
* Sends an SNS email notification.

Configure the following environment variables:

```text
SNS_TOPIC_ARN=<your-sns-topic-arn>

DELETE_AFTER_MINUTES=60
```

Attach IAM permissions:

```text
ec2:DescribeSnapshots
ec2:DescribeVolumes
ec2:CreateTags
sns:Publish
```

---

### Lambda Function 2: Snapshot Deletion

Create a Lambda function named:

```text
stale-snapshot-deletion
```

Upload the following file:

```text
stale-snapshot-deletion.py
```

Purpose:

* Reads snapshots tagged with `DeleteAfter`.
* Compares the timestamp with the current UTC time.
* Automatically deletes expired snapshots.

Attach IAM permissions:

```text
ec2:DescribeSnapshots
ec2:DeleteSnapshot
```

---

### EventBridge Configuration

Create two EventBridge Schedules.

#### Schedule 1 – Snapshot Detection Schedule

Target:

```text
stale-snapshot-detection
```

Schedule:

```text
rate(1 day)
```

or any custom schedule.

## EventBridge Schedule for Snapshot Detection

The Detection Lambda is triggered automatically using an EventBridge schedule.

![Detection Schedule](eventbridge-scan-schedule.jpg)

---

#### Schedule 2 – Snapshot Deletion Schedule

Target:

```text
stale-snapshot-deletion
```

Schedule:

```text
rate(1 minute)
```

This rule continuously checks whether the deletion timestamp has expired.

## EventBridge Schedule for Snapshot Deletion

The Deletion Lambda executes periodically and removes snapshots whose retention period has expired.

![Deletion Schedule](eventbridge-delete-schedule.jpg)
---


## Snapshot Detection Logic

A snapshot is considered stale if:

### Condition 1

The snapshot is not associated with any volume.

```text
Snapshot
    │
    └── No Volume Found
            │
            ▼
         Stale
```

### Condition 2

The snapshot is associated with a volume, but the volume state is:

```text
available
```

This means the volume is detached and not actively being used.

```text
Snapshot
    │
    ▼
Volume Found
    │
    ▼
Volume State = available
    │
    ▼
Stale
```

---

## Initial Snapshot State

The AWS account initially contains multiple EBS snapshots before the cleanup workflow is triggered.

![Initial Snapshots](initial-snapshots.jpg)

---

## Detection Lambda Workflow

The Detection Lambda performs the following actions:

1. Retrieve all EBS snapshots owned by the AWS account.
2. Check whether the snapshot has an associated volume.
3. Validate the state of the volume.
4. Identify stale snapshots.
5. Generate a deletion timestamp.
6. Tag the snapshot with:

```text
DeleteAfter=<timestamp>
```

7. Send an SNS email notification.

Example:

```text
DeleteAfter=2026-06-22T10:30:00Z
```
---

## SNS Email Notification

When a stale snapshot is detected, an email notification is sent to administrators.

Example notification:

### Sample Notification 1

![SNS Mail 1](sample-mail-1.jpg)

### Sample Notification 2

![SNS Mail 2](sample-mail-2.jpg)

This provides administrators with an opportunity to restore or preserve the snapshot before automatic deletion.

---

## Snapshot Deletion Workflow

The Deletion Lambda runs every minute.

Steps:

1. Retrieve all snapshots.
2. Read the DeleteAfter tag.
3. Compare current UTC time with the stored timestamp.
4. Delete the snapshot if the retention period has expired.

```text
Current Time >= DeleteAfter
        │Snapshot Detection Lambda
        ▼
Delete Snapshot
```
---

## Snapshot State After Lambda Execution

After the retention period expires, stale snapshots are automatically deleted.

![Cleanup Result](snapshots-after-lambdaTrigger.jpg)

---

## Key Features

* Fully serverless architecture
* Automatic stale snapshot identification
* SNS email notifications
* Configurable deletion window
* Cost optimization
* Event-driven automation
* Tag-based lifecycle management
* Minimal operational overhead

---

## Benefits

### Cost Optimization

Removes unused snapshots that consume storage.

### Automated Governance

Ensures stale resources do not remain indefinitely.

### Improved Cloud Hygiene

Maintains a clean AWS environment.

### Reduced Manual Effort

Eliminates the need for manual snapshot audits.

---

## Author

**Nandimandalam Keerthan**

Aspiring DevOps & Cloud Engineer

GitHub: https://github.com/Keerthan2006

