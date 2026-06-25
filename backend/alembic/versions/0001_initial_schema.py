"""initial ACIS schema

Revision ID: 0001_initial_schema
Revises: 
Create Date: 2026-06-24
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("attacker_profiles", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("ip_address", sa.String(64), nullable=False), sa.Column("first_seen", sa.DateTime()), sa.Column("last_seen", sa.DateTime()), sa.Column("reputation_score", sa.Float()), sa.Column("notes", sa.Text()))
    op.create_index("ix_attacker_profiles_ip_address", "attacker_profiles", ["ip_address"], unique=True)
    op.create_table("sessions", sa.Column("id", sa.String(128), primary_key=True), sa.Column("attacker_ip", sa.String(64)), sa.Column("source_system", sa.String(64)), sa.Column("status", sa.String(32)), sa.Column("risk_score", sa.Float()), sa.Column("severity", sa.String(32)), sa.Column("started_at", sa.DateTime()), sa.Column("last_seen", sa.DateTime()))
    op.create_index("ix_sessions_attacker_ip", "sessions", ["attacker_ip"])
    op.create_index("ix_sessions_source_system", "sessions", ["source_system"])
    op.create_table("events", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("session_id", sa.String(128), sa.ForeignKey("sessions.id")), sa.Column("source_system", sa.String(64)), sa.Column("event_type", sa.String(64)), sa.Column("attacker_ip", sa.String(64)), sa.Column("severity", sa.String(32)), sa.Column("normalized", sa.JSON()), sa.Column("raw", sa.JSON()), sa.Column("created_at", sa.DateTime()))
    for col in ["session_id", "source_system", "event_type", "attacker_ip", "created_at"]:
        op.create_index(f"ix_events_{col}", "events", [col])
    op.create_table("incidents", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("session_id", sa.String(128), sa.ForeignKey("sessions.id")), sa.Column("attacker_ip", sa.String(64)), sa.Column("source_system", sa.String(64)), sa.Column("severity", sa.String(32)), sa.Column("score", sa.Float()), sa.Column("status", sa.String(32)), sa.Column("title", sa.String(255)), sa.Column("summary", sa.Text()), sa.Column("reasons", sa.JSON()), sa.Column("recommended_response", sa.String(128)), sa.Column("created_at", sa.DateTime()), sa.Column("updated_at", sa.DateTime()))
    op.create_index("ix_incidents_session_id", "incidents", ["session_id"])
    op.create_index("ix_incidents_attacker_ip", "incidents", ["attacker_ip"])
    op.create_table("responses", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("incident_id", sa.Integer(), sa.ForeignKey("incidents.id")), sa.Column("session_id", sa.String(128)), sa.Column("action_type", sa.String(64)), sa.Column("target", sa.String(128)), sa.Column("status", sa.String(32)), sa.Column("details", sa.JSON()), sa.Column("created_at", sa.DateTime()))
    op.create_table("reports", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("incident_id", sa.Integer(), sa.ForeignKey("incidents.id")), sa.Column("format", sa.String(16)), sa.Column("path", sa.String(512)), sa.Column("content", sa.Text()), sa.Column("created_at", sa.DateTime()))
    op.create_index("ix_reports_incident_id", "reports", ["incident_id"])

def downgrade() -> None:
    for table in ["reports", "responses", "incidents", "events", "sessions", "attacker_profiles"]:
        op.drop_table(table)
