USER_PERMISSIONS = {
    "post:read",
    "author:read",
    "category:read",
    "about:read"
}

AUTHOR_PERMISSIONS = USER_PERMISSIONS | {
    "post:create",
    "post:update"
}

ADMIN_PERMISSIONS = AUTHOR_PERMISSIONS | {
    "post:delete",
    "user:read",
    "user:approve",
    "user:reject",
    "user:delete",
    "user:assign_role"
}

ROLE_PERMISSIONS = {
    "admin": ADMIN_PERMISSIONS,
    "user": USER_PERMISSIONS,
    "author": AUTHOR_PERMISSIONS
}


def get_permissions(role: str | None) -> set[str]:
    return ROLE_PERMISSIONS.get(role, set()).copy()