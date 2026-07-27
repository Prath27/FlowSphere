"""
Role-Based Access Control (RBAC) Module for UrbanPulse ITS.

Defines role permissions (ADMIN, TRAFFIC_OPERATOR, ANALYST, VIEWER)
and provides authorization validators for protected control room endpoints.
"""

import sys
import os
from typing import Dict, List, Set, Optional
from fastapi import HTTPException, Header

from utils.logger import get_logger

logger = get_logger("RBACSecurity")


class UserRole:
    """Supported Enterprise ITS User Roles."""
    ADMIN = "ADMIN"
    TRAFFIC_OPERATOR = "TRAFFIC_OPERATOR"
    ANALYST = "ANALYST"
    VIEWER = "VIEWER"


# Endpoint Permission Hierarchy Matrix
ROLE_PERMISSIONS: Dict[str, Set[str]] = {
    UserRole.ADMIN: {"*"},
    UserRole.TRAFFIC_OPERATOR: {
        "read:all",
        "action:incident_acknowledge",
        "action:incident_assign",
        "action:incident_escalate",
        "action:incident_resolve",
        "action:run_simulation"
    },
    UserRole.ANALYST: {
        "read:all",
        "read:predictions",
        "read:analytics",
        "read:ml_status",
        "action:run_simulation"
    },
    UserRole.VIEWER: {
        "read:all"
    }
}


def verify_role_permission(required_permission: str, x_user_role: Optional[str] = Header(default="TRAFFIC_OPERATOR")) -> str:
    """
    Validates if user role has required permission.

    Args:
        required_permission (str): Permission scope string required for endpoint.
        x_user_role (str): Role passed in X-User-Role header (defaults to TRAFFIC_OPERATOR for dev).

    Returns:
        str: Validated user role name.
    """
    role = (x_user_role or "TRAFFIC_OPERATOR").upper()

    if role not in ROLE_PERMISSIONS:
        logger.warning(f"[SECURITY BREACH] Unknown role '{role}' attempted access to permission '{required_permission}'.")
        raise HTTPException(status_code=403, detail=f"Access Denied: Invalid role '{role}'.")

    user_perms = ROLE_PERMISSIONS[role]
    if "*" in user_perms or "read:all" in user_perms and required_permission.startswith("read:"):
        return role

    if required_permission in user_perms:
        return role

    logger.warning(f"[SECURITY BREACH] Role '{role}' denied access to restricted action '{required_permission}'.")
    raise HTTPException(
        status_code=403,
        detail=f"Access Denied: Role '{role}' lacks required permission '{required_permission}'."
    )
