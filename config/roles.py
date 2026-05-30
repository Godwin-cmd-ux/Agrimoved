"""Role definitions and dashboard routing."""

ROLES = {
    "farmer": "Can request transport, view market prices, accept buyer offers",
    "driver": "Can accept deliveries, update status, view earnings",
    "buyer": "Can post crop demands, make payments via escrow",
    "storage_manager": "Can manage storage facilities, view bookings",
    "admin": "Full system access, manage all entities",
}

ROLE_DASHBOARDS = {
    "farmer": "farmer.dashboard",
    "driver": "driver.dashboard",
    "buyer": "buyer.dashboard",
    "storage_manager": "storage_manager.dashboard",
    "admin": "admin.dashboard",
}

PERMISSIONS = {
    "farmer": {
        "requests:create",
        "requests:read",
        "prices:read",
        "offers:read",
        "storage:book",
    },
    "driver": {"requests:read", "requests:accept", "requests:update_status"},
    "buyer": {"offers:create", "offers:read", "payments:initiate", "prices:read"},
    "storage_manager": {"storage:manage", "bookings:manage"},
    "admin": {"*"},
}


def has_permission(role, permission):
    """Return whether a role grants a permission."""
    role_permissions = PERMISSIONS.get(role, set())
    return "*" in role_permissions or permission in role_permissions
