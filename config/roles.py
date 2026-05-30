"""Role definitions and permissions for RBAC."""
ROLES = {
    'farmer': 'Can request transport, view market prices, accept buyer offers',
    'driver': 'Can accept deliveries, update status, view earnings',
    'buyer': 'Can post crop demands, make payments via escrow',
    'storage_manager': 'Can manage storage facilities, view bookings',
    'admin': 'Full system access, manage all entities',
}
ROLE_REDIRECTS = {'farmer':'farmer.dashboard','driver':'driver.dashboard','buyer':'buyer.dashboard','storage_manager':'storage_manager.dashboard','admin':'admin.dashboard'}
PERMISSIONS = {
    'farmer': {'request:create','request:view-own','offer:accept','storage:book','market:view'},
    'driver': {'request:view-open','request:accept','request:update-status','earnings:view','market:view'},
    'buyer': {'offer:create','offer:view-own','payment:initiate','market:view'},
    'storage_manager': {'storage:manage-own','booking:manage-own','market:view'},
    'admin': {'*'},
}
def has_permission(role: str, permission: str) -> bool:
    """Return whether a role has a permission."""
    return '*' in PERMISSIONS.get(role, set()) or permission in PERMISSIONS.get(role, set())
