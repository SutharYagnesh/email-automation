from flask import Blueprint, render_template, session, jsonify
from concurrent.futures import ThreadPoolExecutor
from app.db import get_db
from app.routes.auth import login_required

dashboard_bp = Blueprint("dashboard", __name__)


def _sent_email_status_counts(db, user_id):
    pipeline = [
        {"$match": {"user_id": user_id}},
        {"$group": {
            "_id": "$status",
            "count": {"$sum": 1},
        }},
    ]
    counts = {row["_id"]: row["count"] for row in db.sent_emails.aggregate(pipeline)}
    total = sum(counts.values())
    delivered = sum(counts.get(status, 0) for status in ("delivered", "opened", "replied"))
    opened = counts.get("opened", 0) + counts.get("replied", 0)
    replied = counts.get("replied", 0)
    sent = counts.get("sent", 0)
    failed = counts.get("failed", 0)
    not_opened = max(0, delivered - opened)

    return {
        "total_emails_sent": total,
        "sent_count": sent,
        "delivered_count": delivered,
        "opened_count": opened,
        "not_opened_count": not_opened,
        "replied_count": replied,
        "failed_count": failed,
    }


def _dashboard_stats(db, user_id):
    with ThreadPoolExecutor(max_workers=4, thread_name_prefix="dashboard") as executor:
        sent_future = executor.submit(_sent_email_status_counts, db, user_id)
        contacts_future = executor.submit(db.contacts.count_documents, {"user_id": user_id})
        groups_future = executor.submit(db.groups.count_documents, {"user_id": user_id})
        campaigns_future = executor.submit(db.campaigns.count_documents, {"user_id": user_id})
        sent_stats = sent_future.result()
    stats = {
        "total_contacts": contacts_future.result(),
        "total_groups": groups_future.result(),
        "total_campaigns": campaigns_future.result(),
        **sent_stats,
    }
    stats["open_rate"] = round(
        sent_stats["opened_count"] / sent_stats["delivered_count"] * 100, 1
    ) if sent_stats["delivered_count"] else 0.0
    stats["reply_rate"] = round(
        sent_stats["replied_count"] / sent_stats["delivered_count"] * 100, 1
    ) if sent_stats["delivered_count"] else 0.0
    return stats


@dashboard_bp.route("/")
@login_required
def index():
    user_id = session.get("user_id")
    db = get_db()
    stats = _dashboard_stats(db, user_id)

    recent_campaigns = list(
        db.campaigns.find(
            {"user_id": user_id},
            {
                "name": 1,
                "status": 1,
                "total_recipients": 1,
                "sent_count": 1,
                "opened_count": 1,
                "replied_count": 1,
                "created_at": 1,
            },
        ).sort("created_at", -1).limit(5)
    )
    for c in recent_campaigns:
        c["_id"] = str(c["_id"])

    chart_data = {
        "labels": ["Delivered (Unopened)", "Opened", "Replied", "Failed"],
        "series": [
            stats["not_opened_count"],
            max(0, stats["opened_count"] - stats["replied_count"]),
            stats["replied_count"],
            stats["failed_count"],
        ],
    }
    return render_template(
        "dashboard/index.html",
        stats=stats,
        recent_campaigns=recent_campaigns,
        chart_data=chart_data,
    )

@dashboard_bp.route("/api/dashboard/stats")
@login_required
def stats_api():
    user_id = session.get("user_id")
    db = get_db()
    stats = _dashboard_stats(db, user_id)
    chart_data = {
        "labels": ["Delivered (Unopened)", "Opened", "Replied", "Failed"],
        "series": [
            stats["not_opened_count"],
            max(0, stats["opened_count"] - stats["replied_count"]),
            stats["replied_count"],
            stats["failed_count"],
        ],
    }
    return jsonify(chart_data)
